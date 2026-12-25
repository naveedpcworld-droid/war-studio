# Ranked source list — original war POV footage

Data date: 25 Dec 2026. Per-video data `sources/videos_all.csv` (har video: keep/maybe/reject + wajah + commentary score). **Use karne wali list: `sources/videos_keep.csv`** (sirf original sources, score ke hisaab se). Segments kaatne wali: `videos_maybe_cut_segments.csv`. Aggregators/competitors ki KEEP (original dhoondhne ke liye, khud mat uthao): `videos_keep_from_aggregators.csv`. Filter summary `sources/FILTER-SUMMARY.md`.

Ranking: (1) competitors kis source ki footage sabse zyada use karte hain (unke titles/descriptions ke credits), (2) us source ki KEEP videos ka performance, (3) side/country. Phir baqi war-footage sources.

**KEEP** = poori video (~600 frames, ego lite) check: POV ≥55%, combat ≥45%, interviews ≤15%, commentary score ≥7 · **MAYBE** = POV combat hai lekin doc/interview mix ya low-intensity ya chhota clip (segments kaat ke) · checked = jitni videos check ki gayi (bade channels par latest 50 + top 250 by views). **Origin (verified)** = har channel ka about/links/uploads dekh kar: OFFICIAL_UNIT / OWN_FOOTAGE_CREATOR = asli owner; AGGREGATOR_REPOST / TRANSLATOR = faceless repost (footage mat uthao). Evidence: `sources_ranked.csv` → `audit_evidence`.


## Tier 1 — original units jinki footage competitors sabse zyada use karte hain + best performance

