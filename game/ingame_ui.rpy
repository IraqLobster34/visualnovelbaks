################################################################################
## Unified Dark Archival In-Game Menus & Overlays (УВС–19F)
##
## Replaces stock Ren'Py pause, save/load, history, preferences, help, about,
## confirm, notify, and skip screens with a cohesive dark dossier UI matching
## the interactive main menu in archive_menu.rpy.
################################################################################

init python:
    def ingame_hyperlink_styler(target):
        return style.ingame_hyperlink_text

    def ingame_save_page_label():
        p = persistent._file_page
        if p == "auto":
            return "Автосохранения"
        elif p == "quick":
            return "Быстрые сохранения"
        return f"Страница {p}"


################################################################################
## Core Pause Layout (game_menu + navigation)
################################################################################

screen navigation():
    vbox:
        xpos 24 ypos 216 xsize 312 spacing 6

        if not main_menu:
            textbutton "Продолжить":
                style "arch_nav_btn"
                action [Play("sound", "audio/dossier-tab.wav"), Return()]
            textbutton "История":
                style "arch_nav_btn"
                action [Play("sound", "audio/dossier-tab.wav"), ShowMenu("history")]
            textbutton "Сохранить":
                style "arch_nav_btn"
                action [Play("sound", "audio/dossier-tab.wav"), ShowMenu("save")]

        textbutton "Загрузить":
            style "arch_nav_btn"
            action [Play("sound", "audio/dossier-tab.wav"), ShowMenu("load")]
        textbutton "Настройки":
            style "arch_nav_btn"
            action [Play("sound", "audio/dossier-tab.wav"), ShowMenu("preferences")]
        textbutton "Управление":
            style "arch_nav_btn"
            action [Play("sound", "audio/dossier-tab.wav"), ShowMenu("help")]
        textbutton "Об игре":
            style "arch_nav_btn"
            action [Play("sound", "audio/dossier-tab.wav"), ShowMenu("about")]

        null height 10
        add Solid("#c6a77d28") xysize (280, 1) xalign 0.5
        null height 10

        if not main_menu:
            textbutton "Главное меню":
                style "arch_nav_btn"
                action [Play("sound", "audio/dossier-tab.wav"), MainMenu()]

        textbutton "Выход":
            style "arch_nav_btn_danger"
            action Quit(confirm=True)


screen game_menu(title, scroll=None, yinitial=0.0, spacing=0):
    style_prefix "arch_menu"

    if main_menu:
        add "gui/dossier/desk-bg.png" xysize (1920, 1080)
        add Solid("#090a0ee6")
    else:
        add Solid("#090a0ee2")

    # Left archival sidebar
    fixed:
        xysize (360, 1080)
        add Solid("#101118fa")
        add Solid("#c6a77d30") xpos 359 xysize (1, 1080)

        # Top department header
        vbox:
            xpos 36 ypos 44 xsize 288 spacing 8
            hbox:
                spacing 10
                add Solid("#9e102c") xysize (8, 8) yalign 0.5
                text "УВС–19F" font "DejaVuSans-Bold.ttf" size 13 color "#c6a77d" kerning 3 yalign 0.5
            text "АРХИВНОЕ МЕНЮ" font DOSSIER_FONT_SERIF_BOLD size 24 color "#f2eae0"
            if not main_menu and chapter:
                text chapter font DOSSIER_FONT_SANS size 13 color "#9b9085"
            null height 6
            add Solid("#c6a77d30") xysize (288, 1)

        # Bottom return control
        textbutton "← Вернуться":
            xpos 24 ypos 996
            xysize (312, 50)
            style "arch_return_btn"
            action [Play("sound", "audio/dossier-tab.wav"), Return()]

    use navigation

    # Right content stage
    fixed:
        xpos 360 xysize (1560, 1080)

        # Section header
        vbox:
            xpos 64 ypos 42 xsize 1432 spacing 12
            hbox:
                xsize 1432
                text title font DOSSIER_FONT_SERIF_BOLD size 38 color "#f2eae0" yalign 0.5
                text "Esc — вернуться" font DOSSIER_FONT_SANS size 14 color "#8b8177" xalign 1.0 yalign 0.5
            fixed:
                xysize (1432, 2)
                add Solid("#c6a77d2e") xysize (1432, 1) ypos 1
                add Solid("#9e102c") xysize (92, 2)

        # Transcluded content area
        fixed:
            xpos 64 ypos 132 xysize (1432, 906)

            if scroll == "viewport":
                viewport:
                    xysize (1432, 906)
                    yinitial yinitial
                    scrollbars "vertical"
                    mousewheel True
                    draggable True
                    pagekeys True
                    vscrollbar_unscrollable "hide"
                    vscrollbar_xsize 8
                    vscrollbar_base_bar Solid("#ffffff14")
                    vscrollbar_thumb Solid("#9e102cc8")
                    side_spacing 14
                    vbox:
                        spacing spacing
                        xsize 1408
                        transclude

            elif scroll == "vpgrid":
                vpgrid:
                    cols 1
                    xysize (1432, 906)
                    yinitial yinitial
                    scrollbars "vertical"
                    mousewheel True
                    draggable True
                    pagekeys True
                    vscrollbar_unscrollable "hide"
                    vscrollbar_xsize 8
                    vscrollbar_base_bar Solid("#ffffff14")
                    vscrollbar_thumb Solid("#9e102cc8")
                    side_spacing 14
                    spacing spacing
                    transclude

            else:
                transclude

    if main_menu:
        key "game_menu" action ShowMenu("main_menu")


