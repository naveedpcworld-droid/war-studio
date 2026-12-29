# judge storyboard frames; usage: stageB.py detail_dir stageA.jsonl out.jsonl
import json,os,re,sys,base64,time,glob,concurrent.futures as cf,urllib.request
D,A,OUT=sys.argv[1],sys.argv[2],sys.argv[3]
KEY=os.environ['VISION_API_KEY']  # export VISION_API_KEY=... in your shell. NEVER commit keys.
A={json.loads(l)['id']:json.loads(l) for l in open(A)}
done=set()
if os.path.exists(OUT):
    for l in open(OUT): done.add(json.loads(l)['id'])
todo=[]
for f in glob.glob(D+'/*.json'):
    d=json.load(open(f))
    if d.get('sb') and d['id'] not in done: todo.append(d)
print('todo',len(todo),flush=True)
P='''These are YouTube storyboard contact sheets (grids of small frames, read left-to-right, top-to-bottom) sampled from the START, 1/3, 2/3 and END of one video from a war-footage channel. Title: "%s". Duration: %ss.
Our commentary channel ONLY uses real first-person combat footage: camera on a soldier's helmet/head/chest (GoPro/bodycam) during actual combat (firefight, assault, trench/house clearing, ambush, being shelled/droned, capturing enemies under fire).
Judge from the FRAMES (not the title). Estimate what share of the frames are:
 pov_combat (first-person helmet/body cam in combat), pov_other (first-person but calm: driving, walking, training, rest),
 drone (aerial/FPV/thermal top-down), talking (interview/talking head/presenter/podcast), other (third-person filming, graphics, maps, title cards, montage, B-roll, studio).
Return ONLY JSON: {"pov_combat":0-100,"pov_other":0-100,"drone":0-100,"talking":0-100,"other":0-100,"verdict":"KEEP"|"MAYBE"|"REJECT","type":"raw_pov|pov_compilation|pov_with_interviews|documentary|interview|drone_compilation|training|news|montage|other","why":"<=18 words describing what the frames show"}
KEEP = POV combat is the main content (>=40%% of frames) and there is usable continuous action. MAYBE = POV combat present but 15-40%% or mixed with interviews/docs (usable clips exist). REJECT = little or no POV combat.'''
def call(d):
    content=[{"type":"text","text":P%(d.get('title'),d.get('duration'))}]
    for p in d['sb'][:4]:
        content.append({"type":"image_url","image_url":{"url":"data:image/jpeg;base64,"+base64.b64encode(open(p,'rb').read()).decode()}})
    body=json.dumps({"model":os.environ.get("VISION_MODEL","gemini-3.8-flash"),"messages":[{"role":"user","content":content}],"temperature":0.1,"reasoning_effort":"low","max_tokens":4000}).encode()
    for att in range(4):
        try:
            r=urllib.request.Request(os.environ.get('VISION_URL','https://api.openlux.ai/v1/chat/completions'),body,{"Content-Type":"application/json","Authorization":"Bearer "+KEY})
            t=json.load(urllib.request.urlopen(r,timeout=180))['choices'][0]['message']['content']
            j=json.loads(t[t.find('{'):t.rfind('}')+1]); j['id']=d['id']; return j
        except Exception as e:
            err=e; time.sleep(3+5*att)
    print('FAIL',d['id'],err,flush=True); return None
with cf.ThreadPoolExecutor(int(os.environ.get("PAR","8"))) as ex, open(OUT,'a') as fo:
    for n,r in enumerate(ex.map(call,todo)):
        if r: fo.write(json.dumps(r,ensure_ascii=False)+'\n'); fo.flush()
        if n%50==0: print(n,flush=True)
print('done')
