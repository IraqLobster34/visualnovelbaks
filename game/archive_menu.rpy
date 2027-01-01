################################################################################
## Interactive Dossier Main Menu (УВС-19F — Личное дело Ларри Бакса)
################################################################################

init -1 python:
    # Subtle 3D page-bend & lamplight shading shader for turning dossier sheets.
    renpy.register_shader("dossier.page_turn", variables="""
        uniform float u_curl;
        uniform float u_hinge;
        uniform float u_light;
        attribute vec2 a_tex_coord;
        varying vec2 v_dossier_uv;
    """,
    vertex_50="""
        v_dossier_uv = a_tex_coord;
        float dist = abs(a_tex_coord.x - u_hinge);
        float arch = sin(dist * 3.14159265);
        float corner_lift = dist * dist * (a_tex_coord.y - 0.5) * 28.0 * u_curl;
        gl_Position.z += (arch * 92.0 + corner_lift) * u_curl;
        gl_Position.y -= arch * 8.0 * u_curl;
    """,
    fragment_300="""
        float dist = abs(v_dossier_uv.x - u_hinge);
        float arch = sin(dist * 3.14159265);
        float shade = 1.0 + (arch * 0.08 - (1.0 - dist) * 0.08) * u_light;
        gl_FragColor.rgb = clamp(gl_FragColor.rgb * shade, 0.0, gl_FragColor.a);
    """)

init python:
    DOSSIER_TABS = (
        (0, "ДЕЛО", "01"),
        (1, "ГЛАВЫ", "02"),
        (2, "АРХИВ", "03"),
        (3, "НАСТРОЙКИ", "04"),
        (4, "ОБ ИГРЕ", "05"),
    )

    DOSSIER_FONT_SERIF_BOLD = "gui/dossier/fonts/roboto-slab-v7-bold.ttf"
    DOSSIER_FONT_SERIF = "gui/dossier/fonts/roboto-slab-v7-regular.ttf"
    DOSSIER_FONT_SANS = "DejaVuSans.ttf"
    DOSSIER_FONT_SANS_BOLD = "DejaVuSans-Bold.ttf"

    dossier_open = False
    dossier_page = 0
    dossier_pending_page = None
    dossier_anim_mode = None      # None | "opening" | "closing" | "flip_next" | "flip_prev"
    dossier_anim_from = 0
    dossier_anim_to = 0
    dossier_anim_token = 0
    dossier_preview_token = 0

    def dossier_on_menu_show():
        global dossier_open, dossier_page, dossier_anim_mode
        global dossier_anim_from, dossier_anim_to
        pending = renpy.session.pop("dossier_pending_page", None)
        if pending is not None:
            target = max(0, min(len(DOSSIER_TABS) - 1, int(pending)))
            dossier_open = True
            dossier_page = target
            dossier_anim_mode = None
            dossier_anim_from = target
            dossier_anim_to = target
        elif getattr(persistent, "auto_open_dossier", False):
            dossier_open = True
            dossier_page = 0
            dossier_anim_mode = None
            dossier_anim_from = 0
            dossier_anim_to = 0
        else:
            dossier_reset_state()

    def dossier_open_chapters_menu():
        renpy.session["dossier_pending_page"] = 1

    def dossier_toggle_auto_open():
        persistent.auto_open_dossier = not getattr(persistent, "auto_open_dossier", False)
        renpy.save_persistent()
        renpy.restart_interaction()

    def dossier_replay_preview():
        global dossier_preview_token
        dossier_preview_token += 1
        renpy.restart_interaction()

    def dossier_chapter_done(num):
        done = getattr(persistent, "chapters_completed", None) or []
        return num in done

    def dossier_hyperlink_styler(target):
        return style.dossier_hyperlink_text

    def dossier_text_speed_label():
        cps = int(round(_preferences.text_cps))
        if cps <= 0:
            return "Мгновенно"
        return f"{cps} симв/с"

    def dossier_afm_label():
        return f"{int(round(_preferences.afm_time))} с"

    def dossier_mixer_pct(mixer_name):
        if _preferences.mute.get(mixer_name, False):
            return "ВЫКЛ"
        val = int(round(_preferences.get_mixer(mixer_name) * 100))
        return f"{val}%"

    def dossier_textbox_opacity_pct():
        val = getattr(persistent, "textbox_opacity", 0.88)
        return f"{int(round(val * 100))}%"

    def dossier_reset_state():
        global dossier_open, dossier_page, dossier_anim_mode
        global dossier_anim_from, dossier_anim_to
        dossier_open = False
        dossier_page = 0
        dossier_anim_mode = None
        dossier_anim_from = 0
        dossier_anim_to = 0

    def dossier_open_folder():
        global dossier_open, dossier_page, dossier_anim_mode, dossier_anim_token
        if dossier_open and dossier_anim_mode is None:
            return
        renpy.play("audio/dossier-open.wav", channel="sound")
        dossier_page = 0
        if not _preferences.transitions:
            dossier_open = True
            dossier_anim_mode = None
        else:
            dossier_open = True
            dossier_anim_mode = "opening"
            dossier_anim_token += 1
        renpy.restart_interaction()

    def dossier_close_folder():
        global dossier_open, dossier_anim_mode, dossier_anim_token
        if not dossier_open and dossier_anim_mode is None:
            return
        renpy.play("audio/dossier-close.wav", channel="sound")
        if not _preferences.transitions:
            dossier_open = False
            dossier_anim_mode = None
        else:
            dossier_anim_mode = "closing"
            dossier_anim_token += 1
        renpy.restart_interaction()

    def dossier_go_page(target):
        global dossier_page, dossier_anim_mode, dossier_anim_from, dossier_anim_to, dossier_anim_token
        target = max(0, min(len(DOSSIER_TABS) - 1, int(target)))

        # If a previous flip is still mid-flight, commit its destination first.
        if dossier_anim_mode in ("flip_next", "flip_prev"):
            dossier_page = dossier_anim_to

        if target == dossier_page and dossier_anim_mode is None:
            renpy.play("audio/dossier-tab.wav", channel="sound")
            return

        if not _preferences.transitions:
            renpy.play("audio/dossier-flip.wav", channel="sound")
            dossier_page = target
            dossier_anim_mode = None
            renpy.restart_interaction()
            return

        renpy.play("audio/dossier-flip.wav", channel="sound")
        dossier_anim_from = dossier_page
        dossier_anim_to = target
        dossier_anim_mode = "flip_next" if target > dossier_page else "flip_prev"
        dossier_anim_token += 1
        renpy.restart_interaction()

    def dossier_finish_anim():
        global dossier_open, dossier_page, dossier_anim_mode
        if dossier_anim_mode == "opening":
            dossier_open = True
            dossier_anim_mode = None
        elif dossier_anim_mode == "closing":
            dossier_open = False
            dossier_anim_mode = None
        elif dossier_anim_mode in ("flip_next", "flip_prev"):
            dossier_page = dossier_anim_to
            dossier_anim_mode = None
        renpy.restart_interaction()

    def dossier_escape_action():
        if not dossier_open or dossier_anim_mode == "closing":
            return
        if dossier_anim_mode in ("flip_next", "flip_prev"):
            dossier_finish_anim()
            return
        if dossier_page != 0:
            dossier_go_page(0)
        else:
            dossier_close_folder()

    def dossier_latest_save_info():
        """Return (slot_id, formatted_time) for the newest real save slot, or None."""
        newest = renpy.newest_slot(regexp=r"^(?:auto|quick|\d+)-\d+$")
        if not newest:
            newest = renpy.newest_slot()
        if not newest or not renpy.can_load(newest):
            return None
        stamp = renpy.slot_mtime(newest)
        if stamp:
            import time
            tstr = time.strftime("%d.%m.%Y · %H:%M", time.localtime(stamp))
        else:
            tstr = ""
        return (newest, tstr)

    def dossier_load_latest():
        info = dossier_latest_save_info()
        if info:
            slot_id, _ = info
            renpy.play("audio/dossier-stamp.wav", channel="sound")
            renpy.load(slot_id)

    def dossier_save_page_label():
        page = renpy.current_screen()
        p = persistent._file_page
        if p == "auto":
            return "Автосохранения"
        elif p == "quick":
            return "Быстрые сохранения"
        return f"Страница {p}"

    def dossier_slot_display_time(slot):
        t = FileTime(slot, format="%d.%m.%Y · %H:%M", empty="")
        return t


################################################################################
## 3D Flip & Desk Motion Transforms
################################################################################

# Gentle desk lamp breathing glow in upper-left corner
transform dossier_lamp_breathe:
    alpha 0.22
    ease 4.5 alpha 0.34
    ease 4.5 alpha 0.22
    repeat

# Closed folder resting on desk with tactile lift on hover
transform dossier_closed_hover:
    subpixel True
    rotate_pad False
    anchor (0.0, 0.5)
    pos (610, 540)
    rotate -1.6
    zoom 1.0
    on hover:
        easeout 0.18 rotate -0.4 zoom 1.016 yoffset -6
    on idle:
        easeout 0.22 rotate -1.6 zoom 1.0 yoffset 0