################################################################################
## Save & Load Screens (Archival Slot Cards)
################################################################################

screen save():
    tag menu
    use file_slots("Сохранить запись")

screen load():
    tag menu
    use file_slots("Загрузить запись")

screen file_slots(title):
    default page_name_value = FilePageNameInputValue(pattern="Страница {}", auto="Автосохранения", quick="Быстрые сохранения")

    use game_menu(title):
        fixed:
            order_reverse True
            xysize (1432, 906)

            # Top row: active page title & hint
            hbox:
                xsize 1432 ypos 0
                button:
                    style "arch_page_title_btn"
                    key_events True
                    action page_name_value.Toggle()
                    input:
                        style "arch_page_title_input"
                        value page_name_value
                text "Клик — действие  ·  ✕ — удалить  ·  F5 — быстрое сохранение" font DOSSIER_FONT_SANS size 14 color "#8b8177" xalign 1.0 yalign 0.5

            # 3x2 grid of archival save cards
            grid 3 2:
                xpos 0 ypos 54
                xspacing 22 yspacing 22

                for i in range(6):
                    $ slot = i + 1
                    $ _has_save = FileLoadable(slot)
                    $ _sname = FileSaveName(slot)

                    frame:
                        xysize (462, 368)
                        padding (16, 14)
                        background (Solid("#171822f0") if _has_save else Solid("#13141cc4"))
                        fixed:
                            xfill True yfill True

                            # Top subtle accent line
                            add (Solid("#9e102c") if _has_save else Solid("#c6a77d24")) xysize (430, 2) ypos 0

                            # Main clickable slot body
                            button:
                                style "arch_slot_btn"
                                ypos 8 xysize (430, 330)
                                action [Play("sound", "audio/dossier-stamp.wav"), FileAction(slot)]
                                vbox:
                                    spacing 10 xfill True

                                    hbox:
                                        xfill True
                                        text "ЗАПИСЬ #[slot]" font DOSSIER_FONT_SANS_BOLD size 13 color ("#e68393" if _has_save else "#776e66") kerning 2 yalign 0.5

                                    frame:
                                        xalign 0.5
                                        xysize (374, 210)
                                        padding (3, 3)
                                        background (Solid("#c6a77d44") if _has_save else Solid("#ffffff12"))
                                        if _has_save:
                                            add FileScreenshot(slot) xysize (368, 204)
                                        else:
                                            fixed:
                                                xysize (368, 204)
                                                add Solid("#0d0e14")
                                                text "СВОБОДНЫЙ СЛОТ" font DOSSIER_FONT_SANS_BOLD size 13 color "#5d564f" kerning 2 xalign 0.5 yalign 0.5

                                    vbox:
                                        spacing 3 xfill True
                                        text FileTime(slot, format="%d.%m.%Y · %H:%M", empty="Пусто"):
                                            font DOSSIER_FONT_SERIF_BOLD
                                            size 17
                                            color ("#f0e8dc" if _has_save else "#6e665e")
                                        if _sname:
                                            text "[_sname]" font DOSSIER_FONT_SANS size 12 line_spacing 2 color "#b7aca0"
                                        elif _has_save:
                                            text "Сохранённая запись УВС–19F" font DOSSIER_FONT_SANS size 12 color "#8e847a"
                                        else:
                                            text ("Нажмите, чтобы записать" if CurrentScreenName() == "save" else "Нет данных") font DOSSIER_FONT_SANS size 12 color "#655e57"

                            if _has_save:
                                textbutton "✕":
                                    xpos 430 xanchor 1.0 ypos 8
                                    style "arch_slot_del_btn"
                                    action FileDelete(slot)

                            key "save_delete" action FileDelete(slot)

            # Bottom page selector
            hbox:
                xalign 0.5 ypos 842 spacing 8
                textbutton "‹":
                    style "arch_page_btn"
                    action [Play("sound", "audio/dossier-tab.wav"), FilePagePrevious()]
                key "save_page_prev" action FilePagePrevious()

                if config.has_autosave:
                    textbutton "АВТО":
                        style "arch_page_btn"
                        action [Play("sound", "audio/dossier-tab.wav"), FilePage("auto")]

                if config.has_quicksave:
                    textbutton "БЫСТРЫЕ":
                        style "arch_page_btn"
                        action [Play("sound", "audio/dossier-tab.wav"), FilePage("quick")]

                for page in range(1, 10):
                    textbutton "[page]":
                        style "arch_page_btn"
                        action [Play("sound", "audio/dossier-tab.wav"), FilePage(page)]

                textbutton "›":
                    style "arch_page_btn"
                    action [Play("sound", "audio/dossier-tab.wav"), FilePageNext()]
                key "save_page_next" action FilePageNext()


