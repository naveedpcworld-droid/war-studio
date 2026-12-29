# Final video FFmpeg se (`make_video.py`)

Koi editor nahi chahiye. Claude `projects/<naam>/edit.json` likhta hai, ye tool final MP4 bana deta hai.

```bash
python3 tools/subs/soldier_subs.py <youtube-url> --out projects/<naam>/ --lang en    # 1. soldiers ke subtitles
python3 tools/build/make_video.py projects/<naam>/edit.json --preview                # 2. jaldi wala 540p check
python3 tools/build/make_video.py projects/<naam>/edit.json                          # 3. final_<lang>.mp4 (1080p)
```
Shorts: `"format": "9:16"` (center crop, bade captions, narration captions on). Example: `tools/build/example_edit.json`.

**Kya banta hai:** highlight cold open (clips + flag + gaali wale starred subtitles, flash cut) → channel naam card →
title / time card → mission segments (template ka grade) → narration (free edge-tts, video ki zabaan mein) jiske neeche
asli awaaz khud dab jati hai → soldiers ke subtitles (template style, W01 blue box / UPPERCASE) → labels "(grenade)" →
flags → blur (lashen / chehre) → outro card. Channel naam kone mein, credit neeche. Loudness YouTube ke liye -14 LUFS.

**Waqt:** sab source video ke "mm:ss" mein likho; tool khud output timeline par le jata hai. Narration line agli line
se takraye to tool warning deta hai — text chhota karo.

**Music (optional):** `"music": "music.mp3"` (royalty-free; YouTube Audio Library). Volume template se.
