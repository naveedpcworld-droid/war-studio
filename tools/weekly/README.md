# Weekly refresh

Har hafte repo mein **nayi GoPro videos** aur **naye original channels** khud-ba-khud aate hain. Purana data waisa hi rehta hai, sirf naya judta hai.

```bash
export VISION_API_KEY=...                              # apni vision key (OpenLux / koi OpenAI-compatible). Repo mein kabhi nahi
export WORK=~/Documents/Remotion/war-studio-work       # repo se BAHAR: thumbs, storyboards, judge files
python3 tools/weekly/weekly.py                         # poora: fetch + discover + judge + update + push
python3 tools/weekly/weekly.py --no-discover --no-push # sirf purane channels, push nahi
python3 tools/weekly/weekly.py --dry                   # sirf naye video IDs + thumbnails (koi AI call nahi)
```
Zaroori cheezein: `yt-dlp`, `ego-browser` (ego lite browser, YouTube **logged in**), `python3`. Ek run 30-90 min leta hai.

## Kya karta hai
1. **Fetch:** `sources/sources_ranked.csv` ke har source channel (Tier 1-4, competitors nahi) ki latest 40 videos. Nayi IDs `sources/raw/wk<date>_*.json` mein jaati hain (sirf metadata).
2. **Discover:** ego lite se YouTube search karta hai, 10 queries ("gopro combat footage ukraine", "штурм gopro окоп", "international legion gopro combat"…), aur sirf is mahine ki videos dekhta hai. Naye channels ki recent titles + description LLM audit karta hai:
   - official unit / apni footage wala soldier → **khud add** (`sources_ranked.csv` mein tier 3, "weekly discovery")
   - faceless repost / competitor / translator → sirf report
   - Report: `sources/new_channels_weekly.md`
3. **Judge (wahi pipeline jo pehle chali thi):** thumbnail triage (`stageA.py`) → candidates → ego lite full-video storyboard (`ego_run.sh`) → strict judge (`stageC.py`). Age-restricted videos ke liye `age_judge.py`. Repost ho to asli unit trace (`trace.py`).
4. **Update:** `videos_all.csv` (poora data, yahi source of truth; `tools/filter/allio.py` se load), `videos_usable.csv`, keep/maybe/aggregator CSVs, `compilation_picks.csv`, `review/review.html`, `analysis/competitor_videos.csv` (competitors ki nayi videos).
5. **Log:** `sources/WEEKLY-LOG.md` (kitni nayi, usable pehle → baad). Phir secret check (`sk-`, `AIza`, `ghp_`, gmail), aur saaf ho tabhi commit + push.

## Schedule
Owner ke Mac par Claude ka scheduled task **"war-studio-weekly"** har **Monday 10 AM** yeh script chalata hai, 3 nayi KEEP videos + 1 naya channel khud check karta hai, aur short report deta hai. Mac so raha ho ya app band ho to agli dafa khulne par chalta hai.
