# Саундтрек «История Ларри Бакса» — Фоновый OST (Главы 1–4)

Полный перезапуск саундтрека: **строго по одному фоновому треку на акт** во всех четырёх главах (21 трек по актам + 1 тема главного меню).

## Настройки Suno (Custom Mode)

1. Включи **Instrumental**.
2. В поле **Styles** вставляй промпт нужного трека из блока кода ниже.
3. В поле **Exclude Styles** для **всех актовых треков (№ 1–21)** обязательно вставляй этот стоп-лист — он наглухо убирает любые биты, драм-машины, лоуфай и хип-хоп:

```text
drums, drum kit, percussion, beat, hip-hop, lo-fi, boom bap, trap, kick, snare, hi-hat, claps, bassline, funk, jazz drums, electronic beat, vocals, singing, choir, brass blasts, trailer hits, epic orchestra, guitar solo, EDM
```

> **Почему раньше лезли хип-хоп биты:** Suno автоматически подставляет биты на слова вроде `lo-fi`, `Rhodes`, `groove`, `pulse`, `sub-bass`, `tape` и темпы 80–86 BPM. Здесь все треки переведены на **чистый безударный (beatless/drumless) камерный и дарк-эмбиент звук** — фетровое пианино, виолончель, альт, тихие струнные, бас-кларнет и глубокие воздушные дроны в единой эстетике с хоровой главной темой.

---

## Главное меню

### 0. «Архив УВС-19F» · Главная тема (`soundtrack.mp3`)
*Тягучий атмосферный хор без слов («ааааа…»), мягкий вечерний свет, ощущение тайны и глубины без пафоса.*

> **Важно для Suno:** для главной темы используй **отдельный** стоп-лист ниже (без запрета `choir` и `vocals`). Генерируй с включённым **Instrumental**; если Suno сделает хор слишком тихим, выключи **Instrumental** и вставь в поле **Lyrics** одну строчку: `[Wordless ethereal choir pad, sustained "aaaah" harmonies, no lyrics]`.

**Styles:**
```text
Beatless atmospheric dark ambient with ethereal wordless choir, slow free tempo, D minor. Haunting soft sustained legato choir singing warm airy "aaaah" harmonies, slow hypnotic vocal swells blended with distant felt piano and deep warm bowed cello drone. Mesmerizing, melancholic, mysterious, spacious cathedral reverb, smooth even dynamics.
```

**Exclude Styles (только для главной темы):**
```text
drums, drum kit, percussion, beat, hip-hop, lo-fi, trap, kick, snare, hi-hat, lyrics, spoken word, solo lead singer, pop vocals, opera vibrato, brass blasts, trailer hits, guitar solo, EDM
```

---

## Глава 1 · «Кадровое решение» (6 актов)

### 1. Акт I · «После окончания смены» (`ch1-act1-after-hours.mp3`)
*Вечерний кабинет директора, старое дерево, остывший кофе, спокойный вход Бакса и появление Морэ у окна.*
```text
Drumless neoclassical dark ambient underscore, slow tempo, D minor, instrumental. Warm close-mic felt piano playing sparse unhurried chords, soft low bowed cello sustain, quiet airy chamber string harmonics. Evening calm, poised, subdued, flat unobtrusive volume for reading.
```

### 2. Акт II · «Язык конкретных примеров» (`ch1-act2-cross-exam.mp3`)
*Хладнокровный «перекрёстный допрос» Бакса по фактам, сухая интеллектуальная дуэль с Брандо и Морэ.*
```text
Beatless minimalist classical chamber underscore, moderate unhurried tempo, D minor, instrumental. Crisp quiet upright piano arpeggios, dry delicate classical cello pizzicato, restrained low viola sustain. Analytical, cool, sharp intellectual tension, completely drumless and even under dialogue.
```

### 3. Акт III · «Оговорки и старые шрамы» (`ch1-act3-old-scars.mp3`)
*Упоминание G-19 и комы, капкан «А я этого не говорил», резкое вмешательство Морэ и холод при упоминании семьи.*
```text
Beatless dark chamber ambient underscore, slow tempo, D minor, instrumental. Brooding low bowed cello and contrabass drone, sparse dampened dark piano notes, tense quiet dissonant viola harmonics. Cold psychological pressure, understated unease, steady low-profile dynamics.
```

### 4. Акт IV · «Давление и усталость» (`ch1-act4-exhaustion.mp3`)
*Усталость Брандо после вспышки, тихий человеческий момент («Поздравляю, Шерлок», «Я действительно тебя ценю... Но»).*
```text
Drumless quiet neoclassical piano and strings underscore, very slow tempo, D minor, instrumental. Fragile intimate felt piano melody with wide pauses, warm hushed solo cello, soft sustained muted strings. Tired, bittersweet, tender and unobtrusive under calm dialogue.
```

