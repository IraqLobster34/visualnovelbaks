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
        if open_path and renpy.loadable(open_path):
            return DynamicDisplayable(
                vn_two_frame_talk,
                actor=actor,
                closed_img=Transform(closed_path, size=(1920, 1080)),
                open_img=Transform(open_path, size=(1920, 1080)),
            )
        return Transform(closed_path, size=(1920, 1080))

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
                    loaded_opens[actor_id] = Transform(open_path, size=(1920, 1080))
        if loaded_opens:
            return DynamicDisplayable(
                vn_ensemble_talk,
                base_img=base_img,
                actor_open_imgs=loaded_opens,
            )
        return base_img


define bucks = Character(
    "Ларри Бакс",
    who_color="#e4c49b",
    callback=vn_speech_cb("bucks"),
)
define brando = Character(
    "Молли Брандо",
    who_color="#e7afbc",
    callback=vn_speech_cb("brando"),
)
define more = Character(
    "Александр Морэ",
    who_color="#a6bdcf",
    callback=vn_speech_cb("more"),
)
define secretary = Character(
    "Секретарь · внутренняя связь",
    who_color="#a9c9bf",
)
define fazen = Character(
    "Джейкоб Фазен",
    who_color="#c9b9cf",
    callback=vn_speech_cb("fazen"),
)
define bolderik = Character(
    "Ирвин Болдерик",
    who_color="#a6bdcf",
    callback=vn_speech_cb("bolderik"),
)
define narrator = Character(None, what_color="#d1c8bd")

default active_speaker = ""
default chapter = "ГЛАВА 1 · КАДРОВОЕ РЕШЕНИЕ"

image bg office = Transform("images/office-scp-v2.png", size=(1920, 1080))

# Clean archival chapter / time-skip intertitle screen shared by Chapters 1–3
screen vn_intertitle(kicker, heading, subtitle=""):
    add Solid("#0d0c10")
    vbox:
        xalign 0.5 yalign 0.5 spacing 18
        text kicker xalign 0.5 size 20 color "#be9f79" kerning 4
        text heading xalign 0.5 size 56 bold True color "#f0e8dc"
        if subtitle:
            add Solid("#9e102c") xysize (84, 2) xalign 0.5
            text subtitle xalign 0.5 size 24 color "#b7aca0"

screen scene_header(location="КАБИНЕТ ДИРЕКТОРА"):
    zorder 10
    on "show" action Function(discord_rpc_set_location, location)
    on "replace" action Function(discord_rpc_set_location, location)
    frame:
        background Solid("#0b0c10c9")
        xfill True ysize 58 padding (52, 0)
        hbox:
            yalign 0.5 spacing 22
            text "УВС—19F" size 20 bold True color "#d3b28c"
            text "/" size 20 color "#6f6761"
            text location size 17 color "#c5bdb2"
        text chapter xalign 1.0 yalign 0.5 size 17 color "#b7a38e"

screen say(who, what):
    style_prefix "novel"
    window:
        id "window"
        background Solid("#101014f4")
        xfill True yalign 1.0 ysize 284
        add Solid("#8e6a47") xsize 1920 ysize 2
        vbox:
            xpos 100 ypos 28 xsize 1720 spacing 14
            if who:
                text who id "who" size 27 bold True
            else:
                text "ЗАПИСЬ РАЗГОВОРА" size 17 color "#a38e77" kerning 2
            text what id "what" size 29 line_spacing 7 color "#eee7dd" layout "greedy"
        text "▸" xalign 0.96 yalign 0.83 size 22 color "#bba180"

screen quick_menu():
    zorder 100
    if quick_menu:
        hbox:
            xalign 0.5 yalign 0.992 spacing 34
            style_prefix "novel_quick"
            textbutton "НАЗАД" action Rollback()
            textbutton "ИСТОРИЯ" action ShowMenu("history")
            textbutton "АВТО" action Preference("auto-forward", "toggle")
            textbutton "СОХРАНИТЬ" action ShowMenu("save")
            textbutton "ЗАГРУЗИТЬ" action ShowMenu("load")
            textbutton "НАСТРОЙКИ" action ShowMenu("preferences")

screen navigation():
    vbox:
        style_prefix "navigation"
        xpos gui.navigation_xpos yalign 0.5 spacing 14
        if not main_menu:
            textbutton "Продолжить" action Return()
            textbutton "История" action ShowMenu("history")
            textbutton "Сохранить" action ShowMenu("save")
        textbutton "Загрузить" action ShowMenu("load")
        textbutton "Настройки" action ShowMenu("preferences")
        textbutton "Об игре" action ShowMenu("about")
        if not main_menu:
            textbutton "Главное меню" action MainMenu()
        textbutton "Выход" action Quit(confirm=True)

screen about():
    tag menu
    use game_menu("Об игре", scroll="viewport"):
        vbox:
            spacing 22
            text "[config.name]" size 38 bold True
            text gui.about
            text "Все три главы выполнены в едином визуальном стиле: цельные 16:9 аниме-CG, 2-кадровая анимация речи и индивидуальные фоли-звуки."
            text "Управление: щелчок, пробел или Enter — дальше; колесо вверх — назад; Esc — меню; H — скрыть текст; F — полный экран."
            text "Громкость музыки и звуковых эффектов настраивается раздельно."
            text "История содержит ненормативную лексику."
            text "Движок Ren’Py [renpy.version_only].\n[renpy.license!t]" size 19

screen end_card(first_chapter=True):
    modal True
    add Solid("#101014")
    vbox:
        xalign 0.5 yalign 0.5 spacing 30
        text ("УВС—19F / ГЛАВА 1" if first_chapter else "УВС—19F / ГЛАВА 2") xalign 0.5 size 20 color "#be9f79" kerning 3
        text "КОНЕЦ ЗАПИСИ" xalign 0.5 size 62 bold True color "#eee5d9"
        if first_chapter:
            text "«Ты ведь никогда не умел просто уйти.»" xalign 0.5 size 28 color "#b7aca0"
        else:
            text "«Что ж. Пожалуй, пора сменить специальность.»" xalign 0.5 size 28 color "#b7aca0"
        null height 35
        if first_chapter:
            textbutton "Перейти к главе 2" action Jump("chapter_two") xalign 0.5 style "archive_primary_button" default_focus True
        else:
            textbutton "Перейти к главе 3" action Jump("chapter_three") xalign 0.5 style "archive_primary_button" default_focus True
        textbutton "Вернуться в главное меню" action Return() xalign 0.5 style "archive_secondary_button"

style novel_quick_button:
    padding (5, 9)
    background None
style novel_quick_button_text:
    size 16 color "#b0a89d" hover_color "#e5c49e" selected_color "#e5c49e"

init 5 python:
    gui.accent_color = "#c6a77d"
    gui.hover_color = "#f0cfa0"
    gui.idle_color = "#b9b0a5"
    gui.selected_color = "#eee5d9"
    gui.text_color = "#eee5d9"
    gui.interface_text_color = "#ded6cc"
    gui.main_menu_background = "images/office-scp-v2.png"
    gui.game_menu_background = Solid("#121217f9")

style navigation_button_text:
    size 26
    hover_color "#f0cfa0"
style game_menu_label_text:
    color "#c6a77d"
style history_text:
    size 28
style history_name_text:
    size 24

# Character defaults use the stock say styles; reset their fixed offsets inside
# the custom text container so long Russian lines use its full width.
style say_dialogue:
    xpos 0
    ypos 0
    xsize 1720
    size 29
    line_spacing 7
style say_label:
    xpos 0
    ypos 0
    size 27