transform dossier_closed_shadow_idle:
    subpixel True
    rotate_pad False
    anchor (0.5, 0.5)
    pos (968, 552)
    easeout 0.22 rotate -1.6 zoom 1.0 yoffset 0 alpha 0.92

transform dossier_closed_shadow_lifted:
    subpixel True
    rotate_pad False
    anchor (0.5, 0.5)
    pos (968, 552)
    easeout 0.18 rotate -0.4 zoom 1.024 yoffset 4 alpha 0.78

transform dossier_prompt_pulse:
    alpha 0.78
    ease 1.35 alpha 1.0
    ease 1.35 alpha 0.78
    repeat

# Opening: right base stack slides from closed spine (610, 540) to open spine (910, 540)
transform dossier_open_base_slide:
    subpixel True
    rotate_pad False
    anchor (0.0, 0.5)
    pos (610, 540)
    rotate -1.6
    easein_cubic 0.74 pos (910, 540) rotate 0.0

# 3D perspective stage wrapping turning cover & paper leaves
transform dossier_3d_stage:
    perspective 3000.0

# Opening Phase 1 (0.00 -> 0.37s): Front cover swings UP around left spine toward camera
transform dossier_open_cover_front:
    subpixel True
    rotate_pad False
    mesh (20, 2)
    shader "dossier.page_turn"
    anchor (0.0, 0.5)
    matrixanchor (0.0, 0.5)
    pos (610, 540)
    rotate -1.6
    u_hinge 0.0
    u_curl 0.0
    u_light 0.0
    matrixtransform RotateMatrix(0.0, 0.0, 0.0)
    alpha 1.0
    parallel:
        easein_cubic 0.74 pos (910, 540) rotate 0.0
    parallel:
        easein 0.37 matrixtransform RotateMatrix(0.0, -90.0, 0.0) u_curl 0.55 u_light 0.9
        alpha 0.0

# Opening Phase 2 (0.37 -> 0.74s): Inner left cover + Page 0 Left swings down onto left blotter
transform dossier_open_cover_inside:
    subpixel True
    rotate_pad False
    mesh (20, 2)
    shader "dossier.page_turn"
    anchor (1.0, 0.5)
    matrixanchor (1.0, 0.5)
    pos (610, 540)
    u_hinge 1.0
    u_curl 0.55
    u_light 0.9
    matrixtransform RotateMatrix(0.0, 90.0, 0.0)
    alpha 0.0
    parallel:
        easein_cubic 0.74 pos (910, 540)
    parallel:
        pause 0.37
        alpha 1.0
        easeout 0.37 matrixtransform RotateMatrix(0.0, 0.0, 0.0) u_curl 0.0 u_light 0.0

# Opening: shadow widens under the opening folder
transform dossier_open_shadow_grow:
    subpixel True
    xpos 910 xanchor 0.5 ypos 552 yanchor 0.5
    xzoom 0.52 alpha 0.72
    easeout_cubic 0.74 xzoom 1.0 alpha 0.96

# Opening: index tabs slide gently out from behind right edge
transform dossier_tabs_emerge:
    subpixel True
    xoffset -44 alpha 0.0
    pause 0.40
    easeout 0.32 xoffset 0 alpha 1.0

# Closing: reverse of opening (0.68s)
transform dossier_close_base_slide:
    subpixel True
    rotate_pad False
    anchor (0.0, 0.5)
    pos (910, 540)
    rotate 0.0
    easeout_cubic 0.68 pos (610, 540) rotate -1.6

transform dossier_close_cover_inside:
    subpixel True
    rotate_pad False
    mesh (20, 2)
    shader "dossier.page_turn"
    anchor (1.0, 0.5)
    matrixanchor (1.0, 0.5)
    pos (910, 540)
    u_hinge 1.0
    u_curl 0.0
    u_light 0.0
    matrixtransform RotateMatrix(0.0, 0.0, 0.0)
    alpha 1.0
    parallel:
        easeout_cubic 0.68 pos (610, 540)
    parallel:
        easein 0.34 matrixtransform RotateMatrix(0.0, 90.0, 0.0) u_curl 0.55 u_light 0.9
        alpha 0.0

transform dossier_close_cover_front:
    subpixel True
    rotate_pad False
    mesh (20, 2)
    shader "dossier.page_turn"
    anchor (0.0, 0.5)
    matrixanchor (0.0, 0.5)
    pos (910, 540)
    rotate 0.0
    u_hinge 0.0
    u_curl 0.55
    u_light 0.9
    matrixtransform RotateMatrix(0.0, -90.0, 0.0)
    alpha 0.0
    parallel:
        easeout_cubic 0.68 pos (610, 540) rotate -1.6
    parallel:
        pause 0.34
        alpha 1.0
        easeout 0.34 matrixtransform RotateMatrix(0.0, 0.0, 0.0) u_curl 0.0 u_light 0.0

transform dossier_close_shadow_shrink:
    subpixel True
    xpos 910 xanchor 0.5 ypos 552 yanchor 0.5
    xzoom 1.0 alpha 0.96
    easeout_cubic 0.68 xzoom 0.52 alpha 0.72

# Page Flip FORWARD (Right -> Left, 0.68s): Phase 1 lifts old right page UP toward camera (0 -> -90 deg)
transform dossier_leaf_right_out:
    subpixel True
    rotate_pad False
    mesh (24, 2)
    shader "dossier.page_turn"
    anchor (0.0, 0.5)
    matrixanchor (0.0, 0.5)
    pos (912, 540)
    u_hinge 0.0
    u_curl 0.0
    u_light 0.0
    matrixtransform RotateMatrix(0.0, 0.0, 0.0)
    alpha 1.0
    easein 0.34 matrixtransform RotateMatrix(0.0, -90.0, 0.0) u_curl 0.85 u_light 1.0
    alpha 0.0

# Page Flip FORWARD (Right -> Left, 0.68s): Phase 2 lands new left page from camera (+90 -> 0 deg)
transform dossier_leaf_left_in:
    subpixel True
    rotate_pad False
    mesh (24, 2)
    shader "dossier.page_turn"
    anchor (1.0, 0.5)
    matrixanchor (1.0, 0.5)
    pos (908, 540)
    u_hinge 1.0
    u_curl 0.85
    u_light 1.0
    matrixtransform RotateMatrix(0.0, 90.0, 0.0)
    alpha 0.0
    pause 0.34
    alpha 1.0
    easeout 0.34 matrixtransform RotateMatrix(0.0, 0.0, 0.0) u_curl 0.0 u_light 0.0

# Page Flip BACKWARD (Left -> Right, 0.68s): Phase 1 lifts old left page UP toward camera (0 -> +90 deg)
transform dossier_leaf_left_out:
    subpixel True
    rotate_pad False
    mesh (24, 2)
    shader "dossier.page_turn"
    anchor (1.0, 0.5)
    matrixanchor (1.0, 0.5)
    pos (908, 540)
    u_hinge 1.0
    u_curl 0.0
    u_light 0.0
    matrixtransform RotateMatrix(0.0, 0.0, 0.0)
    alpha 1.0
    easein 0.34 matrixtransform RotateMatrix(0.0, 90.0, 0.0) u_curl 0.85 u_light 1.0
    alpha 0.0

# Page Flip BACKWARD (Left -> Right, 0.68s): Phase 2 lands new right page from camera (-90 -> 0 deg)
transform dossier_leaf_right_in:
    subpixel True
    rotate_pad False
    mesh (24, 2)
    shader "dossier.page_turn"
    anchor (0.0, 0.5)
    matrixanchor (0.0, 0.5)
    pos (912, 540)
    u_hinge 0.0
    u_curl 0.85
    u_light 1.0
    matrixtransform RotateMatrix(0.0, -90.0, 0.0)
    alpha 0.0
    pause 0.34
    alpha 1.0
    easeout 0.34 matrixtransform RotateMatrix(0.0, 0.0, 0.0) u_curl 0.0 u_light 0.0

# Sweeping cast shadows on the open spread during a page flip
transform dossier_flip_shadow_next_r:
    subpixel True
    xpos 910 xanchor 0.0 ypos 108
    xzoom 1.0 alpha 0.0
    easein 0.34 xzoom 0.22 alpha 0.72
    alpha 0.0

transform dossier_flip_shadow_next_l:
    subpixel True
    xpos 910 xanchor 1.0 ypos 108
    xzoom 0.22 alpha 0.0
    pause 0.34
    alpha 0.72
    easeout 0.34 xzoom 1.0 alpha 0.0

transform dossier_flip_shadow_prev_l:
    subpixel True
    xpos 910 xanchor 1.0 ypos 108
    xzoom 1.0 alpha 0.0
    easein 0.34 xzoom 0.22 alpha 0.72
    alpha 0.0

transform dossier_flip_shadow_prev_r:
    subpixel True
    xpos 910 xanchor 0.0 ypos 108
    xzoom 0.22 alpha 0.0
    pause 0.34
    alpha 0.72
    easeout 0.34 xzoom 1.0 alpha 0.0

transform dossier_arrow_nudge:
    subpixel True
    xoffset 0
    on hover, selected_hover:
        easeout 0.12 xoffset 6
    on idle, selected_idle:
        easeout 0.12 xoffset 0

