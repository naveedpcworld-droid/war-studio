# 🌍 Dub tool — English video ko doosri language mein

English commentary wali video ko Spanish, Hindi, Urdu, Arabic, Portuguese, German, French, Russian, Indonesian, Turkish… mein banao.
Tool 2 cheezein deta hai:
1. **Dubbed narration audio** (`narration_<lang>.mp3`): poori video jitni lambi, har line apne waqt par.
2. **Captions usi language mein** (`narration_<lang>.srt` + soldiers ki baat ke liye `subs_<lang>.srt`).

Phir ye files **React Video Editor Pro** mein lagao (English narration track hata kar ye mp3 + srt), ya `--burn` se seedha final mp4 bana lo.

## Kaise kaam karta hai
1. English narration SRT ki har line LLM se translate hoti hai (25-25 lines ke batch). Lines ki ginti aur timing bilkul wahi rehti hai. Translation bolne wali, natural, aur English jitni lambi taake time mein fit ho.
2. Har line ki awaaz banti hai: **edge-tts** (free, default) ya **ElevenLabs** (`--engine eleven`).
3. Timing fit: line apne slot (agli line shuru hone tak) se lambi ho to ffmpeg `atempo` se tez (max **1.35x**). Phir bhi lambi ho to warning, aur agli line utni der baad (`--on-overflow mix` = dono saath chalein).
4. Output: `narration_<lang>.mp3`, `narration_<lang>.srt`, `subs_<lang>.srt`, `dub_report.json` (har line: slot, speedup, warnings).
5. `--burn video.mp4` → `video_<lang>.mp4`: original audio (goliyan, soldiers) rehti hai, narration ke waqt **~25%** par dab jati hai, nayi narration mix, captions jal kar (burn) video par.

`--subs` wali SRT (soldiers ki baat) **sirf translate** hoti hai, kabhi bolwai nahi jati. Burn mein peeli, narration captions ke upar.

## Install
```bash
pip install edge-tts
# ffmpeg + ffprobe:  Mac: brew install ffmpeg   ·   Windows: winget install ffmpeg
```
Python 3.9+. `numpy` ho to track jaldi banta hai (zaroori nahi).

## Env vars (keys sirf shell mein, kabhi file/repo mein nahi)
| Var | Kis liye |
|---|---|
| `LLM_API_KEY` | Translation (zaroori, jab tak `--no-translate` na ho) |
| `LLM_URL` | default `https://api.openlux.ai/v1/chat/completions` (koi bhi OpenAI-compatible chat endpoint) |
| `LLM_MODEL` | default `gemini-3.8-flash` |
| `ELEVENLABS_API_KEY` | Sirf `--engine eleven` aur `--full-dub` |

```bash
export LLM_API_KEY=...        # Windows PowerShell:  $env:LLM_API_KEY="..."
```
Key na ho to tool saaf bata deta hai kaunsi missing hai.

## 3 example commands
```bash
# 1) Free (edge-tts): Spanish narration + captions
python3 tools/dub/dub.py --srt projects/x/narration_en.srt --subs projects/x/subs_en.srt \
  --lang es --out projects/x/dub_es/

# 2) ElevenLabs awaaz (behtar, paid). Voice id ElevenLabs Voice Library se
python3 tools/dub/dub.py --srt projects/x/narration_en.srt --lang hi --out projects/x/dub_hi/ \
  --engine eleven --voice-id <VOICE_ID>

# 3) Seedha final video (ducked original + Urdu dub + Urdu captions burned)
python3 tools/dub/dub.py --srt projects/x/narration_en.srt --subs projects/x/subs_en.srt \
  --lang ur --out projects/x/dub_ur/ --burn projects/x/video_en_no_narration.mp4
```
`--burn` wali video mein **English narration nahi honi chahiye** (sirf footage ki asli awaaz + music), warna dono narrations sunai dengi. RVE se "narration off" export karo.

Kaam ki options: `--voice es-ES-AlvaroNeural` (doosri edge awaaz, list: `edge-tts --list-voices`) · `--rate +5%` · `--duck 0.3` · `--wav` · `--font "Noto Sans"` / `--fontsdir <folder>`.

**Translation theek karni ho:** `narration_<lang>.srt` khud edit karo (timing mat chhedo), phir wahi command `--reuse` ke saath. Sirf badli hui lines ki nayi awaaz banti hai, baaki purani rehti hain.

