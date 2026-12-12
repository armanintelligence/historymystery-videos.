# Daily run: how to make and schedule one Short

Follow these steps in order. Read `CHANNEL_RULES.md` first; its rules override everything else.

## 1. Set up

```bash
bash pipeline/setup.sh
```

## 2. Pick the topic

**Quick trend check first (2–3 minutes, no paid tools).** Run one or two `WebSearch` queries for big news in the last few days that fits the channel: a space or sky event (a meteor shower peak, an eclipse, a new interstellar object, a supernova), a natural phenomenon, or an archaeology find that reopens a mystery. Only if a story is clearly big right now, fits the channel rules (no recent tragedies with living victims, no politics or religion), and can be told without faces, add it as a new `[ ]` line at the top of the open topics in `topics.md`, or move its existing line there. A dated topic (like a meteor shower) that would post after its peak moves to the bottom. Otherwise keep the order: it is already ranked by search demand.

**Then pick the most-searched topic** (the owner's rule: most monthly YouTube searches first).

- Run `vidiq_balance` (free). If there are at least 25 credits, check the top 5 open topics and any new trend candidate with `vidiq_keyword_research` (mode `research`, `includeRelated: false`) and update their `/mo` figures and the checked date in `topics.md`. Spend no more than 25 credits a day.
- If vidIQ has no credits, act as the demand estimator yourself. Keep the last measured vidIQ figures. Mark a figure older than 4 weeks `(stale)`. A topic that is big news this week (from the trend check) counts as roughly double its usual demand while the news lasts. Give any new topic an `est.` figure based on measured topics it compares with, and say in the report which figures are estimates. Never present an estimate as a vidIQ number.
- Reorder the open `[ ]` lines by monthly searches, highest first (see the rules at the top of `topics.md`), then take the first `[ ]` topic. The episode slug is `<posting date>-<short-name>`, for example `2026-11-26-wow-signal`. The posting date is **tomorrow** (India time), which gives the owner a day to review. First check the Metricool planner with `getScheduledPosts`. If tomorrow already has a Short (a YouTube post of type `short`, at any time), use the first free day after it. Long videos (YouTube type `video`, see `LONG_RUN.md`) do not make the day busy.

Read the **Growth playbook** in `CHANNEL_RULES.md` now. The hook, series label, loop, outro question and pinned comment are required.

## 3. Research

Search the web and open at least 3 reliable sources. Write down every number, date and name you will use. Drop any fact you can't confirm.

## 3b. Real photos

Read **Real photos** in `CHANNEL_RULES.md`. Find 1–3 free photos that fit the story: Wikimedia Commons (search the web for the Commons file page and note its exact `File:` title), or NASA, NOAA or USGS images (note the direct image link on a US-government host and the page it came from). Only photos with no people, animals or birds.

Request them:

```bash
mkdir -p photos/requests
cat > photos/requests/<slug>.json <<'JSON'
{"photos": [
  {"file": "storm.jpg", "commons": "File:Wall cloud with lightning - NOAA.jpg"},
  {"file": "crater.jpg", "url": "https://images-assets.nasa.gov/image/.../...~large.jpg", "author": "NASA", "page": "https://images.nasa.gov/details/..."}
]}
JSON
git add photos/requests/<slug>.json && git commit -m "Photo request: <slug>" && git -c push.negotiate=true push origin daily
for i in $(seq 1 20); do sleep 15; git pull -q --rebase origin daily; [ -f photos/<slug>/credits.json ] && break; done
cat photos/<slug>/fetch-log.txt photos/<slug>/credits.json
```

File names: lowercase letters, digits, `-` and `_`, ending `.jpg` or `.png`. Then open every photo you got and look at it in full. Drop any photo that shows a person, face, animal or bird, or doesn't really show what the script says. If nothing arrives within 5 minutes, carry on with drawn scenes only and mention it in the report.

## 4. Write the episode

Create `episodes/<slug>/`:

- `scenes.py`, modelled on `episodes/2026-11-25-tunguska/scenes.py`:
  - 8–10 scenes, 50–65 seconds in total. Scene 1 is the hook: the most dramatic picture plus a big 2–5 word hook text, no fade-in, and `top_label` `UNEXPLAINED FILES #<n>`. Each scene is a function `fn(t) -> PIL.Image` (1080×1920), with a base duration in seconds and caption chunks.
  - Use `lib.py` helpers: `Cam`/`draw_map` for maps (real coastlines, rivers), `glow`, `stars`, `conifer`, `caption`, `top_label`, `text_c`.
  - Show real photos with `photo(path, t, dur, zoom=..., pan=...)`: a slow zoom and pan over the photo, fading into the navy background above the captions. Lay only text, arrows, rings or labels over it. A real photo can be the hook if it is the most dramatic picture.
  - Draw only maps, skies, landscapes, objects, buildings, diagrams and text. **No people, animals or birds.**
  - Optionally set `OUTRO` to an episode-specific question that ends with "follow for a new mystery every day."
  - Add `SPOKEN` for numbers and names the voice might misread, and `SFX(tr, G)` with natural sounds only.
- `meta.json`: `{"title": ..., "caption": ..., "first_comment": ..., "tags": [...], "sources": [{"title": ..., "url": ...}], "photos": [{"file": ..., "author": ..., "licence": ..., "page": ...}]}`. `first_comment` is the two-choice question for the pinned comment. If the Short uses photos, the caption has a short credit line (`Photo: <author> / <source> (<licence>).`) just before the hashtags. The caption ends with at most 4 hashtags, including `#shorts`.

## 5. Check before the full render

```bash
PREVIEW=1 python3 pipeline/build.py episodes/<slug>
```

Open `/tmp/build/<slug>/preview.png` and look at every frame. Check the very first frame on its own too (`ffmpeg -ss 0 -frames:v 1`, after rendering): would it stop someone scrolling? Fix anything that is cut off, overlapping or unreadable, and anything that breaks the rules.

## 6. Render

```bash
python3 pipeline/build.py episodes/<slug>
```

This writes `videos/<slug>.mp4`. Grab 6 frames with ffmpeg and look at them once more.

## 7. Publish the file

Commit and push to the `daily` branch:

```bash
git add episodes/<slug> videos/<slug>.mp4 topics.md photos/<slug>
git commit -m "Short: <title>"
git -c push.negotiate=true push origin daily
```

The public link is `https://raw.githubusercontent.com/armanintelligence/historymystery-videos./daily/videos/<slug>.mp4`. Check it returns HTTP 200 before scheduling.

Delete videos older than 14 days from `videos/` in the same commit. By then Metricool has already copied them.

## 8. Schedule in Metricool

Use brand `8303864`, timezone `Asia/Calcutta`, **21:30** on the posting date. Set providers to youtube, instagram and facebook, with media set to the raw link, and `firstCommentText` set to `first_comment` from `meta.json`.

- `youtubeData`: `{"title": <title>, "type": "short", "privacy": "public", "madeForKids": false, "category": "EDUCATION", "tags": [...]}`
- `instagramData`: `{"type": "REEL", "showReelOnFeed": true}`, with no `audioConfiguration`, since the rules ban music.
- `facebookData`: `{"type": "REEL", "title": <title>}`

## 9. Report

Send the channel owner:
- the video file,
- the title and posting time,
- the sources, the photo credits, and
- how to cancel: delete the post in the Metricool planner before 9:30 PM.
