# Filter summary — kaunsi videos rakhi, kaunsi bahar

Kul **8,757 videos** check hui. Result: **599 KEEP · 291 MAYBE · 7,867 REJECT**.

In mein se **2,373 videos** (har POV/mixed candidate) ki **poori video** frame-by-frame check hui (ego lite browser, logged-in): 599 KEEP · 204 MAYBE · 1570 REJECT.

## Kaise check kiya (title par bharosa nahi)
1. **Har video:** title + length + thumbnail → category (POV combat / mixed / drone / documentary / interview / soldier story / news / montage-promo / other). Saaf non-POV (interview, news, documentary, drone) yahin REJECT.
2. **Har POV / mixed candidate** → ego lite browser (YouTube logged-in) se watch page: views, date, subtitles + **poori video ke storyboard sheets** (start se end tak ~600 chhote frames + 4 bade frame-sheets).
3. **Strict commentary judge** (Stage C) har video par: POV share, combat share, interview/drone/graphics share, sabse lamba lagataar POV-combat hissa, face-cam/reaction overlay, burned subtitles → `commentary_score` 1-10.
   - **KEEP** = POV ≥55%, combat ≥45%, interviews ≤15%, score ≥7 (10-25 min commentary utha sakti hai).
   - **MAYBE** = kaam ke hisse hain lekin mix, ya chhota strong clip (multi-clip compilation ke liye).
   - **REJECT** = promo/training/non-combat, documentary/interview mix, drone-only, face-cam reaction, bohat chhota.
4. Har row mein `checked_by`, `commentary_score`, `pov_share`, `combat_share`, `longest_pov_run`, `channel_origin` aur `reason` likha hai. Videos ki files download nahi ki — sirf metadata aur frames.
5. Main ne random KEEP/REJECT ke frames khud dekh kar judge verify kiya.

**Files:** `videos_keep.csv` = use-ready (sirf original sources) · `videos_maybe_cut_segments.csv` = segments kaatne wali · `videos_keep_from_aggregators.csv` = repost/competitor channels ki KEEP (original dhoondho) · `source_audit.csv` = channel origin evidence.

## Har channel

