#!/usr/bin/env python3
"""War Studio: weekly refresh (incremental). Purana data nahi chhedta; sirf nayi videos + naye channels jodta hai.

  export VISION_API_KEY=...            # OpenAI-compatible vision key (default OpenLux gemini-3.8-flash)
  export WORK=~/Documents/Remotion/war-studio-work   # repo se BAHAR (thumbs, storyboards, jsonl)
  python3 tools/weekly/weekly.py [--days 10] [--per-channel 40] [--no-discover] [--no-push] [--dry]

Steps:
  1. sources_ranked.csv ke har source channel (competitors chhod kar) ki latest videos (yt-dlp, sirf metadata)
  2. Discovery: ego lite se YouTube search (is hafte ki GoPro/helmet-cam videos) → naye channels → LLM audit
     (official unit / apni footage wala soldier = add; faceless repost/competitor = sirf report)
  3. Nayi videos: thumbnail triage (stageA) → candidates → ego lite full-video storyboard → strict judge (stageC)
     → age-restricted = YouTube auto-frames judge → repost ho to asli unit trace
  4. videos_all + videos_usable + keep/maybe/aggregator CSVs + compilation_picks + review page update
  5. sources/WEEKLY-LOG.md + sources/new_channels_weekly.md, competitor_videos.csv refresh, git commit + push
"""
import argparse, csv, datetime, glob, json, os, re, subprocess, sys, time, urllib.request, collections

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SRC = os.path.join(ROOT, 'sources'); RAW = os.path.join(SRC, 'raw'); FIL = os.path.join(ROOT, 'tools', 'filter')
WORK = os.path.expanduser(os.environ.get('WORK', '~/Documents/Remotion/war-studio-work')).rstrip('/')
os.environ['WORK'] = WORK
TODAY = datetime.date.today().strftime('%Y%m%d'); PFX = f'wk{TODAY}_'
ORIG = ('OFFICIAL_UNIT', 'OWN_FOOTAGE_CREATOR')
URL = os.environ.get('VISION_URL', 'https://api.openlux.ai/v1/chat/completions')
QUERIES = ['gopro combat footage ukraine', 'helmet cam combat ukraine', 'bodycam assault trench ukraine',
           'штурм gopro окоп', 'бойове відео gopro штурм', 'ukrainian brigade gopro assault', 'international legion gopro combat',
           'first person combat footage', 'helmet camera firefight', 'foreign volunteer combat footage ukraine']

def log(*a): print(time.strftime('%H:%M:%S'), *a, flush=True)
def sh(cmd, env=None, check=False):
    log('$', cmd if isinstance(cmd, str) else ' '.join(cmd))
    return subprocess.run(cmd, shell=isinstance(cmd, str), env={**os.environ, **(env or {})}, check=check)
def jl(p): return [json.loads(l) for l in open(p) if l.strip()] if os.path.exists(p) else []
def num(v):
    try: return float(v)
    except Exception: return 0.0

def llm(prompt, max_tokens=1500):
    key = os.environ.get('VISION_API_KEY')
    if not key: raise SystemExit('VISION_API_KEY env set karo (key repo mein kabhi nahi).')
    body = json.dumps({"model": os.environ.get('VISION_MODEL', 'gemini-3.8-flash'), "messages": [{"role": "user", "content": prompt}],
                       "temperature": 0.1, "reasoning_effort": "low", "max_tokens": max_tokens}).encode()
    for att in range(4):
        try:
            r = urllib.request.Request(URL, body, {"Content-Type": "application/json", "Authorization": "Bearer " + key})
            t = json.load(urllib.request.urlopen(r, timeout=120))['choices'][0]['message']['content']
            return json.loads(t[t.find('{'):t.rfind('}') + 1])
        except Exception as e:
            err = e; time.sleep(3 + 4 * att)
    log('LLM fail', err); return None

def ytdlp_flat(url, n):
    p = subprocess.run(['yt-dlp', '--flat-playlist', '-J', '--playlist-end', str(n), '--extractor-args', 'youtubetab:approximate_date', url],
                       capture_output=True, text=True, timeout=300)
    if p.returncode != 0: log('yt-dlp fail', url, p.stderr[-200:]); return None
    d = json.loads(p.stdout)
    d.pop('_version', None)
    for e in d.get('entries') or []:
        for k in ('thumbnails', '__x_forwarded_for_ip', 'release_timestamp'): e.pop(k, None)
    return d

