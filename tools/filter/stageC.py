# Stage C — strict commentary-suitability judge on FULL-VIDEO storyboards (ego lite, logged in).
# usage: stageC.py detail_dir out.jsonl   (re-runnable; judges every <id>.json that has sb_full and is not yet in out)
import json,os,re,sys,base64,glob,time,concurrent.futures as cf,urllib.request
D=sys.argv[1].rstrip('/'); OUT=sys.argv[2]
KEY=os.environ['VISION_API_KEY']  # export VISION_API_KEY=... in your shell. NEVER commit keys.
done=set(json.loads(l)['id'] for l in open(OUT)) if os.path.exists(OUT) else set()
todo=[]
for f in sorted(glob.glob(D+'/*.json')):
    try: j=json.load(open(f))
    except Exception: continue
    if j.get('id') in done or j.get('error') or not (j.get('sb_full') or j.get('sb')): continue
    todo.append(j)
print('todo',len(todo),flush=True)
P='''You are the footage editor of a faceless YouTube channel that adds calm English COMMENTARY over real first-person war footage (helmet cam / GoPro / bodycam) — like "Sinyor Military" or "San English". Decide if THIS source video can carry a 10-25 minute commentary video.

Video: "%(title)s" — channel "%(channel)s" — %(dur)s s long — %(views)s views. Subtitle tracks: %(subs)s.
Description (start): %(desc)s

Images: the first %(nfull)d images are storyboard sheets covering the WHOLE video in order (each tile = one evenly spaced frame, left-to-right, top-to-bottom). The last %(nmid)d images are larger-frame sheets from spread points of the video. Judge ONLY from what the frames show; the title can lie.

Be STRICT. The channel needs:
- Most of the runtime is first-person POV from a soldier's body/helmet in REAL combat (firefight, assault, trench/house clearing, ambush, under drone/artillery fire, taking prisoners under fire).
- Long continuous action segments (not a 3-second clip inside a documentary).
- No talking-head interviews, no studio/news anchor, no reaction face-cam overlay, no heavy on-screen narration text, no big branding/graphics for most of the video, not a slideshow/photo montage, not drone-only, not training/range/parade/promo.
Return ONLY JSON:
{"pov_share":0-100 (%% of tiles that are first-person body/helmet cam),
 "combat_share":0-100 (%% of tiles showing real combat action),
 "drone_share":0-100,"interview_share":0-100 (talking heads/interviews/anchors),
 "graphics_share":0-100 (title cards, maps, text slides, logos),
 "longest_pov_run_tiles":int (longest consecutive run of POV-combat tiles in the full-video sheets),
 "facecam_overlay":true|false,"burned_subtitles":true|false,"night_thermal":true|false,
 "format":"raw_pov|pov_compilation|pov_doc_mix|documentary|interview|drone|news|montage|training|other",
 "commentary_score":1-10 (10 = perfect raw combat POV with long continuous action),
 "verdict":"KEEP"|"MAYBE"|"REJECT",
 "why":"<=22 words: what the frames actually show"}
KEEP only if pov_share>=55 AND combat_share>=45 AND interview_share<=15 AND it is real combat (score>=7). MAYBE = usable parts but mixed (score 5-6). Otherwise REJECT.'''
def b64(p):
    return base64.b64encode(open(p,'rb').read()).decode()
def call(j):
    full=[p for p in (j.get('sb_full') or []) if os.path.exists(p)]
    mid=[p for p in (j.get('sb') or []) if os.path.exists(p)]
    if not full and not mid: return None
    txt=P%dict(title=j.get('title'),channel=j.get('channel'),dur=j.get('duration'),views=j.get('view_count'),
              subs=', '.join(j.get('subs') or []) or 'none',desc=(j.get('description') or '')[:500].replace('\n',' '),nfull=len(full),nmid=len(mid))
    content=[{"type":"text","text":txt}]+[{"type":"image_url","image_url":{"url":"data:image/jpeg;base64,"+b64(p)}} for p in full+mid]
    body=json.dumps({"model":os.environ.get("VISION_MODEL","gemini-3.8-flash"),"messages":[{"role":"user","content":content}],"temperature":0.1,"reasoning_effort":"low","max_tokens":int(os.environ.get("VISION_MAX_TOKENS","3000"))}).encode()
    err=None
    for att in range(4):
        try:
            r=urllib.request.Request(os.environ.get('VISION_URL','https://api.openlux.ai/v1/chat/completions'),body,{"Content-Type":"application/json","Authorization":"Bearer "+KEY})
            t=json.load(urllib.request.urlopen(r,timeout=240))['choices'][0]['message']; t=(t.get('content') or t.get('reasoning') or '')
            o=json.loads(t[t.find('{'):t.rfind('}')+1]); o['id']=j['id']; o['method']='fullvideo_storyboard'; o['n_sheets']=len(full)+len(mid); return o
        except Exception as e:
            err=e; time.sleep(3+5*att)
    print('FAIL',j['id'],err,flush=True); return None
with cf.ThreadPoolExecutor(int(os.environ.get('PAR','12'))) as ex, open(OUT,'a') as fo:
    for n,r in enumerate(ex.map(call,todo)):
        if r: fo.write(json.dumps(r,ensure_ascii=False)+'\n'); fo.flush()
        if n%50==0: print(n,flush=True)
print('done')
