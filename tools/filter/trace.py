# trace original unit/source for GoPro videos hosted on aggregator/repost channels (text only: title + description)
# usage: trace.py out.jsonl   (reads videos_all.json + fv_detail descriptions)
import json,os,re,sys,glob,time,concurrent.futures as cf,urllib.request
W=os.environ.get('WORK','work')+'/'
SRC=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','sources')+'/videos_all.json'
OUT=sys.argv[1]
KEY=os.environ['VISION_API_KEY']  # NEVER commit keys
URL=os.environ.get('VISION_URL','https://api.openlux.ai/v1/chat/completions')
ORIG=('OFFICIAL_UNIT','OWN_FOOTAGE_CREATOR')
R=json.load(open(SRC))
done=set(json.loads(l)['id'] for l in open(OUT)) if os.path.exists(OUT) else set()
todo=[r for r in R if r['decision'] in ('KEEP','CLIP','MAYBE') and r.get('channel_origin') not in ORIG and r['id'] not in done]
print('todo',len(todo),flush=True)
P='''A war-footage YouTube video was uploaded by "%s", which is NOT the original owner (re-upload / aggregator / translator / commentary channel). From the title and description below, identify who ORIGINALLY filmed or published this first-person footage (military unit, brigade, special forces group, soldier, or Telegram channel). Only use what is written; never guess.
Title: %s
Description: %s
Return ONLY JSON: {"original_source":"<unit or person name, or empty>","source_link":"<URL or @handle/Telegram t.me link if written, else empty>","side":"Ukraine|Russia|US/NATO|Israel|Other|Unknown","traced":true|false,"evidence":"<=15 words quoting the credit line"}
traced=true only if the description/title explicitly names the original unit/person/channel.'''
def call(r):
    d={}
    f=W+'fv_detail/'+r['id']+'.json'
    if os.path.exists(f):
        try: d=json.load(open(f))
        except Exception: pass
    desc=(d.get('description') or '')[:2500].replace('\n',' ')
    body=json.dumps({"model":os.environ.get("VISION_MODEL","gemini-3.8-flash"),"messages":[{"role":"user","content":P%(r['channel'],r['title'],desc or '(none)')}],"temperature":0.1,"reasoning_effort":"low","max_tokens":int(os.environ.get("VISION_MAX_TOKENS","1500"))}).encode()
    for att in range(4):
        try:
            q=urllib.request.Request(URL,body,{"Content-Type":"application/json","Authorization":"Bearer "+KEY})
            t=json.load(urllib.request.urlopen(q,timeout=120))['choices'][0]['message']; t=(t.get('content') or t.get('reasoning') or '')
            o=json.loads(t[t.find('{'):t.rfind('}')+1]); o['id']=r['id']; return o
        except Exception as e:
            err=e; time.sleep(3+4*att)
    print('FAIL',r['id'],err,flush=True); return None
with cf.ThreadPoolExecutor(int(os.environ.get('PAR','24'))) as ex, open(OUT,'a') as fo:
    for n,o in enumerate(ex.map(call,todo)):
        if o: fo.write(json.dumps(o,ensure_ascii=False)+'\n'); fo.flush()
print('done')
