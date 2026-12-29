# Thumbnail styles (10)

**ChatGPT ke banaye asli examples: `thumbnails/examples/`** (har style ka naam file ke shuru mein, jaise `T7_...jpg`).

> **Asli thumbnail hamesha ChatGPT se (`@thumbnail-gpt` tool, owner ka setup: `thumbnail-tool-chatgpt/`).**
> Reference = competitor ka asli top thumbnail (`analysis/sheets/`) + source video ka frame. Pillow renderer
> (`tools/thumbnail.py`) sirf layout ka rough mock hai — final thumbnail nahi.

### ChatGPT flow (default)
1. Style chuno (neeche T1-T6 table) aur us style ka **competitor thumbnail** `--ref` do + source video ka 1-2 frame `--ref`.
2. Prompt (hamesha **16:9** likho): scene asli video wala, flags sach (armband dekh kar), 0-4 words text, ek red arrow/circle focal point, lashen/khoon censor.
   ```bash
   node thumbnail-tool-chatgpt/thumb.js "16:9 YouTube thumbnail in the exact style of reference 1: first-person helmet-cam view from reference 2 ... circle flags UA over the soldier, RU over the enemy treeline, red arrow, no other text" --ref analysis/sheets/<competitor>.jpg --ref frame.jpg --out projects/<video>/
   ```
3. Khud judge karo (flags, spelling, arrow, text size 160px par readable). Ghalat ho to `--change "..."` — ghalat thumbnail kabhi aage mat do. 2-3 options do.


### ChatGPT refusal se bachne ka tareeqa (tested 2026-12-29, dono thumbnails bane)
- **Mat likho:** "enemy position", "targeting arrow", "marking the enemy", "grenade throw at enemy". ChatGPT ne mana kiya: "can't add a tactical enemy-position marker and targeting arrow to real combat footage".
- **Likho:** "YouTube thumbnail for a war history documentary commentary video", "recreate the scene from reference 2 as a dramatic photoreal illustration", flags = "round flag badges showing each soldier's nationality", arrow/circle = "highlight around/pointing at the main soldier".
- Khoon chalta hai: "a few dark red blood stains on the rubble/mud, bandaged arm (no wounds shown up close)". Aankhon par black bar aur "4K ULTRA HD" badge bhi chalta hai.
- Har thumbnail `--new-chat --no-upscale`. Ref 1 = competitor thumbnail (`gpt-test/refs/comp_*.jpg`), ref 2 = source frame (`i.ytimg.com/vi/<ID>/maxres1.jpg`, 2, 3).
- Test results: `thumbnails/gpt-test/` (Azov = Brothers In Arms style, 3rd Brigade trench = War Vault style).

10 styles, competitors ke top thumbnails se banaye gaye (sheets: `analysis/sheets/`).
Rough layout mocks (Pillow, sirf reference ke liye): `thumbnails/previews/ALL-STYLES.jpg`.

```bash
python3 tools/thumbnail.py job.json          # ek thumbnail (job format: tools/thumbnail.py ke upar likha hai)
python3 tools/thumbnail.py --demo OUT FRAME  # sab 6 styles ek frame par
```
Renderer sirf Pillow use karta hai. Fonts `assets/fonts` mein hain (Anton, Bebas Neue, Oswald, sab OFL). Flags `tools/flags.py` se bante hain (22 mulk, rect/circle/pin).

| ID | Naam | Kis se liya | Kab use karo |
|---|---|---|---|
| **T1** | Flag Tag POV | Brothers In Arms 2.7M, Sinyor 3.5M, War Vault 2.7M | **Default.** POV frame (rifle/optic foreground) + circle flags heads ke upar. Text nahi |
| **T2** | Censored Enemy | San English 1.3M, SAN Tactical, Jupiter Intel | Surrender / prisoners / "found something". Enemy body red silhouette, rectangle flags. Text nahi |
| **T3** | Big Word | Cappy 5.2M, War Vault ("TOO CALM", "BIG MISTAKE!") | Analysis / armor / mistakes. 2-3 words CAPS (Anton) black ya yellow box + red arrow |
| **T4** | Scope Zoom | BATTLELOG 1.3M, Sinyor sniper 2.2M | Sniper / distant enemy / "1 second to…". Crosshair magnifier + red arrow |
| **T5** | Raw GoPro | Civ Div 21M | W08 raw uncut. Sirf frame + 3-4 words center + "PART 1" badge |
| **T6** | Time Card Series | Brothers In Arms intro, San English date banner | Series branding: "08:30" card + unit label chip + flag |
| **T7** | 4K Eye-Bar | War Vault 2.7M / 2.1M | Surrender, wounded, "I'm hit". Gold "4K ULTRA HD" badge, aankhon par black bar, round flags, bada yellow quote. Example: `T7_*.jpg` |
| **T8** | AI-Enhanced Patch | San English 1.3M, SAN Tactical | Foreigners / Americans. Sleeve par flag patch, chehra blur, ek bada word ("AMBUSHED"). Example: `T8_*.jpg` |
| **T9** | Compilation 3-Panel | Sinyor top-N, Combat Veteran News | W09 compilations: 3 panels, "5 TIMES" / "TOP 10", "#1" badge. Example: `T9_*.jpg` |
| **T10** | Shorts Cover 9:16 | Shorts feed | W07/W10: vertical, 2-line yellow text upar, neeche ka 20% khali (YouTube UI). Example: `T10_*.jpg` |


