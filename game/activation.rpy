################################################################################
## Протокол активации копии (УВС-19F · Версия 0.5)
## Без ввода корректного ключа активации игра не допускает к меню и главам.
################################################################################

init -5 python:
    import hashlib

    # SHA-256 от нормализованного ключа активации (uppercase, без пробелов)
    ACTIVATION_KEY_SHA256 = "14c244316cd44ab71110fa99080bbf63c30a59427e14dabe5a60b2b66f07920e"

    activation_key_input = ""
    activation_error = ""

    def activation_is_unlocked():
        return getattr(persistent, "uvs19f_v05_activated_hash", "") == ACTIVATION_KEY_SHA256

    class ActivationSubmitAction(Action):
        def __init__(self, from_call=True):
            self.from_call = from_call

        def __call__(self):
            global activation_error
            cleaned = (activation_key_input or "").strip().upper().replace(" ", "")
            if not cleaned:
                activation_error = "Введите ключ активации."
                renpy.restart_interaction()
                return None

            digest = hashlib.sha256(cleaned.encode("utf-8")).hexdigest()
            if digest == ACTIVATION_KEY_SHA256:
                persistent.uvs19f_v05_activated_hash = digest
                renpy.save_persistent()
                activation_error = ""
                if self.from_call:
                    renpy.end_interaction(True)
                else:
                    renpy.restart_interaction()
                return True

            activation_error = "Неверный ключ активации. Доступ запрещён."
            renpy.restart_interaction()
            return None

    class ActivationInputValue(InputValue):
        def __init__(self, from_call=True):
            self.from_call = from_call
            self.default = True
            self.editable = True
            self.returnable = False

        def get_text(self):
            return activation_key_input

        def set_text(self, s):
            global activation_key_input, activation_error
            activation_key_input = s
            if activation_error:
                activation_error = ""
            renpy.restart_interaction()

        def enter(self):
            return ActivationSubmitAction(self.from_call)()


screen activation_gate_body(from_call=True):
    default key_value = ActivationInputValue(from_call=from_call)

    # Блокируем выход по Esc / ПКМ — пройти можно только ключом или кнопкой выхода
    key "game_menu" action NullAction()
    key "K_ESCAPE" action NullAction()
    key "K_RETURN" action ActivationSubmitAction(from_call=from_call)
    key "K_KP_ENTER" action ActivationSubmitAction(from_call=from_call)

    add "gui/dossier/desk-bg.png" xysize (1920, 1080)
    add Solid("#09080bcc")

    frame:
        xalign 0.5
        yalign 0.5
        xsize 820
        padding (54, 46)
        background Frame(Solid("#141217f2"), 2, 2)

        vbox:
            spacing 20
            xfill True

            hbox:
                xfill True
                text "УВС–19F  ·  ПРОТОКОЛ ДОПУСКА":
                    font DOSSIER_FONT_SANS_BOLD
                    size 15
                    kerning 2
                    color "#c5a16e"
                text "v[config.version]":
                    xalign 1.0
                    font DOSSIER_FONT_SANS
                    size 15
                    color "#8a8074"

            add Solid("#c5a16e44") xysize (712, 1)

            text "АКТИВАЦИЯ КОПИИ":
                font DOSSIER_FONT_SERIF_BOLD
                size 36
                color "#f0e6d6"

            text "Доступ к материалам дела закрыт. Введите ключ активации, чтобы продолжить запуск игры.":
                font DOSSIER_FONT_SANS
                size 21
                color "#bdb4a6"
                line_spacing 5

            null height 4

            button:
                xfill True
                ysize 64
                padding (20, 14)
                background Solid("#0c0b0e")
                hover_background Solid("#111015")
                action key_value.Toggle()

                input:
                    value key_value
                    length 32
                    allow "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789- "
                    font DOSSIER_FONT_SANS_BOLD
                    size 24
                    color "#f5ebd8"
                    caret Solid("#d4af74", xysize=(2, 28))
                    yalign 0.5
                    copypaste True

            if activation_error:
                text "[activation_error]":
                    font DOSSIER_FONT_SANS_BOLD
                    size 18
                    color "#e05a5a"
            else:
                text "Поддерживается вставка из буфера обмена (Ctrl+V).":
                    font DOSSIER_FONT_SANS
                    size 16
                    color "#7e766b"

            null height 6

            hbox:
                spacing 18
                xfill True

                textbutton "АКТИВИРОВАТЬ":
                    xsize 360
                    ysize 54
                    background Solid("#8f1d2c")
                    hover_background Solid("#b32639")
                    text_font DOSSIER_FONT_SANS_BOLD
                    text_size 18
                    text_kerning 1.5
                    text_color "#f8efe2"
                    text_xalign 0.5
                    text_yalign 0.5
                    action ActivationSubmitAction(from_call=from_call)

                textbutton "ВЫХОД":
                    xsize 200
                    ysize 54
                    background Solid("#232026")
                    hover_background Solid("#332f38")
                    text_font DOSSIER_FONT_SANS_BOLD
                    text_size 18
                    text_kerning 1.5
                    text_color "#cfc5b6"
                    text_xalign 0.5
                    text_yalign 0.5
                    action Quit(confirm=False)


screen activation_gate():
    modal True
    zorder 200
    use activation_gate_body(from_call=True)


label splashscreen:
    if not activation_is_unlocked():
        call screen activation_gate
    return