# ---------------------------------------------------------------- state
def load_state():
    rows = json.load(open(os.path.join(SRC, 'videos_all.json')))
    ranked = list(csv.DictReader(open(os.path.join(SRC, 'sources_ranked.csv'))))
    return rows, ranked

# ---------------------------------------------------------------- 1. fetch new uploads
def fetch_new(rows, ranked, per_channel, extra_channels, only_import=False, import_max=3000):
    have = {r['id'] for r in rows}
    chans = [] if only_import else [(c['channel_id'], c['channel'], c.get('origin', ''), c.get('tier', '')) for c in ranked if c.get('channel_id') and c.get('tier') != '5']
    chans += [(c['channel_id'], c['channel'], c['origin'], 'new') for c in extra_channels]
    newc = {c['channel_id'] for c in extra_channels}
    seen = set(); total = 0
    for cid, name, origin, tier in chans:
        if cid in seen: continue
        seen.add(cid)
        d = ytdlp_flat(f'https://www.youtube.com/channel/{cid}/videos', import_max if cid in newc else per_channel)
        if not d: continue
        new = [e for e in d.get('entries') or [] if e.get('id') and e['id'] not in have]
        if not new: continue
        key = PFX + cid
        d['entries'] = new; d['channel_id'] = d.get('channel_id') or cid
        json.dump(d, open(os.path.join(RAW, key + '.json'), 'w'), ensure_ascii=False)
        total += len(new); log(f'{name[:30]:30} +{len(new)}')
    return total

def import_videos(rows, path):
    # search results → synthetic raw files per channel (sirf metadata; judge pipeline baaqi kaam karti hai)
    have = {r['id'] for r in rows}
    for f in glob.glob(os.path.join(RAW, '*.json')):
        if os.path.basename(f).startswith(PFX): continue
    def secs(t):
        try:
            p = [int(x) for x in str(t).split(':')]; v = 0
            for x in p: v = v * 60 + x
            return v
        except Exception: return None
    def views(t):
        m = re.search(r'([\d.,]+)\s*([KMB]?)', str(t).replace('\u00a0', ' '))
        if not m: return None
        n = float(m.group(1).replace(',', '')); return int(n * {'': 1, 'K': 1e3, 'M': 1e6, 'B': 1e9}[m.group(2)])
    by = collections.defaultdict(list)
    for o in jl(path):
        if o.get('id') in have or not o.get('channel_id'): continue
        have.add(o['id'])
        by[o['channel_id']].append({'id': o['id'], 'title': o.get('title'), 'duration': secs(o.get('length')), 'view_count': views(o.get('views_text')), 'url': 'https://www.youtube.com/watch?v=' + o['id']})
    n = 0
    for cid, es in by.items():
        key = PFX + 'sv_' + cid; p = os.path.join(RAW, key + '.json')
        old = json.load(open(p)).get('entries', []) if os.path.exists(p) else []
        ids = {e['id'] for e in old}; es = old + [e for e in es if e['id'] not in ids]
        json.dump({'channel': next((o.get('channel') for o in jl(path) if o.get('channel_id') == cid), cid), 'channel_id': cid, 'entries': es}, open(p, 'w'), ensure_ascii=False)
        n += len(es) - len(old)
    log('imported search videos', n, 'from', len(by), 'channels'); return n

# ---------------------------------------------------------------- 2. discovery via ego lite
EGO_SEARCH = r'''
import fs from 'node:fs';
const NAME="war-studio youtube metadata";
const entry=(await listTaskSpaces()).find(s=>s.name===NAME);
const task = !entry ? await createTaskSpace(NAME) : entry.ownership==='user' ? await claimTaskSpace(NAME) : entry.ownership==='agentDelegatedToUser' ? await takeOverTaskSpace(NAME) : await useTaskSpace(NAME);
const page = task.page("p1");
const Q = __QUERIES__; const out = {};
for (const q of Q) {
  await page.goto('https://www.youtube.com/results?search_query='+encodeURIComponent(q)+'&sp=EgQIBBAB');  // this month, videos
  await page.waitForTimeout(2500);
  const items = await page.evaluate(() => {
    const d = window.ytInitialData; const res = [];
    const walk = o => { if (!o || typeof o !== 'object') return; if (o.videoRenderer) { const v=o.videoRenderer;
      const ch = v.ownerText?.runs?.[0]; res.push({id:v.videoId, title:v.title?.runs?.map(r=>r.text).join(''), channel:ch?.text,
        channel_id: ch?.navigationEndpoint?.browseEndpoint?.browseId, views: v.viewCountText?.simpleText||'', len: v.lengthText?.simpleText||''}); }
      for (const k in o) walk(o[k]); };
    walk(d); return res; });
  out[q] = items; console.log(q, items.length);
}
fs.writeFileSync('__OUT__', JSON.stringify(out));
await task.finish({ keep: [] });
'''

