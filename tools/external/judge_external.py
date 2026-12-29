#!/usr/bin/env python3
"""Har external candidate ko vision LLM se judge karo (3-6 frame thumbnails + title/description).

Key sirf shell env se:  export VISION_API_KEY=...      (kabhi file mein mat likho)
Optional: VISION_URL (default OpenLux), VISION_MODEL (default gemini-3.8-flash), JUDGE_WORKERS (12),
          JUDGE_ALL=1 (text-cue ke baghair wale items bhi judge karo), JUDGE_LIMIT=N.
Run:  python3 judge_external.py                 -> candidates.jsonl (append/resume) + external_videos.csv
      python3 judge_external.py --csv-only      -> sirf CSV dobara banao
Sirf thumbnails download hoti hain ($EXT_WORK/frames/), video kabhi nahi.
"""
import base64, csv, glob, hashlib, json, os, re, sys, time, urllib.request, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import WORK, get, read_jsonl, scrub, dumps

URL = os.environ.get('VISION_URL', 'https://api.openlux.ai/v1/chat/completions')
MODEL = os.environ.get('VISION_MODEL', 'gemini-3.8-flash')
OUT = os.environ.get('JUDGE_OUT') or os.path.join(WORK, 'candidates.jsonl')  # JUDGE_OUT: parallel run, cat into candidates.jsonl later
CSV = os.path.join(WORK, 'external_videos.csv')
FR = os.path.join(WORK, 'frames')

POV = re.compile(r"helmet ?cam|helmet camera|helmetcam|head ?cam|gopro|go pro|\bpov\b|first[- ]person|body ?cam|"
                 r"нашлем|на шлеме|шолом|від першої особи|от первого лица|камера бойца|с камеры", re.I)
COMBAT = re.compile(r"firefight|fire fight|contact|ambush|assault|clearing|engagement|gun ?battle|gunfight|attack|"
                    r"taliban|insurgent|enemy|storm|trench|raid|combat|fighting|battle|clash|shootout|liberat|frontline|front line|"
                    r"positions|штурм|\bбо(й|и|я|ю|ев|ём|ях)|\bбі(й|ї|ю|єм)|бойов|боев|зачист|окоп|атак|засад|позиц|наступ", re.I)

PROMPT = """You are a strict footage researcher for a war-commentary channel. The channel ONLY wants REAL first-person
combat footage: helmet-cam / GoPro / bodycam of soldiers in actual firefights, assaults, ambushes, trench or house clearing.

Item source: {source}
Title: {title}
Length: {length}
Description / metadata: {desc}

You get {n} frames sampled across the video (or a poster image). Judge the WHOLE video from frames + text.
Return ONLY JSON:
{{"pov_share": 0-100 (estimated % of runtime that is first-person helmet/body/GoPro camera),
 "combat_share": 0-100 (% showing real combat: shooting, explosions under fire, assault, contact, clearing),
 "is_training": true/false (exercise, range, demo, course, live-fire training, airsoft, reenactment),
 "is_drone_only": true/false,
 "extremist_produced": true/false (made by ISIS/Hamas/al-Qaeda or similar terrorist media; watermarks like Amaq, al-Qassam),
 "format": "raw_pov" | "pov_compilation" | "documentary" | "news" | "other",
 "side": "short guess of army/unit shown, or unknown",
 "commentary_score": 1-10 (how good as base footage for a 15-25 min or Shorts first-person combat commentary video),
 "verdict": "KEEP" | "MAYBE" | "REJECT",
 "why": "one short sentence"}}
Rules: KEEP = mostly first-person REAL combat and commentary_score >= 7. MAYBE = has usable real POV combat segments
but mixed (news package with long POV, compilation with drone, unclear real vs training, short).
REJECT = training/exercise/range/parade/ceremony, news packages without long POV, drone-only, artillery from afar,
video games, airsoft, police, interviews, slideshows, WWII/old newsreel without first-person view, extremist-produced.
Be strict. If frames are unclear, lean MAYBE/REJECT, never KEEP on title alone."""


LOWVALUE = re.compile(r"tvarchive|tvnews|prelinger|PeriscopeFilm|ephemera|feature_films|classic_tv|radioprograms", re.I)
YTID = re.compile(r"^youtube-([\w-]{11})$|(?:youtube\.com/watch\?v=|youtu\.be/)([\w-]{11})")