transform dossier_tab_shift(active=False):
    subpixel True
    xoffset (12 if active else 0)
    on hover:
        easeout 0.12 xoffset (14 if active else 8)
    on idle:
        easeout 0.14 xoffset (12 if active else 0)

transform dossier_stamp_angle(deg=-5.0):
    subpixel True
    rotate deg


################################################################################
## Reusable Dossier Surface Pieces (Front Cover, Left & Right Pages)
################################################################################

screen dossier_front_cover_visual(interactive=False):
    fixed:
        xysize (700, 900)
        add "gui/dossier/folder-front.png"

        # Subtle dark framing rules & archival top metadata
        vbox:
            xpos 84 ypos 52 xsize 560 spacing 10
            hbox:
                xsize 560
                text "УВС–19F  ·  КАДРОВЫЙ АРХИВ" style "dossier_cover_meta"
                text "№ 19F-Б/03" style "dossier_cover_meta" xalign 1.0
            add Solid("#3d2f2180") xysize (560, 2)
            add Solid("#3d2f2138") xysize (560, 1)

        # Centerpiece: crisp constructivist game logo directly on kraft cardboard
        add "gui/dossier/cover-logo.png" xpos 110 ypos 144 xysize (512, 293)

        # Printed dossier index lines below the logo
        vbox:
            xpos 98 ypos 474 xsize 536 spacing 12
            add Solid("#3d2f2170") xysize (536, 1)
            hbox:
                xsize 536
                text "СУБЪЕКТ ДЕЛА" style "dossier_cover_field_label" yalign 0.5
                text "Ларри Бакс" style "dossier_cover_field_val" xalign 1.0 yalign 0.5
            add Solid("#3d2f2138") xysize (536, 1)
            hbox:
                xsize 536
                text "МАТЕРИАЛЫ" style "dossier_cover_field_label" yalign 0.5
                text "Главы I — III  (УВС–19F)" style "dossier_cover_field_val" xalign 1.0 yalign 0.5
            add Solid("#3d2f2138") xysize (536, 1)
            hbox:
                xsize 536
                text "СТАТУС ДЕЛА" style "dossier_cover_field_label" yalign 0.5
                text "Передано в Трибунал" style "dossier_cover_field_val" color "#7d1424" xalign 1.0 yalign 0.5
            add Solid("#3d2f2170") xysize (536, 1)

        # Angled crimson archival rubber stamp (positioned well above bottom prompt)
        frame:
            xpos 356 ypos 662
            at dossier_stamp_angle(-5.0)
            background Solid("#9e102c")
            padding (3, 3)
            frame:
                background Solid("#b5986e")
                padding (18, 9)
                vbox:
                    spacing 2
                    text "ЛИЧНОЕ ДЕЛО" font DOSSIER_FONT_SERIF_BOLD size 22 color "#8e0f27" kerning 2 xalign 0.5
                    text "ДОПУСК УВС–19F" font DOSSIER_FONT_SANS_BOLD size 13 color "#8e0f27" kerning 2 xalign 0.5

        # Bottom prompt to open folder
        if interactive:
            hbox:
                xpos 98 ypos 822 spacing 10
                at (dossier_prompt_pulse if _preferences.transitions else Transform())
                text "▸" font DOSSIER_FONT_SANS_BOLD size 20 color "#8e0f27" yalign 0.5
                text "Нажмите на папку, чтобы открыть" font DOSSIER_FONT_SERIF_BOLD size 21 color "#241b13" yalign 0.5


screen dossier_page_header(left_label, right_label):
    vbox:
        xsize 576 spacing 8
        hbox:
            xsize 576
            text left_label style "dossier_running_head"
            text right_label style "dossier_running_head" xalign 1.0
        add Solid("#9e8f7a") xysize (576, 2)


screen dossier_page_footer_left(page_idx, interactive=True):
    if interactive and page_idx > 0:
        button:
            xpos 36 ypos 804
            style "dossier_corner_btn"
            action Function(dossier_go_page, page_idx - 1)
            hbox:
                spacing 8
                text "‹" style "dossier_corner_btn_text" size 24
                text "Предыдущий лист" style "dossier_corner_btn_text" yalign 0.5


screen dossier_page_footer_right(page_idx, interactive=True):
    if interactive and page_idx < len(DOSSIER_TABS) - 1:
        button:
            xpos 636 xanchor 1.0 ypos 804
            style "dossier_corner_btn"
            action Function(dossier_go_page, page_idx + 1)
            hbox:
                spacing 8
                text "Следующий лист" style "dossier_corner_btn_text" yalign 0.5
                text "›" style "dossier_corner_btn_text" size 24


################################################################################
## Page Contents (Spreads 0..4, Split into Left and Right 672x864 Sheets)
################################################################################

