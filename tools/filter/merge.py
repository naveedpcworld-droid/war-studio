import json,glob,os,csv,datetime,collections,statistics as st
W=os.environ.get('WORK','work')+'/'
RAW=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','sources')+'/raw/'
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','sources')+'/'
def jl(p): return [json.loads(l) for l in open(p)] if os.path.exists(p) else []
A={o['id']:o for o in jl(W+'stageA.jsonl')+jl(W+'stageA_new.jsonl')+jl(W+'stageA_x.jsonl')}
B={o['id']:o for o in jl(W+'stageB.jsonl')}
B3={o['id']:o for o in jl(W+'stageB3.jsonl')+jl(W+'stageB3_new.jsonl')}
C={o['id']:o for o in jl(W+'stageC.jsonl')+jl(W+'stageC_age.jsonl')}
import re as _re
EM=_re.compile(r'[\w.+-]+@[\w-]+\.[\w.]+')
TR={}
for o in jl(W+'trace.jsonl'):
    TR[o['id']]={k:EM.sub('[email removed]',str(o.get(k) or '')) for k in ('original_source','source_link','evidence')}; TR[o['id']]['traced']=bool(o.get('traced'))
FV={}
for f in glob.glob(W+'fv_detail/*.json'):
    try:
        d=json.load(open(f))
        if not d.get('error'): FV[d['id']]=d
    except Exception: pass
AUD={o.get('channel_id'):o for o in jl(W+'new_sources2.jsonl')+jl(W+'source_audit.jsonl') if o.get('channel_id')}
D={}
for f in glob.glob(W+'src_detail/*.json'):
    d=json.load(open(f)); D[d['id']]=d
flat={}; chinfo={}
for f in glob.glob(RAW+'src_*.json')+glob.glob(RAW+'new_*.json')+glob.glob(RAW+'add_*.json')+glob.glob(RAW+'add2_*.json'):
    d=json.load(open(f)); key=os.path.basename(f)[:-5]
    chinfo[key]=dict(name=d.get('channel'),id=d.get('channel_id'),total_videos=len(d.get('entries') or []),group='original' if key.startswith('src_') else ('added' if key.startswith(('add_','add2_')) else 'new'))
    for e in d.get('entries') or []: flat.setdefault(e['id'],(key,e))
REJ_REASON={'DOCUMENTARY':'documentary / produced package','INTERVIEW':'interview / talking head','STORY':'single soldier life story / profile','NEWS':'news report / statement',
 'MONTAGE_PROMO':'montage / promo / recruitment','DRONE':'drone-only footage','OTHER':'not combat (event, equipment, training, misc)','POV_NONCOMBAT':'first-person but no combat','MIXED':'mixed compilation'}
