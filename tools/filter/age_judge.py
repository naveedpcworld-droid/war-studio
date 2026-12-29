# Age-restricted videos (no storyboard without age verification): judge from YouTube's own auto-frames
# (maxres1/2/3 = 25/50/75% of runtime, fallback hq1/2/3) + thumbnail + title/description.
import json,os,re,sys,base64,time,urllib.request,concurrent.futures as cf
W=os.environ.get('WORK','.').rstrip('/')+'/'; D=W+'fv_detail/'; F=W+'age_frames/'; OUT=W+'stageC_age.jsonl'
os.makedirs(F,exist_ok=True)
KEY=os.environ['VISION_API_KEY']; URL=os.environ.get('VISION_URL','https://api.openlux.ai/v1/chat/completions')
ids=open(W+'age_ids.txt').read().split()
done=set(json.loads(l)['id'] for l in open(OUT)) if os.path.exists(OUT) else set()
def get(i):
    out=[]
    for a,b in (('maxres1','hq1'),('maxres2','hq2'),('maxres3','hq3'),('hqdefault',None)):
        p=F+f'{i}_{a}.jpg'
        if not os.path.exists(p):
            for n in (a,b):
                if not n: continue
                try:
                    d=urllib.request.urlopen(urllib.request.Request(f'https://i.ytimg.com/vi/{i}/{n}.jpg',headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read()
                    if len(d)>2000: open(p,'wb').write(d); break
                except Exception: pass
        if os.path.exists(p): out.append(p)
    return out
P='''You are the footage editor of a faceless YouTube channel that adds English COMMENTARY over real first-person war footage (helmet cam / GoPro / bodycam).
This video is AGE-RESTRICTED on YouTube (usually graphic real combat), so you only get YouTube's own auto-frames: image 1 = frame at 25%% of runtime, 2 = 50%%, 3 = 75%%, 4 = the thumbnail (may be edited).
Video: "%(title)s" — channel "%(channel)s" — %(dur)s s — %(views)s views.
Description (start): %(desc)s
Judge mainly from frames 1-3 (real frames); use title/description as supporting evidence only.
Return ONLY JSON:
{"pov_share":0-100 (estimated %% of runtime that is first-person body/helmet cam),
 "combat_share":0-100 (estimated %% real combat),
 "interview_share":0-100,"drone_share":0-100,"facecam_overlay":true|false,
 "format":"raw_pov|pov_compilation|pov_doc_mix|documentary|interview|drone|news|montage|training|other",
 "commentary_score":1-10,"verdict":"KEEP"|"MAYBE"|"REJECT",
 "why":"<=22 words: what the frames actually show"}
KEEP = frames 1-3 are mostly first-person POV in real combat and nothing suggests interviews/news/drone-only (score>=7). MAYBE = POV present but mixed or unclear. Otherwise REJECT.'''
def b64(p): return base64.b64encode(open(p,'rb').read()).decode()
def call(i):
    try: j=json.load(open(D+i+'.json'))
    except Exception: return None
    fr=get(i)
    if len(fr)<2: print('NOFRAMES',i,flush=True); return None
    txt=P%dict(title=j.get('title'),channel=j.get('channel'),dur=j.get('duration'),views=j.get('view_count'),desc=(j.get('description') or '')[:500].replace('\n',' '))
    content=[{"type":"text","text":txt}]+[{"type":"image_url","image_url":{"url":"data:image/jpeg;base64,"+b64(p)}} for p in fr]
    body=json.dumps({"model":os.environ.get("VISION_MODEL","gemini-3.8-flash"),"messages":[{"role":"user","content":content}],"temperature":0.1,"reasoning_effort":"low","max_tokens":int(os.environ.get("VISION_MAX_TOKENS","2000"))}).encode()
    err=None
    for att in range(4):
        try:
            r=urllib.request.Request(URL,body,{"Content-Type":"application/json","Authorization":"Bearer "+KEY})
            t=json.load(urllib.request.urlopen(r,timeout=180))['choices'][0]['message']; t=(t.get('content') or t.get('reasoning') or '')
            o=json.loads(t[t.find('{'):t.rfind('}')+1]); o['id']=i; o['method']='age_restricted_4frames'; o['n_sheets']=len(fr); return o
        except Exception as e: err=e; time.sleep(3+5*att)
    print('FAIL',i,err,flush=True); return None
todo=[i for i in ids if i not in done]; print('todo',len(todo),flush=True)
with cf.ThreadPoolExecutor(12) as ex, open(OUT,'a') as fo:
    for n,r in enumerate(ex.map(call,todo)):
        if r: fo.write(json.dumps(r,ensure_ascii=False)+'\n'); fo.flush()
        if n%50==0: print(n,flush=True)
print('done')