screen dossier_left_sheet(page_idx, interactive=True):
    fixed:
        xysize (672, 864)
        add "gui/dossier/page-left.png"

        if page_idx == 0:
            # SPREAD 0 LEFT — Personnel File Card for Larry Bucks
            vbox:
                xpos 48 ypos 38 xsize 576 spacing 22
                use dossier_page_header("УВС–19F  ·  ЛИЧНОЕ ДЕЛО", "ЛИСТ 01 / 05")

                hbox:
                    spacing 22
                    add "gui/dossier/bucks-photo.png"

                    vbox:
                        xsize 302 spacing 12
                        yoffset 6
                        text "ЛАРРИ БАКС" font DOSSIER_FONT_SERIF_BOLD size 31 color "#1a1512"
                        text "Сотрудник участка УВС–19F" font DOSSIER_FONT_SANS size 16 color "#615447"
                        add Solid("#c2b49e") xysize (296, 1)

                        vbox:
                            spacing 9
                            hbox:
                                xsize 296
                                text "КОД ДЕЛА" style "dossier_kv_key" yalign 0.5
                                text "№ 19F-Б/03" style "dossier_kv_val" xalign 1.0 yalign 0.5
                            hbox:
                                xsize 296
                                text "ГЛАВ В ДЕЛЕ" style "dossier_kv_key" yalign 0.5
                                text "Главы I–III" style "dossier_kv_val" xalign 1.0 yalign 0.5
                            hbox:
                                xsize 296
                                text "СТАТУС" style "dossier_kv_key" yalign 0.5
                                text "Пересмотр" style "dossier_kv_val" color "#9e102c" xalign 1.0 yalign 0.5
                            hbox:
                                xsize 296
                                text "РЕДАКЦИЯ" style "dossier_kv_key" yalign 0.5
                                text "v[config.version]" style "dossier_kv_val" xalign 1.0 yalign 0.5

                # Brief dossier summary box
                frame:
                    xsize 576
                    padding (22, 18)
                    background Solid("#e2d7c2c4")
                    vbox:
                        spacing 10
                        text "КРАТКАЯ АННОТАЦИЯ" font DOSSIER_FONT_SANS_BOLD size 13 color "#786958" kerning 2
                        text "От кабинета директора до слушания в Трибунале." font DOSSIER_FONT_SERIF_BOLD size 22 color "#1c1613"
                        text "В папке собраны официальные стенограммы и аудиозаписи по делу об отказе в назначении. Перелистывайте вкладки справа для выбора главы, загрузки архивов и настройки записи." font DOSSIER_FONT_SANS size 16 line_spacing 5 color "#3f362e"

                # Angled archival stamp (cleanly cleared above footer button)
                fixed:
                    xysize (576, 92)
                    frame:
                        xpos 224 ypos 4
                        at dossier_stamp_angle(-3.2)
                        background Solid("#9e102c")
                        padding (2, 2)
                        frame:
                            background Solid("#efe7d7")
                            padding (16, 8)
                            vbox:
                                spacing 2
                                text "ПРИНЯТО К РАССМОТРЕНИЮ" font DOSSIER_FONT_SERIF_BOLD size 16 color "#9e102c" kerning 1
                                text "ВНУТРЕННИЙ ТРИБУНАЛ · Б-4" font DOSSIER_FONT_SANS_BOLD size 12 color "#9e102c" kerning 2 xalign 0.5

        elif page_idx == 1:
            # SPREAD 1 LEFT — Playable Chapters (1 & 2)
            vbox:
                xpos 48 ypos 38 xsize 576 spacing 18
                use dossier_page_header("ПРОТОКОЛЫ ДЕЛА", "ЛИСТ 02 / 05")

                text "Доступные главы" font DOSSIER_FONT_SERIF_BOLD size 30 color "#1b1613"

                # Chapter 1 Card
                button:
                    style "dossier_chapter_card"
                    xsize 576
                    sensitive interactive
                    action [Play("sound", "audio/dossier-stamp.wav"), Start()]
                    hbox:
                        spacing 18
                        add "gui/dossier/chapter1-thumb.png" yalign 0.5
                        vbox:
                            xsize 264 spacing 8 yalign 0.5
                            hbox:
                                xsize 264
                                text ("ГЛАВА 01" if dossier_chapter_done(1) else "ГЛАВА 01  ·  ДОСТУПНА") font DOSSIER_FONT_SANS_BOLD size 12 color "#9e102c" kerning 1 yalign 0.5
                                if dossier_chapter_done(1):
                                    frame:
                                        xalign 1.0 yalign 0.5
                                        padding (8, 2)
                                        background Solid("#9e102c")
                                        text "ИЗУЧЕНО" font DOSSIER_FONT_SANS_BOLD size 10 color "#fff7ef" kerning 1
                            text "Кадровое решение" font DOSSIER_FONT_SERIF_BOLD size 24 color "#1b1613"
                            text "Разговор в кабинете директора." font DOSSIER_FONT_SANS size 16 color "#4b4137" line_spacing 3
                            null height 4
                            hbox:
                                spacing 6
                                text "Открыть протокол" font DOSSIER_FONT_SANS_BOLD size 16 color "#9e102c"
                                text "›" font DOSSIER_FONT_SANS_BOLD size 19 color "#9e102c" at (dossier_arrow_nudge if _preferences.transitions else Transform())

                # Chapter 2 Card
                button:
                    style "dossier_chapter_card"
                    xsize 576
                    sensitive interactive
                    action [Play("sound", "audio/dossier-stamp.wav"), Start("chapter_two")]
                    hbox:
                        spacing 18
                        add "gui/dossier/chapter2-thumb.png" yalign 0.5
                        vbox:
                            xsize 264 spacing 8 yalign 0.5
                            hbox:
                                xsize 264
                                text ("ГЛАВА 02" if dossier_chapter_done(2) else "ГЛАВА 02  ·  ДОСТУПНА") font DOSSIER_FONT_SANS_BOLD size 12 color "#9e102c" kerning 1 yalign 0.5
                                if dossier_chapter_done(2):
                                    frame:
                                        xalign 1.0 yalign 0.5
                                        padding (8, 2)
                                        background Solid("#9e102c")
                                        text "ИЗУЧЕНО" font DOSSIER_FONT_SANS_BOLD size 10 color "#fff7ef" kerning 1
                            text "Внутренний Трибунал" font DOSSIER_FONT_SERIF_BOLD size 24 color "#1b1613"
                            text "Заседание в переговорной Б-4." font DOSSIER_FONT_SANS size 16 color "#4b4137" line_spacing 3
                            null height 4
                            hbox:
                                spacing 6
                                text "Открыть протокол" font DOSSIER_FONT_SANS_BOLD size 16 color "#9e102c"
                                text "›" font DOSSIER_FONT_SANS_BOLD size 19 color "#9e102c" at (dossier_arrow_nudge if _preferences.transitions else Transform())

                frame:
                    xsize 576
                    padding (16, 12)
                    background Solid("#e2d7c2b0")
                    text "Совет: «Начать историю» на первом листе запускает Главу 01 и последовательно ведёт через все три доступные главы." font DOSSIER_FONT_SANS size 15 color "#52463a"

        elif page_idx == 2:
            # SPREAD 2 LEFT — Save Slots 1..3
            vbox:
                xpos 48 ypos 38 xsize 576 spacing 16
                use dossier_page_header("АРХИВ СОХРАНЕНИЙ", "ЛИСТ 03 / 05")

                hbox:
                    xsize 576
                    text "Загрузка записи" font DOSSIER_FONT_SERIF_BOLD size 28 color "#1b1613" yalign 0.5
                    text dossier_save_page_label() font DOSSIER_FONT_SANS_BOLD size 15 color "#9e102c" xalign 1.0 yalign 0.5

                vbox:
                    spacing 14
                    for slot in (1, 2, 3):
                        use dossier_save_slot_row(slot, interactive)

        elif page_idx == 3:
            # SPREAD 3 LEFT — Display, Skip, Text Speed, Auto-Forward
            vbox:
                xpos 48 ypos 38 xsize 576 spacing 16
                use dossier_page_header("ПАРАМЕТРЫ СИСТЕМЫ", "ЛИСТ 04 / 05")

                text "Экран и чтение" font DOSSIER_FONT_SERIF_BOLD size 28 color "#1b1613"

                if renpy.variant("pc") or renpy.variant("web"):
                    vbox:
                        spacing 8
                        text "РЕЖИМ ОТОБРАЖЕНИЯ" style "dossier_pref_section"
                        hbox:
                            spacing 12
                            textbutton "Оконный":
                                style "dossier_toggle_btn"
                                sensitive interactive
                                selected (not _preferences.fullscreen)
                                action [Play("sound", "audio/dossier-tab.wav"), Preference("display", "window")]
                            textbutton "Полный экран":
                                style "dossier_toggle_btn"
                                sensitive interactive
                                selected _preferences.fullscreen
                                action [Play("sound", "audio/dossier-tab.wav"), Preference("display", "fullscreen")]

                vbox:
                    spacing 8
                    text "ПОВЕДЕНИЕ И АНИМАЦИИ" style "dossier_pref_section"
                    hbox:
                        spacing 12
                        textbutton "Пропуск непрочитанного":
                            style "dossier_toggle_btn"
                            sensitive interactive
                            selected _preferences.skip_unseen
                            action [Play("sound", "audio/dossier-tab.wav"), Preference("skip", "toggle")]
                        textbutton "Анимации и переходы":
                            style "dossier_toggle_btn"
                            sensitive interactive
                            selected (_preferences.transitions != 0)
                            action [Play("sound", "audio/dossier-tab.wav"), InvertSelected(Preference("transitions", "toggle"))]
                    textbutton ("Открывать папку сразу при входе: ВКЛ" if persistent.auto_open_dossier else "Открывать папку сразу при входе: ВЫКЛ"):
                        style "dossier_toggle_btn"
                        sensitive interactive
                        selected bool(persistent.auto_open_dossier)
                        action [Play("sound", "audio/dossier-tab.wav"), Function(dossier_toggle_auto_open)]

                add Solid("#c2b49e") xysize (576, 1)

                vbox:
                    spacing 6
                    hbox:
                        xsize 576
                        text "СКОРОСТЬ ТЕКСТА" style "dossier_pref_section" yalign 0.5
                        text dossier_text_speed_label() style "dossier_slider_val" xalign 1.0 yalign 0.5
                    bar:
                        style "dossier_bar"
                        value Preference("text speed")
                    hbox:
                        xsize 576
                        text "Медленно" style "dossier_slider_hint"
                        text "Мгновенно" style "dossier_slider_hint" xalign 1.0

                vbox:
                    spacing 6
                    hbox:
                        xsize 576
                        text "ЗАДЕРЖКА АВТОЧТЕНИЯ" style "dossier_pref_section" yalign 0.5
                        text dossier_afm_label() style "dossier_slider_val" xalign 1.0 yalign 0.5
                    bar:
                        style "dossier_bar"
                        value Preference("auto-forward time")
                    hbox:
                        xsize 576
                        text "Быстрее" style "dossier_slider_hint"
                        text "Медленнее" style "dossier_slider_hint" xalign 1.0

                add Solid("#c2b49e") xysize (576, 1)

                vbox:
                    spacing 6
                    hbox:
                        xsize 576
                        text "DISCORD RICH PRESENCE" style "dossier_pref_section" yalign 0.5
                        text "[discord_rpc.status_label()]" font DOSSIER_FONT_SANS size 13 color "#665849" xalign 1.0 yalign 0.5
                    textbutton ("Показывать статус в Discord: ВКЛ" if persistent.discord_rpc else "Показывать статус в Discord: ВЫКЛ"):
                        style "dossier_toggle_btn"
                        sensitive interactive
                        selected bool(persistent.discord_rpc)
                        action [Play("sound", "audio/dossier-tab.wav"), Function(discord_rpc_toggle)]

        elif page_idx == 4:
            # SPREAD 4 LEFT — Release Notes & Credits
            vbox:
                xpos 48 ypos 38 xsize 576 spacing 18
                use dossier_page_header("ВЫПИСКА ИЗ ЖУРНАЛА", "ЛИСТ 05 / 05")

                hbox:
                    xsize 576
                    text "[config.name]" font DOSSIER_FONT_SERIF_BOLD size 28 color "#1b1613" yalign 0.5
                    text "v[config.version]" font DOSSIER_FONT_SANS_BOLD size 16 color "#9e102c" xalign 1.0 yalign 0.5

                frame:
                    xsize 576
                    padding (20, 16)
                    background Solid("#e2d7c2c4")
                    text gui.about font DOSSIER_FONT_SANS size 16 line_spacing 5 color "#26201a"

                vbox:
                    spacing 10
                    text "О ПРОИЗВОДСТВЕ" style "dossier_pref_section"
                    text "Все три главы выполнены в едином визуальном стиле: цельные 16:9 аниме-CG, 2-кадровая анимация речи и индивидуальные фоли-звуки." font DOSSIER_FONT_SANS size 16 line_spacing 4 color "#3a3129"
                    text "Иллюстрации созданы ИИ по авторскому референсу. Сюжет линеен и не содержит альтернативных концовок." font DOSSIER_FONT_SANS size 16 line_spacing 4 color "#3a3129"

                frame:
                    xsize 576
                    padding (14, 10)
                    background Solid("#9e102c18")
                    hbox:
                        spacing 10
                        text "■" size 15 color "#9e102c" yalign 0.5
                        text "В тексте присутствует ненормативная лексика." font DOSSIER_FONT_SANS_BOLD size 15 color "#8b0f27" yalign 0.5

        use dossier_page_footer_left(page_idx, interactive)


