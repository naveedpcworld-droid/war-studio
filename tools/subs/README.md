# Soldiers ki baat → subtitles (video ki zabaan mein)

```bash
python3 tools/subs/soldier_subs.py "https://www.youtube.com/watch?v=..." --out projects/my-video/            # English
python3 tools/subs/soldier_subs.py "https://www.youtube.com/watch?v=..." --out projects/my-video/ --lang de  # German
python3 tools/subs/soldier_subs.py clip.mp4 --out projects/my-video/ --lang es --model medium                # local file, behtar Whisper
```
- Pehle YouTube ke **insaan ke likhe English subtitles** (auto-generated nahi). Na hon → **Whisper** (`pip install faster-whisper`) audio sun kar seedha English mein likhta hai (`--whisper` se hamesha Whisper).
- `--lang` English na ho → English SRT `tools/dub/dub.py --subs-only` se translate. Iske liye shell mein export karo (file mein kabhi nahi):
  `LLM_API_KEY=<OpenRouter key>`, `LLM_URL=https://openrouter.ai/api/v1/chat/completions`, `LLM_MODEL=deepseek/deepseek-v4.1-flash-1214`
- Output: `subs_en.srt` (+ `subs_<lang>.srt`). Gaaliyan stars ke saath. Naam / unit / jagah ek dafa parh kar theek karo.
- Video par lagana: editor mein SRT import (template ka style), ya `dub.py --subs subs_en.srt ... --burn video.mp4`.
