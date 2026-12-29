
## 2026-12-29
- Nayi videos check: 382 → KEEP 0 · CLIP 1 · MAYBE 0 · REJECT 360
- videos_usable.csv: 1589 → **1590**
- Naye original channels add: 0 (report: `new_channels_weekly.md`)
- Competitor videos naye: 0
- Total rows: 51660 ({'KEEP': 602, 'REJECT': 49628, 'MAYBE': 426, 'CLIP': 1004})

## 2026-12-29
- Nayi videos check: 26 → KEEP 1 · CLIP 3 · MAYBE 0 · REJECT 184
- videos_usable.csv: 1590 → **1593**
- Naye original channels add: 0 (report: `new_channels_weekly.md`)
- Competitor videos naye: 0
- Total rows: 51660 ({'KEEP': 603, 'REJECT': 49625, 'MAYBE': 426, 'CLIP': 1006})
- **Durusti (dono runs mila kar, 2026-12-29):** 382 nayi videos, 361 judge (21 < 20s skip) → KEEP 1 · CLIP 3 · MAYBE 0 · REJECT 357. usable 1589 → **1593**. Pehle run mein `age_frames/` folder na hone se 5 age-restricted videos frames ke baghair REJECT hui thin; `age_judge.py` fix, dobara judge → 1 KEEP + 2 CLIP. (Upar "REJECT 184" adhoora count hai.)

## 2026-12-29 — extra round (owner: "500-1000 aur dhoondo")
- YouTube deep search (ego lite, 743 searches: brigades 1-160, unit names, own-footage): 970 naye channels audit → **48 original** (`new_channels_2026-12-29.csv`), + 2,294 nayi video ids.
- Pipeline: 2,793 nayi videos → thumbnail triage → **812 candidates** → poori storyboard ego lite se ban chuki (`war-studio-work/fv_detail`). Final judge DeepSeek (OpenRouter) se hua → usable **1593 → 1703** (neeche). Credit aate hi: `python3 tools/weekly/weekly.py --import-channels <WORK>/discoverA/import_channels.jsonl --import-videos <WORK>/discoverA/import_videos.jsonl --only-import --no-discover --prefix add3_` (thumbs + storyboards cache se, sirf judge chalega).
- YouTube ke bahar (`external_videos.csv`): archive.org 1,818 + Commons 427 + DVIDS 258 + ArmyInform 3 judge → **106 KEEP + 87 MAYBE**. ~2,450 archive.org/ArmyInform items abhi unjudged (`tools/external/judge_external.py` resume karta hai).
- Har tool ab `VISION_MODEL` + `VISION_URL` env se koi bhi OpenAI-compatible vision provider le sakta hai.

## 2026-12-29
- Nayi videos check: 1262 → KEEP 45 · CLIP 64 · MAYBE 70 · REJECT 2413
- videos_usable.csv: 1593 → **1703**
- Naye original channels add: 48 (report: `new_channels_weekly.md`)
- Competitor videos naye: 3
- Total rows: 54252 ({'KEEP': 648, 'REJECT': 52038, 'MAYBE': 496, 'CLIP': 1070})
- YouTube ke bahar (DeepSeek se baqi items bhi judge): archive.org 4,126 + Commons 435 + ArmyInform 143 + DVIDS 258 → **124 KEEP + 151 MAYBE** (`external_videos.csv`).

## 2026-12-29
- Nayi videos check: 0 → KEEP 42 · CLIP 2 · MAYBE 63 · REJECT 4346
- videos_usable.csv: 1703 → **1751**
- Naye original channels add: 0 (report: `new_channels_weekly.md`)
- Competitor videos naye: 2
- Total rows: 58705 ({'KEEP': 690, 'REJECT': 56384, 'MAYBE': 559, 'CLIP': 1072})

## 2026-12-29
- Nayi videos check: 31619 → KEEP 6 · CLIP 304 · MAYBE 47 · REJECT 31260
- videos_usable.csv: 1751 → **2108**
- Naye original channels add: 0 (report: `new_channels_weekly.md`)
- Competitor videos naye: 1
- Total rows: 90322 ({'KEEP': 696, 'REJECT': 87644, 'MAYBE': 606, 'CLIP': 1376})