screen dossier_right_sheet(page_idx, interactive=True):
    fixed:
        xysize (672, 864)
        add "gui/dossier/page-right.png"

        if page_idx == 0:
            # SPREAD 0 RIGHT — Primary Actions & Dossier Index
            $ _latest = dossier_latest_save_info()
            vbox:
                xpos 48 ypos 38 xsize 576 spacing 18
                use dossier_page_header("ОГЛАВЛЕНИЕ ДЕЛА", "УВС–19F")

                vbox:
                    spacing 4
                    text "История Ларри Бакса" font DOSSIER_FONT_SERIF_BOLD size 31 color "#1a1512"
                    text "Выберите действие или перелистните нужную вкладку." font DOSSIER_FONT_SANS size 16 color "#594d40"

                # Primary CTA: Start Story
                button:
                    style "dossier_primary_cta"
                    xysize (576, 78)
                    sensitive interactive
                    default_focus interactive
                    action [Play("sound", "audio/dossier-stamp.wav"), Start()]
                    fixed:
                        vbox:
                            yalign 0.5 spacing 2
                            text "Начать историю" font DOSSIER_FONT_SERIF_BOLD size 26 color "#fff7ef"
                            text "Глава 1 · Кадровое решение" font DOSSIER_FONT_SANS size 14 color "#f4ccd3"
                        text "›" font DOSSIER_FONT_SANS_BOLD size 40 color "#fff7ef" xalign 1.0 yalign 0.5:
                            at (dossier_arrow_nudge if _preferences.transitions else Transform())

                # Continue latest save (when available)
                if _latest:
                    $ _ls, _lt = _latest
                    button:
                        style "dossier_secondary_cta"
                        xysize (576, 66)
                        sensitive interactive
                        action Function(dossier_load_latest)
                        fixed:
                            vbox:
                                yalign 0.5 spacing 2
                                text "Продолжить запись" font DOSSIER_FONT_SERIF_BOLD size 22 color "#1c1613"
                                if _lt:
                                    text "Последнее сохранение: [_lt]" font DOSSIER_FONT_SANS size 14 color "#665849"
                            text "›" font DOSSIER_FONT_SANS_BOLD size 34 color "#9e102c" xalign 1.0 yalign 0.5:
                                at (dossier_arrow_nudge if _preferences.transitions else Transform())

                add Solid("#c2b49e") xysize (576, 1)

                # Directory index rows that physically flip to each section
                vbox:
                    spacing 6
                    use dossier_index_row("02", "Выбрать главу", "Кадровое решение / Трибунал / Ламперуж и Сович", 1, interactive)
                    use dossier_index_row("03", "Загрузить сохранение", "Архив записей и автосохранения", 2, interactive)
                    use dossier_index_row("04", "Настройки", "Экран, текст, музыка и звуки", 3, interactive)
                    use dossier_index_row("05", "Об игре", "Журнал УВС–19F, управление и лицензия", 4, interactive)

                add Solid("#c2b49e") xysize (576, 1)

                text "← / → — перелистывать листы  ·  Esc — закрыть папку" font DOSSIER_FONT_SANS size 14 color "#6d5e4e"

        elif page_idx == 1:
            # SPREAD 1 RIGHT — Chapter 3 (Unlocked Full Chapter!) + Remaining Classified Chapters
            vbox:
                xpos 48 ypos 38 xsize 576 spacing 16
                use dossier_page_header("ПРОТОКОЛЫ ДЕЛА", "УВС–19F")

                text "Новая запись" font DOSSIER_FONT_SERIF_BOLD size 28 color "#1b1613"

                # Chapter 3 Card (full 5-act chapter!)
                button:
                    style "dossier_chapter_card"
                    xsize 576
                    sensitive interactive
                    action [Play("sound", "audio/dossier-stamp.wav"), Start("chapter_three")]
                    hbox:
                        spacing 18
                        add "gui/dossier/chapter3-thumb.png" yalign 0.5
                        vbox:
                            xsize 264 spacing 6 yalign 0.5
                            hbox:
                                xsize 264
                                text ("ГЛАВА 03" if dossier_chapter_done(3) else "ГЛАВА 03  ·  ДОСТУПНА") font DOSSIER_FONT_SANS_BOLD size 12 color "#9e102c" kerning 1 yalign 0.5
                                if dossier_chapter_done(3):
                                    frame:
                                        xalign 1.0 yalign 0.5
                                        padding (8, 2)
                                        background Solid("#9e102c")
                                        text "ИЗУЧЕНО" font DOSSIER_FONT_SANS_BOLD size 10 color "#fff7ef" kerning 1
                            text "Ламперуж и Сович" font DOSSIER_FONT_SERIF_BOLD size 23 color "#1b1613"
                            text "Научная служба, коридор зоны и старая фотография." font DOSSIER_FONT_SANS size 15 color "#4b4137" line_spacing 3
                            null height 2
                            hbox:
                                spacing 6
                                text "Открыть протокол" font DOSSIER_FONT_SANS_BOLD size 15 color "#9e102c"
                                text "›" font DOSSIER_FONT_SANS_BOLD size 18 color "#9e102c" at (dossier_arrow_nudge if _preferences.transitions else Transform())

                add Solid("#c2b49e") xysize (576, 1)
                text "Засекреченные записи" font DOSSIER_FONT_SERIF_BOLD size 22 color "#3c3229"

                vbox:
                    spacing 12
                    use dossier_locked_card("ГЛАВА 04", "Ларри находит новое пристанище", "Не передано в отдел")
                    use dossier_locked_card("ПРОЛОГ", "Инцидент S65-028", "Требуется допуск уровня 4")

        elif page_idx == 2:
            # SPREAD 2 RIGHT — Save Slots 4..6 + Page Selector
            vbox:
                xpos 48 ypos 38 xsize 576 spacing 16
                use dossier_page_header("СТРАНИЦЫ АРХИВА", "УВС–19F")

                hbox:
                    xsize 576
                    text "Слоты 4 — 6" font DOSSIER_FONT_SERIF_BOLD size 28 color "#1b1613" yalign 0.5
                    text "Клик — загрузить · ✕ — удалить" font DOSSIER_FONT_SANS size 14 color "#665849" xalign 1.0 yalign 0.5

                vbox:
                    spacing 14
                    for slot in (4, 5, 6):
                        use dossier_save_slot_row(slot, interactive)

                add Solid("#c2b49e") xysize (576, 1)

                # Save page picker (Auto, Quick, 1..9)
                vbox:
                    xsize 576 spacing 6
                    hbox:
                        xalign 0.5 spacing 6
                        textbutton "‹":
                            style "dossier_savepage_btn"
                            sensitive interactive
                            action [Play("sound", "audio/dossier-tab.wav"), FilePagePrevious()]
                        if config.has_autosave:
                            textbutton "А":
                                style "dossier_savepage_btn"
                                sensitive interactive
                                action [Play("sound", "audio/dossier-tab.wav"), FilePage("auto")]
                        if config.has_quicksave:
                            textbutton "Б":
                                style "dossier_savepage_btn"
                                sensitive interactive
                                action [Play("sound", "audio/dossier-tab.wav"), FilePage("quick")]
                        for p in range(1, 10):
                            textbutton "[p]":
                                style "dossier_savepage_btn"
                                sensitive interactive
                                action [Play("sound", "audio/dossier-tab.wav"), FilePage(p)]
                        textbutton "›":
                            style "dossier_savepage_btn"
                            sensitive interactive
                            action [Play("sound", "audio/dossier-tab.wav"), FilePageNext()]
                    text "А — автосохранения  ·  Б — быстрые сохранения (F5)" font DOSSIER_FONT_SANS size 13 color "#786958" xalign 0.5

        elif page_idx == 3:
            # SPREAD 3 RIGHT — Audio Mixer, HUD Opacity & Live Dialogue Preview
            vbox:
                xpos 48 ypos 38 xsize 576 spacing 14
                use dossier_page_header("АУДИО И ИНТЕРФЕЙС", "УВС–19F")

                text "Звук и окно диалога" font DOSSIER_FONT_SERIF_BOLD size 28 color "#1b1613"

                if config.has_music:
                    vbox:
                        spacing 5
                        hbox:
                            xsize 576
                            text "ГРОМКОСТЬ МУЗЫКИ" style "dossier_pref_section" yalign 0.5
                            text dossier_mixer_pct("music") style "dossier_slider_val" xalign 1.0 yalign 0.5
                        bar:
                            style "dossier_bar"
                            value Preference("music volume")

                if config.has_sound:
                    vbox:
                        spacing 5
                        hbox:
                            xsize 576
                            text "ГРОМКОСТЬ ЗВУКОВ" style "dossier_pref_section" yalign 0.5
                            hbox:
                                xalign 1.0 spacing 10
                                text dossier_mixer_pct("sfx") style "dossier_slider_val" yalign 0.5
                                textbutton "Тест":
                                    style "dossier_mini_btn"
                                    sensitive interactive
                                    action Play("sound", "audio/dossier-stamp.wav")
                        bar:
                            style "dossier_bar"
                            value Preference("sound volume")

                textbutton "Выключить весь звук":
                    style "dossier_toggle_btn"
                    sensitive interactive
                    selected Preference("all mute", "toggle").get_selected()
                    action [Play("sound", "audio/dossier-tab.wav"), Preference("all mute", "toggle")]

                add Solid("#c2b49e") xysize (576, 1)

                vbox:
                    spacing 5
                    hbox:
                        xsize 576
                        text "ПЛОТНОСТЬ ОКНА ДИАЛОГА" style "dossier_pref_section" yalign 0.5
                        text dossier_textbox_opacity_pct() style "dossier_slider_val" xalign 1.0 yalign 0.5
                    bar:
                        style "dossier_bar"
                        value FieldValue(persistent, "textbox_opacity", range=0.43, offset=0.55, step=0.05)
                    hbox:
                        xsize 576
                        text "Прозрачнее" style "dossier_slider_hint"
                        text "Плотнее" style "dossier_slider_hint" xalign 1.0

                # Live mini dialogue preview
                vbox:
                    spacing 6
                    hbox:
                        xsize 576
                        text "ПРЕДПРОСМОТР ТЕКСТА" style "dossier_pref_section" yalign 0.5
                        textbutton "Повторить":
                            style "dossier_mini_btn"
                            xalign 1.0
                            sensitive interactive
                            action [Play("sound", "audio/dossier-tab.wav"), Function(dossier_replay_preview)]
                    frame:
                        xsize 576 ysize 124
                        padding (0, 0)
                        background Solid("#2b2621")
                        fixed:
                            xysize (576, 124)
                            add Transform("images/office-scp-v2.png", size=(576, 124)) alpha 0.65
                            add Solid("#101014") alpha persistent.textbox_opacity
                            add Solid("#e4c49b") xysize (576, 2)
                            vbox:
                                xpos 18 ypos 14 xsize 540 spacing 6
                                hbox:
                                    spacing 8
                                    add Solid("#e4c49b") xysize (3, 18) yalign 0.5
                                    text "Ларри Бакс" font DOSSIER_FONT_SERIF_BOLD size 16 color "#e4c49b"
                                if dossier_preview_token % 2 == 0:
                                    text "«Настоящий памятник канцелярскому минимализму.»":
                                        font DOSSIER_FONT_SANS size 16 line_spacing 4 color "#f4eee6"
                                        slow_cps (_preferences.text_cps if _preferences.text_cps > 0 else None)
                                else:
                                    text "«Настоящий памятник канцелярскому минимализму.»":
                                        font DOSSIER_FONT_SANS size 16 line_spacing 4 color "#f4eee6"
                                        slow_cps (_preferences.text_cps if _preferences.text_cps > 0 else None)

                # Compact archival controls cheat-sheet
                frame:
                    xsize 576
                    padding (16, 10)
                    background Solid("#e2d7c2b0")
                    vbox:
                        spacing 4
                        text "ПАМЯТКА УПРАВЛЕНИЯ" font DOSSIER_FONT_SANS_BOLD size 12 color "#786958" kerning 2
                        text "Клик / Пробел — далее  ·  Колесо вверх — назад  ·  F5 — б.сохр." font DOSSIER_FONT_SANS size 13 color "#342c24"
                        text "Esc — меню  ·  H — скрыть интерфейс  ·  F — полный экран" font DOSSIER_FONT_SANS size 13 color "#342c24"

        elif page_idx == 4:
            # SPREAD 4 RIGHT — Controls, Engine & License
            vbox:
                xpos 48 ypos 38 xsize 576 spacing 16
                use dossier_page_header("СЛУЖЕБНАЯ СПРАВКА", "УВС–19F")

                text "Управление и движок" font DOSSIER_FONT_SERIF_BOLD size 28 color "#1b1613"

                vbox:
                    spacing 8
                    text "Клик, пробел или Enter — дальше; колесо вверх — назад; Esc — меню; H — скрыть текст; F — полный экран." font DOSSIER_FONT_SANS size 16 line_spacing 4 color "#302821"
                    text "В главном меню можно листать папку стрелками ← / → или кликая по ярлыкам справа." font DOSSIER_FONT_SANS size 16 line_spacing 4 color "#302821"

                add Solid("#c2b49e") xysize (576, 1)

                text "Движок Ren’Py [renpy.version_only]" font DOSSIER_FONT_SERIF_BOLD size 20 color "#1b1613"

                frame:
                    xsize 576 ysize 418
                    padding (16, 14)
                    background Solid("#e2d7c2a8")
                    viewport:
                        mousewheel True
                        draggable True
                        scrollbars "vertical"
                        vscrollbar_unscrollable "hide"
                        vscrollbar_thumb Solid("#8c7c68")
                        vscrollbar_base_bar Solid("#d1c3ab")
                        vscrollbar_xsize 8
                        text "[renpy.license!t]":
                            font DOSSIER_FONT_SANS
                            size 14
                            line_spacing 4
                            color "#4a4036"
                            hyperlink_functions (dossier_hyperlink_styler, renpy.open_url, None)

        use dossier_page_footer_right(page_idx, interactive)


