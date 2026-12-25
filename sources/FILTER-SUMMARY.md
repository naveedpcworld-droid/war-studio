# Filter summary — kaunsi videos rakhi, kaunsi bahar

Kul **104 channels, 51,299 videos** check hui. GoPro combat mili: **602 KEEP · 1003 CLIP · 426 MAYBE** (49,268 REJECT = interview/news/doc/drone/promo).

**Use-ready list `videos_usable.csv`: 1,589 videos** — 514 original channels se + 1075 re-upload channels se jinki asli unit description se trace ho gayi (credit + link saath).

In mein se **7,321 videos** (har POV/mixed candidate) ki **poori video** frame-by-frame check hui (ego lite browser, logged-in): 502 KEEP · 717 CLIP · 314 MAYBE · 5,788 REJECT.

## Kaise check kiya (title par bharosa nahi)
1. **Har video:** title + length + thumbnail → category (POV combat / mixed / drone / documentary / interview / soldier story / news / montage-promo / other). Saaf non-POV (interview, news, documentary, drone) yahin REJECT.
2. **Har POV / mixed candidate** → ego lite browser (YouTube logged-in) se watch page: views, date, subtitles + **poori video ke storyboard sheets** (start se end tak ~600 chhote frames + 4 bade frame-sheets).
3. **Strict commentary judge** (Stage C) har video par: POV share, combat share, interview/drone/graphics share, sabse lamba lagataar POV-combat hissa, face-cam/reaction overlay, burned subtitles → `commentary_score` 1-10.
   - **KEEP** = POV ≥55%, combat ≥45%, interviews ≤15%, score ≥7 (10-25 min commentary utha sakti hai).
   - **CLIP** = chhota (<5 min) strong POV combat clip — compilation (W06) / Shorts (W07) ke liye.
   - **MAYBE** = kaam ke hisse hain lekin doc/interview mix ya low-intensity — POV segments kaat ke.
   - **REJECT** = promo/training/non-combat, documentary/interview mix, drone-only, face-cam reaction, bohat chhota.
4. Har row mein `checked_by`, `commentary_score`, `pov_share`, `combat_share`, `longest_pov_run`, `channel_origin` aur `reason` likha hai. Videos ki files download nahi ki — sirf metadata aur frames.
5. Main ne random KEEP/REJECT ke frames khud dekh kar judge verify kiya.

**Files:** `videos_usable.csv` = SAB use-ready (original + traced) · `videos_keep.csv` = use-ready (sirf original sources) · `videos_maybe_cut_segments.csv` = segments kaatne wali · `videos_keep_from_aggregators.csv` = repost/competitor channels ki KEEP (original dhoondho) · `source_audit.csv` = channel origin evidence.

## Har channel