def yt_id(it):
    m = YTID.search(it['id']) or YTID.search(it.get('description', '') or '')
    return (m.group(1) or m.group(2)) if m else None


def known_youtube_ids():
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'sources', 'videos_all.csv')
    try:
        return {r['id'] for r in csv.DictReader(open(p))}
    except Exception:
        return set()


def key(it):
    return f"{it['source']}::{it['id']}"


def cue(it):
    t = f"{it.get('title','')} {it.get('description','')[:600]} {it.get('subject','')}"
    return (2 if POV.search(t) else 0) + (1 if COMBAT.search(t) else 0)


def _fetch(args):
    u, p = args
    if os.path.exists(p) and os.path.getsize(p) >= 500:
        return p
    try:
        b = get(u, raw=True, timeout=30, tries=2)
        if len(b) < 500 or b[:15].lower().startswith((b'<!doctype', b'<html')):
            return None
        open(p, 'wb').write(b)
        return p
    except Exception:
        return None


def fetch_frames(it):
    d = os.path.join(FR, it['source'], hashlib.md5(it['id'].encode()).hexdigest()[:12])
    os.makedirs(d, exist_ok=True)
    jobs = [(u, os.path.join(d, f'{i:02d}.jpg')) for i, u in enumerate(it.get('frames', [])[:6])]
    with cf.ThreadPoolExecutor(6) as ex:  # frames in parallel (Commons seek-thumbs can be slow to render)
        return [p for p in ex.map(_fetch, jobs) if p]


def mime(p):
    b = open(p, 'rb').read(12)
    return 'image/png' if b.startswith(b'\x89PNG') else 'image/webp' if b[8:12] == b'WEBP' else 'image/jpeg'


def call(it, frames):
    L = it.get('length_sec')
    content = [{"type": "text", "text": PROMPT.format(source=it['source'], title=it.get('title', '')[:300],
                length=f'{L}s' if L else 'unknown', desc=(it.get('description') or '')[:1200].replace('\n', ' '),
                n=len(frames))}]
    for p in frames:
        content.append({"type": "image_url", "image_url": {"url": f"data:{mime(p)};base64," + base64.b64encode(open(p, 'rb').read()).decode()}})
    body = json.dumps({"model": MODEL, "messages": [{"role": "user", "content": content}], "temperature": 0.1,
                       "reasoning_effort": "low", "max_tokens": int(os.environ.get("JUDGE_MAX_TOKENS", "3000"))}).encode()
    last = None
    for a in range(4):
        try:
            r = urllib.request.Request(URL, body, {"Content-Type": "application/json", "Authorization": "Bearer " + os.environ['VISION_API_KEY']})
            t = json.load(urllib.request.urlopen(r, timeout=240))['choices'][0]['message']['content']
            m = re.search(r'\{.*\}', t, re.S)
            return json.loads(m.group(0))
        except Exception as e:
            last = e
            time.sleep(5 * (a + 1))
    return {"verdict": "ERROR", "why": str(last)[:200]}


def enforce(j, n_frames):
    v = str(j.get('verdict', 'REJECT')).upper()
    sc = int(j.get('commentary_score') or 0)
    if j.get('extremist_produced') or j.get('is_training') or j.get('is_drone_only'):
        v = 'REJECT'
    if v == 'KEEP' and (sc < 7 or j.get('format') not in ('raw_pov', 'pov_compilation') or int(j.get('pov_share') or 0) < 50):
        v = 'MAYBE'
    if v == 'KEEP' and n_frames < 2:
        v = 'MAYBE'  # one poster frame is not enough proof for KEEP
    j['verdict'] = v
    return j


def judge_one(it):
    frames = fetch_frames(it)
    if not frames:
        j = {"verdict": "REJECT", "why": "no frames available to check"}
    else:
        j = enforce(call(it, frames), len(frames))
    rec = {k: v for k, v in it.items() if k not in ('frames',)}
    rec.update({'key': key(it), 'frames_checked': len(frames), 'judge': j, 'judged_at': time.strftime('%Y-%m-%d %H:%M')})
    return rec


def pd_norm(v):
    v = (v or 'unknown').lower()
    return 'yes' if v.startswith('yes') else 'no' if v.startswith('no') else 'unknown'