################################################################################
## Reusable Sub-Components inside Pages
################################################################################

screen dossier_index_row(num, title, subtitle, target_page, interactive=True):
    button:
        style "dossier_index_btn"
        xsize 576
        sensitive interactive
        action Function(dossier_go_page, target_page)
        hbox:
            xsize 544 spacing 14
            text num font DOSSIER_FONT_SERIF_BOLD size 21 color "#9e102c" yalign 0.5 xsize 36
            vbox:
                xsize 462 spacing 2 yalign 0.5
                text title font DOSSIER_FONT_SERIF_BOLD size 21 color "#1c1613"
                text subtitle font DOSSIER_FONT_SANS size 14 color "#665849"
            text "›" font DOSSIER_FONT_SANS_BOLD size 28 color "#8e0f27" yalign 0.5:
                at (dossier_arrow_nudge if _preferences.transitions else Transform())


screen dossier_locked_card(code, title, status_text):
    frame:
        xsize 576
        padding (20, 16)
        background Solid("#dfd4be")
        vbox:
            spacing 8
            hbox:
                xsize 536
                text code font DOSSIER_FONT_SANS_BOLD size 13 color "#756553" kerning 2 yalign 0.5
                frame:
                    xalign 1.0
                    padding (8, 3)
                    background Solid("#1d1917")
                    text "ДОСТУП ЗАКРЫТ" font DOSSIER_FONT_SANS_BOLD size 11 color "#e8dfd0" kerning 1
            text title font DOSSIER_FONT_SERIF_BOLD size 22 color "#332b24"
            hbox:
                spacing 10
                add Solid("#1d1917") xysize (148, 12) yalign 0.5
                text status_text font DOSSIER_FONT_SANS size 14 color "#6d5f50" yalign 0.5


screen dossier_save_slot_row(slot, interactive=True):
    $ _has_save = FileLoadable(slot)
    frame:
        xsize 576 ysize 174
        padding (14, 14)
        background (Solid("#e5dac6") if _has_save else Solid("#e5dac678"))
        hbox:
            spacing 16
            # Clickable main load area
            button:
                style "dossier_slot_main_btn"
                xsize (502 if _has_save else 548)
                ysize 146
                sensitive (interactive and _has_save)
                action [Play("sound", "audio/dossier-stamp.wav"), FileLoad(slot)]
                hbox:
                    spacing 16
                    frame:
                        xysize (192, 114)
                        yalign 0.5
                        padding (3, 3)
                        background Solid("#b5a68e")
                        if _has_save:
                            add FileScreenshot(slot) xysize (186, 108)
                        else:
                            fixed:
                                xysize (186, 108)
                                add Solid("#d7cab4")
                                text "ПУСТО" font DOSSIER_FONT_SANS_BOLD size 13 color "#8b7c69" kerning 2 xalign 0.5 yalign 0.5

                    vbox:
                        xsize (272 if _has_save else 318)
                        yalign 0.5
                        spacing 6
                        text "ЗАПИСЬ #[slot]" font DOSSIER_FONT_SANS_BOLD size 13 color ("#9e102c" if _has_save else "#857664") kerning 1
                        text FileTime(slot, format="%d.%m.%Y · %H:%M", empty="Свободный слот"):
                            font DOSSIER_FONT_SERIF_BOLD
                            size 19
                            color ("#1b1613" if _has_save else "#7a6c5b")
                        $ _sname = FileSaveName(slot)
                        if _sname:
                            text "[_sname]" font DOSSIER_FONT_SANS size 14 color "#4f4438"
                        elif _has_save:
                            text "Нажмите, чтобы загрузить" font DOSSIER_FONT_SANS size 14 color "#665849"
                        else:
                            text "Сохраняется во время игры (Esc)" font DOSSIER_FONT_SANS size 13 color "#877867"

            if _has_save:
                textbutton "✕":
                    style "dossier_delete_btn"
                    yalign 0.5
                    sensitive interactive
                    action FileDelete(slot)