def discover(ranked, rows):
    known = {c['channel_id'] for c in ranked}
    for f in glob.glob(os.path.join(RAW, '*.json')):
        try: known.add(json.load(open(f)).get('channel_id'))
        except Exception: pass
    outp = os.path.join(WORK, f'search_{TODAY}.json')
    js = EGO_SEARCH.replace('__QUERIES__', json.dumps(QUERIES)).replace('__OUT__', outp)
    p = subprocess.run(['ego-browser', 'nodejs'], input=js, text=True, capture_output=True, timeout=900)
    log(p.stdout[-600:], p.stderr[-300:])
    if not os.path.exists(outp): return [], []
    found = collections.defaultdict(list)
    for q, items in json.load(open(outp)).items():
        for it in items:
            if it.get('channel_id') and it['channel_id'] not in known: found[it['channel_id']].append(it)
    report, add = [], []
    for cid, its in sorted(found.items(), key=lambda kv: -len(kv[1]))[:25]:
        d = ytdlp_flat(f'https://www.youtube.com/channel/{cid}/videos', 25) or {}
        titles = [e.get('title') for e in (d.get('entries') or [])][:25]
        a = llm(f'''A YouTube channel appeared in searches for first-person (GoPro/helmet-cam) war combat footage.
Channel: "{its[0].get('channel')}" ({cid}). Description: {(d.get('description') or '')[:600]}
Recent titles: {json.dumps(titles, ensure_ascii=False)}
Classify who it is. Return ONLY JSON: {{"origin":"OFFICIAL_UNIT|OWN_FOOTAGE_CREATOR|AGGREGATOR_REPOST|TRANSLATOR|COMMENTARY_OR_REACTION|OTHER",
"side":"Ukraine|Russia|US/NATO|Israel|Other","gopro_share":0-100 (share of titles that look like real first-person combat footage),
"faceless_repost":true|false,"why":"<=20 words evidence"}}
OFFICIAL_UNIT = an army unit/brigade/ministry channel. OWN_FOOTAGE_CREATOR = a soldier posting his own footage. Reposters of others' footage = AGGREGATOR_REPOST.''') or {}
        row = dict(channel=its[0].get('channel'), channel_id=cid, url=f'https://www.youtube.com/channel/{cid}', hits=len(its),
                   origin=a.get('origin', '?'), side=a.get('side', '?'), gopro_share=a.get('gopro_share', 0), why=a.get('why', ''),
                   example=f"https://www.youtube.com/watch?v={its[0]['id']}")
        report.append(row)
        if row['origin'] in ORIG and num(row['gopro_share']) >= 15 and row['side'] != 'Russia' or (row['origin'] in ORIG and row['side'] == 'Russia' and num(row['gopro_share']) >= 30):
            add.append(row)
    return report, add

