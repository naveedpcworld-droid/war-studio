# External sources (YouTube ke bahar) — first-person combat footage finder

Maqsad: YouTube ke ilawa public / official jagahon se real helmet-cam / GoPro / bodycam combat videos dhoondna.
**Sirf metadata + thumbnails.** Koi video file download nahi hoti (video sirf tab lo jab us par kaam ho raha ho).

Data folder: `~/Documents/Remotion/war-studio-work/external/` (`EXT_WORK` env se badal sakte ho).

## Chalao (order)
```bash
cd ~/Documents/Remotion/war-studio/tools/external
python3 archive_search.py        # archive.org  -> archive_items.jsonl   (~1 ghanta, 4k+ items ka metadata)
python3 commons_search.py        # Wikimedia Commons -> commons_items.jsonl
python3 dvids_search.py          # DVIDS (tag RSS + public video pages) -> dvids_items.jsonl  (slow: polite delays)
AI_PAGES=80 python3 armyinform_search.py   # ArmyInform (Ukraine MoD, CC BY 4.0) -> armyinform_items.jsonl

export VISION_API_KEY=<apni OpenRouter key>   # file mein kabhi mat likho
export VISION_URL=https://openrouter.ai/api/v1/chat/completions VISION_MODEL=deepseek/deepseek-v4.1-flash-1214
python3 judge_external.py        # sab *_items.jsonl judge -> candidates.jsonl + external_videos.csv
python3 judge_external.py --csv-only   # sirf CSV dobara
```
Judge resume karta hai (jo ho chuke wo dobara nahi; API ERROR wale agli dafa dobara). OpenLux quota khatam
(`403 insufficient_quota`) ho to recharge karo ya `VISION_URL` + `VISION_MODEL` se koi aur OpenAI-compatible
vision endpoint do — phir wahi command, baqi items se shuru.
archive.org ke YouTube mirrors (`youtube-<id>`) jo `sources/videos_all.csv` mein pehle se hain, skip hote hain;
baqi mirrors CSV `reason` mein `[YouTube mirror <id>]` se mark hain. Pehle POV/combat words wale items judge hote hain.
archive.org + Commons ke wo items jin ke text mein koi POV/combat lafz nahi, skip hote hain (`JUDGE_ALL=1` se shamil).

## Keys
- `VISION_API_KEY` sirf shell mein export karo. **Kabhi file / repo mein nahi.** (`VISION_URL`, `VISION_MODEL` optional.)
- `DVIDS_API_KEY` (optional) — ho to DVIDS API search bhi chalti hai. Hum ne signup nahi kiya.

## Output
- Emails (public descriptions mein) save hone se pehle `[email]` ban jate hain. `frames/` = sirf JPG thumbnails (~0.5 GB).
- `candidates.jsonl` — har checked item + LLM ka poora faisla (pov_share, combat_share, is_training, format, side, why).
- `external_videos.csv` — decision, source, url, title, uploader_or_unit, date, length_sec, license, public_domain,
  pov_share, combat_share, commentary_score, frames_checked, reason. KEEP pehle, score ke hisaab se.
- KEEP = zyada tar first-person REAL combat + score ≥ 7 + kam se kam 2 frames dekhe gaye. Training / range / parade /
  news package / drone-only / extremist = REJECT. Sirf 1 poster frame wala item kabhi KEEP nahi (max MAYBE).
- **KEEP bhi final nahi:** use karne se pehle poori video khud dekh kar confirm karo (CLAUDE.md wala rule).

## Source notes
- **archive.org:** `.thumbs/` folder = har ~30s ka frame (judge in mein se 6 leta hai). Bohat items LiveLeak /
  YouTube ke re-uploads hain — uploader asli maalik nahi hota.
- **DVIDS:** website `/search/` robots.txt mein Disallow + AWS WAF challenge; RSS search query ignore karta hai.
  Is liye sirf `/rss/tag/<tag>` feeds + har video ka public page (Length, poster). 429 aaye to delay barhao.
  DVIDS ka zyada tar maal training/exercise hai — judge `is_training` mark karta hai.
- **Commons:** PK network par `commons.wikimedia.org` SNI block hai; script khud en.wikipedia.org ke raste
  `Host: commons.wikimedia.org` header bhejti hai. Frames = `500px-seek=<sec>-File.webm.jpg` (thumb.wikimedia.org).
- **ArmyInform:** footer: content CC BY 4.0 (jab tak alag na likha ho). Video unke CDN par .mp4; asal source aksar
  Telegram hota hai — Telegram se kuch nahi lena. Zyada tar drone videos (REJECT).
- **ngu.gov.ua, zsu.gov.ua, dpsu.gov.ua:** Cloudflare challenge (403) — bot-check bypass nahi karte, skip.
  NGU ka YouTube CC BY 4.0 hai, wo main YouTube pipeline (`tools/filter/`) mein hai.
- Hamas / ISIS / extremist media aur Telegram: kabhi nahi.

## License note (zaroori)
- **Public domain ≠ automatically safe.** US gov (DVIDS) kaam aam taur par PD hai, lekin har page par restrictions
  check karo, aur chehre / lashen blur.
- **archive.org par uploader aksar asli maalik nahi** (LiveLeak/YouTube re-upload). `licenseurl` khaali = koi license nahi.
  PD mark bhi uploader ka daawa hai — asli unit / source dhoondo aur usi ko credit do.
- CC BY (Commons, ArmyInform) = credit lazmi: "Original footage: <unit/author> — <link>. License: CC BY 4.0."
- Har video ki description mein source credit do (CLAUDE.md format).
