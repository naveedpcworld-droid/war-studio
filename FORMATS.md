# Video formats: Long, Shorts, Compilations

Is repo se 4 tarah ki videos banti hain. Har format ke saath batata hai ke footage kis list se leni hai, kaunsa template lagana hai, length kitni rakhni hai aur commentary kitni honi chahiye.

| # | Format | Size | Length | Template | Footage kahan se |
|---|---|---|---|---|---|
| 1 | **Long commentary video** | 16:9 | **15-25 min** (10 min sabse kam, 20+ aur achha) | W01 (default), W02, W03, W04, W05, W08 | `videos_usable.csv` → `decision=KEEP` |
| 2 | **YouTube Shorts / Reels** | 9:16 | 30-58 sec | W07 | `CLIP` rows + har long video ke best 3-5 moments |
| 3 | **Shorts compilation** | 9:16 short **aur** 16:9 long | Short: 1-2.8 min · Long: 15-20 min | W10 (vertical), W09 (long) | Pichhle hafte ke Shorts + `CLIP` rows |
| 4 | **Best-moments compilation** | 16:9 (+ W10 se vertical cut) | 15-25 min | W09, W06 | `sources/compilation_picks.csv` (theme column) |

## 1. Long video (15 min+)
Footage ke hisaab se 15 min tak pohanchne ke 4 tareeqe hain:

| Source footage | Kaise 15+ min banegi |
|---|---|
| KEEP, 15 min+ (**143 videos**) | Seedha W01/W02. Commentary + zoom + map daal kar 18-25 min |
| KEEP, 10-15 min (**117**) | W01 + freeze-breakdown (W05) ke 3-4 ruk kar samjhane wale hisse + map intro → 15-18 min |
| KEEP, 10 min se kam (**217**) | **W03:** 2 operations ek video mein ("…and then a second assault the same week"). Ya same unit ki 2-3 videos |
| MAYBE, 15 min+ (**65**) | Documentary ke GoPro hisse kaat kar (W08 chapters) |

Har long video ke saath: 3-5 Shorts (W07), aur uske best moment se agla compilation.

## 2. Shorts (9:16, 30-58 sec)
- **Ek** moment: contact, grenade, surrender, "I'm hit", close call. Shuru ke 1 second mein hook text (W07).
- Center-crop POV, 3-word captions, yellow highlight, ek circle flag.
- Commentary 40-50%: hook line + 1-2 WHY lines. Action ke waqt chup.
- Har roz 1-2 Shorts. Long video ka link pinned comment mein ("Full mission →").
- **Dub:** Shorts ko Spanish/Hindi/Portuguese mein dub karke **alag channel ya multi-audio track** se views double karo (`tools/dub/README.md`).

## 3. Shorts compilation
- **Vertical (W10):** hafte ke 3-5 sabse achhe Shorts → 1-2.8 min, number badges #5 → #1. Title: "Top 5 Closest Calls This Week 🇺🇦".
- **Long (W09):** 20-30 Shorts/CLIP clips ki 16:9 asal footage → 15-20 min "Best GoPro Moments of the Week / Month". Har clip se pehle chapter card. Yahan vertical crop **nahi**, 16:9 original use karo.

## 4. Best-moments compilation (title formulas)
`python3 tools/compile/themes.py` chalao: har usable video ko theme tags milte hain (`sources/compilation_picks.csv`). Phir ek theme ke 8-15 clips chuno (score + views ke hisaab se upar wale).

| Theme (column `themes`) | Videos | Title ideas |
|---|---|---|
| `close_call` | 42 | **5 Times Russian Soldiers Almost Died on GoPro** · 7 Closest Calls Caught on Helmet Cam · The Luckiest Soldiers in Ukraine · 1 Second From Death |
| `trench_clearing` | 561 | 10 Most Intense Trench Clearings on GoPro · They Jumped Into the Trench… · Inside a Russian Trench |
| `surrender_prisoners` | 262 | When Russian Soldiers Surrendered on Camera · "Don't Shoot!" — 8 Surrenders Caught on GoPro |
| `grenade` | 57 | Grenade Landed Next to Him… · 6 Grenade Moments That Changed Everything |
| `wounded_evac` | 172 | "I'm Hit!" — Soldiers Wounded on Camera (blur!) · Saving a Wounded Brother Under Fire |
| `armor_tank` | 146 | Infantry vs Tanks: 7 GoPro Moments · BMP Ambushed at Close Range |
| `foreigners` | 143 | American Volunteers' Most Intense GoPro Moments · Foreign Legion Storms Russian Positions |
| `ambush` | 72 | Ambushed: 5 Times Russian Soldiers Walked Into a Trap |
| `drone_threat` | 64 | Hunted by FPV Drones: Soldiers Fight Back |
| `urban_house` | 381 | House-to-House: 10 Urban Battles on GoPro |
| `night_thermal` | 41 | Night Raids on Thermal: 6 Missions |
| `sniper` | 19 | Sniper Duels Caught on Helmet Cam |