# ---------------------------------------------------------------- 3. judge
def judge(dry):
    env = {'PAT': PFX, 'OUT': f'{WORK}/stageA.jsonl', 'MINDUR': '20'}
    sh([sys.executable, os.path.join(FIL, 'thumbs_dl.py'), PFX], env={'MINDUR': '20'})
    if dry: return
    sh([sys.executable, os.path.join(FIL, 'stageA.py')], env=env)
    A = {o['id']: o for o in jl(f'{WORK}/stageA.jsonl')}
    ent = {}
    for f in glob.glob(os.path.join(RAW, PFX + '*.json')):
        for e in json.load(open(f)).get('entries') or []: ent[e['id']] = (os.path.basename(f)[:-5], e)
    have = {os.path.basename(f)[:-5] for f in glob.glob(f'{WORK}/fv_detail/*.json')}
    C = []
    for i, (key, e) in ent.items():
        a = A.get(i); dur = e.get('duration') if e.get('duration') is not None else 60
        if not a: continue
        if (a.get('cat') in ('POV_COMBAT', 'MIXED') and dur >= 20) or (a.get('cat') == 'POV_NONCOMBAT' and dur >= 60) or (a.get('cat') in ('DOCUMENTARY', 'STORY') and dur >= 900):
            C.append(i)
    need = [i for i in C if i not in have]  # storyboard pehle se ho to dobara ego mat chalao (resume)
    open(f'{WORK}/wk_ids.txt', 'w').write('\n'.join(need) + '\n')
    log('candidates', len(C), 'need storyboard', len(need))
    if C:
        if need: sh(['bash', os.path.join(FIL, 'ego_run.sh'), f'{WORK}/wk_ids.txt', f'{WORK}/fv_detail', '1', str(len(need) + 10), '6', '1200'])
        sh([sys.executable, os.path.join(FIL, 'stageC.py'), f'{WORK}/fv_detail', f'{WORK}/stageC.jsonl'], env={'PAR': os.environ.get('PAR', '12')})
        age = [i for i in C if os.path.exists(f'{WORK}/fv_detail/{i}.json') and
               json.load(open(f'{WORK}/fv_detail/{i}.json')).get('playability') in ('AGE_CHECK_REQUIRED', 'CONTENT_CHECK_REQUIRED')]
        done = {o['id'] for o in jl(f'{WORK}/stageC_age.jsonl')}
        age = [i for i in age if i not in done]
        if age:
            open(f'{WORK}/age_ids.txt', 'w').write('\n'.join(age) + '\n')
            sh([sys.executable, os.path.join(FIL, 'age_judge.py')])
    finish_ego()

def finish_ego():
    js = 'const e=(await listTaskSpaces()).find(s=>s.name==="war-studio youtube metadata");\nif(e){const t=await useTaskSpace("war-studio youtube metadata"); await t.finish({keep:[]});}\nconsole.log("ego finished");'
    subprocess.run(['ego-browser', 'nodejs'], input=js, text=True, capture_output=True, timeout=120)

# ---------------------------------------------------------------- 4. decide (same rules as merge.py)
REJ = {'DOCUMENTARY': 'documentary / produced package', 'INTERVIEW': 'interview / talking head', 'STORY': 'single soldier life story / profile',
       'NEWS': 'news report / statement', 'MONTAGE_PROMO': 'montage / promo / recruitment', 'DRONE': 'drone-only footage',
       'OTHER': 'not combat (event, equipment, training, misc)', 'POV_NONCOMBAT': 'first-person but no combat', 'MIXED': 'mixed compilation'}

