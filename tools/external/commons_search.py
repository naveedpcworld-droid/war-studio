#!/usr/bin/env python3
"""Wikimedia Commons se war videos (category walk + file search). Sirf metadata + thumbnails.

Run:  python3 commons_search.py     -> $EXT_WORK/commons_items.jsonl
Note: kuch networks (PK) par commons.wikimedia.org ka SNI block hai. Agar direct na chale to script
same Wikimedia server ko en.wikipedia.org ke raste `Host: commons.wikimedia.org` header se call karti hai
(COMMONS_VIA=direct|wikipedia se force kar sakte ho).
Thumbnails thumb.wikimedia.org se: `500px-seek=<sec>-File.webm.jpg` = video ke us second ka frame.
"""
import json, os, re, sys, time, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import WORK, UA, parse_len, is_pd, write_jsonl, text_ok, NEG, EXTREMIST

ROOT_CATS = ["Category:Videos of the Russo-Ukrainian War", "Category:Videos of the Russian invasion of Ukraine",
             "Category:Videos of the War in Afghanistan (2001–2021)", "Category:Videos of the Iraq War",
             "Category:Videos of the Syrian civil war", "Category:Helmet camera videos",
             "Category:Videos of the Armed Forces of Ukraine", "Category:Videos of the National Guard of Ukraine"]
SEARCHES = ["helmet camera", "helmet cam", "headcam", "gopro combat", "bodycam soldier", "firefight", "combat footage",
            "storming positions", "trench assault", "штурм", "бій", "штурм позицій", "бойове відео", "зачистка"]
MAX_DEPTH = int(os.environ.get('COMMONS_DEPTH', 3))
MIN_LEN, MAX_LEN = 30, 90 * 60
VIA = os.environ.get('COMMONS_VIA', 'auto')


def _req(params, base):
    params = dict(params, format='json')
    if base == 'direct':
        u, h = 'https://commons.wikimedia.org/w/api.php?', {'User-Agent': UA}
    else:
        u, h = 'https://en.wikipedia.org/w/api.php?', {'User-Agent': UA, 'Host': 'commons.wikimedia.org'}
    data = urllib.parse.urlencode(params).encode()
    r = urllib.request.Request(u, data=data, headers=dict(h, **{'Content-Type': 'application/x-www-form-urlencoded'}))
    return json.load(urllib.request.urlopen(r, timeout=60))  # POST: long Cyrillic title lists otherwise hit 414


def api(**params):
    global VIA
    for a in range(4):
        try:
            if VIA == 'auto':
                try:
                    d = _req(params, 'direct'); VIA = 'direct'; return d
                except Exception:
                    VIA = 'wikipedia'
            return _req(params, VIA)
        except Exception as e:
            print('  api retry', e, flush=True); time.sleep(10 * (a + 1))
    return {}


def cat_members(cat):
    files, subs, cont = [], [], {}
    while True:
        d = api(action='query', list='categorymembers', cmtitle=cat, cmlimit=500, cmtype='file|subcat', **cont)
        for m in d.get('query', {}).get('categorymembers', []):
            (subs if m['ns'] == 14 else files).append(m['title'])
        if 'continue' not in d:
            return files, subs
        cont = {'cmcontinue': d['continue']['cmcontinue']}


def walk():
    titles, seen_cat, q = {}, set(), [(c, 0) for c in ROOT_CATS]
    while q:
        cat, depth = q.pop(0)
        if cat in seen_cat:
            continue
        seen_cat.add(cat)
        files, subs = cat_members(cat)
        vids = [f for f in files if f.lower().endswith(('.webm', '.ogv', '.mpg', '.mpeg', '.mp4', '.ogg'))]
        for f in vids:
            titles.setdefault(f, cat)
        print(f'  [{depth}] {cat}: {len(vids)} videos, {len(subs)} subcats', flush=True)
        if depth < MAX_DEPTH:
            # skip obviously non-combat subcats to keep the walk small
            q += [(s, depth + 1) for s in subs if not re.search(r'speech|address|interview|press|parade|protest|refugee|humanitarian|concert|music|diplomat', s, re.I)]
        time.sleep(0.3)
    return titles


