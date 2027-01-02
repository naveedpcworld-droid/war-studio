import json,csv,os,collections
W=os.environ.get('WORK','work')+'/'
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','sources')+'/'
S={s['key']:s for s in json.load(open(W+'channel_stats.json'))}
import sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from allio import load_all
R=load_all()
subs={}
for f in ['sim_ab3army','sim_sinyor','sim_civdiv','sim_ild','sim_san','sim_bia']:
    for l in open(W+f+'.jsonl'):
        o=json.loads(l)
        if o['id']: subs[o['id']]=o['subs']
# key: (tier, rank, type, handle, competitor usage, note)
M={
 'src_ab3army':(1,1,'Official unit (3rd Army Corps / 3rd Assault Bde)','@ab3army','Sinyor 19 videos (11.4M views), Brothers In Arms 2.7M, Cappy 1.25M, San English (watermark seen), Eye on the Line','Sabse best. Human EN subtitles, raw GoPro, 2-3M median.'),
 'src_UNITED24media':(1,2,'Ukrainian state media (GoPro compilations from brigades)','@UNITED24media','Sinyor 6 videos (10.4M; 7.2M top), Sinyor credits @UNITED24 in titles','English. "GoPro Combat Footage from the Frontline" series. Documentaries reject.'),
 'src_ILDUkraine':(1,3,'Official (International Legion) — long combat docs, English audio','@ILDUkraine','Sinyor 5 (7.2M; "28 Minutes of Hell" 3.5M), Cappy 4 (5.5M), San English 2','Foreign-volunteer angle, English audio. Videos doc+interview mix hain: MAYBE wali videos mein lambe POV combat segments hain, unhein kaat kar use karo (Sinyor/Cappy yahi karte hain).'),
 'src_AZOV_EN':(1,4,'Official English channel, 1st Corps Azov','UCOUOyPGMp0R9b3smn0EkUbw','Sinyor 6 (0.9M), Brothers In Arms 435K, Cappy 1.0M','EN subs. "POV: Azov Recon…" series. Azov International = foreigners angle.'),
 'src_AZOVmedia':(1,5,'Official Ukrainian channel, 1st Corps Azov','@AZOVmedia','Same unit as above; ICTV reposts get 3.7M','1,151 videos, zyada tar news/interviews; KEEP wali POV videos 1.7M median.'),
 'new_SSOUkraine':(1,6,'Official Special Operations Forces','UCkvDofoCa152WCbkns4Pkpw','Cappy 3 (2.2M)','zyada tar chhote (1-5 min) raids. Compilations ke liye best.'),
 'new_KRAKEN1654':(1,7,'Official (Kraken unit, 3rd Corps)','UC_UzTS9eRKb99eEj2QoWzLA','War Vault 2.1M (Kraken GoPro), Cappy 2 (1.6M)','EN subs, kam lekin strong KEEP.'),
 'new_ILegionDIU':(1,8,'Official (International Legion of DIU/HUR), English audio','UCTJXgFXmb3weMHue29n0MgA','Combat Veteran News 346K ("DIU clearing"), Oleg Reacts','Foreigner angle; "Med Team Alpha" 518K.'),
 'new_MarkusUA':(2, 17, 'Ukrainian officer creator (own footage) — Valerii Markus', '@MarkusUA', 'Sinyor 1.2M "The Most Intense Ukrainian Raid Ever Recorded"', 'Zyada tar vlogs; asli combat kam. Credit zaroor.'),
 'src_MILITARY_CAMERAMAN':(2,10,'Ukrainian military cameraman (own POV, 2014-2026)','UCRlIySOf9RBvCy12Xjt03rQ','koi credit nahi mila','views kam (median 48K). Untapped footage, 4K POV, bilingual titles.'),
 'new_RubizhBde':(2,11,'Official (Rubizh Brigade, National Guard)','UC2rN1oHNTRGbUB-v5AR1bPg','–','Zyada drone; .'),
 'new_PresidentialBde':(2,12,'Official (Presidential Brigade)','UCE8YlydF46TR_FoiyP_o4rQ','–','2.9M GoPro assault (2023), baqi interviews.'),
 'new_24thBde':(2,13,'Official (24th Mech Bde)','UCDmjCfvcFzcnWQXA7F7R4cA','–','.'),
 'new_155thBde':(2,14,'Official (155th Mech Bde)','UCVNrSGvsvqD0wYd_sAIDLZQ','–','EN subs, naya ("Kill Zone POV" 265K). 1 MAYBE.'),
 'new_PomstaBorderGuard':(2,15,'Official (Luhansk border guard "Pomsta")','UCnX8SD1_hYRBj8yzx_F7xMQ','–','Zyada drone; 5 MAYBE.'),
 'new_Northline':(2, 16, 'Foreign volunteers group (own footage)', 'UC4zwmkEUOynCy0RH4SqNuqQ', '–', 'English audio; village clearing.'),
 'new_CivDivOwnGoPro':(5, 32, 'COMPETITOR — US veteran creator; recent uploads talking-head analysis', '@CivDiv', 'Civ Div khud (21M top)', 'Purani GoPro videos uski apni hain, lekin ye competitor/creator hai: permission ke baghair footage mat uthao.'),
 'new_ButusovPlus':(4, 27, 'Journalist channel (brigades ki footage repost)', 'UCg7T647ROSeONOCHeNMBduQ', '–', 'Owner nahi. Original brigade dhoondh kar wahan se lo.'),
 'new_VoennayaSvodka':(4, 28, 'AGGREGATOR — Russian-side Telegram reposts (koi unit credit nahi)', 'UCvlpc-IgLBzIEk8Q_c3imAw', '–', 'Faceless repost. Russian-side clip chahiye to original Telegram unit dhoondho.'),
 'new_NovostiSegodnyaRossiya':(4, 29, 'AGGREGATOR — Russian-side numbered compilations', 'UCHndxvrF0jx4Me3tDkQLUPQ', '–', 'Faceless repost, descriptions khaali.'),
 'new_FaceTank':(4, 30, 'AGGREGATOR — Russian-side compilations', 'UCQ49_FDLfcMxhkWFnRLE_Mw', '–', 'Faceless repost.'),
 'new_FUNKER530':(4, 31, 'AGGREGATOR — US veteran community, duniya bhar ke clips repost', 'UC6xBhF4QYIPPF2_-ExZzd2w', 'BATTLELOG-style compilations', 'Afghanistan/Iraq helmet-cam classics yahan hain lekin owner nahi. Original soldier/unit ya DVIDS dhoondho.'),
 'new_WiscoOutdoors':(3, 22, 'US veteran own Afghanistan helmet-cam', 'UCXpGyVIn_yDKgYS5rF0gD9w', '–', 'Apni footage; kuch hi combat videos.'),
 'new_WILDJaeger':(5, 36, 'Veteran vlogs (hunting/benefits) — combat nahi', 'UChOYDBQA1R03JQtD5cAE-MA', '–', 'Bahar.'),
 'new_MarkJannGino':(3, 23, 'US soldier own Afghanistan deployment cam', 'UCipbDte6WqDIBcBej5B4h0w', '–', 'Apni footage (5.5M / 2.3M views wali videos).'),
 'new_IDF':(3, 25, 'Official Israel Defense Forces', 'UCawNWlihdgaycQpO3zi-jYg', '–', 'Helmet-cam sirf 2023-24. Hamas-filmed footage REJECT (policy).'),
 'src_WarLeaker':(4, 32, 'AGGREGATOR (WarLeaks) — unit/Telegram footage repost', '@WarLeaker', 'competitors isko credit nahi karte', 'Footage original unit ki hai (description mein link): wahan se lo, WarLeaks se nahi.'),
 'new_UACombatArchive':(4, 33, 'AGGREGATOR archive (9,230 uploads, Telegram mirror)', 'UCl988No4lV2A_OIBZgaVC4g', '–', 'Sirf original dhoondhne ke liye.'),
 'new_WarInUkraineEnSubs':(4, 34, 'TRANSLATOR (EN subs on unit footage)', 'UCRlDnXhnQTbk3H45S9mXrLA', '–', 'Subtitles ke liye kaam ka, footage original unit se lo.'),
 'new_COMBATFOOTAGEARCHIVE':(4, 35, 'AGGREGATOR archive', 'UChcoUeRRmT9gyx-WZjuS7Eg', '–', 'Faceless repost.'),
 'new_DifferentBreedTV':(5, 37, "COMPETITOR — reaction (face-cam overlay on others' footage)", 'UCna8nLou1FMDPSKL3gARWyg', '–', 'Bahar: source nahi.'),
 'src_sinyor-tv':(5, 38, 'COMPETITOR (= Sinyor Military)', '@sinyor-tv', '–', 'Bahar: re-edited commentary; footage ab3army/UNITED24/ILD ki. Original units use karo.'),
 'new_KRAKENSpecialUnit':(3, 26, 'Official (Kraken old US channel, 2022 assaults)', 'UChbQ1EaiyN8mp5Nq4uSbktQ', '–', '7 videos, purani footage.'),
 'new_WayToVictory':(5, 39, 'TRANSLATOR/archive (1 video)', 'UCyjVpQnyGFSCu5XCoUfIg8w', '–', 'Bahar.'),
 'add_NationalGuardUA':(1,10,'Official National Guard of Ukraine — content CC BY 4.0','UCftsubDkv2usUTqQIODP66A','–','NAYA. CC BY 4.0 license = credit ke saath legally use.'),
 'add_95thAirAssault':(2,18,'Official 95th Air Assault Brigade','UCfWFdytZKJmM72Q5C4Vnubw','MILITARY CAMERAMAN archive zyada tar isi unit ka','NAYA. Prisoner captures, first combat clips.'),
 'add_80thAirAssault':(2,19,'Official 80th Air Assault Brigade','UCSSyM0IFRJM8M6Zbg4Y_iGQ','–','NAYA. Lambi combat-path stories.'),
 'add_ArmyTV':(2,20,'Armed Forces media (Army TV) — brigade combat reports','UCWRZ7gEgbry5FI2-46EX3jA','–','NAYA. UNITED24 jaisa: original unit ko credit do.'),
 'add_BrandonMitchell':(2,21,'Canadian volunteer combat medic (own GoPro)','UCAToOj_Ie3an5cSeDG2t6Mg','–','NAYA. Creator hai: pehle permission.'),
 'add_BryceWilson':(3,24,'Photojournalist own Donbas 2015-16 footage','UC0CyM4u7GkhT4-kLjv5H_sQ','–','NAYA. Journalist (soldier nahi).'),
}
TIER={1:'Tier 1 — original units jinki footage competitors sabse zyada use karte hain + best performance',2:'Tier 2 — achhe original POV sources (kam use hue = kam competition)',3:'Tier 3 — doosri jangen / doosri sides ke original sources (US-Afghanistan, Israel, Kraken old, journalist)',4:'Tier 4 — FACELESS REPOST / aggregators / translators (footage ke owner NAHI — yahan se mat uthao, sirf original dhoondhne ke liye)',5:'Bahar — competitors / reaction / non-combat'}
NS={}
if os.path.exists(W+'new_sources2.jsonl'):
    for l in open(W+'new_sources2.jsonl'):
        o=json.loads(l); NS[o['channel_id']]=o