| Channel | Origin (audit) | Checked | Full-video checked | KEEP+CLIP | MAYBE | Avg score | Top views |
|---|---|---|---|---|---|---|---|
| Ukraine - Combat Footage Archive | AGGREGATOR_REPOST | 4200 | 1782 | **781** | 190 | 7.5 | 76,311 |
| FUNKER530 - Veteran Community & Combat Footage | AGGREGATOR_REPOST | 594 | 277 | **120** | 24 | 7.9 | 47,932,073 |
| WarLeaks - Military Blog | AGGREGATOR_REPOST | 610 | 203 | **79** | 24 | 7.7 | 71,839,596 |
| Военная сводка  | AGGREGATOR_REPOST | 242 | 139 | **66** | 8 | 8.2 | 707,253 |
| ССО України / SOF UA | OFFICIAL_UNIT | 530 | 137 | **55** | 9 | 7.4 | 685,280 |
| War in Ukraine with English Subtitles | TRANSLATOR | 364 | 115 | **51** | 11 | 8.5 | 82,092 |
| Третій армійський корпус | OFFICIAL_UNIT | 266 | 80 | **41** | 8 | 8.6 | 16,383,370 |
| sinyor | COMMENTARY_OR_REACTION | 132 | 56 | **38** | 1 | 8.2 | 3,591,220 |
| UNITED24 | OFFICIAL_UNIT | 568 | 62 | **36** | 3 | 7.8 | 3,987,767 |
| Civ Div | COMMENTARY_OR_REACTION | 524 | 168 | **34** | 18 | 8.1 | 21,492,901 |
| MILITARY CAMERAMAN | OWN_FOOTAGE_CREATOR | 727 | 135 | **29** | 27 | 8.0 | 859,399 |
| Новости сегодня Россия | AGGREGATOR_REPOST | 73 | 46 | **28** | 5 | 7.8 | 152,551 |
| АЗОВ | OFFICIAL_UNIT | 1151 | 57 | **23** | 2 | 8.5 | 6,026,281 |
| COMBAT FOOTAGE ARCHIVE   | AGGREGATOR_REPOST | 93 | 27 | **21** | 1 | 6.8 | 239,268 |
| 2-й механізований батальйон 3 ОШБр |  | 119 | 46 | **20** | 1 | 8.1 | 209,277 |
| AZOV | OFFICIAL_UNIT | 112 | 22 | **13** | 1 | 8.2 | 10,615,140 |
| Defence Intelligence of Ukraine |  | 1459 | 102 | **13** | 8 | 7.2 | 271,503 |
| 6 полк ССО "РЕЙНДЖЕРС" |  | 47 | 15 | **12** | 1 | 6.8 | 56,881 |
| Operational leadership |  | 56 | 19 | **11** | 5 | 7.5 | 2,803,281 |
| 28 ОМБр ім. Лицарів Зимового Походу |  | 94 | 27 | **9** | 3 | 7.6 | 267,283 |
| International Legion of DIU | OFFICIAL_UNIT | 86 | 15 | **8** | 1 | 7.8 | 2,516,719 |
| Nucking Futs Yuri |  | 34 | 13 | **8** | 2 | 9.1 | 3,502,040 |
| Об'єднана штурмова бригада Нацполіції «Лють» |  | 64 | 23 | **8** | 2 | 8.4 | 952,966 |
| KRAKEN¹⁶⁵⁴ · ПБС 3 Армійського Корпусу | OFFICIAL_UNIT | 115 | 21 | **7** | 2 | 7.9 | 1,076,207 |
| Wisco Outdoors | OWN_FOOTAGE_CREATOR | 61 | 20 | **7** | 3 | 8.1 | 690,958 |
| Butusov Plus | OTHER | 880 | 56 | **7** | 6 | 8.6 | 2,787,321 |
| Пресслужба ДПСУ |  | 3895 | 234 | **6** | 5 | 7.3 | 164,911 |
| The Kalinoŭski Regiment |  | 231 | 38 | **5** | 1 | 7.6 | 1,323,441 |
| Israel Defense Forces | OFFICIAL_UNIT | 1240 | 57 | **4** | 0 | 6.8 | 5,115,869 |
| Національна гвардія України | OFFICIAL_UNIT | 1178 | 192 | **4** | 3 | 7.8 | 372,618 |
| 93 бригада Холодний Яр |  | 603 | 58 | **4** | 2 | 7.2 | 220,524 |
| KalinouskiPolk |  | 31 | 15 | **4** | 1 | 8.5 | 2,112,137 |
| Центр спеціального призначення "Омега" НГУ |  | 62 | 24 | **4** | 1 | 8.0 | 111,751 |
| 14-та БрОП НГУ «Червона Калина» |  | 210 | 24 | **3** | 0 | 7.3 | 58,239 |
| Russian Volunteer Corps |  | 44 | 8 | **3** | 2 | 8.7 | 258,194 |
| «Freedom of Russia» Legion |  | 273 | 38 | **3** | 1 | 6.7 | 77,513 |
| MarkJannGino | OWN_FOOTAGE_CREATOR | 59 | 11 | **2** | 0 | 8.0 | 5,535,520 |
| 24 ОМБр імені короля Данила | OFFICIAL_UNIT | 114 | 23 | **2** | 1 | 9.0 | 543,021 |
| Northline International Group | OWN_FOOTAGE_CREATOR | 11 | 2 | **2** | 0 | 7.0 | 14,643 |
| Президентська бригада ім. Богдана Хмельницького | OFFICIAL_UNIT | 202 | 6 | **2** | 0 | 8.5 | 832,034 |
| Бригада РУБІЖ | OFFICIAL_UNIT | 304 | 34 | **2** | 3 | 8.5 | 2,541,461 |
| 80th Separate Air Assault Halytska Brigade | OFFICIAL_UNIT | 191 | 111 | **2** | 1 | 8.5 | 9,053 |
| 92 окрема штурмова бригада імені Івана Сірка  |  | 260 | 26 | **2** | 0 | 7.0 | 141,971 |
| Alexander Machiavelli |  | 29 | 11 | **2** | 3 | 8.0 | 19,013 |
| Heston Russell |  | 121 | 7 | **2** | 4 | 8.0 | 40,040 |
| Державна прикордонна служба України |  | 3818 | 273 | **2** | 1 | 6.0 | 7,603 |
| Степові Хижаки ·59 ОШБр БпС 9АК КСВ |  | 127 | 12 | **2** | 0 | 8.0 | 279,387 |
| Way to Victory | TRANSLATOR | 1 | 0 | **1** | 0 | 7.0 | 15 |
| MARKUS | OWN_FOOTAGE_CREATOR | 177 | 35 | **1** | 1 | 8.0 | 4,224,055 |
| WILD Jaeger Veteran Adventures (WJVA) | OTHER | 234 | 19 | **1** | 1 | 7.0 | 5,626 |
| KRAKEN Special Unit | OFFICIAL_UNIT | 7 | 1 | **1** | 1 | 7.0 | 53,620 |
| DifferentBreedTV | COMMENTARY_OR_REACTION | 300 | 224 | **1** | 0 | 8.0 | 11,568 |
| ХАРТІЯ |  | 219 | 35 | **1** | 0 | 8.0 | 56,967 |
| 40 окрема бригада морської піхоти |  | 211 | 7 | **1** | 0 | 8.0 | 56,250 |
| Перша Президентська бригада НГУ «Буревій» |  | 148 | 8 | **1** | 0 | 7.0 | 75,715 |
| 66 окрема механізована бригада |  | 50 | 13 | **1** | 1 | 9.0 | 45,386 |
| ГУР МОУ ХИМЕРА |  | 23 | 9 | **1** | 0 | 7.0 | 19,445 |
| Launglone People Defence Force |  | 188 | 37 | **1** | 0 | 8.0 | 366 |
| K-2 |  | 286 | 21 | **1** | 1 | 8.0 | 198,126 |
| 10 гірсько - штурмова бригада Едельвейс |  | 250 | 31 | **1** | 0 | 7.0 | 41,189 |
| 63rd Mechanized Brigade |  | 132 | 12 | **1** | 0 | 8.0 | 51,039 |
| 71st Airmobile Brigade |  | 248 | 12 | **1** | 0 | 7.0 | 928 |
| «Артан». Спецпідрозділ ГУР МО України |  | 98 | 24 | **1** | 0 | 8.0 | 366 |
| 33 ОМБр імені Дмитра «Байди» Вишневецького |  | 71 | 8 | **1** | 0 | 8.0 | 47,074 |
| Стрілецький батальйон 33 ОШП |  | 51 | 14 | **1** | 0 | 7.0 | 9 |
| International Legionnaires · Ukraine | OFFICIAL_UNIT | 59 | 16 | **0** | 10 |  | 0 |
| ЛУГАНСЬКИЙ ПРИКОРДОННИЙ ЗАГІН | OFFICIAL_UNIT | 270 | 35 | **0** | 2 |  | 0 |
| FaceTank | AGGREGATOR_REPOST | 53 | 44 | **0** | 0 |  | 0 |
| 155th | OFFICIAL_UNIT | 22 | 6 | **0** | 1 |  | 0 |
| Army TV – Ukrainian military channel | OFFICIAL_UNIT | 15956 | 1115 | **0** | 3 |  | 0 |
| 95 окрема десантно-штурмова Поліська бригада | OFFICIAL_UNIT | 208 | 98 | **0** | 0 |  | 0 |
| Bryce Wilson | OWN_FOOTAGE_CREATOR | 9 | 8 | **0** | 0 |  | 0 |
| Brandon Mitchell 🇺🇦 | OWN_FOOTAGE_CREATOR | 305 | 171 | **0** | 1 |  | 0 |
| 110 ОМБр імені генерал-хорунжого Марка Безручка |  | 164 | 8 | **0** | 2 |  | 0 |
| СКЕЛЯ 425 |  | 192 | 23 | **0** | 0 |  | 0 |
| Бригада "Гарт" |  | 305 | 12 | **0** | 0 |  | 0 |
| 155 окрема механізована бригада |  | 100 | 8 | **0** | 0 |  | 0 |
| Батальйон БРАТСТВО |  | 95 | 26 | **0** | 0 |  | 0 |
| Бригада «Форпост» |  | 149 | 6 | **0** | 1 |  | 0 |
| 225 ОШП |  | 190 | 27 | **0** | 0 |  | 0 |
| 60th Separate Mechanized Brigade |  | 286 | 12 | **0** | 0 |  | 0 |
| Штурмовий батальйон "MOРOK" 225-го ОШП |  | 31 | 3 | **0** | 0 |  | 0 |
| 35 бригада морської піхоти |  | 122 | 16 | **0** | 0 |  | 0 |
| 141 окрема механізована бригада |  | 161 | 12 | **0** | 1 |  | 0 |
| 36 ОБрМП |  | 378 | 41 | **0** | 0 |  | 0 |
| «Любарт» 20та бригада оперативного призначення НГУ |  | 35 | 10 | **0** | 0 |  | 0 |
| 1-ий Штурм подкаст  |  | 30 | 5 | **0** | 1 |  | 0 |
| 1 ШТУРМОВИЙ БАТАЛЬЙОН 92 ОШБр |  | 50 | 6 | **0** | 0 |  | 0 |
| Карпатська Січ |  | 34 | 8 | **0** | 0 |  | 0 |
| 41 separate mechanized brigades |  | 178 | 9 | **0** | 0 |  | 0 |
| 67 ОМБр |  | 159 | 19 | **0** | 0 |  | 0 |
| 23 ШТУРМОВИЙ ПОЛК РУГ 23 REGIMIENTO DE ASALTO RUG |  | 15 | 2 | **0** | 1 |  | 0 |
| Doomer  |  | 9 | 8 | **0** | 2 |  | 0 |
| Десантно-штурмові війська ЗС України |  | 475 | 36 | **0** | 0 |  | 0 |
| 152 окрема єгерська бригада імені Симона Петлюри |  | 121 | 7 | **0** | 0 |  | 0 |
| 68 окрема аеромобільна бригада ім. Олекси Довбуша |  | 168 | 25 | **0** | 0 |  | 0 |
| 115 окрема механізована бригада ЗСУ |  | 256 | 24 | **0** | 0 |  | 0 |
| 204 Battalion TDF AFU |  | 46 | 5 | **0** | 0 |  | 0 |
| International Legion for Defenсe of Ukraine |  | 90 | 5 | **0** | 1 |  | 0 |
| 65th Brigade "Velyky Lug" |  | 59 | 3 | **0** | 0 |  | 0 |
| 5 окрема штурмова Київська бригада |  | 303 | 11 | **0** | 0 |  | 0 |
| 1 ОШП |  | 157 | 8 | **0** | 0 |  | 0 |
|  253 ОШП Арей  |  | 226 | 29 | **0** | 0 |  | 0 |
| Eastern operational territorial formation  |  | 935 | 37 | **0** | 0 |  | 0 |

