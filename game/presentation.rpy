################################################################################
## Единая презентация и 2-кадровый CG-движок (Стандарт 0.5 — Главы 1, 2 и 3)
################################################################################

init -10 python:
    import time as _vn_time

    vn_speaking_actor = ""
    vn_speech_started_at = 0.0

    def vn_speech_cb(actor_id):
        def _cb(event, interact=True, **kwargs):
            global vn_speaking_actor, vn_speech_started_at
            if not interact:
                return
            if event == "begin":
                vn_speaking_actor = actor_id
                vn_speech_started_at = _vn_time.monotonic()
                renpy.restart_interaction()
            elif event in ("slow_done", "end"):
                if vn_speaking_actor == actor_id:
                    vn_speaking_actor = ""
                    renpy.restart_interaction()
        return _cb

    # Smooth anime 2-frame speech rhythm with natural closed pauses (always starts OPEN on t=0)
    VN_TALK_CADENCE = (1, 1, 0, 1, 0, 0, 1, 1, 0, 1, 0)

    def vn_two_frame_talk(st, at, actor, closed_img, open_img):
        if vn_speaking_actor == actor:
            elapsed = max(0.0, _vn_time.monotonic() - vn_speech_started_at)
            idx = int(elapsed / 0.135) % len(VN_TALK_CADENCE)
            return (open_img if VN_TALK_CADENCE[idx] else closed_img, 0.06)
        return (closed_img, 0.06)

    def vn_ensemble_talk(st, at, base_img, actor_open_imgs):
        open_img = actor_open_imgs.get(vn_speaking_actor)
        if open_img is not None:
            elapsed = max(0.0, _vn_time.monotonic() - vn_speech_started_at)
            idx = int(elapsed / 0.135) % len(VN_TALK_CADENCE)
            return (open_img if VN_TALK_CADENCE[idx] else base_img, 0.06)
        return (base_img, 0.06)

    def vn_cg_static(path, fallback_path=None):
        if fallback_path and not renpy.loadable(path):
            return Transform(fallback_path, size=(1920, 1080))
        return Transform(path, size=(1920, 1080))

    def vn_cg_talk(actor, closed_path, open_path, fallback_closed=None, fallback_open=None):
        if fallback_closed and not renpy.loadable(closed_path):
            closed_path = fallback_closed
            open_path = fallback_open or ""
        closed_img = Transform(closed_path, size=(1920, 1080))
        if open_path and renpy.loadable(open_path):
            return DynamicDisplayable(
                vn_two_frame_talk,
                actor=actor,
                closed_img=closed_img,
                open_img=vn_cg_open_cel(closed_img, open_path),
            )
        return closed_img

    def vn_cg_open_cel(base_img, open_path):
        # A registered transparent cel keeps the background and other actors pixel-identical.
        return Composite((1920, 1080), (0, 0), base_img, (0, 0), open_path)

    def vn_cg_ensemble(base_path, actor_open_paths=None, fallback_path=None):
        """Multi-character ensemble CG: keeps ALL characters on screen simultaneously and
        animates ONLY the currently speaking character's cel-locked open-mouth frame."""
        if fallback_path and not renpy.loadable(base_path):
            return Transform(fallback_path, size=(1920, 1080))
        base_img = Transform(base_path, size=(1920, 1080))
        loaded_opens = {}
        if actor_open_paths:
            for actor_id, open_path in actor_open_paths.items():
                if open_path and renpy.loadable(open_path):
                    loaded_opens[actor_id] = vn_cg_open_cel(base_img, open_path)
        if loaded_opens:
            return DynamicDisplayable(
                vn_ensemble_talk,
                base_img=base_img,
                actor_open_imgs=loaded_opens,
            )
        return base_img


    VN_SPEAKER_COLORS = {
        "Ларри Бакс": "#e4c49b",
        "Молли Брандо": "#e7afbc",
        "Александр Морэ": "#a6bdcf",
        "Секретарь · внутренняя связь": "#a9c9bf",
        "Джейкоб Фазен": "#c9b9cf",
        "Ирвин Болдерик": "#a6bdcf",
        "Уильям Ламперуж": "#e87979",
        "Михаил Сович": "#a9c6d9",
        "Артур Финч · внутренняя линия": "#a9c9bf",
    }

    VN_END_CARDS = {
        1: {
            "code": "УВС–19F / ГЛАВА 1 ИЗ 3",
            "stamp": "ПРОТОКОЛ ЗАКРЫТ",
            "quote": "«Ты ведь никогда не умел просто уйти.»",
            "next_btn": "Перейти к главе 2",
            "next_sub": "Глава 2 · Внутренний Трибунал",
            "next_label": "chapter_two",
            "bg": "images/ch1_full/c1_12_brando_alone_end_closed.png",
        },
        2: {
            "code": "УВС–19F / ГЛАВА 2 ИЗ 3",
            "stamp": "ПРОТОКОЛ ЗАКРЫТ",
            "quote": "«Что ж. Пожалуй, пора сменить специальность.»",
            "next_btn": "Перейти к главе 3",
            "next_sub": "Глава 3 · Ламперуж и Сович",
            "next_label": "chapter_three",
            "bg": "images/ch2_full/c2_16_corridor_depart.png",
        },
        3: {
            "code": "УВС–19F / ГЛАВА 3 ИЗ 3",
            "stamp": "ДЕЛО ПРИОСТАНОВЛЕНО",
            "quote": "«...его друг только что перевернул доску в очередной раз — и шёл прямиком в его службу.»",
            "next_btn": "Переиграть главу 3",
            "next_sub": "Глава 3 · Ламперуж и Сович",
            "next_label": "chapter_three",
            "bg": "images/ch3_act45/act45_08_old_photo.png",
        },
    }

    def vn_update_scene_meta(location):
        store.current_location = location
        ch = getattr(store, "chapter", "")
        if ch and location:
            store.save_name = f"{ch} · {location}"
        elif ch:
            store.save_name = ch
        else:
            store.save_name = location
        discord_rpc_set_location(location)

    def vn_mark_chapter_completed(chapter_num):
        done = list(getattr(persistent, "chapters_completed", None) or [])
        if chapter_num not in done:
            done.append(chapter_num)
            done.sort()
            persistent.chapters_completed = done
            renpy.save_persistent()