## Languages + default awaaz (edge, male documentary)
| Code | Language | Default voice | Caption font |
|---|---|---|---|
| es | Spanish (LatAm) | es-MX-JorgeNeural | Noto Sans |
| pt | Portuguese (BR) | pt-BR-AntonioNeural | Noto Sans |
| de | German | de-DE-ChristophNeural | Noto Sans |
| fr | French | fr-FR-YvesNeural | Noto Sans |
| it | Italian | it-IT-DiegoNeural | Noto Sans |
| ru | Russian | ru-RU-DmitryNeural | Noto Sans |
| uk | Ukrainian | uk-UA-OstapNeural | Noto Sans |
| pl | Polish | pl-PL-MarekNeural | Noto Sans |
| nl | Dutch | nl-NL-MaartenNeural | Noto Sans |
| tr | Turkish | tr-TR-AhmetNeural | Noto Sans |
| id | Indonesian | id-ID-ArdiNeural | Noto Sans |
| vi | Vietnamese | vi-VN-NamMinhNeural | Noto Sans |
| hi | Hindi | hi-IN-MadhurNeural | Noto Sans Devanagari |
| ur | Urdu | ur-PK-AsadNeural | Noto Naskh Arabic (warna Noto Nastaliq Urdu) |
| ar | Arabic | ar-SA-HamedNeural | Noto Naskh Arabic |
| fa | Persian | fa-IR-FaridNeural | Noto Naskh Arabic |
| bn | Bengali | bn-BD-PradeepNeural | Noto Sans Bengali |
| ja / ko / zh | Japanese / Korean / Chinese | ja-JP-KeitaNeural / ko-KR-InJoonNeural / zh-CN-YunjianNeural | Noto Sans CJK |

**Fonts:** Noto font installed na ho to tool system font leta hai (Mac: Arial, Kohinoor Devanagari, Noto Nastaliq Urdu, Geeza Pro · Windows: Arial, Nirmala UI, Segoe UI), warna libass ka default. Noto chahiye to Google Fonts se `.ttf` le kar `war-studio/assets/fonts/` mein daal do, tool khud dhoond leta hai. Urdu/Arabic right-to-left aur jude hue huroof ke saath sahi banti hai (libass `.ass` file, `captions_<lang>.ass`).

**edge-tts note:** kabhi kabhi edge ek line par "No audio was received" deta hai (server ki taraf se, thodi der mein theek). Tool khud dobara try karta hai, phir usi language + usi gender ki doosri awaaz leta hai aur `dub_report.json` mein warning likhta hai. Aisa ho to thodi der baad wahi command dobara chalao.

## ElevenLabs full dub (soldiers ki awaaz bhi)
```bash
export ELEVENLABS_API_KEY=...
python3 tools/dub/dub.py --full-dub projects/x/video_en.mp4 --lang es --out projects/x/dub_es/
```
Poori video (narration + soldiers) ElevenLabs Dubbing API (`POST /v1/dubbing`) par upload, wo khud awaazein clone kar ke translate karta hai. Tool har 15 second status dekhta hai, phir `video_es_elevenlabs.mp4` (aur mile to `subs_es_elevenlabs.srt`) download.
- Mehnga hai (minute ke hisaab se credits). Pehle 1-2 min ki clip par try karo.
- `--speakers 3` (default 0 = khud pehchane) · `--watermark` (kuch plans par sasta).
- ⚠️ **Ye path abhi test nahi hua** (ElevenLabs ke public docs se likha hai; ye endpoints docs mein "deprecated" likhe hain lekin chal rahe hain). Kuch ghalat ho to dubbing ElevenLabs dashboard se karo.

## Tips
- **Soldiers ki asli awaaz rakho.** Wahi video ki jaan hai. Sirf narration dub karo; soldiers ki baat ke captions (`subs_<lang>.srt`) do. Full dub sirf tab jab channel poori tarah us language ka ho.
- **Captions hamesha dub wali language mein.** Spanish audio + English captions = viewer chala jata hai.
- **YouTube multi-language audio track:** alag channel ki jagah wohi video ek channel par rakho aur YouTube Studio → Languages mein `narration_<lang>.mp3` wali audio "audio track" ke taur par add karo (feature jin channels ke paas on hai). Captions bhi wahan `.srt` upload.
- Lambi language (Hindi, Urdu, German) mein lines lambi ban sakti hain: `dub_report.json` ke warnings dekho, wo lines `narration_<lang>.srt` mein chhoti karo, phir `--reuse`.
- Final check: video poori ek dafa suno. Naam, units, numbers ghalat to SRT edit + `--reuse`.