################################################################################
## History Screen («Стенограмма дела» — Dynamic Variable Height)
################################################################################

screen history():
    tag menu
    predict False

    use game_menu("Стенограмма дела", scroll="viewport", yinitial=1.0, spacing=10):
        if not _history_list:
            frame:
                xsize 1400
                padding (36, 44)
                background Solid("#15161ec8")
                vbox:
                    xalign 0.5 spacing 8
                    text "СТЕНОГРАММА ПУСТА" xalign 0.5 font DOSSIER_FONT_SANS_BOLD size 14 color "#c6a77d" kerning 3
                    text "Прочитанные реплики текущей главы будут автоматически фиксироваться здесь." xalign 0.5 font DOSSIER_FONT_SANS size 18 color "#9c9288"
        else:
            for h in _history_list:
                $ _who_col = ((h.who_args.get("color") if isinstance(h.who_args, dict) else None) or VN_SPEAKER_COLORS.get(h.who, "#c6a77d")) if h.who else "#7f756b"
                $ _what = renpy.filter_text_tags(h.what, allow=gui.history_allow_tags)

                frame:
                    xsize 1400
                    padding (24, 16)
                    background (Solid("#161720d8") if h.who else Solid("#12131aa8"))
                    hbox:
                        spacing 20
                        # Left speaker column
                        vbox:
                            xsize 250
                            if h.who:
                                text h.who:
                                    substitute False
                                    font DOSSIER_FONT_SERIF_BOLD
                                    size 20
                                    color _who_col
                                    xalign 1.0
                                    text_align 1.0
                            else:
                                text "ПРОТОКОЛ":
                                    font DOSSIER_FONT_SANS_BOLD
                                    size 12
                                    kerning 2
                                    color "#776d63"
                                    xalign 1.0
                                    yoffset 6

                        # Accent marker
                        add Solid(_who_col) xysize (3, 24) yoffset 3 alpha (0.95 if h.who else 0.45)

                        # Dialogue body (dynamic height, never clipped!)
                        text _what:
                            substitute False
                            xsize 1058
                            font DOSSIER_FONT_SANS
                            size 22
                            line_spacing 6
                            color ("#f1e9df" if h.who else "#cfc6bc")


