#!/usr/bin/env python3
"""DVIDS (US military, aam taur par public domain US gov work) se candidates.

DVIDS ka API free api_key maangta hai (signup) aur website ki /search/ robots.txt mein Disallow hai +
AWS WAF challenge deti hai. Is liye ye script sirf allowed public raste use karti hai:
  1) /rss/tag/<tag> feeds (robots allowed)  2) har video ka public page (Length, Category, description, poster).
Agar tumhare paas DVIDS API key hai:  export DVIDS_API_KEY=...  -> script API search bhi chalayegi.

Run:  python3 dvids_search.py   -> $EXT_WORK/dvids_items.jsonl     (polite: 20s feed delay, 6s page delay)
"""
import json, os, re, sys, time, html, urllib.parse
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import scrub, dumps, WORK, get, getjson, parse_len, write_jsonl, read_jsonl

TAGS = ["helmet-cam", "helmetcam", "helmet-camera", "helmet-camera-footage", "headcam", "head-cam", "gopro",
        "go-pro", "firefight", "troops-in-contact", "tic", "enemy-contact", "small-arms-fire", "combat-patrol",
        "taliban", "insurgents", "insurgent", "ambush", "room-clearing", "close-quarters-battle", "raid",
        "combat-operations", "combat-footage", "combat-camera", "operation-enduring-freedom", "oef",
        "operation-iraqi-freedom", "oif", "kunar", "helmand", "korengal", "pech-river-valley", "sangin",
        "marjah", "kandahar", "patrol", "contact", "live-fire", "clearing-operation"]
TAGS += [t for t in os.environ.get('DVIDS_TAGS_EXTRA', '').split('|') if t.strip()]
API_QUERIES = ["helmet cam", "helmet camera", "combat camera firefight", "patrol contact", "live fire assault",
               "room clearing", "headcam", "troops in contact", "taliban attack", "gopro"]
FEED_DELAY, PAGE_DELAY = 20, 6
MIN_LEN, MAX_LEN = 30, 90 * 60
CACHE = os.path.join(WORK, 'dvids_pages.jsonl')


def feed(tag):
    out, seen_first = [], None
    for page in range(1, 6):
        u = f'https://www.dvidshub.net/rss/tag/{tag}' + (f'?page={page}' if page > 1 else '')
        try:
            x = get(u, headers={'User-Agent': 'Mozilla/5.0 (war-studio metadata research)'})
        except Exception as e:
            print(f'  feed {tag} p{page}: {e}', flush=True); break
        try:
            items = ET.fromstring(x.encode()).findall('.//item')
        except ET.ParseError:
            break
        if not items or items[0].findtext('link') == seen_first:
            break
        seen_first = items[0].findtext('link')
        for i in items:
            link = i.findtext('link') or ''
            if '/video/' in link:
                out.append({'link': link, 'title': i.findtext('title'), 'pubDate': i.findtext('pubDate'),
                            'author': i.findtext('author') or '', 'tag': tag})
        time.sleep(FEED_DELAY)
        if len(items) < 10:
            break
    return out


def api_search(key):
    out = []
    for q in API_QUERIES:
        for page in range(1, 4):
            u = 'https://api.dvidshub.net/search?' + urllib.parse.urlencode(
                {'api_key': key, 'q': q, 'type': 'video', 'max_results': 50, 'page': page})
            try:
                d = getjson(u)
            except Exception as e:
                print('  api', q, e); break
            for r in d.get('results', []):
                out.append({'link': r.get('url'), 'title': r.get('title'), 'pubDate': r.get('date'),
                            'author': r.get('credit', ''), 'tag': 'api:' + q})
            if len(d.get('results', [])) < 50:
                break
            time.sleep(2)
    return out


def td(page, label):
    m = re.search(r'<td>\s*' + re.escape(label) + r':?\s*</td>\s*<td[^>]*>(.*?)</td>', page, re.S)
    return html.unescape(re.sub(r'<[^>]+>', ' ', m.group(1))).strip() if m else ''