| Channel | Origin (audit) | Checked | Full-video checked | KEEP | MAYBE | Avg KEEP score | Top KEEP views |
|---|---|---|---|---|---|---|---|
| FUNKER530 - Veteran Community & Combat Footage | AGGREGATOR_REPOST | 300 | 136 | **79** | 26 | 8.4 | 47,932,073 |
| WarLeaks - Military Blog | AGGREGATOR_REPOST | 610 | 181 | **68** | 34 | 8.0 | 71,839,596 |
| Военная сводка  | AGGREGATOR_REPOST | 242 | 133 | **59** | 15 | 8.2 | 707,253 |
| War in Ukraine with English Subtitles | TRANSLATOR | 300 | 85 | **47** | 14 | 8.5 | 82,092 |
| ССО України / SOF UA | OFFICIAL_UNIT | 300 | 93 | **43** | 16 | 7.7 | 685,280 |
| sinyor | COMMENTARY_OR_REACTION | 132 | 56 | **38** | 1 | 8.2 | 3,591,220 |
| Третій армійський корпус | OFFICIAL_UNIT | 266 | 63 | **35** | 14 | 8.6 | 16,383,370 |
| UNITED24 | OFFICIAL_UNIT | 568 | 62 | **33** | 6 | 7.9 | 3,987,767 |
| Ukraine - Combat Footage Archive | AGGREGATOR_REPOST | 300 | 101 | **33** | 49 | 7.8 | 22,408 |
| Civ Div | COMMENTARY_OR_REACTION | 300 | 121 | **32** | 17 | 8.1 | 21,492,901 |
| MILITARY CAMERAMAN | OWN_FOOTAGE_CREATOR | 727 | 123 | **28** | 28 | 8.0 | 859,399 |
| Новости сегодня Россия | AGGREGATOR_REPOST | 73 | 43 | **23** | 12 | 8.0 | 152,551 |
| АЗОВ | OFFICIAL_UNIT | 1151 | 57 | **21** | 3 | 8.6 | 6,026,281 |
| COMBAT FOOTAGE ARCHIVE   | AGGREGATOR_REPOST | 93 | 25 | **12** | 11 | 7.8 | 38,200 |
| AZOV | OFFICIAL_UNIT | 112 | 22 | **11** | 3 | 8.2 | 10,615,140 |
| KRAKEN¹⁶⁵⁴ · ПБС 3 Армійського Корпусу | OFFICIAL_UNIT | 115 | 17 | **6** | 2 | 7.8 | 1,076,207 |
| Wisco Outdoors | OWN_FOOTAGE_CREATOR | 61 | 15 | **6** | 4 | 8.2 | 690,958 |
| International Legion of DIU | OFFICIAL_UNIT | 86 | 11 | **6** | 3 | 8.0 | 2,516,719 |
| Butusov Plus | OTHER | 300 | 22 | **3** | 6 | 9.0 | 2,787,321 |
| Israel Defense Forces | OFFICIAL_UNIT | 300 | 10 | **2** | 2 | 7.5 | 3,738,811 |
| MarkJannGino | OWN_FOOTAGE_CREATOR | 59 | 6 | **2** | 0 | 8.0 | 5,535,520 |
| Президентська бригада ім. Богдана Хмельницького | OFFICIAL_UNIT | 202 | 5 | **2** | 0 | 8.5 | 832,034 |
| Бригада РУБІЖ | OFFICIAL_UNIT | 300 | 25 | **2** | 3 | 8.5 | 2,541,461 |
| Національна гвардія України | OFFICIAL_UNIT | 121 | 121 | **2** | 0 | 8.5 | 372,618 |
| MARKUS | OWN_FOOTAGE_CREATOR | 177 | 3 | **1** | 1 | 8.0 | 4,224,055 |
| 24 ОМБр імені короля Данила | OFFICIAL_UNIT | 114 | 15 | **1** | 1 | 9.0 | 543,021 |
| WILD Jaeger Veteran Adventures (WJVA) | OTHER | 234 | 13 | **1** | 1 | 7.0 | 5,626 |
| Northline International Group | OWN_FOOTAGE_CREATOR | 11 | 2 | **1** | 1 | 9.0 | 14,643 |
| DifferentBreedTV | COMMENTARY_OR_REACTION | 300 | 224 | **1** | 1 | 8.0 | 11,568 |
| 80th Separate Air Assault Halytska Brigade | OFFICIAL_UNIT | 97 | 97 | **1** | 0 | 9.0 | 9,053 |
| International Legionnaires · Ukraine | OFFICIAL_UNIT | 59 | 16 | **0** | 10 |  | 0 |
| Way to Victory | TRANSLATOR | 1 | 0 | **0** | 1 |  | 0 |
| ЛУГАНСЬКИЙ ПРИКОРДОННИЙ ЗАГІН | OFFICIAL_UNIT | 270 | 25 | **0** | 2 |  | 0 |
| FaceTank | AGGREGATOR_REPOST | 53 | 44 | **0** | 0 |  | 0 |
| 155th | OFFICIAL_UNIT | 22 | 6 | **0** | 1 |  | 0 |
| KRAKEN Special Unit | OFFICIAL_UNIT | 7 | 1 | **0** | 0 |  | 0 |
| Army TV – Ukrainian military channel | OFFICIAL_UNIT | 174 | 174 | **0** | 2 |  | 0 |
| 95 окрема десантно-штурмова Поліська бригада | OFFICIAL_UNIT | 95 | 95 | **0** | 0 |  | 0 |
| Bryce Wilson | OWN_FOOTAGE_CREATOR | 8 | 8 | **0** | 0 |  | 0 |
| Brandon Mitchell 🇺🇦 | OWN_FOOTAGE_CREATOR | 117 | 117 | **0** | 1 |  | 0 |

## Top 25 KEEP — sirf original sources (commentary score, phir views)