################################################################################
## Preferences Screen (Unified with Dossier Settings + Live Preview)
################################################################################

screen preferences():
    tag menu

    use game_menu("Настройки", scroll="viewport"):
        hbox:
            spacing 48

            # Left column: Display, Behavior, Reading Speed, Discord
            vbox:
                xsize 676 spacing 22

                if renpy.variant("pc") or renpy.variant("web"):
                    vbox:
                        spacing 10
                        text "РЕЖИМ ОТОБРАЖЕНИЯ" style "arch_section_label"
                        hbox:
                            spacing 12
                            textbutton "Оконный":
                                style "arch_toggle_btn"
                                selected (not _preferences.fullscreen)
                                action [Play("sound", "audio/dossier-tab.wav"), Preference("display", "window")]
                            textbutton "Полный экран":
                                style "arch_toggle_btn"
                                selected _preferences.fullscreen
                                action [Play("sound", "audio/dossier-tab.wav"), Preference("display", "fullscreen")]

                vbox:
                    spacing 10
                    text "ПОВЕДЕНИЕ И АНИМАЦИИ" style "arch_section_label"
                    hbox:
                        spacing 12
                        textbutton "Пропуск непрочитанного":
                            style "arch_toggle_btn"
                            selected _preferences.skip_unseen
                            action [Play("sound", "audio/dossier-tab.wav"), Preference("skip", "toggle")]
                        textbutton "Анимации и переходы":
                            style "arch_toggle_btn"
                            selected (_preferences.transitions != 0)
                            action [Play("sound", "audio/dossier-tab.wav"), InvertSelected(Preference("transitions", "toggle"))]
                    textbutton ("Открывать папку сразу при входе: ВКЛ" if persistent.auto_open_dossier else "Открывать папку сразу при входе: ВЫКЛ"):
                        style "arch_toggle_btn"
                        selected bool(persistent.auto_open_dossier)
                        action [Play("sound", "audio/dossier-tab.wav"), Function(dossier_toggle_auto_open)]

                add Solid("#c6a77d28") xysize (676, 1)

                vbox:
                    spacing 8
                    hbox:
                        xsize 676
                        text "СКОРОСТЬ ТЕКСТА" style "arch_section_label" yalign 0.5
                        text dossier_text_speed_label() style "arch_slider_val" xalign 1.0 yalign 0.5
                    bar:
                        style "arch_bar"
                        value Preference("text speed")
                    hbox:
                        xsize 676
                        text "Медленно" style "arch_slider_hint"
                        text "Мгновенно" style "arch_slider_hint" xalign 1.0

                vbox:
                    spacing 8
                    hbox:
                        xsize 676
                        text "ЗАДЕРЖКА АВТОЧТЕНИЯ" style "arch_section_label" yalign 0.5
                        text dossier_afm_label() style "arch_slider_val" xalign 1.0 yalign 0.5
                    bar:
                        style "arch_bar"
                        value Preference("auto-forward time")
                    hbox:
                        xsize 676
                        text "Быстрее" style "arch_slider_hint"
                        text "Медленнее" style "arch_slider_hint" xalign 1.0

                if renpy.variant("pc"):
                    add Solid("#c6a77d28") xysize (676, 1)
                    vbox:
                        spacing 8
                        hbox:
                            xsize 676
                            text "DISCORD RICH PRESENCE" style "arch_section_label" yalign 0.5
                            text "[discord_rpc.status_label()]" font DOSSIER_FONT_SANS size 13 color "#9c9288" xalign 1.0 yalign 0.5
                        textbutton ("Показывать статус в Discord: ВКЛ" if persistent.discord_rpc else "Показывать статус в Discord: ВЫКЛ"):
                            style "arch_toggle_btn"
                            selected bool(persistent.discord_rpc)
                            action [Play("sound", "audio/dossier-tab.wav"), Function(discord_rpc_toggle)]

            # Right column: Audio Mixer, Textbox Opacity & Live Dialogue Preview
            vbox:
                xsize 676 spacing 22

                if config.has_music:
                    vbox:
                        spacing 8
                        hbox:
                            xsize 676
                            text "ГРОМКОСТЬ МУЗЫКИ" style "arch_section_label" yalign 0.5
                            text dossier_mixer_pct("music") style "arch_slider_val" xalign 1.0 yalign 0.5
                        bar:
                            style "arch_bar"
                            value Preference("music volume")

                if config.has_sound:
                    vbox:
                        spacing 8
                        hbox:
                            xsize 676
                            text "ГРОМКОСТЬ ЗВУКОВ" style "arch_section_label" yalign 0.5
                            hbox:
                                xalign 1.0 spacing 12
                                text dossier_mixer_pct("sfx") style "arch_slider_val" yalign 0.5
                                textbutton "Тест":
                                    style "arch_mini_btn"
                                    action Play("sound", "audio/dossier-stamp.wav")
                        bar:
                            style "arch_bar"
                            value Preference("sound volume")

                textbutton "Выключить весь звук":
                    style "arch_toggle_btn"
                    selected Preference("all mute", "toggle").get_selected()
                    action [Play("sound", "audio/dossier-tab.wav"), Preference("all mute", "toggle")]

                add Solid("#c6a77d28") xysize (676, 1)

                vbox:
                    spacing 8
                    hbox:
                        xsize 676
                        text "ПЛОТНОСТЬ ОКНА ДИАЛОГА" style "arch_section_label" yalign 0.5
                        text dossier_textbox_opacity_pct() style "arch_slider_val" xalign 1.0 yalign 0.5
                    bar:
                        style "arch_bar"
                        value FieldValue(persistent, "textbox_opacity", range=0.43, offset=0.55, step=0.05)
                    hbox:
                        xsize 676
                        text "Прозрачнее" style "arch_slider_hint"
                        text "Плотнее" style "arch_slider_hint" xalign 1.0

                vbox:
                    spacing 8
                    hbox:
                        xsize 676
                        text "ПРЕДПРОСМОТР ОКНА ДИАЛОГА" style "arch_section_label" yalign 0.5
                        textbutton "Повторить":
                            style "arch_mini_btn"
                            xalign 1.0
                            action [Play("sound", "audio/dossier-tab.wav"), Function(dossier_replay_preview)]
                    frame:
                        xsize 676 ysize 152
                        padding (0, 0)
                        background Solid("#2a2420")
                        fixed:
                            xysize (676, 152)
                            add Transform("images/office-scp-v2.png", size=(676, 152)) alpha 0.55
                            add Solid("#0d0e13") alpha persistent.textbox_opacity
                            add Solid("#e4c49b") xysize (676, 2)
                            vbox:
                                xpos 24 ypos 20 xsize 628 spacing 8
                                hbox:
                                    spacing 10
                                    add Solid("#e4c49b") xysize (4, 22) yalign 0.5
                                    text "Ларри Бакс" font DOSSIER_FONT_SERIF_BOLD size 20 color "#e4c49b"
                                if dossier_preview_token % 2 == 0:
                                    text "«Ни одного лишнего слова, ни намёка на человеческое участие. Настоящий памятник канцелярскому минимализму.»":
                                        font DOSSIER_FONT_SANS size 18 line_spacing 5 color "#f4eee6"
                                        slow_cps (_preferences.text_cps if _preferences.text_cps > 0 else None)
                                else:
                                    text "«Ни одного лишнего слова, ни намёка на человеческое участие. Настоящий памятник канцелярскому минимализму.»":
                                        font DOSSIER_FONT_SANS size 18 line_spacing 5 color "#f4eee6"
                                        slow_cps (_preferences.text_cps if _preferences.text_cps > 0 else None)


