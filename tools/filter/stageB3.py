# judge thumbnail + 3 auto frames; usage: stageB3.py ids.txt stageA1.jsonl[,stageA2.jsonl] out.jsonl
import json,os,re,sys,base64,io,time,concurrent.futures as cf,urllib.request
from PIL import Image
W=os.environ.get('WORK','work')+'/'
ids=[l.strip() for l in open(sys.argv[1]) if l.strip()]
A={}
for f in sys.argv[2].split(','):
    for l in open(f): o=json.loads(l); A[o['id']]=o
OUT=sys.argv[3]
KEY=os.environ['VISION_API_KEY']  # export VISION_API_KEY=... in your shell. NEVER commit keys.
done=set(json.loads(l)['id'] for l in open(OUT)) if os.path.exists(OUT) else set()
todo=[i for i in ids if i not in done and i in A]
print('todo',len(todo),flush=True)
P='''This image is a 2x2 grid from ONE YouTube video from a war-footage channel. TOP-LEFT = the uploader's custom thumbnail (may be edited/clickbait). TOP-RIGHT, BOTTOM-LEFT, BOTTOM-RIGHT = real frames auto-captured at 25%%, 50%% and 75%% of the video. Title: "%s". Duration: %ss.
Our commentary channel ONLY uses real first-person combat footage: camera on a soldier's helmet/head/chest (GoPro/bodycam) during actual combat (firefight, assault, trench/house clearing, ambush, being shelled/droned, capturing enemies under fire).
Judge mainly from the 3 REAL frames (not the title). Return ONLY JSON:
{"pov_frames":0-3 (how many of the 3 real frames are first-person helmet/body cam),"combat_evident":true|false,"verdict":"KEEP"|"MAYBE"|"REJECT","type":"raw_pov|pov_compilation|pov_with_interviews|documentary|interview|drone_compilation|training|news|montage|other","why":"<=18 words describing what the real frames show"}
KEEP = >=2 real frames are first-person POV in a combat setting. MAYBE = 1 POV frame, or POV but unclear if combat. REJECT = no POV frames (interviews, drone, third-person, graphics, news).'''
def grid(i):
    ims=[]
    for p in [W+'thumbs/'+i+'.jpg']+[W+f'frames3/{i}_{k}.jpg' for k in (1,2,3)]:
        try: im=Image.open(p).convert('RGB')
        except Exception: im=Image.new('RGB',(480,360))
        w,h=im.size
        if abs(w/h-4/3)<0.05: im=im.crop((0,int(h*.125),w,int(h*.875)))
        ims.append(im.resize((480,270)))
    g=Image.new('RGB',(960,540))
    for k,im in enumerate(ims): g.paste(im,((k%2)*480,(k//2)*270))
    b=io.BytesIO(); g.save(b,'JPEG',quality=85); return base64.b64encode(b.getvalue()).decode()
def call(i):
    a=A[i]
    content=[{"type":"text","text":P%(a.get('title'),a.get('dur'))},{"type":"image_url","image_url":{"url":"data:image/jpeg;base64,"+grid(i)}}]
    body=json.dumps({"model":os.environ.get("VISION_MODEL","gemini-3.8-flash"),"messages":[{"role":"user","content":content}],"temperature":0.1,"reasoning_effort":"low","max_tokens":3000}).encode()
    for att in range(4):
        try:
            r=urllib.request.Request(os.environ.get('VISION_URL','https://api.openlux.ai/v1/chat/completions'),body,{"Content-Type":"application/json","Authorization":"Bearer "+KEY})
            t=json.load(urllib.request.urlopen(r,timeout=180))['choices'][0]['message']['content']
            j=json.loads(t[t.find('{'):t.rfind('}')+1]); j['id']=i; j['method']='thumb+3frames'; return j
        except Exception as e:
            err=e; time.sleep(3+5*att)
    print('FAIL',i,err,flush=True); return None
with cf.ThreadPoolExecutor(int(os.environ.get('PAR','16'))) as ex, open(OUT,'a') as fo:
    for n,r in enumerate(ex.map(call,todo)):
        if r: fo.write(json.dumps(r,ensure_ascii=False)+'\n'); fo.flush()
        if n%50==0: print(n,flush=True)
print('done')
