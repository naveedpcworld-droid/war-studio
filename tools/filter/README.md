# Source filter pipeline (jo is repo ki source list banane mein use hui)

1. `yt-dlp --flat-playlist -J <channel>/videos > sources/raw/<group>_<name>.json`  (sirf metadata, koi video download nahi)
2. Thumbnails: `https://i.ytimg.com/vi/<id>/hqdefault.jpg` → `$WORK/thumbs/`
3. **Stage A** `stageA.py`: title + duration + thumbnail → Gemini category (POV_COMBAT, DOCUMENTARY, INTERVIEW, STORY, NEWS, DRONE, MONTAGE_PROMO …) + side.
4. **Stage B** (frames): candidates (POV/MIXED, aur 4 min+ ke DOCUMENTARY/STORY/DRONE)
   - `ego_run.sh` (Eagle Eye / ego-browser): watch page parse → date, views, subtitles + storyboard sheets (~100 frames). `stageB.py` frames judge karta hai.
   - YouTube rate-limit ho jaye to `frames3.py` (auto frames 25/50/75%) + `stageB3.py`.
5. `merge.py` → `sources/videos_all.csv`, `videos_keep.csv`, channel stats.

Env: `export VISION_API_KEY=...` (OpenAI-compatible vision endpoint, default OpenLux `gemini-3.8-flash`; `VISION_URL` se badal sakte ho), `export WORK=/tmp/war-work`.
Keys kabhi repo mein mat daalo.
