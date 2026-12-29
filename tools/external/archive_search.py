#!/usr/bin/env python3
"""archive.org se first-person combat footage ke candidates (sirf metadata + frame thumbnails).

Run:  python3 archive_search.py            -> $EXT_WORK/archive_items.jsonl
      QUERIES_EXTRA="foo;;RAW:collection:x AND y" python3 archive_search.py   (aur queries; ARCHIVE_REFRESH=1 = dobara search)
Koi video download nahi hoti. .thumbs/ folder ki JPG frames (har ~30s) judge ke liye use hoti hain.
"""
import json, math, os, sys, time, urllib.parse, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import scrub, dumps, WORK, getjson, parse_len, is_pd, write_jsonl, text_ok

QUERIES = ["helmet cam", "helmet camera", "gopro combat", "combat footage", "firefight", "afghanistan combat",
           "iraq combat footage", "ukraine combat footage", "trench assault", "bodycam soldier", "headcam",
           "war footage gopro", "taliban firefight", "helmetcam", "helmet cam firefight", "gopro war",
           "combat gopro", "troops in contact", "штурм", "бойове відео", "бой gopro", "gopro штурм",
           "окопы штурм", "бой с камеры", "нашлемная камера", "камера на шлеме", "зачистка окопов"]
# Ukraine-war collections are big (14k+) and mixed; only POV/assault words inside them.
POVW = '(gopro OR "go pro" OR helmet OR headcam OR pov OR "first person" OR bodycam OR штурм OR assault OR storming OR trench OR firefight OR "close combat" OR зачистка OR окоп OR бой OR бій)'
QUERIES += [f'RAW:collection:russian-ukranian-df-archive AND {POVW}', f'RAW:collection:russia-ukraine-conflict AND {POVW}',
            f'RAW:collection:mirrortube AND {POVW} AND (ukraine OR russia OR afghanistan OR syria OR iraq OR war)']
QUERIES += [q for q in os.environ.get('QUERIES_EXTRA', '').split(';;') if q.strip()]
MIN_LEN, MAX_LEN = 30, 90 * 60
VIDEO_FMT = ('mpeg4', 'h.264', 'matroska', 'webm', 'quicktime', 'ogg video', 'mpeg2', 'avi', 'flash video',
             'windows media', '512kb mpeg4', 'h.264 ia', 'cinepack', 'mpeg1')
FL = ['identifier', 'title', 'description', 'date', 'licenseurl', 'collection', 'downloads', 'subject', 'creator']  # 'uploader' = email: never fetched


def search(q):
    out, page = [], 1
    while True:
        if q.startswith('RAW:'):  # raw Lucene query, e.g. collection-limited
            qq = f'({q[4:]}) AND mediatype:movies'
        else:
            qq = f'({q}) AND mediatype:movies' if ' ' not in q else f'("{q}" OR ({q})) AND mediatype:movies'
        params = [('q', qq), ('rows', 500), ('page', page), ('output', 'json')] + [('fl[]', f) for f in FL]
        d = getjson('https://archive.org/advancedsearch.php?' + urllib.parse.urlencode(params))
        r = d['response']
        out += r['docs']
        if page * 500 >= min(r['numFound'], 2000):
            return out, r['numFound']
        page += 1
        time.sleep(1)


def s(v):
    if isinstance(v, list):
        return ' '.join(map(str, v))
    return str(v or '')


def details(doc):
    try:
        return _details(doc)
    except Exception as e:
        return None, f'parse error {e}'