def write_csv():
    rows = {}
    for r in read_jsonl(OUT):
        if r['key'] in rows and r['judge'].get('verdict') == 'ERROR':
            continue  # keep the earlier real verdict
        rows[r['key']] = r
    errs = [k for k, r in rows.items() if r['judge'].get('verdict') == 'ERROR']
    for k in errs:
        rows.pop(k)  # API errors are retried on the next run; not written to the CSV
    cols = ['decision', 'source', 'url', 'title', 'uploader_or_unit', 'date', 'length_sec', 'license', 'public_domain',
            'pov_share', 'combat_share', 'commentary_score', 'frames_checked', 'reason']
    order = {'KEEP': 0, 'MAYBE': 1, 'REJECT': 2, 'ERROR': 3}
    data = sorted(rows.values(), key=lambda r: (order.get(r['judge'].get('verdict'), 9), -int(r['judge'].get('commentary_score') or 0)))
    with open(CSV, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in data:
            j = r['judge']
            w.writerow([scrub(str(x)) for x in [j.get('verdict'), r['source'], r['url'], r.get('title', '')[:200], (r.get('uploader_or_unit') or '')[:150],
                        r.get('date', ''), r.get('length_sec') or '', (r.get('license') or '')[:120], pd_norm(r.get('public_domain')),
                        j.get('pov_share', ''), j.get('combat_share', ''), j.get('commentary_score', ''), r.get('frames_checked', 0),
                        (('[YouTube mirror ' + r['youtube_id'] + '] ' if r.get('youtube_id') else '') +
                         ('[training] ' if j.get('is_training') else '') + (j.get('format', '') + ': ' if j.get('format') else '') + (j.get('why') or ''))[:300]]])
    c = {}
    for r in data:
        c[(r['source'], r['judge'].get('verdict'))] = c.get((r['source'], r['judge'].get('verdict')), 0) + 1
    print('CSV ->', CSV, len(data), 'rows;', dict(sorted(c.items())), f'| {len(errs)} API errors left out (rerun to retry)')


def main():
    if '--csv-only' in sys.argv:
        return write_csv()
    if not os.environ.get('VISION_API_KEY'):
        sys.exit('export VISION_API_KEY first (shell only)')
    files = [a for a in sys.argv[1:] if a.endswith('.jsonl')] or sorted(glob.glob(os.path.join(WORK, '*_items.jsonl')))
    done = {r['key'] for r in read_jsonl(OUT) if r['judge'].get('verdict') != 'ERROR'}
    known = known_youtube_ids()
    items, skipped, low, dup = [], 0, 0, 0
    for fp in files:
        for it in read_jsonl(fp):
            if key(it) in done:
                continue
            y = yt_id(it)
            if y:
                it['youtube_id'] = y
                if y in known:  # already judged by the main YouTube pipeline (sources/videos_all.csv)
                    dup += 1; continue
            c = cue(it)
            if c == 0 and not os.environ.get('JUDGE_ALL') and it['source'] in ('archive.org', 'commons'):
                skipped += 1; continue
            if c == 1 and not os.environ.get('JUDGE_ALL') and LOWVALUE.search(it.get('collection', '')):
                low += 1; continue  # old newsreels / TV news / ephemeral films: practically never helmet-cam
            it['_cue'] = c
            items.append(it)
    items.sort(key=lambda x: (-x['_cue'], -(x.get('downloads') or 0)))
    lim = int(os.environ.get('JUDGE_LIMIT', 0) or 0)
    if lim:
        items = items[:lim]
    print(f'judging {len(items)} items; skipped: {skipped} no POV/combat words, {low} TV/newsreel collections, '
          f'{dup} already in sources/videos_all.csv (JUDGE_ALL=1 to include first two)', flush=True)
    with open(OUT, 'a') as f, cf.ThreadPoolExecutor(int(os.environ.get('JUDGE_WORKERS', 12))) as ex:
        for i, rec in enumerate(ex.map(judge_one, items)):
            rec.pop('_cue', None)
            f.write(dumps(rec) + '\n'); f.flush()
            if i % 25 == 0:
                j = rec['judge']
                print(f"  {i}/{len(items)} {rec['source']} {j.get('verdict')} {j.get('commentary_score')} {rec.get('title','')[:60]}", flush=True)
    write_csv()


if __name__ == '__main__':
    main()