rows=[]
for vid,(key,e) in flat.items():
    a=A.get(vid); ci=chinfo[key]
    if not a and vid in C: a={'cat':'(frames only)','side':(AUD.get(ci['id']) or {}).get('side','')}
    if not a: continue  # beyond cap (not classified)
    d=FV.get(vid) or D.get(vid,{})
    dur=d.get('duration') or e.get('duration'); views=d.get('view_count') or e.get('view_count')
    date=d.get('upload_date') or (datetime.date.fromtimestamp(e['timestamp']).strftime('%Y%m%d') if e.get('timestamp') else '')
    c=C.get(vid); score=None; combat=None; run=None
    if c:
        v=c.get('verdict'); method=('age-restricted: YouTube auto-frames 25/50/75% + thumbnail' if c.get('method')=='age_restricted_4frames' else 'full-video storyboard (ego lite, ~600 frames)'); why=c.get('why'); typ=c.get('format'); pov=c.get('pov_share')
        score=c.get('commentary_score'); combat=c.get('combat_share'); run=c.get('longest_pov_run_tiles')
        if v in ('REJECT','MAYBE','KEEP') and (pov or 0)>=70 and (combat or 0)>=50 and (dur or 0)<300 and (c.get('interview_share') or 0)<=15:
            v='CLIP'; why='short strong POV combat clip — use in multi-clip compilations — '+(why or '')
        elif v=='REJECT' and (pov or 0)>=70 and c.get('format') in ('raw_pov','pov_compilation') and (combat or 0)>=10 and (c.get('interview_share') or 0)<=15 and (dur or 0)>=120:
            v='MAYBE'; why='POV but low-intensity (patrol/clearing/tension, little firefight) — story-style commentary only — '+(why or '')
        elif v=='REJECT' and c.get('format') in ('pov_doc_mix','documentary','interview') and (pov or 0)>=30 and (combat or 0)*(dur or 0)/100>=480:
            v='MAYBE'; why=f"documentary with ~{int((combat or 0)*(dur or 0)/6000)} min of POV combat inside — cut those segments (competitors do this) — "+(why or '')
        if c.get('facecam_overlay'): v='REJECT'; why='face-cam / reaction overlay — '+(why or '')
    elif vid in B:
        b=B[vid]; v=b.get('verdict'); method='storyboard ~100 frames'; why=b.get('why'); typ=b.get('type'); pov=b.get('pov_combat')
    elif vid in B3:
        b=B3[vid]; v=b.get('verdict'); method='thumbnail + 3 real frames'; why=b.get('why'); typ=b.get('type'); pov=(b.get('pov_frames') or 0)*33
    else:
        v='REJECT'; method='thumbnail'; typ=a['cat'].lower(); pov=None
        why=REJ_REASON.get(a['cat'],a['cat'])+' — '+(a.get('why') or '')
        if (dur or 0)<60 and a['cat']=='POV_COMBAT': v='MAYBE'; why='short POV clip (<60s) — compilation use only — '+(a.get('why') or '')
    if d.get('playability') in ('AGE_CHECK_REQUIRED','CONTENT_CHECK_REQUIRED'):
        why='YouTube age-restricted / graphic (limited ads, blur needed) — '+(why or '')
    if (a.get('side') in ('Hamas',)) or ('eyes of hamas' in (e.get('title') or '').lower()):
        v='REJECT'; why='extremist-produced footage (Hamas/ISIS-filmed) — YouTube violent-extremism policy, never use — '+(why or '')
    if v=='KEEP' and (dur or 0)<90 and not c: v='CLIP'; why='very short ('+str(dur)+'s) — '+(why or '')
    rows.append(dict(decision=v,url='https://www.youtube.com/watch?v='+vid,id=vid,title=e.get('title'),channel=ci['name'],channel_key=key,group=ci['group'],
        views=views,date=f"{date[:4]}-{date[4:6]}-{date[6:]}" if date else '',length_sec=dur,length=(f"{int(dur)//60}:{int(dur)%60:02d}" if dur else ''),side=a.get('side'),
        thumb_class=a['cat'],frames_type=typ,pov_share=pov,combat_share=combat,longest_pov_run=run,commentary_score=score,channel_origin=(AUD.get(ci['id']) or {}).get('origin',''),traced_original=(TR.get(vid,{}).get('original_source','') if TR.get(vid,{}).get('traced') else ''),traced_link=(TR.get(vid,{}).get('source_link','') if TR.get(vid,{}).get('traced') else ''),checked_by=method,reason=why,
        en_subs=('yes' if any(s.startswith('en') and 'auto' not in s for s in d.get('subs',[])) else ('auto' if any(s.startswith('en') for s in d.get('subs',[])) else ('?' if (not d or d.get('playability')!='OK') else 'no')))))
order={'KEEP':0,'CLIP':1,'MAYBE':2,'REJECT':3}
rows.sort(key=lambda r:(r['channel_key'],order[r['decision']],-(r['views'] or 0)))
cols=list(rows[0].keys())
with open(OUT+'videos_all.csv','w',newline='') as f:
    w=csv.DictWriter(f,cols); w.writeheader(); w.writerows(rows)