## Slang / gaali (censored): har thumbnail par ek soldier-quote (HARD)
Interrogation Studio ki tarah **har thumbnail par ek starred slang line** daalo. Ye soldier ka chillaya hua quote lagta hai, aur competitors ke top thumbnails mein bhi yahi hota hai. Pehle video ke subtitles mein asli gaali dhoondo; wahi best hai. Na mile to moment ke hisaab se neeche ki list se lo:

| Moment | Line (stars ke saath, bilkul aise hi) |
|---|---|
| Contact / pehli fire | `F*CK! CONTACT!` · `CONTACT, F*CKING CONTACT!` · `HOLY SH*T!` |
| Grenade / blast paas mein | `GRENADE! F*CK!` · `SON OF A B*TCH!` · `WHAT THE F*CK WAS THAT?!` |
| Wounded | `I'M F*CKING HIT!` · `SH*T, HE'S HIT!` · `MEDIC! F*CK!` |
| Enemy ghus aaya / ambush | `THEY'RE F*CKING EVERYWHERE` · `MOTHERF*CKERS ON THE LEFT!` · `GET THE F*CK DOWN!` |
| Surrender | `DON'T F*CKING MOVE!` · `HANDS UP, B*TCH!` · `SURRENDER, YOU B*STARD!` |
| Close call | `THAT WAS F*CKING CLOSE` · `JESUS F*CKING CHRIST` · `OH SH*T…` |
| Drone / FPV | `F*CKING DRONE!` · `DRONE! RUN, F*CK!` |
| Tank / armor | `TANK! OH SH*T!` · `THAT MOTHERF*CKER IS HUGE` |
| Russian quotes ka EN translation | `F*CK YOUR MOTHER` (ёб твою мать) · `B*TCH!` (сука) · `WE'RE F*CKED` (пиздец) |

Rules:
- Gaali mein star hamesha **vowel** ki jagah: F*CK, SH*T, B*TCH, MOTHERF*CKER, B*STARD. Poora lafz kabhi nahi (age-gate aur demonetization se bachne ke liye).
- Quote style: double quotes ya bada yellow/white text, black outline, 2-4 lafz.
- ChatGPT prompt mein likho: `huge bold text: 'F*CK! CONTACT!' (keep the asterisk exactly as written, it is a censored word)`.
- Title mein bhi chal sakta hai: `"I'M F*CKING HIT!" — Ukrainian Scout Wounded in Trench Assault`.
- Proof examples: `examples/S1_*.jpg`, `examples/S2_*.jpg`.

## Har thumbnail ke usool (competitors se nikle)
1. **Asli frame best hai** (helmet-cam: rifle barrel / red-dot / haath foreground mein). Sharpen + contrast + saturation boost (style khud karta hai). AI-enhanced bhi chalta hai (San English), lekin scene asli video wala hi ho, jhoota scene nahi.
2. **Flags = kahani.** Kam az kam 2 sides: UA vs RU, ya US/UK + UA vs RU (foreigner angle). Circle flags heads ke upar (T1), rectangle (T2), lambi column par flag-chain (UaWarrior/Sinyor aerial).
3. **Flag sach hona chahiye.** Armband dekho: UA = blue/yellow/green tape, RU = white/red tape. Source description se confirm karo.
4. **Text 0-4 words.** Text ho to title repeat na karo. Sirf emotion ya twist ("TOO CALM", "THEY FOUND THIS") ya starred slang quote ("F*CK! CONTACT!").
5. **Ek hi focal point:** red arrow ya red circle se.
6. **Censor:** lashen aur khoon red silhouette (T2) ya blur. Aankhon par black bar (War Vault). Graphic thumbnail = age-gate/limited ads.
7. **Corner badges** optional: "4K ULTRA HD" (War Vault), unit chip (T6), "PART 1" (T5).
8. **Size:** 1280x720 JPG. 160px wide par bhi samajh aana chahiye (mobile).

## Frame kahan se lo
- Source video ka hq frame: `https://i.ytimg.com/vi/<ID>/sd1.jpg` (25%), `sd2.jpg` (50%), `sd3.jpg` (75%). Ya video ka local frame (`ffmpeg -ss <sec> -i video.mp4 -frames:v 1 frame.jpg`).
- Burned-in text/subtitles wala frame mat lo (demo frame mein Ukrainian text hai, sirf misaal ke liye).
- Behtar quality ke liye owner ke `@thumbnail` / `@thumbnail-gpt` tools (AI enhance) se same composition bana sakte ho. Reference = `previews/` ka style.

## Job JSON misaal (T1)
```json
{"style":"T1","frame":"frames/raid_0412.jpg","out":"out/thumb.jpg",
 "flags":[{"code":"us","x":0.24,"y":0.15},{"code":"ua","x":0.38,"y":0.13},{"code":"ru","x":0.70,"y":0.38}],
 "arrow":{"from":[0.90,0.10],"to":[0.74,0.33]}}
```
