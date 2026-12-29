# War Studio — Claude ke liye

Niche: real first-person (helmet/GoPro/bodycam) **combat** footage + calm English commentary. Faceless.
Owner Roman Urdu mein baat karte hain. Short replies do.

## HARD rules
- **Footage sirf original sources se** (`sources/SOURCES-RANKED.md`, Tier 1-3). Competitors (Sinyor, San English, Brothers In Arms, Cappy, War Vault, UaWarrior…) ki footage **kabhi nahi**, sirf unka style.
- **Sirf `sources/videos_usable.csv` ki videos** (KEEP = full video, CLIP = compilation/Shorts, MAYBE = segments kaato). Re-upload wali row mein `credit_original` ki asli unit se footage lo aur usi ko credit do. REJECT (documentary, interview, story, news, drone-only, promo) use mat karo. Har KEEP ka faisla poori video ke storyboard (~600 frames, ego lite browser) se hua hai — `commentary_score` 7+ pehle. Doubt ho to frames dekh kar khud confirm karo.
- **Koi API key, token, .env, email ya owner ki private info repo mein nahi.** Commit se pehle: `git grep -nE "sk-|AIza|ghp_|token|@gmail"`.
- Video build sirf **React Video Editor Pro** mein (Remotion folder ka editor-build-rule). Bulk mein video files download mat karo, sirf wahi video jis par kaam ho raha hai.
- Flag/unit/side sach hone chahiye (armband + source description). Lashen/chehre blur.
- Description mein credit: "Original footage: <unit> — <channel link>. Used for commentary, analysis and education."

- **Formats:** long 15-25 min (10 sabse kam), Shorts 9:16, Shorts compilation, best-moments compilation. Specs + commentary ratio: `FORMATS.md`.
- **Thumbnail par har dafa ek starred slang quote** ("F*CK! CONTACT!", "SON OF A B*TCH!"). List: `thumbnails/THUMBNAIL-STYLES.md`. ChatGPT ke liye "war history documentary commentary thumbnail" wording use karo; "enemy position / targeting" mat likho.
- **Har long video 20-45s highlight cold open se shuru** (isi video ke best moments, flag + starred gaali subtitles, impact SFX → glitch → logo → intro). Specs: `templates/TEMPLATES.md` + har `template.json` ka `highlight_open`. Length presets 10/15/20 min (target 15+).
- **Dub:** student language maange to `tools/dub/` (proper dub + usi language mein captions).
- **Weekly:** `tools/weekly/weekly.py` (Monday scheduled task). Purana data nahi chhedta.

## "war video banao" flow
1. Owner se poochho: format (long / Shorts / compilation, `FORMATS.md`), template (W01 default, W09 compilation, W07/W10 Shorts), language (English default, dub optional) + topic/angle (foreign volunteers, trench clearing, surrender, armor). Ya `videos_usable.csv` se top 5 suggest karo (KEEP, commentary_score, views, en_subs=yes pehle). W06/W07 ke liye CLIP rows.
2. Source video: description + EN subtitles lo (ab3army/Azov human EN subs dete hain). Timeline banao: contact, grenade, surrender, wounded moments.
3. Script: `analysis/COMMENTARY-DNA.md` 7 beats. Narration ~30-40%, punchy moments par chup.
4. Edit specs: `templates/<ID>/template.json`.
5. Thumbnail: **ChatGPT `@thumbnail-gpt` tool** se, competitor thumbnail + source frame `--ref` (`thumbnails/THUMBNAIL-STYLES.md`). 16:9, khud judge + `--change`. 2-3 options do. (`tools/thumbnail.py` sirf rough mock.)
6. Title + description + tags (`analysis/COMPETITORS.md` §5).

## Files
`sources/` ranked list + per-video keep/reject (wajah ke saath) · `analysis/` competitors, trends, commentary DNA, competitor CSV, thumbnail sheets ·
`templates/` W01-W08 editing templates · `thumbnails/` T1-T6 styles + previews · `tools/` thumbnail.py, template_preview.py, flags.py, filter/ (source filter pipeline) · `assets/fonts` (OFL).