## Top 25 KEEP — sirf original sources (commentary score, phir views)

- **10/10** · [WITHOUT EDITING: fighters of the 3rd OShBr storm the Wagners in Bakhmut](https://www.youtube.com/watch?v=UXM3HjCuP7E) · Третій армійський корпус · 9,253,662 views · 15:28 · 2023-01-31 · EN subs: yes · _Continuous, uncut first-person bodycam footage of intense trench fighting and clearing near Bakhmut without interviews or graphics._
- **10/10** · [Azov storms and clears enemy positions. Destruction of occupiers from the first person [+ENG subs]](https://www.youtube.com/watch?v=PvolEEFTkYo) · АЗОВ · 5,259,087 views · 16:41 · 2024-07-15 · EN subs: yes · _Continuous, high-intensity raw helmet camera footage of Azov infantry clearing Russian trenches and bunkers at close range._
- **10/10** · [original AMMO! AT-4](https://www.youtube.com/watch?v=LdZ3VdXl-Lc) · Nucking Futs Yuri · 3,502,040 views · 5:35 · 2022-09-08 · EN subs: auto · _Intense, continuous raw helmet-cam combat footage of a vehicle-mounted gunner firing a .50 cal and AT-4 launcher._
- **10/10** · [Raw combat footage. Behind enemy lines ran into 2 BMP-2](https://www.youtube.com/watch?v=YrwexTh0joA) · Nucking Futs Yuri · 30,844 views · 6:13 · 2025-07-25 · EN subs: no · _Continuous first-person gunner POV from a Humvee turret engaging enemy vehicles and positions with intense heavy weapon fire._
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
- **9/10** · [Frontline breakthrough: how the 3rd Brigade launched an offensive in Kharkiv region](https://www.youtube.com/watch?v=6ls-t67iazU) · Третій армійський корпус · 3,332,393 views · 16:57 · 2024-08-31 · EN subs: ? · _YouTube age-restricted / graphic (limited ads, blur needed) — All frames show intense first-person helmet cam footage of trench assaults and_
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