### 5. Акт V · «Последний ход на пороге» (`ch1-act5-doorstep.mp3`)
*Прощание у двери, оговорка Брандо про Внутренний Трибунал, тонкая улыбка игрока и уход Бакса.*
```text
Beatless dark minimalist film score underscore, slow tempo, D minor, instrumental. Slow hypnotic low piano notes, deep hollow bowed contrabass drone, faint shadowy string pad. Quietly ominous, sharp, irreversible calm, steady low volume for reading.
```

### 6. Акт VI · «Послевкусие» (`ch1-act6-aftertaste.mp3`)
*Пустой кабинет после ухода Морэ, старое личное дело Бакса, поздний звонок секретаря о запросе документов.*
```text
Beatless sparse ambient piano underscore, very slow free tempo, D minor, instrumental. Distant soft felt piano chords fading into quiet dark reverb, faint low cello undertone, subtle airy ambient stillness. Lingering, pensive, late-night solitude, loop-friendly.
```

---

## Глава 2 · «Внутренний трибунал» (6 актов)

### 7. Акт I · «Холодная комната» (`ch2-act1-cold-room.mp3`)
*Переговорная Б-4 без окон, холод, красный огонёк диктофона, Фазен и Болдерик, чтение планировки допросной.*
```text
Beatless cold dark ambient drone underscore, very slow free tempo, D minor, instrumental. Sterile deep atmospheric room drone, sparse icy high piano notes, faint glassy bowed string harmonics. Clinical, stark, watchful silence, ultra-quiet interrogation background.
```

### 8. Акт II · «Светлая папка» (`ch2-act2-light-folder.mp3`)
*Стенограмма первого вечера, медкарта и СИОЗС, методичная юридическая защита Бакса против Фазена.*
```text
Drumless minimalist chamber thriller underscore, moderate tempo, D minor, instrumental. Quiet precise muted piano figures, dry sparse bowed viola, understated low bass clarinet notes. Methodical, cool-headed, procedural clarity, completely beatless under long dialogue.
```

### 9. Акт III · «Серый том» (`ch2-act3-grey-dossier.mp3`)
*«Чёрная Ложа Охотника», Зона 65, S65-028, пропавший Джеймс Федерал, угроза ареста и ледяной разбор блефа.*
```text
Beatless deep shadowy dark ambient underscore, very slow tempo, C minor, instrumental. Heavy low bowed contrabass drone, distant dampened dark piano chords, faint eerie bowed metal resonance, muted dark string swell. Grave, dense, ice-cold composure, flat restrained volume.
```

### 10. Акт IV · «Ловушка для директора» (`ch2-act4-director-trap.mp3`)
*Появление Молли Брандо в тесной Б-4, вскрытие игры Трибунала против 19F и отказ Бакса стать отмычкой.*
```text
Drumless intense minimalist chamber strings underscore, steady moderate tempo, D minor, instrumental. Quiet urgent bowed cello ostinato, restrained dark piano chords, taut muted viola harmony. Controlled psychological pressure, sharp strategic focus, even volume without swells.
```

### 11. Акт V · «Жертва ладьи» (`ch2-act5-rook-sacrifice.mp3`)
*Раскрытие расчёта Бакса, пат комиссии через замороженный отчёт G-19 и добровольный уход в секретари.*
```text
Beatless contemporary classical minimalist underscore, unhurried tempo, D minor, instrumental. Steady calm felt piano arpeggio, warm deep cello sustain, soft airy upper strings, gentle bass clarinet undertone. Poised, calculating, quietly triumphant, smooth loopable texture.
```

### 12. Акт VI · «Смена специальности» (`ch2-act6-new-path.mp3`)
*Тёплый тихий административный коридор, ослабленный галстук, бюллетень с циклом лекций доктора Манишека.*
```text
Beatless warm neoclassical ambient epilogue, slow tempo, F major, instrumental. Soft luminous felt piano chords, gentle warm sustained chamber strings, quiet mellow bass clarinet breath. Quiet relief, fresh clarity, subtle intrigue, soothing low-volume background.
```

---

## Глава 3 · «Ламперуж и Сович» (5 актов)

### 13. Акт I · «Утренняя сводка» (`ch3-act1-morning-brief.mp3`)
*08:17, пустой кабинет Ламперужа, остывший чай, сводка о разжаловании Бакса на подхват к Финчу, сжатие протеза.*
```text
Beatless bleak minimalist dark ambient underscore, slow tempo, A minor, instrumental. Low somber solo cello drone, sparse cold felt piano chords, faint hollow atmospheric pad. Tired, suppressed frustration, solitary morning stillness, flat quiet dynamics.
```

