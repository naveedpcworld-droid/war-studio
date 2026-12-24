import json,glob,os,csv,datetime,collections,statistics as st
W=os.environ.get('WORK','work')+'/'
RAW=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','sources','raw')+'/'
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','sources')+'/'
def jl(p): return [json.loads(l) for l in open(p)] if os.path.exists(p) else []
A={o['id']:o for o in jl(W+'stageA.jsonl')+jl(W+'stageA_new.jsonl')}
B={o['id']:o for o in jl(W+'stageB.jsonl')}
B3={o['id']:o for o in jl(W+'stageB3.jsonl')+jl(W+'stageB3_new.jsonl')}
D={}
for f in glob.glob(W+'src_detail/*.json'):
    d=json.load(open(f)); D[d['id']]=d
flat={}; chinfo={}
for f in glob.glob(RAW+'src_*.json')+glob.glob(RAW+'new_*.json'):
    d=json.load(open(f)); key=os.path.basename(f)[:-5]
    chinfo[key]=dict(name=d.get('channel'),id=d.get('channel_id'),total_videos=len(d.get('entries') or []),group='original' if key.startswith('src_') else 'new')
    for e in d.get('entries') or []: flat.setdefault(e['id'],(key,e))
REJ_REASON={'DOCUMENTARY':'documentary / produced package','INTERVIEW':'interview / talking head','STORY':'single soldier life story / profile','NEWS':'news report / statement',
 'MONTAGE_PROMO':'montage / promo / recruitment','DRONE':'drone-only footage','OTHER':'not combat (event, equipment, training, misc)','POV_NONCOMBAT':'first-person but no combat','MIXED':'mixed compilation'}
rows=[]
for vid,(key,e) in flat.items():
    a=A.get(vid); ci=chinfo[key]
    if not a: continue  # beyond cap (not classified)
    d=D.get(vid,{})
    dur=d.get('duration') or e.get('duration'); views=d.get('view_count') or e.get('view_count')
    date=d.get('upload_date') or (datetime.date.fromtimestamp(e['timestamp']).strftime('%Y%m%d') if e.get('timestamp') else '')
    if vid in B:
        b=B[vid]; v=b.get('verdict'); method='storyboard ~100 frames'; why=b.get('why'); typ=b.get('type'); pov=b.get('pov_combat')
    elif vid in B3:
        b=B3[vid]; v=b.get('verdict'); method='thumbnail + 3 real frames'; why=b.get('why'); typ=b.get('type'); pov=(b.get('pov_frames') or 0)*33
    else:
        v='REJECT'; method='thumbnail'; typ=a['cat'].lower(); pov=None
        why=REJ_REASON.get(a['cat'],a['cat'])+' — '+(a.get('why') or '')
        if (dur or 0)<60 and a['cat']=='POV_COMBAT': v='MAYBE'; why='short POV clip (<60s) — compilation use only — '+(a.get('why') or '')
    if v=='KEEP' and (dur or 0)<90: v='MAYBE'; why='very short ('+str(dur)+'s) — '+(why or '')
    rows.append(dict(decision=v,url='https://www.youtube.com/watch?v='+vid,id=vid,title=e.get('title'),channel=ci['name'],channel_key=key,group=ci['group'],
        views=views,date=f"{date[:4]}-{date[4:6]}-{date[6:]}" if date else '',length_sec=dur,length=(f"{int(dur)//60}:{int(dur)%60:02d}" if dur else ''),side=a.get('side'),
        thumb_class=a['cat'],frames_type=typ,pov_share=pov,checked_by=method,reason=why,
        en_subs=('yes' if any(s.startswith('en') and 'auto' not in s for s in d.get('subs',[])) else ('auto' if any(s.startswith('en') for s in d.get('subs',[])) else ('?' if not d else 'no')))))
order={'KEEP':0,'MAYBE':1,'REJECT':2}
rows.sort(key=lambda r:(r['channel_key'],order[r['decision']],-(r['views'] or 0)))
cols=list(rows[0].keys())
with open(OUT+'videos_all.csv','w',newline='') as f:
    w=csv.DictWriter(f,cols); w.writeheader(); w.writerows(rows)
with open(OUT+'videos_keep.csv','w',newline='') as f:
    w=csv.DictWriter(f,cols); w.writeheader(); w.writerows([r for r in rows if r['decision']=='KEEP'])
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
