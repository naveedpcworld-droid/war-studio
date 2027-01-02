# builds sources/FILTER-SUMMARY.md from videos_all.csv (+ channel_stats.json, source_audit.jsonl)
import json,os,collections
W=os.environ.get('WORK','work')+'/'
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','sources')+'/'
import sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from allio import load_all
R=load_all()
S=json.load(open(W+'channel_stats.json'))
AUD={}
if os.path.exists(W+'source_audit.jsonl'):
    for l in open(W+'source_audit.jsonl'):
        try: o=json.loads(l); AUD[o.get('channel_id')]=o
        except Exception: pass
C=collections.Counter(r['decision'] for r in R)
full=[r for r in R if (r.get('checked_by') or '').startswith('full-video')]
FC=collections.Counter(r['decision'] for r in full)
L=[]
L.append('# Filter summary — kaunsi videos rakhi, kaunsi bahar\n')
import csv as _csv
U=list(_csv.DictReader(open(OUT+'videos_usable.csv')))
UO=sum(1 for u in U if u['found_via']=='original channel')
L.append(f"Kul **{len(set(r['channel_key'] for r in R))} channels, {len(R):,} videos** check hui. GoPro combat mili: **{C['KEEP']} KEEP · {C['CLIP']} CLIP · {C['MAYBE']} MAYBE** ({C['REJECT']:,} REJECT = interview/news/doc/drone/promo).\n")
L.append(f"**Use-ready list `videos_usable.csv`: {len(U):,} videos** — {UO} original channels se + {len(U)-UO} re-upload channels se jinki asli unit description se trace ho gayi (credit + link saath).\n")
L.append(f"In mein se **{len(full):,} videos** (har POV/mixed candidate) ki **poori video** frame-by-frame check hui (ego lite browser, logged-in): {FC['KEEP']} KEEP · {FC['CLIP']} CLIP · {FC['MAYBE']} MAYBE · {FC['REJECT']:,} REJECT.\n")
L.append('''## Kaise check kiya (title par bharosa nahi)
1. **Har video:** title + length + thumbnail → category (POV combat / mixed / drone / documentary / interview / soldier story / news / montage-promo / other). Saaf non-POV (interview, news, documentary, drone) yahin REJECT.
2. **Har POV / mixed candidate** → ego lite browser (YouTube logged-in) se watch page: views, date, subtitles + **poori video ke storyboard sheets** (start se end tak ~600 chhote frames + 4 bade frame-sheets).
3. **Strict commentary judge** (Stage C) har video par: POV share, combat share, interview/drone/graphics share, sabse lamba lagataar POV-combat hissa, face-cam/reaction overlay, burned subtitles → `commentary_score` 1-10.
   - **KEEP** = POV ≥55%, combat ≥45%, interviews ≤15%, score ≥7 (10-25 min commentary utha sakti hai).
   - **CLIP** = chhota (<5 min) strong POV combat clip — compilation (W06) / Shorts (W07) ke liye.\n   - **MAYBE** = kaam ke hisse hain lekin doc/interview mix ya low-intensity — POV segments kaat ke.
   - **REJECT** = promo/training/non-combat, documentary/interview mix, drone-only, face-cam reaction, bohat chhota.
4. Har row mein `checked_by`, `commentary_score`, `pov_share`, `combat_share`, `longest_pov_run`, `channel_origin` aur `reason` likha hai. Videos ki files download nahi ki — sirf metadata aur frames.
5. Main ne random KEEP/REJECT ke frames khud dekh kar judge verify kiya.
''')
L.append('**Files:** `videos_usable.csv` = SAB use-ready (original + traced) · `videos_keep.csv` = use-ready (sirf original sources) · `videos_maybe_cut_segments.csv` = segments kaatne wali · `videos_keep_from_aggregators.csv` = repost/competitor channels ki KEEP (original dhoondho) · `source_audit.csv` = channel origin evidence.\n')
L.append('## Har channel\n')
L.append('| Channel | Origin (audit) | Checked | Full-video checked | KEEP+CLIP | MAYBE | Avg score | Top views |')
L.append('|---|---|---|---|---|---|---|---|')
by=collections.defaultdict(list)
for r in R: by[r['channel_key']].append(r)
rows=[]
for s in S:
    rs=by.get(s['key'],[])
    k=[r for r in rs if r['decision'] in ('KEEP','CLIP')]; m=[r for r in rs if r['decision']=='MAYBE']
    fv=[r for r in rs if (r.get('checked_by') or '').startswith('full-video')]
    sc=[r['commentary_score'] for r in k if r.get('commentary_score')]
    org=(AUD.get(s['id']) or {}).get('origin','')
    rows.append((len(k),s['name'].replace('|','·'),org,len(rs),len(fv),len(k),len(m),round(sum(sc)/len(sc),1) if sc else '',max([r['views'] or 0 for r in k] or [0])))
for x in sorted(rows,key=lambda x:-x[0]):
    L.append(f"| {x[1]} | {x[2]} | {x[3]} | {x[4]} | **{x[5]}** | {x[6]} | {x[7]} | {x[8]:,} |")
L.append('\n## Top 25 KEEP — sirf original sources (commentary score, phir views)\n')
top=sorted([r for r in R if r['decision']=='KEEP' and r.get('channel_origin') in ('OFFICIAL_UNIT','OWN_FOOTAGE_CREATOR')],key=lambda r:(-(r.get('commentary_score') or 0),-(r['views'] or 0)))[:25]
for r in top:
    L.append(f"- **{r.get('commentary_score') or '-'}/10** · [{(r['title'] or '').replace('|','·')}]({r['url']}) · {r['channel'].replace('|','·')} · {r['views'] or 0:,} views · {r['length']} · {r['date']} · EN subs: {r['en_subs']} · _{(r['reason'] or '')[:140]}_")
open(OUT+'FILTER-SUMMARY.md','w').write('\n'.join(L)+'\n')
print('written',len(L))