transform vn_ctc_anim:
    subpixel True
    xpos 1676 xanchor 1.0 ypos 1020 yanchor 0.5
    alpha 0.0
    linear 0.14 alpha 1.0
    block:
        ease 0.55 xoffset 5 alpha 1.0
        ease 0.55 xoffset 0 alpha 0.45
        repeat

image vn_ctc = At(Text("▸", font="DejaVuSans.ttf", size=22, color="#d8b68c"), vn_ctc_anim)

transform vn_header_appear:
    on show:
        alpha 0.0 yoffset -10
        easeout 0.22 alpha 1.0 yoffset 0
    on replace:
        alpha 0.55
        easeout 0.18 alpha 1.0

transform vn_auto_dot_pulse:
    alpha 1.0
    ease 0.7 alpha 0.32
    ease 0.7 alpha 1.0
    repeat

transform vn_intertitle_fade:
    on show:
        alpha 0.0 yoffset 8
        easeout 0.35 alpha 1.0 yoffset 0


define bucks = Character(
    "Ларри Бакс",
    who_color="#e4c49b",
    callback=vn_speech_cb("bucks"),
    ctc="vn_ctc",
    ctc_position="fixed",
)
define brando = Character(
    "Молли Брандо",
    who_color="#e7afbc",
    callback=vn_speech_cb("brando"),
    ctc="vn_ctc",
    ctc_position="fixed",
)
define more = Character(
    "Александр Морэ",
    who_color="#a6bdcf",
    callback=vn_speech_cb("more"),
    ctc="vn_ctc",
    ctc_position="fixed",
)
define secretary = Character(
    "Секретарь · внутренняя связь",
    who_color="#a9c9bf",
    ctc="vn_ctc",
    ctc_position="fixed",
)
define fazen = Character(
    "Джейкоб Фазен",
    who_color="#c9b9cf",
    callback=vn_speech_cb("fazen"),
    ctc="vn_ctc",
    ctc_position="fixed",
)
define bolderik = Character(
    "Ирвин Болдерик",
    who_color="#a6bdcf",
    callback=vn_speech_cb("bolderik"),
    ctc="vn_ctc",
    ctc_position="fixed",
)
define narrator = Character(
    None,
    what_color="#ddd4c8",
    ctc="vn_ctc",
    ctc_position="fixed",
)

default active_speaker = ""
default chapter = "ГЛАВА 1 · КАДРОВОЕ РЕШЕНИЕ"

image bg office = Transform("images/office-scp-v2.png", size=(1920, 1080))

