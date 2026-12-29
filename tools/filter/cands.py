# build fv2_ids.txt: GoPro candidates from stageA_x (originals first, then reposts), not yet scraped
import json,os,glob
W=os.environ.get('WORK','work')+'/'
RAW=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','sources')+'/raw/'
ORIG_PREF=('add_','new_IDF','new_SSOUkraine','new_MarkusUA','new_RubizhBde','add2_')
views={}; chan={}
for f in glob.glob(RAW+'*.json'):
    k=os.path.basename(f)[:-5]
    try: es=json.load(open(f)).get('entries') or []
    except Exception: continue
    for e in es: views[e['id']]=e.get('view_count') or 0; chan.setdefault(e['id'],k)
have=set(os.path.basename(f)[:-5] for f in glob.glob(W+'fv_detail/*.json'))
C=[]
for l in open(W+'stageA_x.jsonl'):
    try: o=json.loads(l)
    except Exception: continue
    cat=o.get('cat'); dur=o.get('dur') or 0
    ok = cat in ('POV_COMBAT','MIXED') or (cat=='POV_NONCOMBAT' and dur>=120) or (cat in ('DOCUMENTARY','STORY') and dur>=900 and chan.get(o['id'],'').startswith(ORIG_PREF))
    if ok and o['id'] not in have and o.get('side')!='Hamas': C.append(o['id'])
C=list(dict.fromkeys(C))
C.sort(key=lambda i:(not chan.get(i,'').startswith(ORIG_PREF),-views.get(i,0)))
open(W+'fv2_ids.txt','w').write('\n'.join(C)+'\n')
print('cands',len(C))