def video_page(link):
    vid = re.search(r'/video/(\d+)', link).group(1)
    p = get(f'https://www.dvidshub.net/video/{vid}', headers={'User-Agent': 'Mozilla/5.0 (war-studio metadata research)'})
    og = lambda k: html.unescape((re.search(r'property="og:%s" content="([^"]*)"' % k, p) or re.search(r'name="%s" content="([^"]*)"' % k, p) or [None, ''])[1])
    desc = og('description')
    m = re.search(r'<div[^>]*class="[^"]*(?:asset-description|description)[^"]*"[^>]*>(.*?)</div>', p, re.S)
    if m:
        d2 = html.unescape(re.sub(r'<[^>]+>', ' ', m.group(1))).strip()
        if len(d2) > len(desc):
            desc = d2
    return {'vid': vid, 'title': og('title'), 'description': re.sub(r'\s+', ' ', desc)[:1500], 'poster': og('image'),
            'length': td(p, 'Length'), 'category': td(p, 'Category'), 'date_taken': td(p, 'Date Taken'),
            'location': td(p, 'Location'), 'virin': td(p, 'VIRIN'),
            'unit': html.unescape((re.search(r'class="the_unit"><a[^>]*>([^<]+)</a>', p) or [None, ''])[1]).strip(),
            'video_by': html.unescape((re.search(r'Video by <a[^>]*>([^<]+)</a>', p) or [None, ''])[1]).strip()}


def main():
    cands = {}
    key = os.environ.get('DVIDS_API_KEY')
    if key:
        for c in api_search(key):
            cands.setdefault(c['link'], c)
        print(f'api: {len(cands)}', flush=True)
    for t in TAGS:
        got = feed(t)
        new = 0
        for c in got:
            if c['link'] not in cands:
                cands[c['link']] = c; new += 1
        print(f'tag {t}: {len(got)} videos, new {new} (total {len(cands)})', flush=True)
    cache = {r['link']: r for r in read_jsonl(CACHE)}
    with open(CACHE, 'a') as cf_:
        for i, (link, c) in enumerate(cands.items()):
            if link in cache:
                continue
            try:
                pg = video_page(link)
            except Exception as e:
                pg = {'error': str(e)}
            pg['link'] = link
            cache[link] = pg
            cf_.write(dumps(pg) + '\n'); cf_.flush()
            if i % 20 == 0:
                print(f'  page {i}/{len(cands)}', flush=True)
            time.sleep(PAGE_DELAY)
    rows, why = [], {}
    for link, c in cands.items():
        pg = cache.get(link, {})
        if pg.get('error'):
            why['page error'] = why.get('page error', 0) + 1; continue
        L = parse_len(pg.get('length'))
        if not L or not (MIN_LEN <= L <= MAX_LEN):
            why['length'] = why.get('length', 0) + 1; continue
        frames = []
        if pg.get('poster'):
            frames = [pg['poster']]
        desc = pg.get('description', '')
        credit = re.search(r'\(([^()]*(?:video|footage)[^()]*by[^()]*)\)', desc, re.I)
        rows.append({
            'source': 'dvids', 'id': pg['vid'], 'url': f"https://www.dvidshub.net/video/{pg['vid']}",
            'title': pg.get('title') or c['title'], 'description': desc,
            'uploader_or_unit': pg.get('unit') or (credit.group(1) if credit else c.get('author', '')),
            'date': pg.get('date_taken') or (c.get('pubDate') or '')[:16], 'length_sec': round(L),
            'license': 'US government work (DVIDS; check per-asset restrictions)', 'public_domain': 'yes (US gov, verify page)',
            'dvids_category': pg.get('category'), 'location': pg.get('location'), 'found_via': c['tag'],
            'frames': frames,
        })
    write_jsonl(os.path.join(WORK, 'dvids_items.jsonl'), rows)
    print(f'dvids: {len(cands)} candidates, {len(rows)} kept -> dvids_items.jsonl; dropped {why}')


if __name__ == '__main__':
    main()