for k,s_ in S.items():
    if k.startswith('add2_') and k not in M:
        o=NS.get(s_.get('id'),{})
        t=2 if (o.get('side') or 'UA') in ('UA','Ukraine') else 3
        M[k]=(t,900,('Official unit' if o.get('origin')=='OFFICIAL_UNIT' else 'Own footage creator')+' — '+(o.get('evidence') or '')[:90],s_.get('id'),'–','NAYA (similar-channel search). Confidence: '+(o.get('confidence') or '?'))
        if o.get('subs') and s_.get('id'): subs[s_['id']]=o['subs']
rows=[]
for k,(t,rk,typ,h,comp,note) in M.items():
    s=S.get(k,{}); cid=s.get('id') or (h if h.startswith('UC') else None)
    url=('https://www.youtube.com/'+h) if h.startswith('@') else f'https://www.youtube.com/channel/{h}'
    rows.append(dict(rank=rk,tier=t,channel=s.get('name') or k,url=url,channel_id=cid,type=typ,listed_by='owner' if k.startswith('src_') else 'new (NexLev/search)',
        subs=subs.get(cid,'') or subs.get(h,''),videos_total=s.get('total'),videos_checked=s.get('checked'),keep=s.get('keep',0),maybe=s.get('maybe',0),reject=s.get('reject',0),
        keep_median_views=s.get('keep_median',0),keep_total_views=s.get('keep_views',0),side=s.get('side',''),latest_keep=s.get('latest',''),competitor_usage=comp,note=note))