Title rules (competitors se):
- Number + emotion + "on GoPro/Helmet Cam".
- Side batao ("Russian Soldiers", "Ukrainian Scouts", "American Volunteers").
- Ek twist bhi daalo ("…Then Find Something Inside", "…Almost Died").
- Thumbnail ke liye T9 (compilation 3-panel) ya T3 (big word) style lo.

## Commentary ratio (har format)
Narration = runtime ka kitna hissa narrator bolta hai. **Kam az kam 30% hamari apni value** hona lazmi hai: narration, map, freeze, flags aur zoom sab is mein ginte hain. Sirf re-upload karoge to reused content mana jayega aur monetization ka risk hai.

| Format / template | Narration | Original audio | Narrator chup kab |
|---|---|---|---|
| W01 Silent Raid (long default) | 35-40% | Ducked 16%, punchy beats par 100% | Contact, grenade, "wounded", surrender |
| W02 Minutes of Hell (25-40 min) | 20-25% | Zyada | Poori firefight |
| W03 Raw Doc + Q&A | ~30% | Music nahi | Action |
| W04 Map Analyst | 55-65% | Ducked | Sirf punchy moments |
| W05 Freeze Breakdown | 50-60% | Freeze par band | Live action replay |
| W06 / W09 Compilations | 35-45% (har moment ka setup + WHY) | Action par full | Har moment ka climax |
| W07 / W10 Shorts | 40-50% | Action par full | Hook ke baad climax |
| W08 Raw Uncut | 5-10% (sirf chapter cards + subtitles) | 100% | Hamesha. **Monetization risk zyada hai**, kam use karo |

W11-W20 ka ratio `templates/TEMPLATES.md` mein hai: W11/W12 30-35%, W13/W15 35-40%, W16 20-25%, W19 25-30%. **Har long video 20-45s highlight cold open se shuru hoti hai**, aur us cold open ke andar narration sirf 1 hook line hoti hai.
Script formula: `analysis/COMMENTARY-DNA.md`.

## Soldiers ki baat ke subtitles (har video, HARD)
Soldier jis bhi zabaan mein bolein (Ukrainian, Russian, Georgian…), unki baat **screen par translate ho kar** likhi aati hai, **video ki zabaan mein**:
- English channel → English subtitles · German channel → German · Spanish → Spanish · Urdu → Urdu.
- `python3 tools/subs/soldier_subs.py <youtube-url> --out projects/<x>/ --lang de`
  1. YouTube par insaan ke likhe English subs hon (ab3army, Azov, UNITED24) → wahi lete hain.
  2. Na hon → Whisper audio sun kar seedha English likhta hai.
  3. `--lang` English nahi → English SRT DeepSeek se us zabaan mein translate (`tools/dub/dub.py --subs-only`).
- Gaaliyan stars ke saath (F*CK, SH*T, B*TCH). Beep nahi.
- Narration ke captions alag (agar template mein hon). Soldiers ki line ke aage flag 🇺🇦/🇷🇺.

## Language / dub
Har video ko dusri zabaan mein bhi nikala ja sakta hai, jaise Spanish, Hindi, Urdu, Arabic, Portuguese, Indonesian, German, French, Russian aur Turkish. Iske 2 hisse hain:
1. **Proper dub:** narration usi language mein, sahi timing par, aur original soldier audio neeche chalta rahe.
2. **Captions usi language mein** (narration + soldier speech dono).

Tool aur commands: `tools/dub/README.md`. Free voice (edge-tts) ya ElevenLabs (behtar voice). ElevenLabs full dub soldiers ki awaaz bhi dub karta hai.

## Weekly plan (ek channel)
| Din | Kya |
|---|---|
| Har roz | 1-2 Shorts (W07) |
| Hafte mein 2-3 | Long video 15-25 min (W01/W02/W03) |
| Hafte mein 1 | Best-moments compilation (W09, 15-20 min) + uska vertical cut (W10) |
| Har hafte (khud-ba-khud) | Naye source videos + naye channels repo mein aate hain (`tools/weekly/`). `videos_usable.csv` aur `review/review.html` update hote hain |
