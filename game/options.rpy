define config.name = "История Ларри Бакса"
define config.version = "0.5"

# Discord Rich Presence Application ID (18–19 цифр из https://discord.com/developers/applications).
# Также можно задать через переменную окружения DISCORD_CLIENT_ID.
define DISCORD_CLIENT_ID = "1586849149368668322"

define gui.about = renpy.file("release-notes.txt").read().decode("utf-8").replace("\r\n", "\n").replace("\r", "\n").strip()
define config.window_title = config.name
define config.window_icon = "images/window_icon.png"
define config.save_directory = "Uvs19F-PrichinaOtkaza"
define config.has_sound = True
define config.has_music = True
define config.has_voice = False
define config.default_language = "russian"
define config.default_text_cps = 42
define config.default_afm_time = 8
define config.default_wait_for_voice = False
define config.end_splash_transition = Dissolve(0.5)
define config.enter_transition = Dissolve(0.18)
define config.exit_transition = Dissolve(0.18)
define config.intra_transition = Dissolve(0.12)
define config.after_load_transition = Dissolve(0.3)
define config.window = "auto"
define config.window_show_transition = Dissolve(0.15)
define config.window_hide_transition = Dissolve(0.15)
define config.main_menu_music = "audio/soundtrack.mp3"
default preferences.fullscreen = False
default preferences.music_volume = 0.28
default preferences.sound_volume = 0.65
default persistent.finished = False
default persistent.chapters_completed = []
default persistent.textbox_opacity = 0.88
default persistent.auto_open_dossier = False
default story_music = "audio/soundtrack.mp3"
default current_location = ""

init python:
    renpy.music.register_channel("ambience", "sfx", loop=True)
    build.name = "LarryBucksStory"
    build.executable_name = "LarryBucksStory"
    build.directory_name = "LarryBucksStory-" + config.version
    build.include_update = False
    build.classify("game/cache/**", None)
    build.classify("**.bak", None)
    build.classify("game/saves/**", None)
    build.classify("game/testcases.rpy", None)
    build.classify("game/testcases.rpyc", None)
    build.classify("game/**", "all")
    build.classify("README.txt", "all")
    build.classify("CREDITS.txt", "all")
    build.classify("**", None)

# Saves made before the soundtrack change can contain the old audio queue.
label after_load:
    stop sound
    stop ambience
    if renpy.get_screen("scene_header") or renpy.get_screen("cast_stage"):
        if not renpy.loadable(story_music):
            $ story_music = "audio/soundtrack.mp3"
        play music story_music loop if_changed fadein 1.0 volume 0.34
    return
