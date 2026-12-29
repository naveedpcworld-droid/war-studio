# Editing templates (20)

Video formats (long 15 min+, Shorts, compilations) aur har format ka commentary ratio: `FORMATS.md`.

## ⚡ Highlight cold open: har template mein lazmi (competitors ki tarah)
Competitors ki videos ke pehle 60 sec frame-by-frame dekhe (29 Dec 2026):
- **War Vault (2.7M):**
  - 2s disclaimer card ("Documentary commentary on combat footage published by …").
  - **44s highlight montage**: sabse tez moments, speaker ke aage flag 🇷🇺/🇺🇦, subtitle mein gaali stars ke saath ("I've f****ing shown you…"), enemy face blur.
  - Phir glitch, logo coin sting, aur town outline wala 3D map.
- **Sinyor (7.2M):** 30s best-moments montage + narrator ka bara hook ("FPV drones, Javelins, mines… turned the assault into a disaster. What happens when…?"), phir 4s logo sting, phir kahani. Subscribe popup ~0:55.
- **Eye on the Line:** 3s soldier quote card ("WE'RE NOT ANIMALS!"), phir wahi moment ("SURRENDER AND YOU'LL LIVE! I SWEAR, F*CK"), phir 20s highlights, phir map card "TASK: CLEAR THE TRENCH".
- **UaWarrior (3.7M):** seedha action, UPPERCASE captions ("RUSSIAN SOLDIERS OPEN FIRE").

**Hamara rule:** har long video **20-45 sec ke highlight cold open** se shuru ho:
1. **Moments:** isi video ke 5-10 sabse intense moments (contact, grenade, gaali wali chillahat, wounded, surrender, close call). Chhote se bade ki taraf, aur climax ka result mat dikhao.
2. **Subtitles:** flag + speaker line, gaali stars ke saath (`F*CK · SH*T · B*TCH · MOTHERF*CKER`). Audio beep **mat** karo, sirf text mein star lagao.
3. **Sound:** har cut par impact/whoosh, aakhri clip par bass drop.
4. **Ending:** glitch/flash, logo sting, phir template ka intro (time card / map / quote card).

Har `template.json` mein `highlight_open` block hai (secs, clips, pick, subs, sfx, music, end). Preview ka pehla panel = cold open.

## Length presets: 10 / 15 / 20 min
Har long template mein `length_presets`:
- **10 min:** ek operation. Cold open 25s + setup 30s + main action, aftermath chhota.
- **15 min:** 10 wala + map/plan intro (60-90s) + 2-3 freeze-breakdown pauses (WHY) + aftermath 2 min.
- **20 min+:** 15 wala + doosra operation / agla din (W03 style) ya lamba aftermath (evac, prisoners, resupply) + end mein best-moments recap.

Owner ka target **15 min+** hai. 10 min sirf tab jab footage kam ho.

Har template ek folder hai: `templates/<ID>/template.json` + `preview.jpg`. Sab ka ek sheet: `templates/ALL-TEMPLATES.jpg`.
Previews dobara banane ke liye: `python3 tools/template_preview.py <frame.jpg> [ID]`.
Ye sab **competitors ke style ka faceless version** hain (data: `analysis/COMPETITORS.md`).