def search_files():
    out = {}
    for s in SEARCHES:
        d = api(action='query', list='search', srsearch=f'{s} filetype:video', srnamespace=6, srlimit=200)
        hits = [x['title'] for x in d.get('query', {}).get('search', [])]
        for t in hits:
            out.setdefault(t, 'search:' + s)
        print(f'  search {s!r}: {len(hits)}', flush=True)
        time.sleep(0.5)
    return out


def strip_html(x):
    return re.sub(r'<[^>]+>', ' ', x or '').replace('&nbsp;', ' ').strip()


def info(titles):
    rows = []
    T = list(titles)
    for i in range(0, len(T), 25):
        d = api(action='query', titles='|'.join(T[i:i + 25]), prop='imageinfo',
                iiprop='url|size|mime|extmetadata|mediatype', iiurlwidth=640)
        for p in d.get('query', {}).get('pages', {}).values():
            ii = (p.get('imageinfo') or [{}])[0]
            if not ii or ii.get('mediatype') != 'VIDEO':
                continue
            L = parse_len(ii.get('duration'))
            if not L or not (MIN_LEN <= L <= MAX_LEN):
                continue
            em = ii.get('extmetadata', {})
            g = lambda k: strip_html(em.get(k, {}).get('value', ''))
            lic = g('LicenseShortName') or g('License')
            thumb = (ii.get('thumburl') or '').split('?')[0]
            frames = []
            m = re.match(r'(.*/)(\d+)px-(?:-)?(.+)$', thumb)
            if m:
                for frac in (0.1, 0.25, 0.4, 0.55, 0.7, 0.85):  # seek frames spread across the video
                    frames.append(f'{m.group(1)}500px-seek={int(L * frac)}-{m.group(3)}')
            elif thumb:
                frames = [thumb]
            title = p['title']
            rows.append({
                'source': 'commons', 'id': title, 'url': ii.get('descriptionurl') or
                'https://commons.wikimedia.org/wiki/' + urllib.parse.quote(title.replace(' ', '_')),
                'title': g('ObjectName') or title[5:], 'description': g('ImageDescription')[:1500],
                'uploader_or_unit': (g('Artist') or g('Credit'))[:200], 'date': g('DateTimeOriginal')[:10],
                'length_sec': round(L), 'license': lic, 'public_domain': is_pd(lic + ' ' + g('UsageTerms')),
                'credit': g('Credit')[:300], 'categories': g('Categories')[:400],
                'found_via': titles[title] if title in titles else '', 'frames': frames,
            })
        time.sleep(0.5)
    return rows


def main():
    tf = os.path.join(WORK, 'commons_titles.json')
    if os.path.exists(tf) and not os.environ.get('COMMONS_REFRESH'):
        titles = json.load(open(tf))
    else:
        titles = walk()
        print(f'category walk: {len(titles)} video files', flush=True)
        for t, v in search_files().items():
            titles.setdefault(t, v)
        json.dump(titles, open(tf, 'w'), ensure_ascii=False)
    print(f'with search: {len(titles)} video files (via={VIA})', flush=True)
    rows = info(titles)
    keep, drop = [], {}
    for r in rows:
        txt = f"{r['title']} {r['description']} {r['categories']}"
        if EXTREMIST.search(txt):
            drop['extremist'] = drop.get('extremist', 0) + 1; continue
        if NEG.search(r['title']):
            drop['non-war'] = drop.get('non-war', 0) + 1; continue
        if r['found_via'].startswith('search:'):
            ok, why = text_ok(r['title'], r['description'], r['categories'])
            if not ok:
                drop[why] = drop.get(why, 0) + 1; continue
        keep.append(r)
    write_jsonl(os.path.join(WORK, 'commons_items.jsonl'), keep)
    print(f'commons: {len(rows)} videos 30s-90min, kept {len(keep)} -> commons_items.jsonl; dropped {drop}')


if __name__ == '__main__':
    main()