################################################################################
## Help Screen («Управление»)
################################################################################

screen help():
    tag menu
    default device = "keyboard"

    use game_menu("Управление", scroll="viewport"):
        vbox:
            spacing 24

            hbox:
                spacing 12
                textbutton "Клавиатура":
                    style "arch_toggle_btn"
                    selected (device == "keyboard")
                    action [Play("sound", "audio/dossier-tab.wav"), SetScreenVariable("device", "keyboard")]
                textbutton "Мышь":
                    style "arch_toggle_btn"
                    selected (device == "mouse")
                    action [Play("sound", "audio/dossier-tab.wav"), SetScreenVariable("device", "mouse")]
                if GamepadExists():
                    textbutton "Геймпад":
                        style "arch_toggle_btn"
                        selected (device == "gamepad")
                        action [Play("sound", "audio/dossier-tab.wav"), SetScreenVariable("device", "gamepad")]

            if device == "keyboard":
                vbox:
                    spacing 10
                    use arch_key_row("Enter / Пробел", "Переход к следующей реплике и активация кнопок")
                    use arch_key_row("Esc", "Открыть или закрыть архивное меню паузы")
                    use arch_key_row("H", "Скрыть интерфейс, чтобы рассмотреть кадр")
                    use arch_key_row("F", "Переключить полноэкранный режим")
                    use arch_key_row("F5 / F9", "Быстрое сохранение / быстрая загрузка")
                    use arch_key_row("Ctrl / Tab", "Удержание или переключение режима пропуска")
                    use arch_key_row("Page Up / Page Down", "Откат к предыдущей или возврат к следующей реплике")
                    use arch_key_row("S", "Сделать скриншот")
                    use arch_key_row("← / →", "Перелистывание листов папки в главном меню")
            elif device == "mouse":
                vbox:
                    spacing 10
                    use arch_key_row("Левый клик", "Следующая реплика или выбор кнопки")
                    use arch_key_row("Правый клик", "Открыть меню паузы / вернуться назад")
                    use arch_key_row("Средний клик", "Скрыть интерфейс")
                    use arch_key_row("Колесо вверх", "Откат к предыдущим репликам")
                    use arch_key_row("Колесо вниз", "Переход вперёд после отката")
            else:
                vbox:
                    spacing 10
                    use arch_key_row("A / RT", "Следующая реплика")
                    use arch_key_row("B / Start", "Меню паузы")
                    use arch_key_row("Y", "Скрыть интерфейс")
                    use arch_key_row("LB / RB", "Откат назад / переход вперёд")
                    textbutton "Калибровка геймпада":
                        style "arch_toggle_btn"
                        action GamepadCalibrate()