### 14. Акт II · «Обычный день в УВС-19F» (`ch3-act2-facility-routine.mp3`)
*Три недели спустя: лаборатория № 4, шлюз, смотровая SCP-939, рутина научной службы и неожиданная подпись Совича.*
```text
Beatless sterile sci-fi ambient underscore, slow free tempo, A minor, instrumental. Cold glassy synthesizer drone, faint crystalline celesta tones, distant bowed string harmonics, clinical airy space. Detached, methodical, sterile research laboratory atmosphere.
```

### 15. Акт III · «Коридор административной зоны» (`ch3-act3-corridor-duel.mp3`)
*Встреча Ламперужа и Совича у кофейного автомата — умная, ироничная и собранная словесная дуэль.*
```text
Drumless sleek chamber string duet underscore, light moderate tempo, D minor, instrumental. Subtle witty interplay between quiet solo violin and warm cello, light classical piano accompaniment, sparse dry string pizzicato. Intelligent, poised, coolly ironic, unobtrusive under speech.
```

### 16. Акт IV · «Внутренний звонок» (`ch3-act4-internal-call.mp3`)
*Возвращение в кабинет, звонок Артура Финча из канцелярии, сухая формальность и пауза перед финальной репликой.*
```text
Beatless quiet suspense ambient underscore, slow tempo, D minor, instrumental. Sparse repeating soft muted piano note, subtle low dark string drone, faint tense atmospheric stillness. Restrained, patient, dryly ominous, open clean midrange for phone dialogue.
```

### 17. Акт V · «Старая фотография» (`ch3-act5-old-photo.mp3`)
*Тишина после трубки, стена казённых грамот, старый снимок со стеллажа: молодые Ламперуж, Бакс и Джеймс Федерал.*
```text
Beatless delicate neoclassical ambient elegy, very slow free tempo, D minor gently resolving to F major, instrumental. Intimate soft felt piano, warm tender solo cello, hushed airy chamber strings swelling softly. Quietly heartbreaking, nostalgic, fragile and spacious.
```

---

## Глава 4 · «Ларри находит новое пристанище» (4 акта)

### 18. Акт I · «Канцелярия нулевого допуска» (`ch4-act1-chancery.mp3`)
*Пост № 2, Артур Финч и Ларри Бакс: утренние реестры, сухая дружеская ирония, визитки «Vanguard» и вечерние походы на лекции.*
```text
Drumless minimalist neoclassical chamber underscore, unhurried moderate tempo, A minor, instrumental. Crisp warm felt piano, gentle quiet solo bass clarinet, soft sparse acoustic cello notes. Dryly witty, clever, composed and relaxed office atmosphere with zero drums.
```

### 19. Акт II · «Архитектура плоти и собеседование у Манишека» (`ch4-act2-manishek-lecture.mp3`)
*Тёплая вечерняя аудитория 11-Б, мел и старые книги, живой и честный разговор с Манишеком о саркицизме и доверии.*
```text
Beatless warm scholarly dark ambient underscore, slow tempo, D minor, instrumental. Resonant muted upright piano, soft deep harmonium drone, gentle warm cello harmonies, quiet library reverberation. Thoughtful, academic, subtly arcane yet grounded and intimate.
```

### 20. Акт III · «Зал совещаний А-1: Все фигуры на доске» (`ch4-act3-boardroom.mp3`)
*Большое совещание у Брандо, вход Ламперужа и Совича, разбор флагов Финча, нейтралитет Морэ и подпись приказа.*
```text
Drumless poised minimalist film score underscore, steady moderate tempo, D minor, instrumental. Quiet taut chamber string sustain, measured dark piano chords, deep low cello anchor, restrained bass clarinet. Serious, strategic, weighty yet smooth and clear under long multi-voice dialogue.
```

### 21. Акт IV · «Новое пристанище» (`ch4-act4-new-sanctuary.mp3`)
*Тихий вечер в кабинете № 7, новый пропуск, казённый чай с Ламперужем и старая фотография на новом столе.*
```text
Beatless warm peaceful neoclassical ambient underscore, slow tempo, F major, instrumental. Gentle intimate felt piano, soft glowing sustained chamber strings, quiet tender solo cello, warm spacious room tone. Grounded, bittersweet relief, quiet friendship, soothing even dynamics.
```

> **Сцена после титров («След в архиве»):** отдельный трек генерировать не нужно — уведи `ch4-act4-new-sanctuary.mp3` в тишину, а на моменте находки штампа `ИНЦИДЕНТ S65-028` тихо подмешай трек **№ 9 (`ch2-act3-grey-dossier.mp3`)**, чтобы музыкально закольцевать сцену с серым томом и Джеймсом Федералом.
