import json,glob,os,re,base64,sys,time,concurrent.futures as cf,urllib.request
RAW=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','sources')+'/raw'
TH=os.environ.get('WORK','work')+'/thumbs'
OUT=os.environ.get('OUT',os.environ.get('WORK','work')+'/stageA.jsonl')
KEY=os.environ['VISION_API_KEY']  # export VISION_API_KEY=... in your shell. NEVER commit keys.
MODEL=sys.argv[1] if len(sys.argv)>1 else os.environ.get('VISION_MODEL','gemini-3.8-flash')
done=set()
if os.path.exists(OUT):
    for l in open(OUT):
        try: done.add(json.loads(l)['id'])
        except: pass
vids=[]
PAT=os.environ.get('PAT','src_'); CAP=int(os.environ.get('CAP','100000'))
for f in sorted(sum([glob.glob(RAW+'/'+pt+'*.json') for pt in PAT.split(',')],[])):
    ch=os.path.basename(f)[:-5].replace('src_','')
    es=json.load(open(f)).get('entries') or []
    if len(es)>CAP:
        es=es[:50]+sorted(es[50:],key=lambda e:-(e.get('view_count') or 0))[:CAP-50]
    for e in es:
        if e['id'] in done or (e.get('duration') if e.get('duration') is not None else 999)<int(os.environ.get('MINDUR','0')): continue
        if not os.path.exists(f"{TH}/{e['id']}.jpg"): continue
        vids.append(dict(id=e['id'],title=e.get('title'),dur=e.get('duration'),channel=ch))
# dedupe (sinyor duplicate)
seen=set();V=[]
for v in vids:
    if v['id'] in seen: continue
    seen.add(v['id']);V.append(v)
print('todo',len(V),flush=True)
PROMPT='''You classify YouTube videos from war-footage channels for a commentary channel that ONLY uses real first-person combat footage: camera mounted on a soldier's helmet/head/chest (GoPro/bodycam/helmet-cam), showing actual combat (firefights, assaults, trench clearing, ambushes, artillery/drone attacks on the soldiers, storming positions, captures under fire).
Each video is given as: index, title, duration (seconds), and its thumbnail image (in the same order). Do NOT trust the title alone; use the thumbnail heavily (helmet-cam look: fisheye/wide, weapon barrel or hands in frame, shaky first-person, trench/forest/ruins at eye level).
Categories:
- POV_COMBAT: first-person helmet/GoPro/bodycam combat footage is the main content.
- POV_NONCOMBAT: first-person cam but no real combat (training, patrol, driving, evacuation, daily life, vlog).
- MIXED: compilation where POV combat is mixed with interviews/drone/news; POV is a meaningful part.
- DRONE: drone/FPV/thermal/aerial strike footage only.
- DOCUMENTARY: documentary / produced film with narration, A-roll/B-roll packages.
- INTERVIEW: interview, talking head, podcast, soldier testimony.
- STORY: one soldier's life story / biography / memorial / profile.
- NEWS: news report, presenter, announcement, statement, politics.
- MONTAGE_PROMO: music montage, recruitment ad, promo, trailer, cinematic edit.
- OTHER: anything else (shorts teaser, livestream, equipment review, event, concert).
side = the side whose POV/footage it mainly is: Ukraine, Russia, Israel, US/NATO (Afghanistan/Iraq), Syria, Kurdish, Hamas, Other, Unknown.
Return ONLY a JSON array, one object per video in order: {"i":index,"cat":CATEGORY,"side":SIDE,"conf":0-1,"why":"<=15 words, what you SEE in the thumbnail + title cue"}'''
def call(batch):
    content=[{"type":"text","text":PROMPT+"\n\n"+"\n".join(f'{k}. "{v["title"]}" ({v["dur"]}s)' for k,v in enumerate(batch))}]
    for k,v in enumerate(batch):
        p=f'{TH}/{v["id"]}.jpg'
        content.append({"type":"text","text":f"thumbnail {k}:"})
        content.append({"type":"image_url","image_url":{"url":"data:image/jpeg;base64,"+base64.b64encode(open(p,'rb').read()).decode()}})
    body=json.dumps({"model":MODEL,"messages":[{"role":"user","content":content}],"temperature":0.1,"reasoning_effort":"low","max_tokens":6000}).encode()
    for att in range(4):
        try:
            r=urllib.request.Request(os.environ.get('VISION_URL','https://api.openlux.ai/v1/chat/completions'),body,{"Content-Type":"application/json","Authorization":"Bearer "+KEY})
            t=json.load(urllib.request.urlopen(r,timeout=180))['choices'][0]['message']['content']
            arr=json.loads(t[t.find('['):t.rfind(']')+1])
            res=[]
            for o in arr:
                v=batch[int(o['i'])]; res.append({**v,**{k:o.get(k) for k in ('cat','side','conf','why')}})
            if len(res)<len(batch)*0.8: raise Exception('short')
            return res
        except Exception as e:
            err=e; time.sleep(3+att*5)
    print('FAIL',batch[0]['id'],err,flush=True); return []
B=[V[i:i+12] for i in range(0,len(V),12)]
n=0
with cf.ThreadPoolExecutor(int(os.environ.get('PAR','8'))) as ex, open(OUT,'a') as fo:
    for res in ex.map(call,B):
        for r in res: fo.write(json.dumps(r,ensure_ascii=False)+'\n')
        fo.flush(); n+=1
        if n%20==0: print('batches',n,'/',len(B),flush=True)
print('done')