screen dossier_index_tabs(active_page, interactive=True, animate_in=False):
    vbox:
        xpos 1602 ypos 152 spacing 18
        if animate_in:
            at dossier_tabs_emerge
        for idx, label_text, code_text in DOSSIER_TABS:
            $ _is_active = (idx == active_page)
            button:
                style "dossier_tab_button"
                xysize (166, 78)
                background ("gui/dossier/tab-active.png" if _is_active else "gui/dossier/tab-idle.png")
                hover_background ("gui/dossier/tab-active.png" if _is_active else "gui/dossier/tab-hover.png")
                sensitive interactive
                action Function(dossier_go_page, idx)
                at dossier_tab_shift(_is_active)
                vbox:
                    xpos 18 yalign 0.5 spacing 2
                    text code_text font DOSSIER_FONT_SANS_BOLD size 11 color ("#9e102c" if _is_active else "#6e5d49") kerning 2
                    text label_text font DOSSIER_FONT_SERIF_BOLD size 16 color ("#9e102c" if _is_active else "#2a2017")


################################################################################
## Main Menu Screen (Desk + Interactive 3D Dossier)
################################################################################

screen main_menu():
    tag menu
    default cover_hovered = False
    on "show" action [Function(mog_finish), Function(dossier_on_menu_show), SetScreenVariable("cover_hovered", False)]

    if not activation_is_unlocked():
        use activation_gate_body(from_call=False)
    else:
        # Keyboard shortcuts for fast page turning & closing
        if dossier_open and dossier_anim_mode is None:
            key "K_RIGHT" action Function(dossier_go_page, min(len(DOSSIER_TABS) - 1, dossier_page + 1))
            key "K_PAGEDOWN" action Function(dossier_go_page, min(len(DOSSIER_TABS) - 1, dossier_page + 1))
            key "K_LEFT" action Function(dossier_go_page, max(0, dossier_page - 1))
            key "K_PAGEUP" action Function(dossier_go_page, max(0, dossier_page - 1))
            key "game_menu" action Function(dossier_escape_action)
        elif not dossier_open and dossier_anim_mode is None:
            key "K_RETURN" action Function(dossier_open_folder)
            key "K_SPACE" action Function(dossier_open_folder)

        # Animation completion timers
        if dossier_anim_mode == "opening":
            timer 0.76 action Function(dossier_finish_anim)
        elif dossier_anim_mode == "closing":
            timer 0.70 action Function(dossier_finish_anim)
        elif dossier_anim_mode in ("flip_next", "flip_prev"):
            timer 0.70 action Function(dossier_finish_anim)

        # Layer 0: Top-down mahogany executive desk & warm brass lamp ambience
        add "gui/dossier/desk-bg.png" xysize (1920, 1080)
        add "gui/dossier/lamp-glow.png" xpos 0 ypos 0 at (dossier_lamp_breathe if _preferences.transitions else Transform(alpha=0.28))

        # Subtle desk corner metadata (non-intrusive brass ink on wood)
        text "УВС–19F  ·  v[config.version]" xpos 38 ypos 1034 font DOSSIER_FONT_SANS size 16 color "#d8c4a690"

        if not dossier_open and dossier_anim_mode is None:
            # ------------------------------------------------------------------
            # STATE 1: CLOSED FOLDER ON THE DESK
            # ------------------------------------------------------------------
            add "gui/dossier/shadow-closed.png" at (dossier_closed_shadow_lifted if cover_hovered else dossier_closed_shadow_idle)

            button:
                style "dossier_closed_folder_btn"
                xysize (700, 900)
                at dossier_closed_hover
                default_focus True
                hovered SetScreenVariable("cover_hovered", True)
                unhovered SetScreenVariable("cover_hovered", False)
                action Function(dossier_open_folder)
                use dossier_front_cover_visual(interactive=True)

            # Quick quit option in far bottom-right desk corner
            textbutton "Выход":
                xpos 1876 xanchor 1.0 ypos 1026
                style "dossier_desk_btn"
                action Quit(confirm=True)

        elif dossier_anim_mode == "opening":
            # ------------------------------------------------------------------
            # STATE 2: 3D OPENING ANIMATION (Front cover swings open)
            # ------------------------------------------------------------------
            add "gui/dossier/shadow-open.png" at dossier_open_shadow_grow

            # Right side of folder + Page 0 Right sliding from center to right
            fixed:
                xysize (700, 900)
                at dossier_open_base_slide
                add "gui/dossier/folder-inner-right.png"
                add "gui/dossier/page-stack-right.png" xpos 2 ypos 16
                fixed:
                    xpos 2 ypos 18 xysize (672, 864)
                    use dossier_right_sheet(0, interactive=False)

            # Right index tabs emerging smoothly
            use dossier_index_tabs(0, interactive=False, animate_in=True)

            # 3D perspective stage for swinging cover halves
            fixed:
                xysize (1920, 1080)
                at dossier_3d_stage
                # Phase 1 swinging leaf: Front Cover (0 -> 90 deg)
                fixed:
                    xysize (700, 900)
                    at dossier_open_cover_front
                    use dossier_front_cover_visual(interactive=False)

                # Phase 2 swinging leaf: Inner Left Cover + Page 0 Left (-90 -> 0 deg)
                fixed:
                    xysize (700, 900)
                    at dossier_open_cover_inside
                    add "gui/dossier/folder-inner-left.png"
                    add "gui/dossier/page-stack-left.png" xpos 12 ypos 16
                    fixed:
                        xpos 26 ypos 18 xysize (672, 864)
                        use dossier_left_sheet(0, interactive=False)

        elif dossier_anim_mode == "closing":
            # ------------------------------------------------------------------
            # STATE 3: 3D CLOSING ANIMATION (Cover flips shut back onto desk)
            # ------------------------------------------------------------------
            add "gui/dossier/shadow-open.png" at dossier_close_shadow_shrink

            fixed:
                xysize (700, 900)
                at dossier_close_base_slide
                add "gui/dossier/folder-inner-right.png"
                add "gui/dossier/page-stack-right.png" xpos 2 ypos 16
                fixed:
                    xpos 2 ypos 18 xysize (672, 864)
                    use dossier_right_sheet(dossier_page, interactive=False)

            fixed:
                xysize (1920, 1080)
                at dossier_3d_stage
                fixed:
                    xysize (700, 900)
                    at dossier_close_cover_inside
                    add "gui/dossier/folder-inner-left.png"
                    add "gui/dossier/page-stack-left.png" xpos 12 ypos 16
                    fixed:
                        xpos 26 ypos 18 xysize (672, 864)
                        use dossier_left_sheet(dossier_page, interactive=False)

                fixed:
                    xysize (700, 900)
                    at dossier_close_cover_front
                    use dossier_front_cover_visual(interactive=False)

        else:
            # ------------------------------------------------------------------
            # STATE 4: OPEN DOSSIER (Idle OR Mid-Page-Flip)
            # ------------------------------------------------------------------
            add "gui/dossier/shadow-open.png" xpos 910 xanchor 0.5 ypos 552 yanchor 0.5

            # Right protruding index tabs (always interactive — switches pages!)
            $ _active_tab = dossier_anim_to if dossier_anim_mode in ("flip_next", "flip_prev") else dossier_page
            use dossier_index_tabs(_active_tab, interactive=True, animate_in=False)

            # Open cardboard folder base + stacked paper edges
            add "gui/dossier/folder-inner-left.png" xpos 210 ypos 90
            add "gui/dossier/folder-inner-right.png" xpos 910 ypos 90
            add "gui/dossier/page-stack-left.png" xpos 222 ypos 106
            add "gui/dossier/page-stack-right.png" xpos 912 ypos 106

            if dossier_anim_mode is None:
                # Static interactive spread
                fixed:
                    xpos 236 ypos 108 xysize (672, 864)
                    use dossier_left_sheet(dossier_page, interactive=True)
                fixed:
                    xpos 912 ypos 108 xysize (672, 864)
                    use dossier_right_sheet(dossier_page, interactive=True)
                add "gui/dossier/spine-crease.png" xpos 893 ypos 108

            elif dossier_anim_mode == "flip_next":
                # Static underneath: old Left page + new Right page
                fixed:
                    xpos 236 ypos 108 xysize (672, 864)
                    use dossier_left_sheet(dossier_anim_from, interactive=False)
                fixed:
                    xpos 912 ypos 108 xysize (672, 864)
                    use dossier_right_sheet(dossier_anim_to, interactive=False)
                add "gui/dossier/spine-crease.png" xpos 893 ypos 108

                # Dynamic sweeping cast shadow & 3D turning leaves (parity branch resets ATL cleanly)
                if dossier_anim_token % 2 == 0:
                    add "gui/dossier/flip-shadow-right.png" at dossier_flip_shadow_next_r
                    add "gui/dossier/flip-shadow-left.png" at dossier_flip_shadow_next_l
                    fixed:
                        xysize (1920, 1080)
                        at dossier_3d_stage
                        fixed:
                            xysize (672, 864)
                            at dossier_leaf_right_out
                            use dossier_right_sheet(dossier_anim_from, interactive=False)
                        fixed:
                            xysize (672, 864)
                            at dossier_leaf_left_in
                            use dossier_left_sheet(dossier_anim_to, interactive=False)
                else:
                    add "gui/dossier/flip-shadow-right.png" at dossier_flip_shadow_next_r
                    add "gui/dossier/flip-shadow-left.png" at dossier_flip_shadow_next_l
                    fixed:
                        xysize (1920, 1080)
                        at dossier_3d_stage
                        fixed:
                            xysize (672, 864)
                            at dossier_leaf_right_out
                            use dossier_right_sheet(dossier_anim_from, interactive=False)
                        fixed:
                            xysize (672, 864)
                            at dossier_leaf_left_in
                            use dossier_left_sheet(dossier_anim_to, interactive=False)

            elif dossier_anim_mode == "flip_prev":
                # Static underneath: new Left page + old Right page
                fixed:
                    xpos 236 ypos 108 xysize (672, 864)
                    use dossier_left_sheet(dossier_anim_to, interactive=False)
                fixed:
                    xpos 912 ypos 108 xysize (672, 864)
                    use dossier_right_sheet(dossier_anim_from, interactive=False)
                add "gui/dossier/spine-crease.png" xpos 893 ypos 108

                if dossier_anim_token % 2 == 0:
                    add "gui/dossier/flip-shadow-left.png" at dossier_flip_shadow_prev_l
                    add "gui/dossier/flip-shadow-right.png" at dossier_flip_shadow_prev_r
                    fixed:
                        xysize (1920, 1080)
                        at dossier_3d_stage
                        fixed:
                            xysize (672, 864)
                            at dossier_leaf_left_out
                            use dossier_left_sheet(dossier_anim_from, interactive=False)
                        fixed:
                            xysize (672, 864)
                            at dossier_leaf_right_in
                            use dossier_right_sheet(dossier_anim_to, interactive=False)
                else:
                    add "gui/dossier/flip-shadow-left.png" at dossier_flip_shadow_prev_l
                    add "gui/dossier/flip-shadow-right.png" at dossier_flip_shadow_prev_r
                    fixed:
                        xysize (1920, 1080)
                        at dossier_3d_stage
                        fixed:
                            xysize (672, 864)
                            at dossier_leaf_left_out
                            use dossier_left_sheet(dossier_anim_from, interactive=False)
                        fixed:
                            xysize (672, 864)
                            at dossier_leaf_right_in
                            use dossier_right_sheet(dossier_anim_to, interactive=False)

            # Desk-level quick controls (Close folder / Quit) tucked in far bottom-right
            hbox:
                xpos 1876 xanchor 1.0 ypos 1024 spacing 24
                textbutton "Закрыть папку":
                    style "dossier_desk_btn"
                    action Function(dossier_close_folder)
                textbutton "Выход":
                    style "dossier_desk_btn"
                    action Quit(confirm=True)