- **10/10** · [WITHOUT EDITING: fighters of the 3rd OShBr storm the Wagners in Bakhmut](https://www.youtube.com/watch?v=UXM3HjCuP7E) · Третій армійський корпус · 9,253,662 views · 15:28 · 2023-01-31 · EN subs: yes · _Continuous, uncut first-person bodycam footage of intense trench fighting and clearing near Bakhmut without interviews or graphics._
- **10/10** · [Azov storms and clears enemy positions. Destruction of occupiers from the first person [+ENG subs]](https://www.youtube.com/watch?v=PvolEEFTkYo) · АЗОВ · 5,259,087 views · 16:41 · 2024-07-15 · EN subs: yes · _Continuous, high-intensity raw helmet camera footage of Azov infantry clearing Russian trenches and bunkers at close range._
- **9/10** · [Last phase of 2023 offensive: fierce fighting by the 3rd Brigade on the way to liberating Andriivka](https://www.youtube.com/watch?v=7ZyhOLdsPcE) · Третій армійський корпус · 16,383,370 views · 42:39 · 2024-02-04 · EN subs: yes · _Extensive authentic helmet cam footage of 3rd Assault Brigade trench fighting, treeline assaults, and ruins clearing with zero interviews._
- **9/10** · [Face to face with the enemy: trench battles of the 3rd SAB for the "road of life" to Bakhmut](https://www.youtube.com/watch?v=-LulaA-U7-M) · Третій армійський корпус · 11,649,649 views · 27:33 · 2023-05-28 · EN subs: yes · _Extensive raw first-person trench assault combat footage by 3rd Assault Brigade near Bakhmut with occasional drone overview shots._
- **9/10** · [The battle on GoPro: how the Third Assault Brigade defeated the russian 72nd brigade near Bakhmut](https://www.youtube.com/watch?v=M74HD_hI45A) · Третій армійський корпус · 8,959,765 views · 20:55 · 2023-06-09 · EN subs: yes · _Extensive, high-intensity first-person GoPro combat footage clearing trenches and treelines near Bakhmut with minimal cutaways to overhead d_
- **9/10** · ["Contact! I'm Hit!": wounded Third Corps fighters stop an enemy infiltration · GoPro](https://www.youtube.com/watch?v=8INlb75bw1c) · Третій армійський корпус · 5,927,213 views · 19:52 · 2026-07-15 · EN subs: yes · _Continuous raw GoPro POV of forest, dugout, and house clearing in real combat; no interviews or burned subtitles._
- **9/10** · [The third contact is successful! Destruction of f*ckers who tried to move positions of 3-rd Brigade](https://www.youtube.com/watch?v=wXTl1wYoSSo) · Третій армійський корпус · 5,470,777 views · 12:38 · 2025-02-04 · EN subs: yes · _Continuous high-intensity first-person trench assault, shooting, grenade throwing, and clearing enemy dugouts with minimal graphic interrupt_
- **9/10** · [GoPro unfiltered: the elimination of the russian vdv troops in the trenches near Bakhmut](https://www.youtube.com/watch?v=RA6zyFwpGZw) · Третій армійський корпус · 5,467,444 views · 19:09 · 2023-05-05 · EN subs: yes · _Continuous uncut helmet-cam footage of an infantry assault with armor support across fields and trench line clearing._
- **9/10** · [Hell after the assault: fighters of 3rd brigade are entrenched in positions under heavy enemy fire](https://www.youtube.com/watch?v=fgcdQmCbz-I) · Третій армійський корпус · 5,367,166 views · 14:41 · 2023-12-02 · EN subs: yes · _Continuous raw first-person GoPro footage of Ukrainian soldiers pinned down and defending trenches under heavy incoming artillery._
- **9/10** · [Azov infantry in trenches recaptured after the assault. Challenging holding of positions [ENG subs]](https://www.youtube.com/watch?v=efod-pa2xIE) · АЗОВ · 5,170,123 views · 17:24 · 2024-06-09 · EN subs: yes · _Continuous authentic helmet-cam footage of Azov infantry holding trenches under fire and repelling counterattacks in Serebryansky forest._
- **9/10** · [At the Wagner positions in Bakhmut: four days on the front line with the Ukrainian soldiers](https://www.youtube.com/watch?v=JHHVuxGoAbc) · Третій армійський корпус · 5,126,720 views · 14:15 · 2023-02-14 · EN subs: yes · _Extensive raw helmet-cam trench assault, defense under fire, and casualty evacuation with minimal drone cutaways and zero interviews._
- **9/10** · [Assault in the forests of Kreminna. Azov clears enemy positions [ENG SUBS]](https://www.youtube.com/watch?v=SI6rAHtDGtc) · АЗОВ · 3,333,622 views · 16:42 · 2024-02-07 · EN subs: yes · _Extensive, high-intensity first-person bodycam footage of a winter forest assault and trench clearing, supported by synchronized drone views_
- **9/10** · [Offensive on the eastern front: Third assault force attacks AHMAT and 72nd Russian brigade](https://www.youtube.com/watch?v=oRAZD87lnAw) · Третій армійський корпус · 3,252,069 views · 10:33 · 2023-08-27 · EN subs: no · _Continuous high-intensity helmet cam footage showing IFV insertion and brutal trench fighting in destroyed treelines._
- **9/10** · ["The Russians won't surrender? Okay" - the 3rd OSB reconnaissance units eliminated the DRG in the...](https://www.youtube.com/watch?v=xssArMvJbd4) · Третій армійський корпус · 3,210,440 views · 10:36 · 2025-10-16 · EN subs: yes · _Continuous first-person helmet cam showing 3rd Assault Brigade clearing ruined buildings, basements, and woodlands under active combat condi_
- **9/10** · [GoPro footage of the Third Assault Brigade's clearing of enemy positions: — Time to act!](https://www.youtube.com/watch?v=jMhEicQxNWA) · Третій армійський корпус · 2,958,690 views · 12:21 · 2025-04-22 · EN subs: yes · _Continuous first-person helmet-cam footage of 3rd Assault Brigade clearing trenches and tree lines under heavy fog._
- **9/10** · [The Third Assault Brigade's entry into Avdiivka: a raid into the occupied areas](https://www.youtube.com/watch?v=jSUlzE1PjZA) · Третій армійський корпус · 2,760,151 views · 13:12 · 2024-02-18 · EN subs: yes · _Extensive, high-intensity first-person helmet cam showing urban assault, building clearings, vehicle transport, and real firefights in Avdii_
- **9/10** · [Battle with the commander's GoPro: soldiers of the Third Assault Brigade capture enemy positions](https://www.youtube.com/watch?v=bfP7IR4yufg) · Третій армійський корпус · 2,680,384 views · 10:16 · 2023-11-18 · EN subs: no · _Continuous, high-intensity first-person GoPro combat footage showing 3rd Assault Brigade clearing trenches and tree lines under heavy fire._
- **9/10** · [ВИДАЛИ СЕБЕ ЗА РУZНЮ! Зачистка на ПОКРОВСЬКУ!](https://www.youtube.com/watch?v=e-UNY_0ecyQ) · Бригада РУБІЖ · 2,541,461 views · 10:34 · 2025-08-03 · EN subs: no · _Continuous raw helmet-cam footage of Ukrainian soldiers clearing village buildings and engaging enemy forces in the Pokrovsk sector._
- **9/10** · [Battle of Severodonetsk - International Legion / FSG Alpha - 8 Hour Firefight (06/08/22)](https://www.youtube.com/watch?v=_AjnWfkEvV8) · International Legion of DIU · 2,516,719 views · 20:00 · 2022-10-27 · EN subs: auto · _Extensive authentic first-person urban combat footage showing house clearing, taking cover under heavy fire, and sustained firefights in Sev_
- **9/10** · ["WHY DID YOU SHOOT AT ME?" – Gunfight and Interrogation of a Captured Occupier Near Toretsk [ENG]](https://www.youtube.com/watch?v=yz0ybrSy_TM) · АЗОВ · 2,449,191 views · 7:36 · 2025-02-27 · EN subs: yes · _High-intensity raw helmet-cam footage of Azov soldiers clearing a ruined building, engaging in firefight, capturing, and evacuating a POW._
- **9/10** · [‘COME OUT UNARMED AND HANDS UP.’ Azov Recon Platoon Conducts Sweep in the Toretsk Sector](https://www.youtube.com/watch?v=q7OMI5LPhCI) · АЗОВ · 2,446,024 views · 16:06 · 2025-09-10 · EN subs: yes · _Continuous high-intensity helmet-cam footage of Azov infantry clearing destroyed houses, basements, and capturing prisoners with minimal tal_
- **9/10** · [Avdiivka. Female Ukrainian combat medic fires back as Russian tanks attack trench](https://www.youtube.com/watch?v=wMYnzJoiYAA) · UNITED24 · 2,430,944 views · 5:15 · 2023-12-08 · EN subs: no · _Continuous authentic helmet-cam footage of trench defense, intense incoming fire, treating wounded, and frantic armored evacuation._
- **9/10** · [Trench warfare. First Person Shooter. 🇺🇦 Azov Brigade storm Russian trenches. Serebryansky Forest](https://www.youtube.com/watch?v=jXU17tOxY2c) · UNITED24 · 2,274,860 views · 7:26 · 2024-07-23 · EN subs: no · _Continuous, high-intensity first-person bodycam footage of Azov soldiers assaulting and clearing Russian trenches in a dense forest._
- **9/10** · ["Sho*t anyone who runs": GoPro footage of Third Corps recon clearing enemy position](https://www.youtube.com/watch?v=iFh0-2rvlg0) · Третій армійський корпус · 2,109,262 views · 13:41 · 2026-03-31 · EN subs: yes · _Continuous raw helmet-cam combat footage of infantry clearing buildings and rural positions under active fire with no interview interruption_
- **9/10** · [Frontline Reality: Azov Brigade Under Heavy Fire in Turetsk](https://www.youtube.com/watch?v=VwsRoiYtQ3o) · UNITED24 · 2,040,165 views · 32:01 · 2025-07-23 · EN subs: no · _Extensive authentic bodycam/helmet cam combat footage featuring Azov assaults, room clearing, artillery strikes, and handling prisoners unde_
