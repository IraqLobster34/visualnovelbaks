################################################################################
## Discord Rich Presence — pure-Python cross-platform Local IPC client
##
## Zero external dependencies (no pypresence / DLLs required).
## Works on Windows (\\.\pipe\discord-ipc-0..9), Linux, and macOS.
## Runs completely off the Ren'Py main thread: never blocks startup or frames,
## auto-reconnects if Discord launches mid-game, and clears presence on exit.
##
## Setup:
##   1. Create an app at https://discord.com/developers/applications
##      named «История Ларри Бакса».
##   2. Paste its Application ID into `config.discord_client_id` in options.rpy.
##   3. (Optional) Upload a 512x512 icon named `cover` under Rich Presence ->
##      Art Assets (ready-made image: tools/discord_assets/cover.png).
################################################################################

default persistent.discord_rpc = True
default discord_rpc_location = ""

init -1 python:
    import io
    import json
    import os
    import socket
    import struct
    import sys
    import threading
    import time
    import uuid


init python:
    class _DiscordIPCTransport(object):
        """Low-level binary framing transport for Discord Local IPC."""

        OP_HANDSHAKE = 0
        OP_FRAME = 1
        OP_CLOSE = 2
        OP_PING = 3
        OP_PONG = 4

        def __init__(self):
            self._fh = None
            self._sock = None
            self._is_win = (sys.platform == "win32")

        @property
        def connected(self):
            return (self._fh is not None) or (self._sock is not None)

        def _unix_candidate_paths(self):
            bases = []
            for env_key in ("XDG_RUNTIME_DIR", "TMPDIR", "TMP", "TEMP"):
                val = os.environ.get(env_key)
                if val and val not in bases:
                    bases.append(val)
            if "/tmp" not in bases:
                bases.append("/tmp")
            subpaths = ("", "app/com.discordapp.Discord", "snap.discord")
            for base in bases:
                for sub in subpaths:
                    folder = os.path.join(base, sub) if sub else base
                    for idx in range(10):
                        yield os.path.join(folder, "discord-ipc-{}".format(idx))

        def connect(self, client_id):
            self.close()
            self.last_error = ""
            if self._is_win:
                last_e = None
                for idx in range(10):
                    pipe_path = r"\\.\pipe\discord-ipc-{}".format(idx)
                    try:
                        fh = io.open(pipe_path, "r+b", buffering=0)
                        self._fh = fh
                        break
                    except OSError as e:
                        last_e = e
                        continue
                if self._fh is None:
                    self.last_error = "open: {}".format(last_e)
                    return False
            else:
                for sock_path in self._unix_candidate_paths():
                    if not os.path.exists(sock_path):
                        continue
                    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                    s.settimeout(2.0)
                    try:
                        s.connect(sock_path)
                        self._sock = s
                        break
                    except OSError:
                        try:
                            s.close()
                        except OSError:
                            pass
                if self._sock is None:
                    self.last_error = "no_unix_sock"
                    return False

            try:
                self.send(self.OP_HANDSHAKE, {"v": 1, "client_id": str(client_id)})
                op, data = self.recv()
                if op == self.OP_FRAME and hasattr(data, "get") and data.get("evt") == "READY":
                    return True
                self.last_error = "bad_ready: op={} evt={}".format(op, data.get("evt") if hasattr(data, "get") else data)
            except Exception as e:
                self.last_error = "handshake: {}: {}".format(type(e).__name__, e)

            self.close()
            return False

        def send(self, opcode, payload):
            raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            packet = struct.pack("<II", opcode, len(raw)) + raw
            if self._fh is not None:
                self._fh.write(packet)
                self._fh.flush()
            elif self._sock is not None:
                self._sock.sendall(packet)
            else:
                raise OSError("Discord IPC not connected")

        def _read_exact(self, size):
            chunks = []
            remaining = size
            while remaining > 0:
                if self._fh is not None:
                    chunk = self._fh.read(remaining)
                elif self._sock is not None:
                    chunk = self._sock.recv(remaining)
                else:
                    raise OSError("Discord IPC not connected")
                if not chunk:
                    raise OSError("Discord IPC closed by peer")
                chunks.append(chunk)
                remaining -= len(chunk)
            return b"".join(chunks)

        def recv(self):
            header = self._read_exact(8)
            opcode, length = struct.unpack("<II", header)
            if length > 1024 * 1024:
                raise OSError("Discord IPC frame too large")
            body = self._read_exact(length)
            try:
                parsed = json.loads(body.decode("utf-8"))
            except Exception:
                parsed = {}
            return opcode, parsed

        def close(self):
            if self._fh is not None:
                try:
                    self.send(self.OP_CLOSE, {})
                except Exception:
                    pass
                try:
                    self._fh.close()
                except Exception:
                    pass
                self._fh = None
            if self._sock is not None:
                try:
                    self.send(self.OP_CLOSE, {})
                except Exception:
                    pass
                try:
                    self._sock.close()
                except Exception:
                    pass
                self._sock = None


    class DiscordRPCManager(object):
        """Asynchronous Rich Presence controller for Ren'Py."""

        RECONNECT_INTERVAL = 15.0
        MIN_PUSH_INTERVAL = 0.5

        def __init__(self):
            self._lock = threading.Lock()
            self._wake = threading.Event()
            self._stop = False
            self._started = False
            self._thread = None
            self._transport = _DiscordIPCTransport()
            self._session_start = int(time.time())
            self._desired = None
            self._last_sent = None
            self._last_sent_at = 0.0
            self._last_connect_try = 0.0
            self._connected = False
            self._status_code = "idle"
            self._last_error = ""

        def get_client_id(self):
            cid = getattr(renpy.store, "DISCORD_CLIENT_ID", "") or ""
            if not cid:
                cid = os.environ.get("DISCORD_CLIENT_ID", "")
            cid = str(cid).strip()
            if not cid or not cid.isdigit():
                return ""
            return cid

        def is_enabled(self):
            if getattr(renpy, "emscripten", False) or renpy.variant("mobile"):
                return False
            val = getattr(persistent, "discord_rpc", True)
            return True if val is None else bool(val)

        def status_label(self):
            if not self.is_enabled():
                return "Отключено"
            if not self.get_client_id():
                return "Укажите Application ID в options.rpy"
            if self._connected:
                return "Подключено к Discord"
            return "Ожидание Discord"

        def start(self):
            with self._lock:
                if self._started:
                    return
                self._started = True
                self._stop = False
                self._thread = threading.Thread(
                    target=self._worker_loop,
                    name="RenPyDiscordRPC",
                    daemon=True,
                )
                self._thread.start()

        def set_activity(self, details, state=None, large_image="cover", large_text=None, small_image=None, small_text=None):
            activity = {
                "type": 0,
                "details": str(details)[:128],
                "timestamps": {"start": self._session_start},
            }
            if state:
                activity["state"] = str(state)[:128]
            assets = {}
            if large_image:
                assets["large_image"] = str(large_image)
                assets["large_text"] = str(large_text or (config.name + " · УВС–19F"))[:128]
            if small_image:
                assets["small_image"] = str(small_image)
                if small_text:
                    assets["small_text"] = str(small_text)[:128]
            if assets:
                activity["assets"] = assets

            with self._lock:
                if self._desired == activity:
                    return
                self._desired = activity
            self._wake.set()

        def clear(self):
            with self._lock:
                self._desired = None
            self._wake.set()

        def notify_settings_changed(self):
            self._wake.set()

        def shutdown(self):
            self._stop = True
            self._wake.set()
            if self._thread is not None and self._thread.is_alive():
                self._thread.join(timeout=0.6)
            self._transport.close()
            self._connected = False

        def _send_set_activity(self, activity):
            payload = {
                "cmd": "SET_ACTIVITY",
                "args": {
                    "pid": os.getpid(),
                    "activity": activity,
                },
                "nonce": str(uuid.uuid4()),
            }
            self._transport.send(self._transport.OP_FRAME, payload)
            op, _ = self._transport.recv()
            if op == self._transport.OP_CLOSE:
                raise OSError("Discord closed connection")

        def _worker_loop(self):
            try:
                self._worker_loop_inner()
            except Exception as e:
                self._last_error = "{}: {}".format(type(e).__name__, e)
                self._connected = False
                self._status_code = "error"

        def _worker_loop_inner(self):
            while not self._stop:
                self._wake.wait(timeout=0.5)
                self._wake.clear()
                if self._stop:
                    break

                enabled = self.is_enabled()
                client_id = self.get_client_id()

                if (not enabled) or (not client_id):
                    if self._transport.connected:
                        try:
                            self._send_set_activity(None)
                        except Exception:
                            pass
                        self._transport.close()
                    self._connected = False
                    self._last_sent = None
                    self._status_code = "disabled" if not enabled else "no_client_id"
                    continue

                now = time.monotonic()
                if not self._transport.connected:
                    if self._last_connect_try > 0.0 and (now - self._last_connect_try) < self.RECONNECT_INTERVAL:
                        continue
                    self._last_connect_try = now
                    ok = self._transport.connect(client_id)
                    self._connected = ok
                    self._last_sent = None
                    if not ok:
                        self._status_code = "waiting"
                        continue
                    self._status_code = "connected"

                with self._lock:
                    desired = self._desired

                if desired != self._last_sent:
                    if self._last_sent_at > 0.0 and (now - self._last_sent_at) < self.MIN_PUSH_INTERVAL:
                        self._wake.set()
                        time.sleep(0.20)
                        continue
                    try:
                        self._send_set_activity(desired)
                        self._last_sent = desired
                        self._last_sent_at = time.monotonic()
                        self._last_error = ""
                    except Exception as e:
                        self._last_error = "{}: {}".format(type(e).__name__, e)
                        self._transport.close()
                        self._connected = False
                        self._last_sent = None
                        self._last_connect_try = time.monotonic()
                        self._status_code = "waiting"

            # Final clean clear on exit
            if self._transport.connected:
                try:
                    self._send_set_activity(None)
                except Exception:
                    pass
                self._transport.close()
                self._connected = False


    discord_rpc = DiscordRPCManager()

    def _discord_pretty_location(raw):
        if not raw:
            return ""
        text = str(raw).strip()
        if not text:
            return ""
        # Keep acronyms intact while converting ALL-CAPS Russian headers to neat title/sentence case
        tokens = text.split("·")
        cleaned = []
        for part in tokens:
            p = part.strip()
            if not p:
                continue
            if p.upper() == p and any(ch.isalpha() for ch in p):
                # Preserve SCP-939, УВС–19F, Б-4, №4, etc.
                words = p.split(" ")
                out_words = []
                for idx, w in enumerate(words):
                    if (
                        w.startswith("SCP")
                        or w.startswith("УВС")
                        or w.startswith("ОВС")
                        or w.startswith("СВТ")
                        or ("-" in w and any(c.isdigit() for c in w))
                        or ("–" in w and any(c.isdigit() for c in w))
                    ):
                        out_words.append(w)
                    elif idx == 0:
                        out_words.append(w[:1].upper() + w[1:].lower())
                    else:
                        out_words.append(w.lower())
                cleaned.append(" ".join(out_words))
            else:
                cleaned.append(p)
        return " · ".join(cleaned)

    def discord_rpc_set_location(location=""):
        global discord_rpc_location
        discord_rpc_location = str(location or "")
        discord_rpc_refresh()

    def discord_rpc_toggle():
        persistent.discord_rpc = not bool(persistent.discord_rpc)
        discord_rpc.notify_settings_changed()
        if persistent.discord_rpc:
            discord_rpc_refresh()
        renpy.restart_interaction()

    def _discord_current_location():
        hdr = renpy.get_screen("scene_header")
        if hdr is not None:
            scope_loc = hdr.scope.get("location")
            if scope_loc:
                return str(scope_loc)
        return str(discord_rpc_location or "")

    def discord_rpc_refresh():
        discord_rpc.start()

        in_main_menu = bool(
            getattr(renpy.store, "main_menu", False)
            or getattr(renpy.context(), "_main_menu", False)
            or renpy.get_screen("main_menu")
        )

        if in_main_menu:
            # Keep one clean Main Menu activity so flipping dossier pages never hits Discord's rate limit.
            discord_rpc.set_activity(
                details="В главном меню",
                state="Архив УВС–19F · v" + config.version,
                large_image="cover",
                large_text=config.name + " · УВС–19F",
            )
            return

        if renpy.get_screen("ch3_end_card"):
            discord_rpc.set_activity(
                details="Глава 3 · Конец записи",
                state="Ламперуж и Сович",
                large_image="cover",
            )
            return

        if renpy.get_screen("end_card"):
            ch_now = str(getattr(renpy.store, "chapter", "") or "")
            is_ch2 = ("ТРИБУНАЛ" in ch_now.upper())
            discord_rpc.set_activity(
                details=("Глава 2 · Конец записи" if is_ch2 else "Глава 1 · Конец записи"),
                state=("Внутренний трибунал" if is_ch2 else "Кадровое решение"),
                large_image="cover",
            )
            return

        # Avoid pushing a spurious Chapter 1 status during splash/startup before any gameplay screen exists.
        if not (
            renpy.get_screen("say")
            or renpy.get_screen("scene_header")
            or renpy.get_screen("vn_intertitle")
            or renpy.get_screen("ch3_intertitle")
        ):
            return

        ch = str(getattr(renpy.store, "chapter", "") or "")
        loc = _discord_pretty_location(_discord_current_location())

        if ch.startswith("ГЛАВА 3"):
            details = "Глава 3 · Ламперуж и Сович"
            state = loc or "Научная служба УВС–19F"
        elif "ТРИБУНАЛ" in ch.upper():
            details = "Глава 2 · Внутренний трибунал"
            state = loc or "Переговорная Б-4"
        else:
            details = "Глава 1 · Кадровое решение"
            state = loc or "Кабинет директора"

        discord_rpc.set_activity(
            details=details,
            state=state,
            large_image="cover",
            large_text=config.name + " · УВС–19F",
        )

    # Start automatically & refresh cleanly on every game interaction and shutdown
    config.start_callbacks.append(discord_rpc.start)
    config.after_load_callbacks.append(discord_rpc_refresh)
    config.interact_callbacks.append(discord_rpc_refresh)
    config.quit_callbacks.append(discord_rpc.shutdown)
