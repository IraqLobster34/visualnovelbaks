# Compatibility stub for saves created prior to v0.5 (full-CG style without sprite stage).
default mog_speaker = ""
default mog_rolls = {}
default mog_duration = 5.25
default mog_music_was_paused = False
default mog_pending_speaker = ""
default mog_ready = False
default mog_delay = 0.08
default mog_first_cycle_done = False

init -20 python:
    def mog_finish():
        store.mog_speaker = ""
        store.mog_pending_speaker = ""
        store.mog_ready = False
        store.mog_first_cycle_done = False