rows.sort(key=lambda r:(r['tier'],r['rank'],-(r['keep'] or 0)))
AUD={}
for l in open(W+'source_audit.jsonl'):
    o=json.loads(l); AUD[o.get('channel_id')]=o
for n,r in enumerate(rows,1):
    r['rank']=n; a=AUD.get(r['channel_id']) or {}
    o2=NS.get(r['channel_id']) or {}
    r['origin']=a.get('origin','') or o2.get('origin',''); r['audit_evidence']=a.get('evidence','') or o2.get('evidence','')
    if not r['subs'] and a.get('subs'): r['subs']=a.get('subs')
with open(OUT+'sources_ranked.csv','w',newline='') as f:
    w=csv.DictWriter(f,list(rows[0].keys())); w.writeheader(); w.writerows(rows)
L=['# Ranked source list — original war POV footage','',
 'Data date: 25 Dec 2026. Per-video data `sources/videos_all.csv` (har video: keep/maybe/reject + wajah + commentary score). **Use karne wali list: `sources/videos_keep.csv`** (sirf original sources, score ke hisaab se). Segments kaatne wali: `videos_maybe_cut_segments.csv`. Aggregators/competitors ki KEEP (original dhoondhne ke liye, khud mat uthao): `videos_keep_from_aggregators.csv`. Filter summary `sources/FILTER-SUMMARY.md`.','',
 'Ranking: (1) competitors kis source ki footage sabse zyada use karte hain (unke titles/descriptions ke credits), (2) us source ki KEEP videos ka performance, (3) side/country. Phir baqi war-footage sources.','',
 '**KEEP** = poori video (~600 frames, ego lite) check: POV ≥55%, combat ≥45%, interviews ≤15%, commentary score ≥7 · **MAYBE** = POV combat hai lekin doc/interview mix ya low-intensity ya chhota clip (segments kaat ke) · checked = jitni videos check ki gayi (bade channels par latest 50 + top 250 by views). **Origin (verified)** = har channel ka about/links/uploads dekh kar: OFFICIAL_UNIT / OWN_FOOTAGE_CREATOR = asli owner; AGGREGATOR_REPOST / TRANSLATOR = faceless repost (footage mat uthao). Evidence: `sources_ranked.csv` → `audit_evidence`.','']