with open(OUT+'videos_keep.csv','w',newline='') as f:
    ORIG=('OFFICIAL_UNIT','OWN_FOOTAGE_CREATOR')
    k=[r for r in rows if r['decision'] in ('KEEP','CLIP') and r['channel_origin'] in ORIG]
    k.sort(key=lambda r:(r['decision']!='KEEP',-(r['commentary_score'] or 0),-(r['views'] or 0)))
    w=csv.DictWriter(f,cols); w.writeheader(); w.writerows(k)
with open(OUT+'videos_maybe_cut_segments.csv','w',newline='') as f:
    m=[r for r in rows if r['decision']=='MAYBE' and r['channel_origin'] in ORIG]
    m.sort(key=lambda r:(-(r['commentary_score'] or 0),-(r['views'] or 0)))
    w=csv.DictWriter(f,cols); w.writeheader(); w.writerows(m)
with open(OUT+'videos_keep_from_aggregators.csv','w',newline='') as f:
    a=[r for r in rows if r['decision'] in ('KEEP','CLIP','MAYBE') and r['channel_origin'] not in ORIG]
    a.sort(key=lambda r:(not r['traced_original'],r['decision']!='KEEP',-(r['views'] or 0)))
    w=csv.DictWriter(f,cols); w.writeheader(); w.writerows(a)
USE={'KEEP':'full commentary video (10-25 min)','CLIP':'compilation clip (W06/W07)','MAYBE':'cut POV segments'}
U=[]
for r in rows:
    if r['decision'] not in USE: continue
    if r['channel_origin'] in ('OFFICIAL_UNIT','OWN_FOOTAGE_CREATOR'): credit=r['channel']; via='original channel'
    elif r['traced_original']: credit=r['traced_original']+((' — '+r['traced_link']) if r['traced_link'] else ''); via='re-upload on '+r['channel']+' (find original first)'
    else: continue
    U.append({**{'use_as':USE[r['decision']],'credit_original':credit,'found_via':via},**r})
U.sort(key=lambda r:(['KEEP','CLIP','MAYBE'].index(r['decision']),r['found_via']!='original channel',-(r['commentary_score'] or 0),-(r['views'] or 0)))
with open(OUT+'videos_usable.csv','w',newline='') as f:
    w=csv.DictWriter(f,list(U[0].keys())); w.writeheader(); w.writerows(U)
print('USABLE',len(U),collections.Counter(r['decision'] for r in U),collections.Counter(r['found_via']=='original channel' for r in U))
json.dump(rows,open(OUT+'videos_all.json','w'),ensure_ascii=False,indent=0)
# channel stats
S=[]
for key,ci in chinfo.items():
    rs=[r for r in rows if r['channel_key']==key]
    if not rs: continue
    k=[r for r in rs if r['decision']=='KEEP']; m=[r for r in rs if r['decision']=='MAYBE']
    sides=collections.Counter(r['side'] for r in k+m)
    S.append(dict(key=key,name=ci['name'],id=ci['id'],group=ci['group'],total=ci['total_videos'],checked=len(rs),keep=len(k),maybe=len(m),reject=len(rs)-len(k)-len(m),
        keep_views=sum(r['views'] or 0 for r in k),keep_median=int(st.median([r['views'] or 0 for r in k])) if k else 0,
        side=', '.join(f'{s}' for s,_ in sides.most_common(2)),en_subs=sum(1 for r in k if r['en_subs']=='yes'),
        latest=max([r['date'] for r in k if r['date']] or ['']),keep_pct=round(100*len(k)/len(rs)) if rs else 0))
json.dump(S,open(W+'channel_stats.json','w'),indent=1,ensure_ascii=False)
for s in sorted(S,key=lambda s:-s['keep_views']): print(f"{s['name'][:34]:34} {s['group']:8} chk {s['checked']:4} K {s['keep']:4} M {s['maybe']:4} keepviews {s['keep_views']:>12,} med {s['keep_median']:>9,} side {s['side'][:22]:22} en {s['en_subs']} latest {s['latest']}")
print('TOTAL', len(rows), collections.Counter(r['decision'] for r in rows))
