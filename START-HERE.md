# 🎖️ START HERE — War Studio

Asli helmet-cam / GoPro war footage par English commentary videos (faceless).

1. **Footage chuno:** `sources/SOURCES-RANKED.md` (Tier 1 se shuru) → `sources/videos_usable.csv` (1,209 GoPro videos; `use_as` + `credit_original` column). KEEP = poori video, CLIP = compilation/Shorts, MAYBE = segments. Tier 4 (faceless repost) se footage kabhi nahi — asli unit se lo.
2. **Format chuno:** `templates/TEMPLATES.md` → default **W01 Silent Raid** (12-18 min). Hafte mein ek **W02 Minutes of Hell** (25-40 min).
3. **Script likho:** `analysis/COMMENTARY-DNA.md` ka 7-beat formula. Facts sirf source video ke description/subtitles se.
4. **Edit:** React Video Editor Pro (`react-video-editor-pro/`, localhost:3000) mein, template ki specs ke saath (intro card, subtitles, flags, zoom, grade).
5. **Thumbnail:** ChatGPT `@thumbnail-gpt` tool se — competitor ka top thumbnail + source frame `--ref`, prompt mein 16:9 (`thumbnails/THUMBNAIL-STYLES.md`, T1 default). Khud check karo, ghalat ho to `--change`.
6. **Title:** `analysis/COMPETITORS.md` §5 formula + `@source` credit. Description mein source unit ka link.

Claude Code mein bas likho: **"war video banao"**. `CLAUDE.md` mein poora tareeqa hai.