def _details(doc):
    ident = doc['identifier']
    try:
        d = getjson('https://archive.org/metadata/' + urllib.parse.quote(ident), timeout=90)
    except Exception as e:
        return None, f'metadata error {e}'
    m, files = d.get('metadata', {}), d.get('files', [])
    vids = []
    for f in files:
        fmt = (f.get('format') or '').lower()
        L = parse_len(f.get('length'))
        if L and (any(v in fmt for v in VIDEO_FMT) or f['name'].lower().endswith(('.mp4', '.mkv', '.webm', '.mov', '.avi', '.ogv', '.mpg', '.flv', '.wmv'))):
            vids.append((L, f))
    if not vids:
        return None, 'no video length'
    vids.sort(key=lambda x: -x[0])
    L, main = vids[0]
    if not (MIN_LEN <= L <= MAX_LEN):
        return None, f'length {L:.0f}s outside range'
    orig = main.get('original') or main['name']
    if isinstance(orig, list):
        orig = orig[0] if orig else main['name']
    base = os.path.splitext(str(orig))[0]
    thumbs = sorted(f['name'] for f in files if '.thumbs/' in f['name'] and f['name'].lower().endswith('.jpg'))
    mine = [t for t in thumbs if os.path.basename(t).startswith(os.path.basename(base))] or thumbs
    if len(mine) > 6:
        idx = [round(1 + i * (len(mine) - 2) / 5) for i in range(6)]
        mine = [mine[i] for i in sorted(set(idx))]
    frames = ['https://archive.org/download/%s/%s' % (urllib.parse.quote(ident), urllib.parse.quote(t)) for t in mine]
    if not frames:
        frames = ['https://archive.org/services/img/' + urllib.parse.quote(ident)]
    lic = s(m.get('licenseurl') or m.get('rights'))
    creator = s(m.get('creator'))
    usgov = any(k in (creator + s(m.get('collection'))).lower() for k in ('dvids', 'department of defense', 'u.s. army', 'us army', 'u.s. marine', 'national archives', 'naval', 'usmc'))
    pd = is_pd(lic)
    if pd != 'yes' and usgov:
        pd = 'likely (US gov creator, verify)'
    return {
        'source': 'archive.org', 'id': ident, 'url': 'https://archive.org/details/' + ident,
        'title': s(m.get('title')), 'description': s(m.get('description'))[:1500],
        'uploader_or_unit': creator or 'unknown (archive.org user upload)',  # uploader field is an email: never stored
        'date': s(m.get('date') or m.get('publicdate'))[:10], 'length_sec': round(L),
        'n_video_files': len(vids), 'license': lic, 'public_domain': pd,
        'collection': s(m.get('collection')), 'subject': s(m.get('subject'))[:300],
        'downloads': doc.get('downloads'), 'frames': frames,
    }, ''


def main():
    raw = os.path.join(WORK, 'archive_search_raw.json')
    if os.path.exists(raw) and not os.environ.get('ARCHIVE_REFRESH'):
        seen = {d['identifier']: d for d in json.load(open(raw))}
        print(f'reusing {raw} ({len(seen)} items); ARCHIVE_REFRESH=1 to search again', flush=True)
        queries = []
    else:
        seen, queries = {}, QUERIES
    for q in queries:
        try:
            docs, n = search(q)
        except Exception as e:
            print('search fail', q, e); continue
        new = 0
        for doc in docs:
            if doc['identifier'] not in seen:
                doc['_q'] = q; seen[doc['identifier']] = doc; new += 1
        print(f'{q!r}: found {n}, new {new}', flush=True)
        time.sleep(1)
    if queries:
        json.dump(list(seen.values()), open(raw, 'w'), ensure_ascii=False)
    keep, drop = [], {}
    for doc in seen.values():
        ok, why = text_ok(s(doc.get('title')), s(doc.get('description')), s(doc.get('subject')))
        if ok:
            keep.append(doc)
        else:
            drop[why] = drop.get(why, 0) + 1
    print(f'total {len(seen)} unique; text-prefilter keep {len(keep)}; dropped {drop}', flush=True)
    cache_p = os.path.join(WORK, 'archive_meta_cache.jsonl')
    cache = {}
    if os.path.exists(cache_p):
        for l in open(cache_p):
            c = json.loads(l); cache[c['id']] = c
    todo = [d for d in keep if d['identifier'] not in cache]
    print(f'metadata: {len(keep) - len(todo)} cached, {len(todo)} to fetch', flush=True)
    with open(cache_p, 'a') as cf_, cf.ThreadPoolExecutor(8) as ex:
        for i, (d, (r, w)) in enumerate(zip(todo, ex.map(details, todo))):
            c = {'id': d['identifier'], 'row': r, 'why': w}
            cache[c['id']] = c
            cf_.write(dumps(c) + '\n'); cf_.flush()
            if i % 100 == 0:
                print(f'  metadata {i}/{len(todo)}', flush=True)
    rows, why = [], {}
    for d in keep:
        c = cache.get(d['identifier'], {})
        if c.get('row'):
            rows.append(c['row'])
        else:
            k = (c.get('why') or 'missing').split(' ')[0]; why[k] = why.get(k, 0) + 1
    have = {r['id'] for r in rows}
    old = [c['row'] for c in cache.values() if c.get('row') and c['id'] not in have]
    rows += old  # keep items found by earlier search runs too (archive search results shift between runs)
    if old:
        print(f'  + {len(old)} items from earlier runs (cache)', flush=True)
    rows.sort(key=lambda r: -(r.get('downloads') or 0))
    write_jsonl(os.path.join(WORK, 'archive_items.jsonl'), rows)
    print(f'archive.org: {len(rows)} items -> archive_items.jsonl (dropped at metadata: {why})')


if __name__ == '__main__':
    main()