# Clean archival chapter / time-skip intertitle screen shared by Chapters 1–3
screen vn_intertitle(kicker, heading, subtitle=""):
    zorder 120
    add Solid("#0b0b10")
    frame:
        xalign 0.5 yalign 0.5
        xsize 1040
        padding (56, 48)
        background Solid("#111218d0")
        at (vn_intertitle_fade if _preferences.transitions else Transform())
        vbox:
            xfill True spacing 18
            hbox:
                xalign 0.5 spacing 12
                add Solid("#9e102c") xysize (8, 8) yalign 0.5
                text kicker font "DejaVuSans-Bold.ttf" size 17 color "#be9f79" kerning 4 yalign 0.5
            text heading xalign 0.5 font "gui/dossier/fonts/roboto-slab-v7-bold.ttf" size 54 color "#f2eae0" text_align 0.5
            if subtitle:
                add Solid("#9e102c") xysize (96, 2) xalign 0.5
                text subtitle xalign 0.5 font "DejaVuSans.ttf" size 23 color "#bfb4a8" text_align 0.5

screen scene_header(location="КАБИНЕТ ДИРЕКТОРА"):
    zorder 10
    on "show" action Function(vn_update_scene_meta, location)
    on "replace" action Function(vn_update_scene_meta, location)
    fixed:
        xfill True ysize 52
        at (vn_header_appear if _preferences.transitions else Transform())
        add Solid("#0b0c10c8") xysize (1920, 51)
        add Solid("#c6a77d36") ypos 51 xysize (1920, 1)
        hbox:
            xpos 46 yalign 0.5 spacing 16
            add Solid("#9e102c") xysize (7, 7) yalign 0.5
            text "УВС–19F" font "gui/dossier/fonts/roboto-slab-v7-bold.ttf" size 18 color "#d9ba93" yalign 0.5
            text "/" size 18 color "#6f6761" yalign 0.5
            text location font "DejaVuSans.ttf" size 16 color "#d0c8be" kerning 1 yalign 0.5
        text chapter xalign 1.0 xoffset -46 yalign 0.5 font "gui/dossier/fonts/roboto-slab-v7-regular.ttf" size 16 color "#bda891" kerning 1

screen say(who, what):
    style_prefix "novel"
    $ _accent = VN_SPEAKER_COLORS.get(who, "#8e6a47") if who else "#8e6a47"
    $ _opacity = getattr(persistent, "textbox_opacity", 0.88)
    $ _long_line = len(what) > 220
    window:
        id "window"
        background None
        xfill True yalign 1.0 ysize 262
        fixed:
            xfill True yfill True
            add Solid("#0d0e13") alpha _opacity
            add Solid(_accent) xsize 1920 ysize 2 alpha (0.92 if who else 0.55)
            add Solid("#ffffff14") xpos 240 ypos 216 xysize (1440, 1)

            if _preferences.afm_enable:
                frame:
                    xpos 1680 xanchor 1.0 ypos 16
                    padding (12, 4)
                    background Solid("#9e102cd8")
                    hbox:
                        spacing 7
                        text "●" size 11 color "#fff4ee" yalign 0.5 at (vn_auto_dot_pulse if _preferences.transitions else Transform())
                        text "АВТО" font "DejaVuSans-Bold.ttf" size 12 color "#fff4ee" kerning 2 yalign 0.5

            vbox:
                xpos 240 ypos (16 if who else 24) xsize 1440 spacing 8
                if who:
                    hbox:
                        spacing 12
                        add Solid(_accent) xysize (4, 24) yalign 0.5
                        text who id "who" font "gui/dossier/fonts/roboto-slab-v7-bold.ttf" size 25 yalign 0.5
                text what id "what":
                    size (24 if _long_line else 26)
                    line_spacing (4 if _long_line else 5)
                    color ("#f4eee6" if who else "#ddd4c8")
                    layout "greedy"

screen quick_menu():
    zorder 100
    key "K_F5" action QuickSave()
    key "K_F9" action QuickLoad()
    if quick_menu:
        hbox:
            xalign 0.5 yalign 0.994 spacing 22
            style_prefix "novel_quick"
            textbutton "НАЗАД" action Rollback()
            textbutton "ИСТОРИЯ" action ShowMenu("history")
            textbutton "ПРОПУСК" action Skip() alternate Skip(fast=True, confirm=True)
            textbutton "АВТО" action Preference("auto-forward", "toggle")
            textbutton "СКРЫТЬ" action HideInterface()
            textbutton "Б.СОХР" action QuickSave()
            textbutton "СОХРАНИТЬ" action ShowMenu("save")
            textbutton "ЗАГРУЗИТЬ" action ShowMenu("load")
            textbutton "НАСТРОЙКИ" action ShowMenu("preferences")

