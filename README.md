# 🎖️ War Studio

Faceless YouTube niche: **asli helmet-cam / GoPro (first-person) combat footage + English commentary.**
Format Brothers In Arms Global / Sinyor Military / San English jaisa hai, footage official units ki (ab3army, UNITED24, Azov, International Legion…).

> Private repo. Isme koi API key, token, `.env` ya personal info nahi hai, aur aage bhi nahi honi chahiye.

## Andar kya hai
| Folder | Kya |
|---|---|
| `START-HERE.md` | Video banane ke steps |
| `FORMATS.md` | **Long 15-25 min, Shorts 9:16, Shorts compilation, best-moments compilation** + title formulas + commentary ratio + weekly plan |
| `analysis/COMPETITORS-FOR-STUDENTS.md` | Competitors ke **links** + top video + "ye kya karte hain → tum kya karo" + homework |
| `CLAUDE.md` | Claude ke liye rules + "war video banao" flow |
| `sources/SOURCES-RANKED.md` | **Ranked source channels** (Tier 1-4 + bahar wale, wajah ke saath) · `sources_ranked.csv` |
| `sources/FILTER-SUMMARY.md` | 8,757 videos kaise filter hui, har channel ka keep/reject |
| `sources/source_audit.csv` | 88 channels: original owner ya faceless repost/competitor (evidence ke saath). 64 naye original units: `sources_ranked.csv` (`audit_evidence`) |
| `sources/videos_all.csv` / `.json` | Har video: URL, title, channel, views, date, length, side, KEEP/MAYBE/REJECT + wajah |
| `sources/videos_usable.csv` | **⭐ Use karne wali list: 2,108 GoPro combat videos (incl. 357 Shorts-ready clips)** — har video ke saath `use_as` (full video / compilation clip / cut segments) aur `credit_original` (asli unit + link) |
| `sources/videos_keep.csv` | 332 KEEP+CLIP sirf original channels se (score ke hisaab se) |
| `sources/videos_maybe_cut_segments.csv` | 144 MAYBE (original channels): docs/mixed videos jinke POV segments kaatne hain |
| `sources/videos_keep_from_aggregators.csv` | 1,133 GoPro videos re-upload/competitor channels par — 733 ki asli unit trace ho gayi (`traced_original`, `traced_link`) |
| `analysis/COMPETITORS.md` | Competitors: commentary, editing, titles, thumbnails, upload frequency |
| `analysis/TRENDS.md` | Kya chal raha hai: themes, sides, nationalities, length |
| `analysis/COMMENTARY-DNA.md` | Script ka 7-beat formula + do/don't |
| `analysis/competitor_videos.csv` | 22 competitor channels ki saari videos (views, date, length) |
| `analysis/sheets/` | Competitors ke top thumbnails ki contact sheets |
| `templates/` | **20 editing templates** (W01-W20) — har ek mein 20-45s highlight cold open (gaali + intense moments) + 10/15/20 min presets; W09 = best-moments compilation, W10/W20 = Shorts `template.json` + `preview.jpg` · `TEMPLATES.md` |
| `thumbnails/` | **10 thumbnail styles** (T1-T10) + slang/gaali list · ChatGPT ke asli examples `thumbnails/examples/` · `THUMBNAIL-STYLES.md` |
| `sources/external_videos.csv` | **YouTube ke bahar** (archive.org, Wikimedia Commons, ArmyInform, DVIDS): 124 KEEP + 151 MAYBE, license column ke saath (public domain / CC BY) — `tools/external/` |
| `sources/new_channels_2026-12-29.csv` | 48 naye original unit / own-footage channels (KRAKEN, Sheikh Mansur, Incognito 54th, ChosenCo, BVC…) — inki videos judge ho chuki (DeepSeek) |
| `sources/compilation_picks.csv` | Usable videos theme ke saath (close_call, grenade, surrender, trench, foreigners…), compilations ke liye (`tools/compile/themes.py`) |
| `tools/subs/` | **Soldiers ki baat → subtitles** video ki zabaan mein (English / German / koi bhi), YouTube subs ya Whisper |
| `tools/dub/` | **Dub + captions** kisi bhi language mein (free edge-tts ya ElevenLabs; ElevenLabs full dub) |
| `tools/weekly/` | **Weekly refresh:** nayi videos + naye channels (ego lite search), judge, update, push. Log: `sources/WEEKLY-LOG.md`, naye channels: `sources/new_channels_weekly.md` |
| `tools/thumbnail.py` | Rough thumbnail mock (Pillow). **Final thumbnail ChatGPT `@thumbnail-gpt` se** |
| `tools/template_preview.py` | Template ka still preview |
| `tools/flags.py` | 22 flags (rect / circle / pin), koi image file nahi chahiye |
| `tools/filter/` | Source filter pipeline (yt-dlp metadata → thumbnail triage → ego lite full-video storyboard → strict commentary judge → merge) |
| `assets/fonts/` | Anton, Bebas Neue, Oswald (OFL) |

## Short findings (25 Dec 2026)
- **104 channels, 51,299 videos** check hue (koi limit nahi). Thumbnail triage ke baad **7,322 GoPro candidates ki poori video ke ~600 frames** ego lite se dekhe, aur **678 age-restricted** videos (jinke frames YouTube age-verification ke bina nahi deta) YouTube ke apne 25/50/75% frames se judge hui → **602 KEEP + 1,003 CLIP + 426 MAYBE**. Use-ready (`videos_usable.csv`): **1,589** (514 original channels + 1,075 re-uploads jinki asli unit trace hui; 431 age-restricted = blur + limited ads).
- **`review/review.html`** — 1,621 GoPro videos jo list mein nahi aayin lekin kareeb thin (chhoti, combat kam, doc ke andar GoPro, repost jiska credit nahi mila). Browser mein kholo, ✅/❌ dabao, "Approved list copy karo" → chat mein paste. Data: `review/review_candidates.csv`.
- **Sach:** official channels zyada tar news/interviews daalte hain (Army TV 18.6k videos mein GoPro ~1%). Units ki asli GoPro zyada tar **Telegram** par hai — 2-3k+ ke liye agla qadam Telegram channels.
- **Channel audit:** FUNKER530, WarLeaks, Военная сводка, archives = faceless repost → Tier 4 (footage wahan se mat uthao, asli unit trace karo). Civ Div, Sinyor, DifferentBreedTV = competitors. **70 naye original sources** mile (64 similar-channel search se: HUR, DPSU, 28th/93rd/92nd/36th/110th brigades, Lyut, Kalinoŭski, Freedom of Russia Legion, foreign volunteers…; 6 pehle: National Guard CC BY 4.0, 95th/80th, Army TV…).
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