screen arch_key_row(key_label, desc):
    frame:
        xsize 1100
        padding (20, 14)
        background Solid("#15161ec8")
        hbox:
            spacing 24
            frame:
                xsize 260
                padding (12, 6)
                background Solid("#222430")
                text key_label xalign 0.5 font DOSSIER_FONT_SANS_BOLD size 15 color "#e4c49b"
            text desc font DOSSIER_FONT_SANS size 18 color "#e5ddd3" yalign 0.5


################################################################################
## About Screen («Об игре»)
################################################################################

screen about():
    tag menu
    use game_menu("Об игре", scroll="viewport"):
        vbox:
            spacing 22 xsize 1180

            hbox:
                spacing 16
                text "[config.name]" font DOSSIER_FONT_SERIF_BOLD size 34 color "#f2eae0" yalign 0.5
                frame:
                    yalign 0.5
                    padding (10, 4)
                    background Solid("#9e102c")
                    text "v[config.version]" font DOSSIER_FONT_SANS_BOLD size 14 color "#fff7ef"

            frame:
                xsize 1180
                padding (26, 22)
                background Solid("#15161ed8")
                text gui.about font DOSSIER_FONT_SANS size 19 line_spacing 6 color "#e8e0d6"

            vbox:
                spacing 10
                text "О ПРОИЗВОДСТВЕ" style "arch_section_label"
                text "Все три главы выполнены в едином визуальном стиле: цельные 16:9 аниме-CG, 2-кадровая анимация речи и индивидуальные фоли-звуки." font DOSSIER_FONT_SANS size 18 line_spacing 5 color "#cfc6bc"
                text "Иллюстрации созданы ИИ по авторскому референсу. Сюжет линеен и не содержит альтернативных концовок." font DOSSIER_FONT_SANS size 18 line_spacing 5 color "#cfc6bc"

            frame:
                xsize 1180
                padding (18, 12)
                background Solid("#9e102c24")
                hbox:
                    spacing 10
                    text "■" size 15 color "#e68393" yalign 0.5
                    text "В тексте присутствует ненормативная лексика." font DOSSIER_FONT_SANS_BOLD size 16 color "#f0b4be" yalign 0.5

            add Solid("#c6a77d28") xysize (1180, 1)

            text "Движок Ren’Py [renpy.version_only]" font DOSSIER_FONT_SERIF_BOLD size 22 color "#e6ddd2"
            text "[renpy.license!t]":
                font DOSSIER_FONT_SANS
                size 15
                line_spacing 5
                color "#9c9288"
                hyperlink_functions (ingame_hyperlink_styler, renpy.open_url, None)


