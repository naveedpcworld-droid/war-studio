# Build review/review.html + review/review_candidates.csv: GoPro videos that did NOT make videos_usable.csv
# but are close (owner approves/rejects them by hand). Reads sources/videos_all.csv.
import json,csv,os,html,collections
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
import sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from allio import load_all
R=load_all()
usable={r['id'] for r in csv.DictReader(open(os.path.join(ROOT,'sources','videos_usable.csv')))}
ORIG=('OFFICIAL_UNIT','OWN_FOOTAGE_CREATOR')
n=lambda v:float(v) if v not in (None,'') else 0.0
def bucket(r):
    if r['id'] in usable or r.get('channel_origin')=='COMMENTARY_OR_REACTION': return None
    why=(r.get('reason') or '').lower()
    if 'face-cam' in why or 'extremist' in why: return None
    pov,cmb,dur=n(r.get('pov_share')),n(r.get('combat_share')),n(r.get('length_sec'))
    if r['decision'] in ('KEEP','CLIP','MAYBE'): return ('1','Strong GoPro, lekin repost channel par aur asli unit ka naam nahi mila (credit nahi pata)')
    cb=r.get('checked_by') or ''
    if cb.startswith(('full','age')):
        if pov>=50 and dur<120: return ('2','GoPro hai, lekin video 2 min se chhoti (Shorts/compilation ke kaam ki ho sakti hai)')
        if pov>=50 and cmb<30: return ('3','GoPro hai, lekin combat kam (patrol, gaadi, evacuation, chalna)')
        if pov>=50: return ('4','GoPro + combat hai, lekin judge ne score kam diya')
        if pov>=30 and cmb>=20: return ('5','Documentary/mix: andar GoPro combat hissa hai (kaat kar use)')
        return None
    if cb.startswith('thumbnail') and r.get('thumb_class') in ('POV_COMBAT','MIXED') and dur>=60: return ('6','Sirf thumbnail se reject hui, thumbnail GoPro combat jaisa (poori video nahi dekhi)')
    if cb.startswith('thumbnail') and r.get('thumb_class')=='POV_NONCOMBAT' and dur>=60: return ('7','Sirf thumbnail se: GoPro lagta hai lekin combat nahi dikha (poori video nahi dekhi)')
    return None
rows=[]
for r in R:
    b=bucket(r)
    if b: rows.append({**r,'bucket':b[0],'bucket_name':b[1],'close':int(min(100,n(r.get('pov_share'))*0.5+n(r.get('combat_share'))*0.5))})
rows.sort(key=lambda r:(r['bucket'],-r['close'],-n(r.get('views'))))
cols=['bucket','bucket_name','close','url','title','channel','channel_origin','length','views','date','pov_share','combat_share','commentary_score','checked_by','decision','reason']
with open(os.path.join(ROOT,'review','review_candidates.csv'),'w',newline='') as f:
    w=csv.DictWriter(f,cols,extrasaction='ignore'); w.writeheader(); w.writerows(rows)