def decide_new(ranked, extra):
    A = {o['id']: o for o in jl(f'{WORK}/stageA.jsonl')}
    C = {o['id']: o for o in jl(f'{WORK}/stageC.jsonl') + jl(f'{WORK}/stageC_age.jsonl')}
    origin = {c['channel_id']: c.get('origin', '') for c in ranked}
    origin.update({c['channel_id']: c['origin'] for c in extra})
    out = []
    for f in glob.glob(os.path.join(RAW, PFX + '*.json')):
        d = json.load(open(f)); key = os.path.basename(f)[:-5]
        for e in d.get('entries') or []:
            vid = e['id']; a = A.get(vid)
            if not a and vid not in C: continue
            a = a or {'cat': '(frames only)', 'side': ''}
            det = {}
            p = f'{WORK}/fv_detail/{vid}.json'
            if os.path.exists(p):
                try: det = json.load(open(p))
                except Exception: det = {}
            dur = det.get('duration') or e.get('duration'); views = det.get('view_count') or e.get('view_count')
            date = det.get('upload_date') or (datetime.date.fromtimestamp(e['timestamp']).strftime('%Y%m%d') if e.get('timestamp') else '')
            c = C.get(vid); score = combat = run = None
            if c:
                v = c.get('verdict'); why = c.get('why'); typ = c.get('format'); pov = c.get('pov_share')
                method = 'age-restricted: YouTube auto-frames 25/50/75% + thumbnail' if c.get('method') == 'age_restricted_4frames' else 'full-video storyboard (ego lite, ~600 frames)'
                score = c.get('commentary_score'); combat = c.get('combat_share'); run = c.get('longest_pov_run_tiles')
                if v in ('REJECT', 'MAYBE', 'KEEP') and (pov or 0) >= 70 and (combat or 0) >= 50 and (dur or 0) < 300 and (c.get('interview_share') or 0) <= 15:
                    v = 'CLIP'; why = 'short strong POV combat clip — use in multi-clip compilations — ' + (why or '')
                elif v == 'REJECT' and (pov or 0) >= 70 and c.get('format') in ('raw_pov', 'pov_compilation') and (combat or 0) >= 10 and (c.get('interview_share') or 0) <= 15 and (dur or 0) >= 120:
                    v = 'MAYBE'; why = 'POV but low-intensity (patrol/clearing/tension, little firefight) — story-style commentary only — ' + (why or '')
                elif v == 'REJECT' and c.get('format') in ('pov_doc_mix', 'documentary', 'interview') and (pov or 0) >= 30 and (combat or 0) * (dur or 0) / 100 >= 480:
                    v = 'MAYBE'; why = f"documentary with ~{int((combat or 0)*(dur or 0)/6000)} min of POV combat inside — cut those segments — " + (why or '')
                if c.get('facecam_overlay'): v = 'REJECT'; why = 'face-cam / reaction overlay — ' + (why or '')
            else:
                v = 'REJECT'; method = 'thumbnail'; typ = a['cat'].lower(); pov = None
                why = REJ.get(a['cat'], a['cat']) + ' — ' + (a.get('why') or '')
            if det.get('playability') in ('AGE_CHECK_REQUIRED', 'CONTENT_CHECK_REQUIRED'):
                why = 'YouTube age-restricted / graphic (limited ads, blur needed) — ' + (why or '')
            if a.get('side') == 'Hamas' or 'eyes of hamas' in (e.get('title') or '').lower():
                v = 'REJECT'; why = 'extremist-produced footage — never use — ' + (why or '')
            if v == 'KEEP' and (dur or 0) < 90 and not c: v = 'CLIP'
            subs = det.get('subs', [])
            out.append(dict(decision=v, url='https://www.youtube.com/watch?v=' + vid, id=vid, title=e.get('title'), channel=d.get('channel'),
                channel_key=key, group='weekly', views=views, date=f"{date[:4]}-{date[4:6]}-{date[6:]}" if date else '', length_sec=dur,
                length=(f"{int(dur)//60}:{int(dur)%60:02d}" if dur else ''), side=a.get('side'), thumb_class=a['cat'], frames_type=typ,
                pov_share=pov, combat_share=combat, longest_pov_run=run, commentary_score=score, channel_origin=origin.get(d.get('channel_id'), ''),
                traced_original='', traced_link='', checked_by=method, reason=why,
                en_subs=('yes' if any(s.startswith('en') and 'auto' not in s for s in subs) else ('auto' if any(s.startswith('en') for s in subs) else '?'))))
    return out

# ---------------------------------------------------------------- 5. write everything
USE = {'KEEP': 'full commentary video (15-25 min)', 'CLIP': 'compilation clip / Shorts (W06/W07/W09/W10)', 'MAYBE': 'cut POV segments'}
EM = re.compile(r'[\w.+-]+@[\w-]+\.[\w.]+')

def write_all(rows):
    order = {'KEEP': 0, 'CLIP': 1, 'MAYBE': 2, 'REJECT': 3}
    rows.sort(key=lambda r: (r['channel_key'], order.get(r['decision'], 3), -num(r.get('views'))))
    cols = list(rows[0].keys())
    def w(name, rs):
        with open(os.path.join(SRC, name), 'w', newline='') as f:
            wr = csv.DictWriter(f, cols, extrasaction='ignore'); wr.writeheader(); wr.writerows(rs)
    w('videos_all.csv', rows)
    w('videos_keep.csv', sorted([r for r in rows if r['decision'] in ('KEEP', 'CLIP') and r['channel_origin'] in ORIG], key=lambda r: (r['decision'] != 'KEEP', -num(r['commentary_score']), -num(r['views']))))
    w('videos_maybe_cut_segments.csv', sorted([r for r in rows if r['decision'] == 'MAYBE' and r['channel_origin'] in ORIG], key=lambda r: (-num(r['commentary_score']), -num(r['views']))))
    w('videos_keep_from_aggregators.csv', sorted([r for r in rows if r['decision'] in USE and r['channel_origin'] not in ORIG], key=lambda r: (not r['traced_original'], r['decision'] != 'KEEP', -num(r['views']))))
    U = []
    for r in rows:
        if r['decision'] not in USE: continue
        if r['channel_origin'] in ORIG: credit = r['channel']; via = 'original channel'
        elif r['traced_original']: credit = r['traced_original'] + ((' — ' + r['traced_link']) if r['traced_link'] else ''); via = 're-upload on ' + str(r['channel']) + ' (find original first)'
        else: continue
        U.append({'use_as': USE[r['decision']], 'credit_original': credit, 'found_via': via, **r})
    U.sort(key=lambda r: (['KEEP', 'CLIP', 'MAYBE'].index(r['decision']), r['found_via'] != 'original channel', -num(r['commentary_score']), -num(r['views'])))
    with open(os.path.join(SRC, 'videos_usable.csv'), 'w', newline='') as f:
        wr = csv.DictWriter(f, list(U[0].keys())); wr.writeheader(); wr.writerows(U)
    json.dump(rows, open(os.path.join(SRC, 'videos_all.json'), 'w'), ensure_ascii=False, indent=0)
    return U