################################################################################
## Modal Confirm, Notify Toast, and Skip Indicator
################################################################################

screen confirm(message, yes_action, no_action):
    modal True
    zorder 200

    add Solid("#06070bc8")

    frame:
        xalign 0.5 yalign 0.5
        xsize 680
        padding (0, 0)
        background Solid("#14151df8")
        vbox:
            xfill True
            add Solid("#9e102c") xysize (680, 4)
            frame:
                background None
                padding (46, 36)
                xfill True
                vbox:
                    xfill True spacing 24

                    hbox:
                        spacing 10
                        add Solid("#9e102c") xysize (7, 7) yalign 0.5
                        text "УВС–19F  ·  ПОДТВЕРЖДЕНИЕ" font DOSSIER_FONT_SANS_BOLD size 13 color "#c6a77d" kerning 3 yalign 0.5

                    text _(message):
                        font DOSSIER_FONT_SERIF_BOLD
                        size 25
                        line_spacing 6
                        color "#f2eae0"

                    add Solid("#c6a77d26") xysize (588, 1)

                    hbox:
                        xalign 1.0 spacing 16
                        textbutton _("No"):
                            style "arch_confirm_secondary"
                            action [Play("sound", "audio/dossier-tab.wav"), no_action]
                        textbutton _("Yes"):
                            style "arch_confirm_primary"
                            default_focus True
                            action [Play("sound", "audio/dossier-stamp.wav"), yes_action]

    key "game_menu" action no_action


screen skip_indicator():
    zorder 100
    frame:
        xpos 46 ypos 66
        padding (16, 8)
        background Solid("#111219e8")
        hbox:
            spacing 10
            add Solid("#9e102c") xysize (4, 18) yalign 0.5
            text _("Skipping") font DOSSIER_FONT_SANS_BOLD size 15 color "#f0e8dc" kerning 1 yalign 0.5
            hbox:
                spacing 4 yalign 0.5
                text "▸" at delayed_blink(0.0, 1.0) font "DejaVuSans.ttf" size 15 color "#e68393"
                text "▸" at delayed_blink(0.2, 1.0) font "DejaVuSans.ttf" size 15 color "#e68393"
                text "▸" at delayed_blink(0.4, 1.0) font "DejaVuSans.ttf" size 15 color "#e68393"


screen notify(message):
    zorder 100
    frame at notify_appear:
        xpos 46 ypos 66
        padding (16, 9)
        background Solid("#111219eb")
        hbox:
            spacing 12
            add Solid("#9e102c") xysize (4, 20) yalign 0.5
            text "[message!tq]" font DOSSIER_FONT_SANS size 16 color "#f0e8dc" yalign 0.5

    timer 3.0 action Hide("notify")


################################################################################
## Styles for Dark Archival In-Game Menus
################################################################################

style arch_nav_btn is button:
    xsize 312
    ysize 50
    padding (20, 0)
    background Solid("#00000000")
    hover_background Solid("#ffffff10")
    selected_background Solid("#9e102cd8")
style arch_nav_btn_text is button_text:
    font DOSSIER_FONT_SERIF_BOLD
    size 20
    color "#bdb4aa"
    hover_color "#f5eee4"
    selected_color "#fff7ef"
    yalign 0.5