cnt=collections.Counter(r['bucket'] for r in rows); names={r['bucket']:r['bucket_name'] for r in rows}
E=lambda s:html.escape(str(s if s is not None else ''))
cards=[]; cur=None
for r in rows:
    if r['bucket']!=cur:
        cur=r['bucket']; cards.append(f'<h2 id="b{cur}">{cur}. {E(names[cur])} <small>({cnt[cur]})</small> <button onclick="allIn(\'{cur}\',1)">sab ✅</button> <button onclick="allIn(\'{cur}\',0)">sab clear</button></h2>')
    pov=r.get('pov_share'); cmb=r.get('combat_share')
    stats=(f'GoPro {int(n(pov))}% · combat {int(n(cmb))}%' if pov not in (None,'') else 'sirf thumbnail')
    cards.append(f'''<div class="c" data-id="{E(r['id'])}" data-b="{cur}"><a href="{E(r['url'])}" target="_blank"><img loading="lazy" src="https://i.ytimg.com/vi/{E(r['id'])}/mqdefault.jpg"></a>
<div class="t"><a href="{E(r['url'])}" target="_blank">{E(r['title'])}</a></div><div class="m">{E(r['channel'])} · {E(r['length'])} · {int(n(r.get('views'))):,} views<br><b>{stats}</b></div>
<div class="w">{E((r.get('reason') or '')[:220])}</div><div class="btn"><button class="y" onclick="setv(this,1)">✅ Approve</button><button class="n" onclick="setv(this,0)">❌ Reject</button></div></div>''')
nav=' · '.join(f'<a href="#b{b}">{b}: {cnt[b]}</a>' for b in sorted(cnt))
H=f'''<!doctype html><meta charset="utf-8"><title>War Studio — review</title><style>
body{{font:14px system-ui;background:#111;color:#eee;margin:0;padding:12px 16px 90px}}h1{{font-size:20px}}h2{{margin:28px 0 8px;font-size:17px;border-bottom:1px solid #333;padding-bottom:6px}}
#g{{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px}}h2{{grid-column:1/-1}}
.c{{background:#1c1c1c;border:2px solid #2a2a2a;border-radius:8px;padding:8px}}.c.ok{{border-color:#2e9b4e;background:#16261a}}.c.no{{border-color:#9b2e2e;opacity:.55}}
img{{width:100%;border-radius:4px}}a{{color:#9cf}}.t{{font-weight:600;margin:4px 0;max-height:3.6em;overflow:hidden}}.m{{color:#aaa;font-size:12px}}.w{{color:#888;font-size:11px;margin-top:4px;max-height:5em;overflow:hidden}}
.btn{{display:flex;gap:6px;margin-top:6px}}.btn button{{flex:1;padding:6px;border:0;border-radius:5px;cursor:pointer}}.y{{background:#234d2f;color:#fff}}.n{{background:#4d2323;color:#fff}}
#bar{{position:fixed;left:0;right:0;bottom:0;background:#000;border-top:1px solid #333;padding:10px 16px;display:flex;gap:10px;align-items:center}}#bar button{{padding:8px 14px;border-radius:6px;border:0;cursor:pointer;font-weight:600}}
</style><h1>War Studio — reject hui / chhooti hui GoPro videos ({len(rows)})</h1>
<p>Har card par ✅ ya ❌ dabao. Aapke faisle isi browser mein save rehte hain. Aakhir mein neeche <b>"Approved list copy karo"</b> daba kar chat mein paste kar dein.<br>Thumbnail ya title par click = YouTube par video khulti hai.</p><p>{nav}</p>
<div id="g">{''.join(cards)}</div>
<div id="bar"><span id="cnt"></span><button onclick="cp()">Approved list copy karo</button><button onclick="dl()">CSV download</button></div>
<script>
const K='warstudio_review_v1';let S=JSON.parse(localStorage.getItem(K)||'{{}}');
function paint(){{document.querySelectorAll('.c').forEach(c=>{{const v=S[c.dataset.id];c.classList.toggle('ok',v===1);c.classList.toggle('no',v===0)}});
const a=Object.values(S).filter(v=>v===1).length,b=Object.values(S).filter(v=>v===0).length;document.getElementById('cnt').textContent='✅ '+a+' approved · ❌ '+b+' rejected'}}
function setv(btn,v){{const id=btn.closest('.c').dataset.id;S[id]=S[id]===v?undefined:v;localStorage.setItem(K,JSON.stringify(S));paint()}}
function allIn(b,v){{document.querySelectorAll('.c[data-b="'+b+'"]').forEach(c=>{{if(v)S[c.dataset.id]=1;else delete S[c.dataset.id]}});localStorage.setItem(K,JSON.stringify(S));paint()}}
function ids(v){{return Object.keys(S).filter(k=>S[k]===v)}}
function cp(){{const t='APPROVED: '+ids(1).join(',')+'\\nREJECTED: '+ids(0).join(',');navigator.clipboard.writeText(t).then(()=>alert('Copy ho gaya: '+ids(1).length+' approved. Ab chat mein paste karo.'))}}
function dl(){{const t='id,decision\\n'+ids(1).map(i=>i+',APPROVED').join('\\n')+'\\n'+ids(0).map(i=>i+',REJECTED').join('\\n');const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([t],{{type:'text/csv'}}));a.download='review_decisions.csv';a.click()}}
paint();</script>'''
open(os.path.join(ROOT,'review','review.html'),'w').write(H)
print('review',len(rows),dict(sorted(cnt.items())))
