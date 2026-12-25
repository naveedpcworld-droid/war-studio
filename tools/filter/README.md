# Source filter pipeline (jo is repo ki source list banane mein use hui)

1. `yt-dlp --flat-playlist -J <channel>/videos > sources/raw/<group>_<name>.json`  (sirf metadata, koi video download nahi)
2. Thumbnails: `https://i.ytimg.com/vi/<id>/hqdefault.jpg` → `$WORK/thumbs/`
3. **Stage A** `stageA.py`: title + duration + thumbnail → Gemini category (POV_COMBAT, DOCUMENTARY, INTERVIEW, STORY, NEWS, DRONE, MONTAGE_PROMO …) + side.
4. **Stage B** (frames): candidates (POV/MIXED, aur 4 min+ ke DOCUMENTARY/STORY/DRONE)
   - `ego_run.sh` (ego lite browser, YouTube **logged in** — logged-out session ~800 pages ke baad "Video unavailable" deta hai): watch page parse → date, views, subtitles + storyboard sheets (~100 frames). `stageB.py` frames judge karta hai.
   - YouTube rate-limit ho jaye to `frames3.py` (auto frames 25/50/75%) + `stageB3.py`.
5. **Stage C (final, strict)** `stageC.py detail_dir out.jsonl`: har candidate video ki **poori video** ke storyboard sheets (L1 = ~600 frames start→end + L2 bade frames) → pov_share, combat_share, interview/drone/graphics share, longest continuous POV run, face-cam overlay, `commentary_score` 1-10, KEEP/MAYBE/REJECT. KEEP = POV ≥55%, combat ≥45%, interviews ≤15%, score ≥7. Ye Stage B ke faisle override karta hai.
6. **Trace** `trace.py out.jsonl`: re-upload/aggregator channels ki GoPro videos ki description se asli unit + link (sirf jo likha ho, guess nahi).
7. `merge.py` → `videos_all`, `videos_usable.csv` (KEEP/CLIP/MAYBE, original + traced), `videos_keep.csv`, `videos_maybe_cut_segments.csv`, `videos_keep_from_aggregators.csv`. Emails automatically hata deta hai. Phir `ranked.py` + `summary.py`.

Naye channels: `yt-dlp --flat-playlist -J <channel>/videos > sources/raw/add2_<name>.json` → `thumbs_dl.py add2_` → `PAT=add2_ MINDUR=60 stageA.py` → `cands.py` → `ego_run.sh fv2_ids.txt …` → `stageC.py` → trace/merge.

(purana) `merge.py` → `sources/videos_all.csv`, `videos_keep.csv`, channel stats.

Env: `export VISION_API_KEY=...` (OpenAI-compatible vision endpoint, default OpenLux `gemini-3.8-flash`; `VISION_URL` se badal sakte ho), `export WORK=/tmp/war-work`.
Keys kabhi repo mein mat daalo.