style arch_nav_btn_danger is arch_nav_btn:
    hover_background Solid("#9e102c48")
style arch_nav_btn_danger_text is arch_nav_btn_text:
    color "#d98290"
    hover_color "#fff0f2"

style arch_return_btn is button:
    padding (20, 0)
    background Solid("#ffffff0e")
    hover_background Solid("#c6a77d2c")
style arch_return_btn_text is button_text:
    font DOSSIER_FONT_SANS_BOLD
    size 16
    color "#d9cfc4"
    hover_color "#fff7ef"
    yalign 0.5

style arch_section_label is text:
    font DOSSIER_FONT_SANS_BOLD
    size 13
    color "#c6a77d"
    kerning 2

style arch_slider_val is text:
    font DOSSIER_FONT_SANS_BOLD
    size 14
    color "#f0b4be"

style arch_slider_hint is text:
    font DOSSIER_FONT_SANS
    size 13
    color "#8e847a"

style arch_toggle_btn is button:
    padding (18, 11)
    background Solid("#1d1f2a")
    hover_background Solid("#2a2d3c")
    selected_background Solid("#9e102c")
style arch_toggle_btn_text is button_text:
    font DOSSIER_FONT_SANS_BOLD
    size 15
    color "#d4cbc0"
    hover_color "#fff7ef"
    selected_color "#fff7ef"

style arch_mini_btn is button:
    padding (12, 4)
    background Solid("#242633")
    hover_background Solid("#9e102c")
style arch_mini_btn_text is button_text:
    font DOSSIER_FONT_SANS_BOLD
    size 13
    color "#d9cfc4"
    hover_color "#fff7ef"

style arch_bar is bar:
    xsize 676
    ysize 24
    left_bar Solid("#9e102c")
    right_bar Solid("#2b2d3a")
    thumb Transform(Solid("#f2eae0"), xsize=14, ysize=28)
    thumb_offset 7

style arch_page_title_btn is button:
    padding (0, 6)
    background None
style arch_page_title_input is input:
    font DOSSIER_FONT_SERIF_BOLD
    size 24
    color "#e6c9a2"

style arch_slot_btn is button:
    padding (4, 4)
    background None
    hover_background Solid("#ffffff0c")

style arch_slot_del_btn is button:
    xysize (30, 30)
    padding (0, 0)
    background Solid("#262836")
    hover_background Solid("#9e102c")
style arch_slot_del_btn_text is button_text:
    font DOSSIER_FONT_SANS_BOLD
    size 14
    color "#bdb4aa"
    hover_color "#fff7ef"
    xalign 0.5
    yalign 0.5

style arch_page_btn is button:
    xminimum 44
    ysize 40
    padding (14, 4)
    background Solid("#1a1c26")
    hover_background Solid("#2c2f3f")
    selected_background Solid("#9e102c")
style arch_page_btn_text is button_text:
    font DOSSIER_FONT_SANS_BOLD
    size 15
    color "#cbc2b8"
    hover_color "#fff7ef"
    selected_color "#fff7ef"
    xalign 0.5
    yalign 0.5

style arch_confirm_primary is button:
    xminimum 136
    ysize 46
    padding (24, 0)
    background Solid("#9e102c")
    hover_background Solid("#bc1738")
style arch_confirm_primary_text is button_text:
    font DOSSIER_FONT_SERIF_BOLD
    size 19
    color "#fff7ef"
    xalign 0.5
    yalign 0.5

style arch_confirm_secondary is button:
    xminimum 136
    ysize 46
    padding (24, 0)
    background Solid("#232531")
    hover_background Solid("#333647")
style arch_confirm_secondary_text is button_text:
    font DOSSIER_FONT_SERIF_BOLD
    size 19
    color "#d9cfc4"
    hover_color "#fff7ef"
    xalign 0.5
    yalign 0.5

style ingame_hyperlink_text is text:
    font DOSSIER_FONT_SANS_BOLD
    color "#e68393"
    hover_color "#ffbac5"
    underline True
