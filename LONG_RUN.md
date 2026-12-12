# Weekly long video: make and schedule one long video

One long, horizontal video a week: the full version of the week's best-performing Short. Read `CHANNEL_RULES.md` first; its rules override everything here. The steps match `DAILY_RUN.md` except where noted.

## 1. Set up

```bash
bash pipeline/setup.sh
```

## 2. Pick the date and topic

- The posting slot is **Sunday 22:30 India time** (Asia/Calcutta), the coming Sunday. The run happens on Saturday afternoon.
- Check the Metricool planner with `getScheduledPosts` for that Sunday. If it already has a long video (a YouTube post whose type is `video`), stop: this week is already done.
- The Short on the same Sunday is expected. Never schedule two long videos in the same week.
- Topic: the most viral of the Shorts from the last 7 days that have no folder in `long/` yet.
  1. If Metricool's YouTube analytics (`getAnalyticsAvailableMetrics` / `getAnalyticsDataByMetrics`) give per-video views, take the Short with the most views.
  2. Otherwise take the one whose topic has the highest search demand: the `/mo` figure noted on its line in `topics.md`. If vidIQ credits are available, you may re-check the candidates with `vidiq_keyword_research` (5 credits each).
  3. If neither tells them apart, take the most recent one.
  Skip any topic that already has a folder in `long/`.
- Slug: `<posting date>-<short-name>-long`, for example `2026-11-29-wow-signal-long`.

## 2b. Refresh the topic ranking for next week's Shorts

Once a week, re-rank the open topics in `topics.md` by monthly searches, most searched first (owner's rule), so the daily Shorts keep picking what people search for most:

- If vidIQ credits are available (`vidiq_balance` is free), check the next 8–10 open topics and any promising new ones with `vidiq_keyword_research` (estimated monthly searches, growth). Also run one `vidiq_keyword_research` in `rising` mode with `niche` set to "space mysteries" or "unexplained history mysteries", and one `vidiq_outliers` search for breakout mystery videos from the last month. Stay under about 60 credits a week.
- Without credits, act as the demand estimator yourself (see `DAILY_RUN.md`, step 2): keep the last measured figures, mark old ones `(stale)`, give new topics an `est.` figure from comparable measured topics, and use `WebSearch` for upcoming dated sky events and news that reopens a mystery. Also add 2–3 new high-demand topics that fit the channel rules.
- Reorder the open `[ ]` lines by monthly searches, highest first. Timely topics and space/sky only break near-ties. Update the `/mo` figures and the "checked" date in the intro. New topics follow the channel rules (no faces, no recent tragedies, no politics or religion). Never touch the `[x]` lines.
- Commit `topics.md` with the long video ("Topics: weekly demand refresh") and mention the new top 3 in the report.

## 3. Research

Start from the Short's `meta.json` sources, then go deeper: at least 5 reliable sources. Write down every number, date, name and quote you use, with the page it came from. Drop anything you can't confirm, and say "about", "still debated" or give a range where sources disagree.

## 4. Write the episode

Create `long/<slug>/scenes.py` and `meta.json`, modelled on `long/2026-11-29-wow-signal-long/`:

- **6–8 minutes**, about 900–1,100 spoken words, 18–25 scenes grouped into numbered chapters (shown with `top_label`, e.g. `CHAPTER 2 · THE BIG EAR`).
- Horizontal 1920×1080. Build with `HM_FORMAT=long` (it switches `lib.py` to the long layout: captions centred at y≈940, top label at y=70). Keep visuals between y=110 and y=830.
- Each caption chunk must fit on **2 lines** (≈90 characters). Split longer sentences into chunks with "…".
- Same visual rules as the Shorts: maps, skies, landscapes, objects, buildings, diagrams and text only. **No people, animals or birds. No music.** Natural sounds only in `SFX`.
- The last spoken line is the default outro (a comment question plus follow), or an episode `OUTRO` that asks the episode's own question.
- Real photos: reuse the Short's `photos/<short-slug>/` and add 3–6 more through `photos/requests/<long-slug>.json`, following **Real photos** in `CHANNEL_RULES.md` and step 3b of `DAILY_RUN.md`. `photo()` works in the long layout too.
- `meta.json`: `{"title", "description", "tags", "sources"}`. The description has a 1–2 sentence summary, chapter timestamps (`0:00 Intro` first, computed from the built timeline), and the sources list. Add a "Photo credits" list after the sources (author, source, licence for each photo).

## 5. Check before the full render

```bash
HM_FORMAT=long PREVIEW=1 python3 pipeline/build.py long/<slug>
```

Look at every frame of `/tmp/build/<slug>/preview.png` (crop it, it is wide). Fix anything cut off, overlapping, unreadable or against the rules.

## 6. Render

```bash
HM_FORMAT=long nohup python3 pipeline/build.py long/<slug> > /tmp/long_build.log 2>&1 &
```

It takes about 20–30 minutes; poll the log. It writes `videos/<slug>.mp4`. Check the length is 6–8 minutes and the file is **under 95 MB** (GitHub rejects files over 100 MB). Look at at least 12 frames spread across the video.

## 7. Thumbnail

Make `videos/<slug>.jpg` (1280×720, under 2 MB) in the channel style: one big line of text, no faces or figures, nothing misleading.

## 8. Publish the files

```bash
git add long/<slug> videos/<slug>.mp4 videos/<slug>.jpg
git commit -m "Long: <title>"
git -c push.negotiate=true push origin daily
```

Check both raw links return HTTP 200:
`https://raw.githubusercontent.com/armanintelligence/historymystery-videos./daily/videos/<slug>.mp4` (and `.jpg`).

## 9. Schedule in Metricool

Brand `8303864`, timezone `Asia/Calcutta`, 22:30 on the posting Sunday. Set `firstCommentText` to a two-choice question about the episode. Providers: **youtube and facebook only** (not Instagram). Media: the raw mp4 link. `text`: the description from `meta.json`.

- `youtubeData`: `{"title": <title>, "type": "video", "privacy": "public", "madeForKids": false, "category": "EDUCATION", "tags": [...]}`
- `facebookData`: `{"type": "POST", "title": <title>}`
- `videoThumbnailUrl`: the raw jpg link. If Metricool rejects the post because of the thumbnail, schedule it again without it and mention that in the report.

## 10. Report

Send the owner the video file, the title, the posting date and time, the sources, and how to cancel: delete the post in the Metricool planner before 10:30 PM on the posting Sunday. Also remind the owner to set this long video as the **Related video** on its Short in YouTube Studio, which sends Short viewers to it.