| # | Channel | Type | Origin (verified) | Subs | Checked | KEEP | MAYBE | KEEP median views | Side | Competitors use | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | [Третій армійський корпус](https://www.youtube.com/@ab3army) | Official unit (3rd Army Corps / 3rd Assault Bde) | OFFICIAL_UNIT | 1.77M | 266 | **35** | 14 | 2,680,384 | Ukraine | Sinyor 19 videos (11.4M views), Brothers In Arms 2.7M, Cappy 1.25M, San English (watermark seen), Eye on the Line | Sabse best. Human EN subtitles, raw GoPro, 2-3M median. |
| 2 | [UNITED24](https://www.youtube.com/@UNITED24media) | Ukrainian state media (GoPro compilations from brigades) | OFFICIAL_UNIT | 2.45M | 568 | **33** | 6 | 439,480 | Ukraine | Sinyor 6 videos (10.4M; 7.2M top), Sinyor credits @UNITED24 in titles | English. "GoPro Combat Footage from the Frontline" series. Documentaries reject. |
| 3 | [International Legionnaires · Ukraine](https://www.youtube.com/@ILDUkraine) | Official (International Legion) — long combat docs, English audio | OFFICIAL_UNIT | 282K | 59 | **0** | 10 | 0 | Ukraine | Sinyor 5 (7.2M; "28 Minutes of Hell" 3.5M), Cappy 4 (5.5M), San English 2 | Foreign-volunteer angle, English audio. Videos doc+interview mix hain: MAYBE wali videos mein lambe POV combat segments hain, unhein kaat kar use karo (Sinyor/Cappy yahi karte hain). |
| 4 | [AZOV](https://www.youtube.com/channel/UCOUOyPGMp0R9b3smn0EkUbw) | Official English channel, 1st Corps Azov | OFFICIAL_UNIT | 332K | 112 | **11** | 3 | 1,150,459 | Ukraine | Sinyor 6 (0.9M), Brothers In Arms 435K, Cappy 1.0M | EN subs. "POV: Azov Recon…" series. Azov International = foreigners angle. |
| 5 | [АЗОВ](https://www.youtube.com/@AZOVmedia) | Official Ukrainian channel, 1st Corps Azov | OFFICIAL_UNIT | 884K | 1151 | **21** | 3 | 1,745,600 | Ukraine | Same unit as above; ICTV reposts get 3.7M | 1,151 videos, zyada tar news/interviews; KEEP wali POV videos 1.7M median. |
| 6 | [ССО України / SOF UA](https://www.youtube.com/channel/UCkvDofoCa152WCbkns4Pkpw) | Official Special Operations Forces | OFFICIAL_UNIT | 190K | 300 | **43** | 16 | 117,349 | Ukraine | Cappy 3 (2.2M) | zyada tar chhote (1-5 min) raids. Compilations ke liye best. |
| 7 | [KRAKEN¹⁶⁵⁴ · ПБС 3 Армійського Корпусу](https://www.youtube.com/channel/UC_UzTS9eRKb99eEj2QoWzLA) | Official (Kraken unit, 3rd Corps) | OFFICIAL_UNIT | 171K | 115 | **6** | 2 | 480,737 | Ukraine | War Vault 2.1M (Kraken GoPro), Cappy 2 (1.6M) | EN subs, kam lekin strong KEEP. |
| 8 | [International Legion of DIU](https://www.youtube.com/channel/UCTJXgFXmb3weMHue29n0MgA) | Official (International Legion of DIU/HUR), English audio | OFFICIAL_UNIT | 71K | 86 | **6** | 3 | 347,546 | Ukraine | Combat Veteran News 346K ("DIU clearing"), Oleg Reacts | Foreigner angle; "Med Team Alpha" 518K. |
| 9 | [Національна гвардія України](https://www.youtube.com/channel/UCftsubDkv2usUTqQIODP66A) | Official National Guard of Ukraine — content CC BY 4.0 | OFFICIAL_UNIT | 137K | 121 | **2** | 0 | 197,456 | Ukraine | – | NAYA. CC BY 4.0 license = credit ke saath legally use. |

## Tier 2 — achhe original POV sources (kam use hue = kam competition)

| # | Channel | Type | Origin (verified) | Subs | Checked | KEEP | MAYBE | KEEP median views | Side | Competitors use | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 10 | [MILITARY CAMERAMAN](https://www.youtube.com/channel/UCRlIySOf9RBvCy12Xjt03rQ) | Ukrainian military cameraman (own POV, 2014-2026) | OWN_FOOTAGE_CREATOR | 171K | 727 | **28** | 28 | 47,604 | Ukraine | koi credit nahi mila | views kam (median 48K). Untapped footage, 4K POV, bilingual titles. |
| 11 | [Бригада РУБІЖ](https://www.youtube.com/channel/UC2rN1oHNTRGbUB-v5AR1bPg) | Official (Rubizh Brigade, National Guard) | OFFICIAL_UNIT | 133K | 300 | **2** | 3 | 1,621,449 | Ukraine | – | Zyada drone; . |
| 12 | [Президентська бригада ім. Богдана Хмельницького](https://www.youtube.com/channel/UCE8YlydF46TR_FoiyP_o4rQ) | Official (Presidential Brigade) | OFFICIAL_UNIT | 1.01M | 202 | **2** | 0 | 430,945 | Ukraine | – | 2.9M GoPro assault (2023), baqi interviews. |
| 13 | [24 ОМБр імені короля Данила](https://www.youtube.com/channel/UCDmjCfvcFzcnWQXA7F7R4cA) | Official (24th Mech Bde) | OFFICIAL_UNIT | 122K | 114 | **1** | 1 | 543,021 | Ukraine | – | . |
| 14 | [155th](https://www.youtube.com/channel/UCVNrSGvsvqD0wYd_sAIDLZQ) | Official (155th Mech Bde) | OFFICIAL_UNIT | 25K | 22 | **0** | 1 | 0 | Ukraine | – | EN subs, naya ("Kill Zone POV" 265K). 1 MAYBE. |
| 15 | [ЛУГАНСЬКИЙ ПРИКОРДОННИЙ ЗАГІН](https://www.youtube.com/channel/UCnX8SD1_hYRBj8yzx_F7xMQ) | Official (Luhansk border guard "Pomsta") | OFFICIAL_UNIT | 42K | 270 | **0** | 2 | 0 | Ukraine | – | Zyada drone; 5 MAYBE. |
| 16 | [Northline International Group](https://www.youtube.com/channel/UC4zwmkEUOynCy0RH4SqNuqQ) | Foreign volunteers group (own footage) | OWN_FOOTAGE_CREATOR | 11K | 11 | **1** | 1 | 14,643 | Ukraine | – | English audio; village clearing. |
| 17 | [MARKUS](https://www.youtube.com/@MarkusUA) | Ukrainian officer creator (own footage) — Valerii Markus | OWN_FOOTAGE_CREATOR | 2.21M | 177 | **1** | 1 | 4,224,055 | Ukraine | Sinyor 1.2M "The Most Intense Ukrainian Raid Ever Recorded" | Zyada tar vlogs; asli combat kam. Credit zaroor. |
| 18 | [95 окрема десантно-штурмова Поліська бригада](https://www.youtube.com/channel/UCfWFdytZKJmM72Q5C4Vnubw) | Official 95th Air Assault Brigade | OFFICIAL_UNIT | 11K | 95 | **0** | 0 | 0 |  | MILITARY CAMERAMAN archive zyada tar isi unit ka | NAYA. Prisoner captures, first combat clips. |
| 19 | [80th Separate Air Assault Halytska Brigade](https://www.youtube.com/channel/UCSSyM0IFRJM8M6Zbg4Y_iGQ) | Official 80th Air Assault Brigade | OFFICIAL_UNIT | 121K | 97 | **1** | 0 | 9,053 | Ukraine | – | NAYA. Lambi combat-path stories. |
| 20 | [Army TV – Ukrainian military channel](https://www.youtube.com/channel/UCWRZ7gEgbry5FI2-46EX3jA) | Armed Forces media (Army TV) — brigade combat reports | OFFICIAL_UNIT | 1.24M | 174 | **0** | 2 | 0 | Ukraine | – | NAYA. UNITED24 jaisa: original unit ko credit do. |
| 21 | [Brandon Mitchell 🇺🇦](https://www.youtube.com/channel/UCAToOj_Ie3an5cSeDG2t6Mg) | Canadian volunteer combat medic (own GoPro) | OWN_FOOTAGE_CREATOR | 85K | 117 | **0** | 1 | 0 | Ukraine (Canadian volunteer) | – | NAYA. Creator hai: pehle permission. |

## Tier 3 — doosri jangen / doosri sides ke original sources (US-Afghanistan, Israel, Kraken old, journalist)

| # | Channel | Type | Origin (verified) | Subs | Checked | KEEP | MAYBE | KEEP median views | Side | Competitors use | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 22 | [Wisco Outdoors](https://www.youtube.com/channel/UCXpGyVIn_yDKgYS5rF0gD9w) | US veteran own Afghanistan helmet-cam | OWN_FOOTAGE_CREATOR | 4K | 61 | **6** | 4 | 7,149 | US/NATO | – | Apni footage; kuch hi combat videos. |
| 23 | [MarkJannGino](https://www.youtube.com/channel/UCipbDte6WqDIBcBej5B4h0w) | US soldier own Afghanistan deployment cam | OWN_FOOTAGE_CREATOR | 27K | 59 | **2** | 0 | 3,947,728 | US/NATO | – | Apni footage (5.5M / 2.3M views wali videos). |
| 24 | [Bryce Wilson](https://www.youtube.com/channel/UC0CyM4u7GkhT4-kLjv5H_sQ) | Photojournalist own Donbas 2015-16 footage | OWN_FOOTAGE_CREATOR | 9K | 8 | **0** | 0 | 0 |  | – | NAYA. Journalist (soldier nahi). |
| 25 | [Israel Defense Forces](https://www.youtube.com/channel/UCawNWlihdgaycQpO3zi-jYg) | Official Israel Defense Forces | OFFICIAL_UNIT | 1.51M | 300 | **2** | 2 | 2,390,580 | Israel | – | Helmet-cam sirf 2023-24. Hamas-filmed footage REJECT (policy). |
| 26 | [KRAKEN Special Unit](https://www.youtube.com/channel/UChbQ1EaiyN8mp5Nq4uSbktQ) | Official (Kraken old US channel, 2022 assaults) | OFFICIAL_UNIT | 14K | 7 | **0** | 0 | 0 |  | – | 7 videos, purani footage. |

## Tier 4 — FACELESS REPOST / aggregators / translators (footage ke owner NAHI — yahan se mat uthao, sirf original dhoondhne ke liye)

| # | Channel | Type | Origin (verified) | Subs | Checked | KEEP | MAYBE | KEEP median views | Side | Competitors use | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 27 | [Butusov Plus](https://www.youtube.com/channel/UCg7T647ROSeONOCHeNMBduQ) | Journalist channel (brigades ki footage repost) | OTHER | 1.30M | 300 | **3** | 6 | 903,730 | Ukraine | – | Owner nahi. Original brigade dhoondh kar wahan se lo. |
| 28 | [Военная сводка ](https://www.youtube.com/channel/UCvlpc-IgLBzIEk8Q_c3imAw) | AGGREGATOR — Russian-side Telegram reposts (koi unit credit nahi) | AGGREGATOR_REPOST | 573K | 242 | **59** | 15 | 93,423 | Russia, Ukraine | – | Faceless repost. Russian-side clip chahiye to original Telegram unit dhoondho. |
| 29 | [Новости сегодня Россия](https://www.youtube.com/channel/UCHndxvrF0jx4Me3tDkQLUPQ) | AGGREGATOR — Russian-side numbered compilations | AGGREGATOR_REPOST | 349K | 73 | **23** | 12 | 6,496 | Russia, Ukraine | – | Faceless repost, descriptions khaali. |
| 30 | [FaceTank](https://www.youtube.com/channel/UCQ49_FDLfcMxhkWFnRLE_Mw) | AGGREGATOR — Russian-side compilations | AGGREGATOR_REPOST | 0K | 53 | **0** | 0 | 0 |  | – | Faceless repost. |
| 31 | [FUNKER530 - Veteran Community & Combat Footage](https://www.youtube.com/channel/UC6xBhF4QYIPPF2_-ExZzd2w) | AGGREGATOR — US veteran community, duniya bhar ke clips repost | AGGREGATOR_REPOST | 2.39M | 300 | **79** | 26 | 1,970,019 | US/NATO, Ukraine | BATTLELOG-style compilations | Afghanistan/Iraq helmet-cam classics yahan hain lekin owner nahi. Original soldier/unit ya DVIDS dhoondho. |
| 32 | [WarLeaks - Military Blog](https://www.youtube.com/@WarLeaker) | AGGREGATOR (WarLeaks) — unit/Telegram footage repost | AGGREGATOR_REPOST | 2.86M | 610 | **68** | 34 | 973,082 | Ukraine, US/NATO | competitors isko credit nahi karte | Footage original unit ki hai (description mein link): wahan se lo, WarLeaks se nahi. |
| 33 | [Ukraine - Combat Footage Archive](https://www.youtube.com/channel/UCl988No4lV2A_OIBZgaVC4g) | AGGREGATOR archive (9,230 uploads, Telegram mirror) | AGGREGATOR_REPOST | 9K | 300 | **33** | 49 | 991 | Ukraine, Russia | – | Sirf original dhoondhne ke liye. |
| 34 | [War in Ukraine with English Subtitles](https://www.youtube.com/channel/UCRlDnXhnQTbk3H45S9mXrLA) | TRANSLATOR (EN subs on unit footage) | TRANSLATOR | 13K | 300 | **47** | 14 | 2,549 | Ukraine | – | Subtitles ke liye kaam ka, footage original unit se lo. |
| 35 | [COMBAT FOOTAGE ARCHIVE  ](https://www.youtube.com/channel/UChcoUeRRmT9gyx-WZjuS7Eg) | AGGREGATOR archive | AGGREGATOR_REPOST | 1K | 93 | **12** | 11 | 734 | Ukraine, Russia | – | Faceless repost. |

## Bahar — competitors / reaction / non-combat

| # | Channel | Type | Origin (verified) | Subs | Checked | KEEP | MAYBE | KEEP median views | Side | Competitors use | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 36 | [Civ Div](https://www.youtube.com/@CivDiv) | COMPETITOR — US veteran creator; recent uploads talking-head analysis | COMMENTARY_OR_REACTION | 1.50M | 300 | **32** | 17 | 810,121 | Ukraine | Civ Div khud (21M top) | Purani GoPro videos uski apni hain, lekin ye competitor/creator hai: permission ke baghair footage mat uthao. |
| 37 | [WILD Jaeger Veteran Adventures (WJVA)](https://www.youtube.com/channel/UChOYDBQA1R03JQtD5cAE-MA) | Veteran vlogs (hunting/benefits) — combat nahi | OTHER | 0K | 234 | **1** | 1 | 5,626 | US/NATO | – | Bahar. |
| 38 | [DifferentBreedTV](https://www.youtube.com/channel/UCna8nLou1FMDPSKL3gARWyg) | COMPETITOR — reaction (face-cam overlay on others' footage) | COMMENTARY_OR_REACTION | 47K | 300 | **1** | 1 | 11,568 | Ukraine | – | Bahar: source nahi. |
| 39 | [sinyor](https://www.youtube.com/@sinyor-tv) | COMPETITOR (= Sinyor Military) | COMMENTARY_OR_REACTION | 581K | 132 | **38** | 1 | 196,758 | Ukraine, Other | – | Bahar: re-edited commentary; footage ab3army/UNITED24/ILD ki. Original units use karo. |
| 40 | [Way to Victory](https://www.youtube.com/channel/UCyjVpQnyGFSCu5XCoUfIg8w) | TRANSLATOR/archive (1 video) | TRANSLATOR |  | 1 | **0** | 1 | 0 | Ukraine | – | Bahar. |

## Aur sources jo dekhne layak hain (abhi check nahi kiye)
- **47th Mechanized Brigade "Magura"**: Sinyor 3 videos (1.8M) + Cappy 3.1M is ki footage use karte hain. Official channel dhoondh kar isi filter se guzaro.
- 88 channels audit hue (34 purane + 54 NexLev similar): 24 competitors aur 25 non-combat/repost bahar. Poori list + evidence `sources/source_audit.csv`.
- 92nd Assault Bde, 93rd "Kholodnyi Yar", Da Vinci Wolves, HUR main channel (brothers-studio notes mein naam hain).
- Telegram-first units (Russian aur Ukrainian dono): YouTube par kam hain. Aggregators (Tier 4) ki descriptions mein original Telegram/unit link hota hai.

## Usool
- Footage hamesha **original unit** se lo (Tier 1-3). Aggregator / competitor se kabhi nahi.
- Description mein credit + link. Sinyor ki tarah title ke end mein `@handle` bhi chalta hai.
- Extremist-produced footage (Hamas/ISIS-filmed bodycam) kabhi nahi, chahe views kitne bhi hon.
