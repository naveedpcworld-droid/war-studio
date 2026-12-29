# Competitors: kis se seekhna hai (students ke liye)

Har channel ka link khol kar uski **top 5 videos** dekho. Har ek mein yeh note karo: hook (pehle 10 sec), narration kitni hai, thumbnail aur title.
**Inki footage kabhi mat uthao.** Footage sirf `sources/videos_usable.csv` ki asli unit se lo. In se sirf style seekhna hai.
Poora data (har video, views, length): `analysis/competitor_videos.csv` · thumbnails ki sheets: `analysis/sheets/` · tafseel: `COMPETITORS.md`.

## Main competitors (inse seedha seekho)

| Channel | Median views | Top video | Ye kya kar rahe hain | Tum kya karo |
|---|---|---|---|---|
| [Brothers In Arms Global](https://www.youtube.com/channel/UCuC8fauf4XN7wmv7E7UyCZg) | 225K (sirf 4 videos) | [2.7M · American Mercenaries Storm a Russian Position](https://www.youtube.com/watch?v=mrI7BlKRceE) | Black time card ("8:30 AM"), calm AI narrator, chhote flags soldiers par, blue-box subtitles | **Hamara default (W01 + T1).** Isi structure ko 15-25 min mein karo |
| [Sinyor Military](https://www.youtube.com/channel/UCFCFtDyyMpUzdlOWNeFJr4w) | 327K | [7.2M · Russia's Biggest Attack Ends in Collapse](https://www.youtube.com/watch?v=EbWZBotFGnQ) | ab3army / UNITED24 footage re-edit, AI narration, title mein `@source` credit, top-N compilations | W02 lambi missions, W06/W09 compilations. Credit hamesha do |
| [Cappy Army](https://www.youtube.com/channel/UCwrpo8z3IgJln2ZidqBUiMA) | 809K | [5.2M · Russian Troops Assault a Bradley](https://www.youtube.com/watch?v=cCfzwH4vZwY) | Face-cam analyst + 3D maps + arrows | Faceless version: W04 Map Analyst + T3 big-word thumbnail |
| [Civ Div](https://www.youtube.com/channel/UCgsCiwJ88up-YyMHo7hL5-A) | 112K | [21M · My MOST INTENSE Combat GoPro Footage](https://www.youtube.com/watch?v=lYvMc-tQvkM) | Veteran apni GoPro raw daalta hai, chapters | W08 raw + T5 "PART 1" thumbnail (iski footage nahi, ye original owner hai) |
| [San English](https://www.youtube.com/channel/UC8Cp-nFoMwrwqpDxiMEccXA) | 58K | [1.3M · Russian Female Soldier Begged for This](https://www.youtube.com/watch?v=erySalyRCnA) | Documentary framing, music nahi, date banner, viewer se sawaal, AI-enhanced thumbnail | W03 + T8 thumbnail |
| [UaWarrior](https://www.youtube.com/channel/UCR9Cm2Kq3hNIctdt_XJj7fA) | 358K | [3.7M · 38 Minutes Of Hell](https://www.youtube.com/watch?v=CinFMub4LXw) | Bohat lambi missions (30-40 min), kam narration | W02 "Minutes of Hell" |
| [War Vault](https://www.youtube.com/channel/UCSPzRjRHsOEt5YwHQC2xfWQ) | 14K (outliers 2M+) | [2.7M · Trapped Russians Asked for "5 Minutes to Pray"](https://www.youtube.com/watch?v=QRmq91kJ1PA) | 4K badge, aankhon par black bar, emotional surrender titles | T7 thumbnail, surrender/rehem wale topics |

## Naye chhote channels (5-40 videos, phir bhi lakhon views: market abhi khula hai)
| Channel | Top video | Seekhne wali baat |
|---|---|---|
| [Trench Clock](https://www.youtube.com/channel/UCkkN9kTMVjoDJuw8_raLTgg) | [678K · The Most Unexpected Ukrainian Find Ever Recorded](https://www.youtube.com/watch?v=fjyMpkUkml4) | 8 videos, median 88K: curiosity title ("find", "unexpected") |
| [SAN Tactical](https://www.youtube.com/channel/UCFPHkTG2AjJbeu4H7yYACqw) | [367K · Ukrainians Found Something Disturbing…](https://www.youtube.com/watch?v=gjeVpkcK9ec) | "Found something" twist |
| [Jupiter Intel](https://www.youtube.com/channel/UCXa6DtpjO03AceadCOk2dVg) | [274K · Russia Sent 2 Full Brigades…](https://www.youtube.com/watch?v=6TTEqv3PM_M) | Bara scale ka title |
| [Iron Recon](https://www.youtube.com/channel/UC_5u1yctjYh2ds9aocqYikA) | [198K · An American Was Sent to a Position…](https://www.youtube.com/watch?v=RyR83w4Ypjw) | Foreigner angle |
| [Eye on the Line](https://www.youtube.com/channel/UC7aIkGsJswLIlsg-BnAHIBA) | [154K · "We're Not Animals! Surrender!"](https://www.youtube.com/watch?v=XQ2E-Hujf7I) | Soldier ka quote title mein |

## Reaction / breakdown channels
| Channel | Top video | Seekhne wali baat |
|---|---|---|
| [Instructor Schastlivy](https://www.youtube.com/channel/UClJ2LbmnrbaQiAiCf3KOwRw) | [2.7M · The last stand of foreign mercenaries](https://www.youtube.com/watch?v=Z4zNdiXFLKU) | Russian side ki commentary bhi bikti hai. Freeze breakdown (W05) |
| [Oleg Reacts](https://www.youtube.com/channel/UCFosNNxoJoF8ohYaJyDjCuA) | [2M · Caught on GoPro: … Abandoned Russian Position](https://www.youtube.com/watch?v=BF4XaRDTosQ) | 58 min ki lambi reactions |
| [Combat Veteran News](https://www.youtube.com/channel/UCMYdyjyHjKMzltuatKxkudw) | [1.4M · GoPro Footage From Ukraine…](https://www.youtube.com/watch?v=uFqm-YFyKtY) | 2,871 videos: volume game, compilations |

## Student homework (pehla hafta)
1. Upar ke 7 main channels ki top 3 videos dekho. Har ek ka hook, narration % aur thumbnail likho.
2. `FORMATS.md` parho, phir ek long video (W01) + 3 Shorts (W07) banao, footage `videos_usable.csv` ke KEEP se.
3. Thumbnail ChatGPT se banao (`thumbnails/THUMBNAIL-STYLES.md`, T1-T10). Competitor ka thumbnail `--ref` mein do.
4. Har hafte yeh file aur `competitor_videos.csv` update hoti hai. Naye channels ke liye `sources/new_channels_weekly.md` dekho.