| ID | Look | Kis se liya | Length | Kab |
|---|---|---|---|---|
| **W01** | Silent Raid Breakdown: black time card, calm 3rd-person narrator, rect flags (tracked, no label), blue-box subtitles, circle zoom, "(grenade)" labels, cool grade, low drone music | Brothers In Arms (2.7M), Eye on the Line, Iron Recon, Trench Clock | 15-25 min | **Default.** Ek operation, raid, capture |
| **W02** | Minutes of Hell: 4s action cold open, kam narration, UPPERCASE subs bina box, logo top-right, source watermark rehne do | Sinyor (3.5M), UaWarrior (3.7M) | 25-40 min | Lambi mission, wounded/withdraw drama |
| **W03** | Raw Doc + Viewer Questions: date+time banner, **music nahi**, circle flags, red target circles, PiP zoom, "What do you think?", cliffhanger → 2nd operation | San English (1.3M), SAN Tactical, Jupiter Intel | 16-26 min | 2 operations ek video mein |
| **W04** | Map Analyst (faceless Cappy): hook line, map + arrows + pins, labeled flags, dashed circles, punch-in zoom | Cappy Army (5.2M), Combat Veteran News | 18-25 min | Armor / Bradley / column fights, bara context |
| **W05** | Freeze-Frame Breakdown: footage freeze + telestrator lines + "look here" instructor narration | Instructor Schastlivy (2.7M), Oleg Reacts (2M) | 20-35 min | Tactics samjhana, mistakes |
| **W06** | Top-N Countdown: fast montage, number cards (#7), labeled flags | Sinyor "20 Most Brutal Tank Duels" (2.3M) | 15-20 min | Compilations (short POV clips) |
| **W07** | Shorts 9:16: POV center crop, 3-word yellow-highlight captions, ek circle flag | sab ke Shorts | 30-55s | Har long video se 2-3 Shorts |
| **W08** | Raw Uncut + Chapters: narration nahi, chapter cards + subtitles | Civ Div (21M), WarLeaks "FULL" | 20-60 min | Lambi raw footage, kam mehnat |
| **W09** | Best Moments Compilation (long): fast montage intro, har moment se pehle chapter card ("MOMENT 3 — 93rd BRIGADE"), 1-2 line setup, action par narrator chup, 1 line WHY, circle flags | Sinyor top-N, War Vault mixes, Combat Veteran News (1.4M) | 15-25 min | "5 Times Russian Soldiers Almost Died", close calls, surrenders, foreigners (`sources/compilation_picks.csv`) |
| **W10** | Vertical Shorts Compilation 9:16: 3-5 moments, bada yellow number badge #5→#1, 3-word captions, loop ending | Shorts feed ke Top 3/Top 5 | 1-2.8 min | Hafte ke best Shorts, W09 ka vertical cut |
| **W11** | Swear Cold Open Raid: 2s disclaimer → 35-45s gaali-wala highlight montage (flag subtitles, face blur) → glitch → logo coin → 3D map → story | War Vault 2.7M | 15-20 min · narration 30-35% | Surrender, close-quarters, house clearing |
| **W12** | Quote Card Open: 3s soldier quote card → wahi moment → 15-20s highlights → map card "TASK: CLEAR THE TRENCH" | Eye on the Line | 12-18 min · 30% | Jab video mein ek zabardast quote ho |
| **W13** | Explosion Montage Hook: 30s best-moments montage + narrator hook (weapons list + question) → 4s logo sting → tracked labeled flags | Sinyor 7.2M | 15-20 min · 35-40% | Bade assaults, armor columns, mixed POV + drone |
| **W14** | Mission Clock: climax ke 20s → VHS rewind → "2 HOURS EARLIER · 06:30" → corner mein chalti mission clock | Trench Clock, Brothers In Arms | 15-20 min · 35% | Lambi missions jinka climax late aata hai |
| **W15** | "Then Find Something Inside": tease (blurred find + "WHAT THE F*CK IS THIS?!") → story → 70% par reveal | Brothers In Arms 2.7M, SAN Tactical, San English | 15-20 min · 35-40% | Bunker/position ke andar kuch mila |
| **W16** | Foreign Volunteer Story: English gaaliyan cold open → callsign/nationality cards → kam narration | Iron Recon, Brothers In Arms, ILD | 12-20 min · 20-25% | American/British/Legion footage |
| **W17** | Surrender / Mercy: plea quote cold open ("5 MINUTES TO PRAY") → story → insani ending, enemy faces blur | War Vault 2.7M/2.1M, San English 1.3M | 15-20 min · 35% | Surrender, prisoners |
| **W18** | Two Helmet Cams: split-screen cold open → "CAM 1 · SQUAD LEAD / CAM 2 · GUNNER" switches, same moment 2 angles | ab3army multi-cam, Sinyor | 15-20 min · 30-35% | Jab ek assault ki 2+ cams hon |
| **W19** | Wounded & Evac Drama: "MEDIC! I'M F*CKING HIT!" cold open (blur) → story → evac → survived? end card | Sinyor 3.5M, UaWarrior 3.7M | 15-25 min · 25-30% | Wounded / evacuation missions |
| **W20** | Shorts Swear Hook 9:16: 0-1s climax + huge starred caption ("F*CK! GRENADE!") → build-up → loop | Shorts feed | 25-55 sec · 35-45% | Har long video se 3-5 Shorts |

## template.json fields
```json
{"name": "...", "from": "kis competitor se", "about": "kab use karna",
 "length_min": [12, 20], "cut_sec": [3, 6],
 "intro": {"type": "time_card | date_time_banner | cold_open_action | hook_line_over_footage | hook_clip_then_title | fast_montage | hook_text | chapter_card", "text": "8:30 AM", "sub": null, "secs": 2.5},
 "narration": {"voice": "...", "tense": "present", "person": "third", "density": "35-45%", "silent_on": ["contact", "grenade"]},
 "original_audio": {"keep": true, "duck_under_vo": 0.16},
 "music": {"type": "low tension drone", "volume": 0.09},
 "subtitles": {"for": "original soldier speech only", "font": "sans | bold", "size": 44, "color": "FFFFFF", "box": "1E3A8A", "box_alpha": 0.55, "stroke": 0, "y": 0.88, "case": "sentence | upper"},
 "flags": {"shape": "rect | circle | pin", "size": 54, "tracked": true, "labels": false},
 "marks": ["circle_zoom", "red_target_circle", "circular_pip_zoom", "map_arrows", "dashed_circle", "zoom_punch_in", "freeze_frame", "telestrator_lines", "number_card", "chapter_card"],
 "brand_chip": {"pos": "tl | tr", "text": "CHANNEL NAME"},
 "grade": {"saturation": 0.85, "contrast": 1.05, "tint": "cool", "vignette": 0.3},
 "censor": "blur KIA faces/bodies", "outro": "..."}
```
Har template ka `commentary_ratio` field bhi hai (`FORMATS.md` ki table ke mutabiq).
Naya look: koi folder copy karo → `templates/S01-mera/template.json` edit karo → `python3 tools/template_preview.py frame.jpg S01-mera`.

## Har template mein lazmi
- Original soldier audio **rakho** (narration ke neeche duck). Ye footage ki jaan hai.
- Original speech ka English subtitle. Source ka human EN subtitle ho to wahi use karo (ab3army aur Azov dete hain).
- Lashen/chehre blur. Source unit ka credit description mein (aur Sinyor ki tarah title ke end mein `@handle`).
- Kam az kam 30-40% hamari apni value: narration, map, flags, zoom, freeze breakdown. Sirf re-upload = reused content (monetization risk).

## Build kahan karna hai
Owner ka hard rule: har video **React Video Editor Pro** (`react-video-editor-pro/`, http://localhost:3000) mein banti hai. Ye templates usi editor ke liye style spec hain: intro card, subtitle style, flag overlays, zoom marks, grade.
