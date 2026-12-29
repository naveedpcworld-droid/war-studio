# 🎖️ START HERE: War Studio

Asli helmet-cam / GoPro war footage par English commentary videos (faceless). Long videos, Shorts, compilations, aur dusri zabaan mein dub bhi.

0. **Competitors dekho:** `analysis/COMPETITORS-FOR-STUDENTS.md`. Har channel ka link aur top video wahan hai, saath mein "ye kya karte hain → tum kya karo". Pehle hafte ka homework bhi wahin hai.
1. **Format chuno:** `FORMATS.md`. 4 format hain:
   - Long 15-25 min
   - Shorts 9:16
   - Shorts compilation
   - Best-moments compilation ("5 Times Russian Soldiers Almost Died…")

   Har format ki length aur commentary ratio wahin likhi hai.
2. **Footage chuno:** `sources/videos_usable.csv` (GoPro combat videos, har ek ke saath `use_as` + `credit_original`).
   - KEEP = poori video (long)
   - CLIP = Shorts / compilation
   - MAYBE = segments kaat kar
   - Compilation ke liye `sources/compilation_picks.csv` mein theme filter karo (close_call, grenade, surrender…).
   - Tier 4 (faceless repost) se footage kabhi nahi uthani. Hamesha asli unit se lo.
3. **Template chuno:** `templates/TEMPLATES.md`, 20 editing templates hain (sab mein highlight cold open, 10/15/20 min presets). Default **W01**. Compilations ke liye **W09**, Shorts ke liye **W07**, vertical compilation ke liye **W10**.
4. **Script likho:** `analysis/COMMENTARY-DNA.md` ka 7-beat formula. Facts sirf source video ke description/subtitles se lo.
5. **Video banao (FFmpeg):** Claude `projects/<naam>/edit.json` likhta hai (cold open, segments, narration, labels, blur), phir `python3 tools/build/make_video.py projects/<naam>/edit.json` → final MP4. Tareeqa: `tools/build/README.md`.
6. **Thumbnail banao:** ChatGPT `@thumbnail-gpt` se. 10 styles hain (`thumbnails/THUMBNAIL-STYLES.md`) aur asli examples `thumbnails/examples/` mein. Har thumbnail par ek starred slang quote lagao ("F*CK! CONTACT!").
7. **Dub karo (optional):** dusri zabaan mein proper dub + usi zabaan mein captions: `tools/dub/README.md`.
8. **Title likho:** `FORMATS.md` ke title formulas + `@source` credit. Description mein source unit ka link do.

Har hafte nayi videos aur naye channels khud repo mein aate hain (`tools/weekly/`, log: `sources/WEEKLY-LOG.md`).
Claude Code mein bas likho: **"war video banao"**. Poora tareeqa `CLAUDE.md` mein hai.
