# Channel rules: historymystery2027

Faceless channel: **unexplained history, investigated with science.** Every video must follow these rules. They are not optional.

## Content rules (set by the channel owner)

1. **No faces of living beings.** No people, animals, birds or insects, in any video, thumbnail, cover frame or trailer. That includes silhouettes with faces, portraits, historical photos that show people, mascots and cartoon characters. Plants (trees, stumps, grass, crops) are fine.
2. **No nudity.** Nothing even partly revealing, including in historical artwork.
3. **No music.** No piano, violin, drums, synths or any instrument, and nothing tune-like. Natural sounds only: wind, rumble, explosions, water, fire, waves, wood snapping. Never add platform music (Instagram audio, TikTok auto-music, YouTube audio library).

## Visual style

- Dark navy background, amber (#FF963C) highlight, cyan (#6ED2FF) secondary, white text, Inter fonts.
- Made of maps, diagrams, skies, landscapes, objects, buildings, cross-sections, globes and timelines, drawn in code (`pipeline/lib.py`).
- Every Short also uses 1–3 **real photos** where good free ones exist (see Real photos below), shown with `photo()` from `pipeline/lib.py`.
- Shorts: vertical 1080×1920, 30 fps. Keep important things between y=220 and y=1150. Captions go in the box at y≈1360, never at the very bottom or the right edge, where YouTube's buttons sit.
- Long videos: horizontal 1920×1080, 30 fps, built with `HM_FORMAT=long`. Visuals between y=110 and y=830, captions centred at y≈940, at most 2 lines.
- Burnt-in captions: every narrated line, with key words in amber.
- **Channel logo** (the round cosmic-hourglass badge, `pipeline/brand/logo_round.png`) sits in the **top-left corner of every frame** of every Short and long video. `pipeline/build.py` adds it automatically (`add_logo` in `lib.py`): 132 px at (34, 40) on Shorts, 112 px at (30, 26) on long videos. Keep the top-left corner free of important visuals and text: x < 190 and y < 190 on Shorts, x < 160 and y < 150 on long videos.

## Real photos

Real photos make the story feel true, so every Short should use 1–3 of them, as long as they follow these rules:

1. **Free to use only.** Public domain (NASA, NOAA, USGS and other US-government work), CC0, CC BY or CC BY-SA. Never copyrighted news, agency or stock photos (Getty, AP, Reuters, Alamy, Shutterstock), never NC or ND licences, never "fair use". When in doubt, leave it out.
2. **Same content rules as everything else.** No people, faces, silhouettes, body parts, animals or birds anywhere in the photo, not even small in the background. No nudity. Look at every photo in full before using it.
3. **Honest.** A photo shows only what it really shows: the real place, object, sky or event, or a clearly related one (e.g. a thunderstorm for a lightning story). Never paste invented objects onto a photo. Text, arrows, rings and labels are fine.
4. **Credited.** `photos/<slug>/credits.json` records each photo's source page, author and licence. The post caption ends with a short credit line before the hashtags, e.g. `Photo: Brad Smull / NOAA (public domain).` CC BY and CC BY-SA photos must name the author and the licence.
5. **How they get here.** The daily workspace can't download from image sites, so a GitHub Action (`.github/workflows/fetch-photos.yml`) does it: push `photos/requests/<slug>.json` and the Action adds the files and `credits.json` to the `daily` branch, usually within a minute. It checks Wikimedia Commons licences itself and rejects anything that isn't free. If no suitable photo exists or the fetch fails, the Short is made from drawn scenes only.

## Narration

- AI narrator voice `bm_george` (Kokoro, British male, documentary tone), speed 0.92.
- Calm, factual, curious. Short sentences. The hook comes in the first 2 seconds (see Growth playbook).
- Spell numbers out in `SPOKEN` when the voice might misread them.
- Last spoken line (the default `OUTRO` in `pipeline/build.py`): "What do you think? Tell me in the comments, and follow for a new mystery every day." An episode may set its own `OUTRO` that asks its own question, ending with "follow for a new mystery every day."

## Accuracy

- Every fact in a script must come from a reliable source (encyclopaedia, museum, university, space agency, major news). List the sources in the episode's `meta.json`.
- If sources disagree, say "about", give a range, or say "still debated".
- Avoid topics that touch religious belief or sacred sites, current politics, or recent tragedies with living victims.

## Format

- **Daily Short:** 50–65 seconds, 8–10 scenes, one topic, one surprising question.
- Posted at **9:30 PM India time** (21:30 Asia/Calcutta = 11 AM New York, 4 PM London) on YouTube (Short), Instagram (Reel) and Facebook (Reel) through Metricool. About half the audience is in the US, then India, the UK, the Philippines, Australia and Canada (YouTube Analytics, Nov–Dec 2026).
- **Weekly long video:** 6–8 minutes, horizontal 1920×1080, the full version of the week's best Short, in numbered chapters. Posted **every Sunday at 10:30 PM India time** (12 PM New York) on YouTube (video) and Facebook (video post). See `LONG_RUN.md`. A Sunday may have one Short and one long video.
- Title: one strong emotion or curiosity word at most, under 70 characters.
- `madeForKids: false`, category `EDUCATION`.

## Growth playbook

From the first two weeks of YouTube Analytics (25 Nov to 2 Dec 2026): 94% of views came from the Shorts feed. Viewers who stayed watched about 83% of each Short, but only about 6 in 10 views counted as engaged, so many people swiped away in the first seconds. 14 subscribers came from about 4,900 views. Space and sky mysteries did best: Tunguska, the Wow! Signal and the Lonar crater lake. Every Short must do the following.

1. **Hook in the first 2 seconds.** The first frame already shows the most dramatic picture of the episode (no fade-in, no empty sky, no slow map), plus a big 2–5 word hook in the middle of the screen, such as "NO CRATER?" or "72 SECONDS". The first spoken sentence is at most 14 words and states the most surprising fact or asks the question. Never open on background.
2. **Change something every 2–3 seconds:** a new scene, a zoom, a number counting up or a flash. Nothing sits still for longer than 4 seconds.
3. **Series label.** The first scene's `top_label` is `UNEXPLAINED FILES #<n>`, where n is that episode's line number among the `[x]` topics in `topics.md`. Keep the other scenes' labels as they are.
4. **Loop.** The last caption line before the outro ties back to the opening question, so a replay feels natural.
5. **End on a question.** The outro asks viewers to comment and follow (see Narration).
6. **Pinned comment.** Every Metricool post sets `firstCommentText` to a short two-choice question about the episode, such as "Asteroid or comet? What's your guess?" Use plain text and no links.
7. **Titles** (under 60 characters): a concrete number or a strange fact, plus what makes it impossible. Examples: "72 Seconds From Deep Space, and Never Heard Again"; "It Exploded With the Force of 1,000 Atomic Bombs… and Left No Crater". Never promise anything the video doesn't show.
8. **Hashtags:** `#shorts` plus 2–3 topic tags. No more than 4 in total.
9. **Topics: most searched first** (owner's rule, 12 Dec 2026). `topics.md` is ranked by estimated monthly YouTube searches for each topic's main keyword, highest first. Figures come from vidIQ when credits are available; otherwise Claude estimates them and marks them `est.`. Growth, timely news and space/sky only break near-ties. Breaking news or a dated sky event may jump to the top. The weekly long video is the week's most viral Short (most views, else highest search demand).