def seed_trace(rows):
    # trace.py sirf woh rows trace kare jo pehle kabhi nahi hui (purani rows 'done' mark)
    p = f'{WORK}/trace.jsonl'; done = {o['id'] for o in jl(p)}
    with open(p, 'a') as f:
        for r in rows:
            if r['id'] not in done:
                f.write(json.dumps({'id': r['id'], 'traced': bool(r.get('traced_original')), 'original_source': r.get('traced_original', ''),
                                    'source_link': r.get('traced_link', ''), 'seed': True}, ensure_ascii=False) + '\n')

def apply_trace(rows):
    T = {o['id']: o for o in jl(f'{WORK}/trace.jsonl')}
    for r in rows:
        t = T.get(r['id'])
        if t and t.get('traced') and not r.get('traced_original'):
            r['traced_original'] = EM.sub('[email removed]', str(t.get('original_source') or ''))
            r['traced_link'] = EM.sub('[email removed]', str(t.get('source_link') or ''))

def refresh_competitors():
    p = os.path.join(ROOT, 'analysis', 'competitor_videos.csv')
    rows = list(csv.DictReader(open(p))); have = {r['url'][-11:] for r in rows}
    chans = {}
    for r in rows: chans.setdefault(r['key'], r['channel'])
    ids = {}
    for f in glob.glob(os.path.join(RAW, 'comp*.json')):
        try: ids[os.path.basename(f)[:-5]] = json.load(open(f)).get('channel_id')
        except Exception: pass
    added = 0
    for key, name in chans.items():
        cid = ids.get(key)
        if not cid: continue
        d = ytdlp_flat(f'https://www.youtube.com/channel/{cid}/videos', 15)
        for e in (d or {}).get('entries') or []:
            if e['id'] in have: continue
            rows.append(dict(channel=name, key=key, url='https://www.youtube.com/watch?v=' + e['id'], title=e.get('title'), views=e.get('view_count') or 0,
                             date=datetime.date.fromtimestamp(e['timestamp']).isoformat() if e.get('timestamp') else '', length_min=round((e.get('duration') or 0) / 60, 1)))
            added += 1
    with open(p, 'w', newline='') as f:
        w = csv.DictWriter(f, list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    return added

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--per-channel', type=int, default=40); ap.add_argument('--no-discover', action='store_true')
    ap.add_argument('--no-push', action='store_true'); ap.add_argument('--dry', action='store_true')
    ap.add_argument('--import-channels', help='jsonl: channel_id,name,origin,side,evidence → saari videos import (naye original channels)')
    ap.add_argument('--import-videos', help='jsonl: id,title,channel,channel_id,length,views_text (search se mili videos)')
    ap.add_argument('--only-import', action='store_true', help='purane channels fetch mat karo, sirf import')
    ap.add_argument('--import-max', type=int, default=3000); ap.add_argument('--prefix')
    ap.add_argument('--rejudge', action='store_true', help='is prefix ki saari raw files dobara judge + decide (resume ke liye)')
    a = ap.parse_args()
    global PFX
    if a.prefix: PFX = a.prefix
    os.makedirs(WORK, exist_ok=True)
    rows, ranked = load_state()
    seed_trace(rows); before = collections.Counter(r['decision'] for r in rows)
    usable_before = sum(1 for _ in csv.DictReader(open(os.path.join(SRC, 'videos_usable.csv'))))
    report, extra = ([], []) if a.no_discover else discover(ranked, rows)
    if a.import_channels:
        known = {c['channel_id'] for c in ranked}
        for o in jl(a.import_channels):
            if o['channel_id'] in known: continue
            extra.append(dict(channel=o.get('name') or o.get('channel'), channel_id=o['channel_id'], url=f"https://www.youtube.com/channel/{o['channel_id']}",
                              origin=o.get('origin', ''), side=o.get('side', ''), gopro_share=o.get('gopro_share', ''), why=o.get('evidence') or o.get('why', '')))
    n_new = fetch_new(rows, ranked, a.per_channel, extra, a.only_import, a.import_max)
    if a.import_videos: n_new += import_videos(rows, a.import_videos)
    log('new videos', n_new)
    if n_new or a.rejudge: judge(a.dry)
    if a.dry: log('dry run: stop'); return
    new_rows = decide_new(ranked, extra) if (n_new or a.rejudge) else []
    have = {r['id'] for r in rows}
    rows += [r for r in new_rows if r['id'] not in have]
    write_all(rows)
    if any(r['decision'] in USE and r['channel_origin'] not in ORIG for r in new_rows):
        sh([sys.executable, os.path.join(FIL, 'trace.py'), f'{WORK}/trace.jsonl'])
        apply_trace(rows)
    U = write_all(rows)
    if extra:  # naye original channels ko sources_ranked.csv mein jodo (tier 3, weekly)
        p = os.path.join(SRC, 'sources_ranked.csv'); R = list(csv.DictReader(open(p)))
        for c in extra:
            R.append({**{k: '' for k in R[0]}, 'rank': len(R) + 1, 'tier': '3', 'channel': c['channel'], 'url': c['url'], 'channel_id': c['channel_id'],
                      'type': 'weekly discovery', 'listed_by': 'weekly ego-lite search', 'side': c['side'], 'origin': c['origin'], 'audit_evidence': c['why']})
        with open(p, 'w', newline='') as f:
            w = csv.DictWriter(f, list(R[0].keys())); w.writeheader(); w.writerows(R)
    sh([sys.executable, os.path.join(ROOT, 'tools', 'compile', 'themes.py')])
    sh([sys.executable, os.path.join(FIL, 'build_review.py')])
    comp = refresh_competitors()
    after = collections.Counter(r['decision'] for r in rows)
    nc = collections.Counter(r['decision'] for r in new_rows)
    with open(os.path.join(SRC, 'new_channels_weekly.md'), 'a') as f:
        f.write(f"\n## {datetime.date.today()}\n")
        if not report: f.write('- (discovery off / kuch nahi mila)\n')
        for r in report:
            f.write(f"- {'✅ ADDED' if r in extra else '·'} [{r['channel']}]({r['url']}) · {r['origin']} · {r['side']} · GoPro ~{r['gopro_share']}% · {r['why']} · e.g. {r['example']}\n")
    with open(os.path.join(SRC, 'WEEKLY-LOG.md'), 'a') as f:
        f.write(f"\n## {datetime.date.today()}\n- Nayi videos check: {n_new} → KEEP {nc['KEEP']} · CLIP {nc['CLIP']} · MAYBE {nc['MAYBE']} · REJECT {nc['REJECT']}\n"
                f"- videos_usable.csv: {usable_before} → **{len(U)}**\n- Naye original channels add: {len(extra)} (report: `new_channels_weekly.md`)\n"
                f"- Competitor videos naye: {comp}\n- Total rows: {sum(after.values())} ({dict(after)})\n")
    log('DONE usable', usable_before, '->', len(U))
    if not a.no_push: push()

def push():
    os.chdir(ROOT)
    bad = subprocess.run("git diff --cached --name-only >/dev/null; git add -A sources analysis review && git diff --cached | grep -nE 'sk-[A-Za-z0-9]{20}|AIza[0-9A-Za-z_-]{20}|ghp_[A-Za-z0-9]{20}|@gmail\\.com' | head -3",
                         shell=True, capture_output=True, text=True).stdout.strip()
    if bad: log('SECRET-LIKE TEXT FOUND, NOT PUSHING:\n' + bad); return
    sh(f'git commit -q -m "weekly refresh {datetime.date.today()}" && git push -q', check=False)

if __name__ == '__main__':
    main()