for t in range(1,6):
    L+=['',f'## {TIER[t]}','','| # | Channel | Type | Origin (verified) | Subs | Checked | KEEP | MAYBE | KEEP median views | Side | Competitors use | Note |','|---|---|---|---|---|---|---|---|---|---|---|---|']
    for r in [r for r in rows if r['tier']==t]:
        sb=f"{r['subs']/1e6:.2f}M" if isinstance(r['subs'],int) and r['subs']>=1e6 else (f"{r['subs']//1000}K" if isinstance(r['subs'],int) else '')
        L.append(f"| {r['rank']} | [{r['channel'].replace('|','·')}]({r['url']}) | {r['type']} | {r['origin']} | {sb} | {r['videos_checked']} | **{r['keep']}** | {r['maybe']} | {r['keep_median_views']:,} | {r['side']} | {r['competitor_usage']} | {r['note']} |")
L+=['','## Aur sources jo dekhne layak hain (abhi check nahi kiye)',
 '- **47th Mechanized Brigade "Magura"**: Sinyor 3 videos (1.8M) + Cappy 3.1M is ki footage use karte hain. Official channel dhoondh kar isi filter se guzaro.',
 '- 88 channels audit hue (34 purane + 54 NexLev similar): 24 competitors aur 25 non-combat/repost bahar. Poori list + evidence `sources/source_audit.csv`.',
 '- 92nd Assault Bde, 93rd "Kholodnyi Yar", Da Vinci Wolves, HUR main channel (brothers-studio notes mein naam hain).',
 '- Telegram-first units (Russian aur Ukrainian dono): YouTube par kam hain. Aggregators (Tier 4) ki descriptions mein original Telegram/unit link hota hai.','',
 '## Usool',
 '- Footage hamesha **original unit** se lo (Tier 1-3). Aggregator / competitor se kabhi nahi.',
 '- Description mein credit + link. Sinyor ki tarah title ke end mein `@handle` bhi chalta hai.',
 '- Extremist-produced footage (Hamas/ISIS-filmed bodycam) kabhi nahi, chahe views kitne bhi hon.']
open(OUT+'SOURCES-RANKED.md','w').write('\n'.join(L)+'\n')
print('ok',len(rows))
