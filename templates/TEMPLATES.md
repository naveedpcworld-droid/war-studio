# Editing templates

Har template ek folder hai: `templates/<ID>/template.json` + `preview.jpg`. Sab ka ek sheet: `templates/ALL-TEMPLATES.jpg`.
Previews dobara banane ke liye: `python3 tools/template_preview.py <frame.jpg> [ID]`.
Ye sab **competitors ke style ka faceless version** hain (data: `analysis/COMPETITORS.md`).

| ID | Look | Kis se liya | Length | Kab |
|---|---|---|---|---|
| **W01** | Silent Raid Breakdown: black time card, calm 3rd-person narrator, rect flags (tracked, no label), blue-box subtitles, circle zoom, "(grenade)" labels, cool grade, low drone music | Brothers In Arms (2.7M), Eye on the Line, Iron Recon, Trench Clock | 12-20 min | **Default.** Ek operation, raid, capture |
| **W02** | Minutes of Hell: 4s action cold open, kam narration, UPPERCASE subs bina box, logo top-right, source watermark rehne do | Sinyor (3.5M), UaWarrior (3.7M) | 25-40 min | Lambi mission, wounded/withdraw drama |
| **W03** | Raw Doc + Viewer Questions: date+time banner, **music nahi**, circle flags, red target circles, PiP zoom, "What do you think?", cliffhanger → 2nd operation | San English (1.3M), SAN Tactical, Jupiter Intel | 16-26 min | 2 operations ek video mein |
| **W04** | Map Analyst (faceless Cappy): hook line, map + arrows + pins, labeled flags, dashed circles, punch-in zoom | Cappy Army (5.2M), Combat Veteran News | 18-25 min | Armor / Bradley / column fights, bara context |
| **W05** | Freeze-Frame Breakdown: footage freeze + telestrator lines + "look here" instructor narration | Instructor Schastlivy (2.7M), Oleg Reacts (2M) | 20-35 min | Tactics samjhana, mistakes |
| **W06** | Top-N Countdown: fast montage, number cards (#7), labeled flags | Sinyor "20 Most Brutal Tank Duels" (2.3M) | 15-20 min | Compilations (short POV clips) |
| **W07** | Shorts 9:16: POV center crop, 3-word yellow-highlight captions, ek circle flag | sab ke Shorts | 30-55s | Har long video se 2-3 Shorts |
| **W08** | Raw Uncut + Chapters: narration nahi, chapter cards + subtitles | Civ Div (21M), WarLeaks "FULL" | 20-60 min | Lambi raw footage, kam mehnat |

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
Naya look: koi folder copy karo → `templates/S01-mera/template.json` edit karo → `python3 tools/template_preview.py frame.jpg S01-mera`.

## Har template mein lazmi
- Original soldier audio **rakho** (narration ke neeche duck). Ye footage ki jaan hai.
- Original speech ka English subtitle. Source ka human EN subtitle ho to wahi use karo (ab3army aur Azov dete hain).
- Lashen/chehre blur. Source unit ka credit description mein (aur Sinyor ki tarah title ke end mein `@handle`).
- Kam az kam 30-40% hamari apni value: narration, map, flags, zoom, freeze breakdown. Sirf re-upload = reused content (monetization risk).

## Build kahan karna hai
Owner ka hard rule: har video **React Video Editor Pro** (`react-video-editor-pro/`, http://localhost:3000) mein banti hai. Ye templates usi editor ke liye style spec hain: intro card, subtitle style, flag overlays, zoom marks, grade.