################################################################################
## Styles (Dossier Typography + Preserved Legacy Styles for end_card)
################################################################################

style dossier_closed_folder_btn is button:
    background None
    padding (0, 0)

style dossier_cover_meta is text:
    font DOSSIER_FONT_SANS_BOLD
    size 14
    color "#34271b"
    kerning 2

style dossier_cover_field_label is text:
    font DOSSIER_FONT_SANS_BOLD
    size 14
    color "#4c3b2a"
    kerning 1

style dossier_cover_field_val is text:
    font DOSSIER_FONT_SERIF_BOLD
    size 18
    color "#201710"

style dossier_running_head is text:
    font DOSSIER_FONT_SANS_BOLD
    size 13
    color "#726453"
    kerning 2

style dossier_kv_key is text:
    font DOSSIER_FONT_SANS_BOLD
    size 12
    color "#756656"
    kerning 1

style dossier_kv_val is text:
    font DOSSIER_FONT_SERIF_BOLD
    size 16
    color "#1c1613"

style dossier_primary_cta is button:
    padding (24, 12)
    background Solid("#9e102c")
    hover_background Solid("#bc1738")
    selected_background Solid("#bc1738")

style dossier_secondary_cta is button:
    padding (22, 10)
    background Solid("#e2d7c2")
    hover_background Solid("#d7c8ad")
    selected_background Solid("#d7c8ad")

style dossier_index_btn is button:
    padding (16, 11)
    background Solid("#00000000")
    hover_background Solid("#dfd2ba")
    selected_background Solid("#dfd2ba")

style dossier_chapter_card is button:
    padding (16, 16)
    background Solid("#e6dcc8")
    hover_background Solid("#dcd0b6")
    selected_background Solid("#dcd0b6")

style dossier_slot_main_btn is button:
    padding (6, 4)
    background None
    hover_background Solid("#d8cab0")
    insensitive_background None

style dossier_delete_btn is button:
    xysize (36, 36)
    padding (0, 0)
    background Solid("#d6c7ae")
    hover_background Solid("#9e102c")
style dossier_delete_btn_text is button_text:
    font DOSSIER_FONT_SANS_BOLD
    size 16
    color "#5a4d3f"
    hover_color "#fff6ef"
    xalign 0.5
    yalign 0.5

style dossier_savepage_btn is button:
    xminimum 38
    ysize 38
    padding (10, 4)
    background Solid("#dfd3bc")
    hover_background Solid("#cbbba0")
    selected_background Solid("#9e102c")
style dossier_savepage_btn_text is button_text:
    font DOSSIER_FONT_SANS_BOLD
    size 15
    color "#2d241c"
    hover_color "#1a1410"
    selected_color "#fff6ef"
    xalign 0.5
    yalign 0.5

style dossier_pref_section is text:
    font DOSSIER_FONT_SANS_BOLD
    size 13
    color "#756553"
    kerning 2

style dossier_toggle_btn is button:
    padding (18, 11)
    background Solid("#dfd3bc")
    hover_background Solid("#d1c2a5")
    selected_background Solid("#9e102c")
style dossier_toggle_btn_text is button_text:
    font DOSSIER_FONT_SANS_BOLD
    size 16
    color "#29211a"
    hover_color "#1a1410"
    selected_color "#fff7ef"

style dossier_mini_btn is button:
    padding (12, 4)
    background Solid("#dfd3bc")
    hover_background Solid("#9e102c")
style dossier_mini_btn_text is button_text:
    font DOSSIER_FONT_SANS_BOLD
    size 13
    color "#382e24"
    hover_color "#fff7ef"

style dossier_bar is bar:
    xsize 576
    ysize 24
    left_bar Solid("#9e102c")
    right_bar Solid("#cfc0a6")
    thumb Transform(Solid("#1d1713"), xsize=14, ysize=28)
    thumb_offset 7

style dossier_slider_hint is text:
    font DOSSIER_FONT_SANS
    size 13
    color "#786958"

style dossier_slider_val is text:
    font DOSSIER_FONT_SANS_BOLD
    size 13
    color "#9e102c"

style dossier_hyperlink_text is text:
    font DOSSIER_FONT_SANS_BOLD
    color "#9e102c"
    hover_color "#bc1738"
    underline True

style dossier_tab_button is button:
    padding (0, 0)

style dossier_corner_btn is button:
    padding (10, 6)
    background None
    hover_background Solid("#dfd2ba")
style dossier_corner_btn_text is button_text:
    font DOSSIER_FONT_SANS_BOLD
    size 15
    color "#6b5b49"
    hover_color "#9e102c"

style dossier_text_link is button:
    padding (4, 6)
    background None
style dossier_text_link_text is button_text:
    font DOSSIER_FONT_SANS_BOLD
    size 16
    color "#5c4f41"
    hover_color "#1b1613"
    hover_underline True

style dossier_text_link_danger is dossier_text_link
style dossier_text_link_danger_text is dossier_text_link_text:
    color "#9e102c"
    hover_color "#bc1738"

style dossier_desk_btn is button:
    padding (12, 6)
    background Solid("#1a120d90")
    hover_background Solid("#9e102cc8")
style dossier_desk_btn_text is button_text:
    font DOSSIER_FONT_SANS_BOLD
    size 16
    color "#e6d5bc"
    hover_color "#fff7ef"

# Preserved styles used by screen end_card in game/presentation.rpy
style archive_primary_button is button:
    padding (25, 12)
    background Solid("#a8092e")
    hover_background Solid("#be1740")
    selected_background Solid("#be1740")
style archive_primary_button_text is button_text:
    font "DejaVuSans-Bold.ttf"
    size 27
    color "#fff5f1"
    hover_color "#fff5f1"
    selected_color "#fff5f1"

style archive_secondary_button is button:
    padding (25, 12)
    background Solid("#eee0cd1c")
    hover_background Solid("#eee0cd3d")
    selected_background Solid("#eee0cd3d")
style archive_secondary_button_text is button_text:
    size 27
    color "#f5eee3"
    hover_color "#fff2f1"
    selected_color "#fff2f1"

style archive_link_button is button:
    padding (0, 10)
    background None
style archive_link_button_text is button_text:
    size 24
    color "#d4c6c6"
    hover_color "#ffb5be"
    hover_underline True