screen end_card(first_chapter=True, chapter_num=None):
    modal True
    zorder 120
    $ _cnum = chapter_num if chapter_num is not None else (1 if first_chapter else 2)
    $ _meta = VN_END_CARDS.get(_cnum, VN_END_CARDS[1])
    on "show" action Function(vn_mark_chapter_completed, _cnum)

    add Solid("#0b0c10")
    if _meta["bg"] and renpy.loadable(_meta["bg"]):
        add Transform(_meta["bg"], size=(1920, 1080)) alpha 0.24
    add Solid("#0b0c10cc")

    frame:
        xalign 0.5 yalign 0.5
        xsize 980
        padding (64, 52)
        background Solid("#121319f0")
        vbox:
            xfill True spacing 22

            hbox:
                xfill True
                hbox:
                    spacing 10 yalign 0.5
                    add Solid("#9e102c") xysize (8, 8) yalign 0.5
                    text _meta["code"] font "DejaVuSans-Bold.ttf" size 15 color "#c6a77d" kerning 3 yalign 0.5
                frame:
                    xalign 1.0 yalign 0.5
                    padding (12, 4)
                    background Solid("#9e102c28")
                    text _meta["stamp"] font "DejaVuSans-Bold.ttf" size 12 color "#e87e8e" kerning 2

            add Solid("#c6a77d36") xysize (852, 1)

            vbox:
                xfill True spacing 14
                text "КОНЕЦ ЗАПИСИ" xalign 0.5 font "gui/dossier/fonts/roboto-slab-v7-bold.ttf" size 56 color "#f2eae0"
                text _meta["quote"] xalign 0.5 font "DejaVuSans.ttf" size 23 line_spacing 6 color "#c5bbb0" text_align 0.5 xmaximum 820

            # Chapter progress tracker (I — II — III)
            hbox:
                xalign 0.5 spacing 14
                for _idx, _roman in ((1, "I"), (2, "II"), (3, "III")):
                    $ _done = (_idx <= _cnum) or (_idx in (getattr(persistent, "chapters_completed", None) or []))
                    $ _curr = (_idx == _cnum)
                    frame:
                        xysize (46, 30)
                        background (Solid("#9e102c") if _curr else (Solid("#c6a77d38") if _done else Solid("#ffffff12")))
                        text _roman xalign 0.5 yalign 0.5 font "gui/dossier/fonts/roboto-slab-v7-bold.ttf" size 14 color ("#fff7ef" if _curr else ("#e4d7c7" if _done else "#706a64"))

            null height 10

            button:
                xalign 0.5 xsize 540
                style "archive_primary_button"
                default_focus True
                action [Play("sound", "audio/dossier-stamp.wav"), Jump(_meta["next_label"])]
                vbox:
                    xalign 0.5 spacing 3
                    text _meta["next_btn"] xalign 0.5 font "gui/dossier/fonts/roboto-slab-v7-bold.ttf" size 24 color "#fff7ef"
                    text _meta["next_sub"] xalign 0.5 font "DejaVuSans.ttf" size 14 color "#f4ccd3"

            hbox:
                xalign 0.5 spacing 18
                textbutton "Выбрать главу":
                    style "archive_secondary_button"
                    action [Play("sound", "audio/dossier-tab.wav"), Function(dossier_open_chapters_menu), Return()]
                textbutton "Вернуться в главное меню":
                    style "archive_secondary_button"
                    action [Play("sound", "audio/dossier-tab.wav"), Return()]

style novel_quick_button:
    padding (10, 6)
    background None
    hover_background Solid("#e5c49e1c")
    selected_background Solid("#9e102cc8")
style novel_quick_button_text:
    font "DejaVuSans-Bold.ttf"
    size 14
    kerning 1
    color "#aba297"
    hover_color "#f2d6b0"
    selected_color "#fff7ef"

init 5 python:
    gui.accent_color = "#c6a77d"
    gui.hover_color = "#f0cfa0"
    gui.idle_color = "#b9b0a5"
    gui.selected_color = "#eee5d9"
    gui.text_color = "#eee5d9"
    gui.interface_text_color = "#ded6cc"
    gui.main_menu_background = "images/office-scp-v2.png"
    gui.game_menu_background = Solid("#121217f9")

# Character defaults use the stock say styles; reset their fixed offsets inside
# the custom text container so long Russian lines use its centered measure.
style say_dialogue:
    xpos 0
    ypos 0
    xsize 1440
    size 26
    line_spacing 5
style say_label:
    xpos 0
    ypos 0
    size 25
