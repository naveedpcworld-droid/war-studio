# 🎖️ War Studio

Faceless YouTube niche: **asli helmet-cam / GoPro (first-person) combat footage + English commentary.**
Format Brothers In Arms Global / Sinyor Military / San English jaisa hai, footage official units ki (ab3army, UNITED24, Azov, International Legion…).

> Private repo. Isme koi API key, token, `.env` ya personal info nahi hai, aur aage bhi nahi honi chahiye.

## Andar kya hai
| Folder | Kya |
|---|---|
| `START-HERE.md` | Video banane ke 6 steps |
| `CLAUDE.md` | Claude ke liye rules + "war video banao" flow |
| `sources/SOURCES-RANKED.md` | **Ranked source channels** (Tier 1-4 + bahar wale, wajah ke saath) · `sources_ranked.csv` |
| `sources/FILTER-SUMMARY.md` | 8,145 videos kaise filter hui, har channel ka keep/reject |
| `sources/videos_all.csv` / `.json` | Har video: URL, title, channel, views, date, length, side, KEEP/MAYBE/REJECT + wajah |
| `sources/videos_keep.csv` | Sirf 710 KEEP videos |
| `analysis/COMPETITORS.md` | Competitors: commentary, editing, titles, thumbnails, upload frequency |
| `analysis/TRENDS.md` | Kya chal raha hai: themes, sides, nationalities, length |
| `analysis/COMMENTARY-DNA.md` | Script ka 7-beat formula + do/don't |
| `analysis/competitor_videos.csv` | 22 competitor channels ki saari videos (views, date, length) |
| `analysis/sheets/` | Competitors ke top thumbnails ki contact sheets |
| `templates/` | **8 editing templates** (W01-W08) `template.json` + `preview.jpg` · `TEMPLATES.md` |
| `thumbnails/` | **6 thumbnail styles** (T1-T6) `styles.json` + previews · `THUMBNAIL-STYLES.md` |
| `tools/thumbnail.py` | Thumbnail renderer (frame + flags + text + arrow + censor + zoom) |
| `tools/template_preview.py` | Template ka still preview |
| `tools/flags.py` | 22 flags (rect / circle / pin), koi image file nahi chahiye |
| `tools/filter/` | Source filter pipeline (yt-dlp metadata → Gemini thumbnail → frames check → merge) |
| `assets/fonts/` | Anton, Bebas Neue, Oswald (OFL) |

## Short findings (25 Dec 2026)
- **8 owner channels + 26 naye channels** check hue → **710 KEEP**, **494 MAYBE** (usable clips).
- **Top sources:** @ab3army (KEEP median 2.7M, competitors ka #1 source) · UNITED24 · @ILDUkraine (foreign volunteers, English audio) · Azov (EN + UA) · SSO · Kraken · DIU Legion.
- **Trend:** armor/tank fights aur trench clearing ka median sabse zyada. Surrender/rehem aur "American volunteers" se sabse bade outliers (2-3M). North Korean soldiers chhota lekin garam topic. ~95% Ukraine side.
- Naye copycat channels 5-40 videos se 100K-3.7M le rahe hain (UaWarrior, War Vault, Trench Clock). Market tezi se bhar raha hai.

## Quick commands
```bash
python3 tools/thumbnail.py --demo thumbnails/previews frame.jpg   # sab thumbnail styles
python3 tools/thumbnail.py job.json                               # ek thumbnail
python3 tools/template_preview.py frame.jpg W01-silent-raid       # template preview
python3 tools/flags.py flags.jpg                                  # flags sheet
```
Requirements: `python3` + `Pillow`.

Abhi license server / student distribution **nahi** hai (owner baad mein batayenge).
