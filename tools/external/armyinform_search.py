#!/usr/bin/env python3
"""ArmyInform (Ukraine MoD news agency, armyinform.com.ua) — site footer: "content CC BY 4.0 unless stated otherwise".
Articles mein video khud host hoti hai (ai-videos.cdn.express .mp4). Hum sirf article page + poster image lete hain.

Robots: /?s= (search) aur /wp-json/ disallowed -> sirf /category/video/page/N/ listing crawl hoti hai.
Run:  AI_PAGES=60 python3 armyinform_search.py   -> $EXT_WORK/armyinform_items.jsonl
Note: zyada tar ArmyInform videos drone footage hain; judge unhe REJECT karega. Original source aksar Telegram
hota hai (credit link) — Telegram se kuch mat uthao, sirf ArmyInform ki apni CC BY copy + unit credit.
"""
import html, json, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import scrub, dumps, WORK, get, write_jsonl, read_jsonl

PAGES = int(os.environ.get('AI_PAGES', 60))
DELAY = 3
# transliterated slug / title cues for ground combat (not drones)
CUE = re.compile(r"shturm|zachyst|okop|pihot|gopro|go-pro|pershoyi-osoby|shol|bodikamer|blyzhn|strilecz|"
                 r"bij-|-bij|boyi|boyu|vognevyj-kontakt|kontakt|posadk|shturmovyk|zasidk|polon|"
                 r"штурм|зачист|окоп|піхот|першої особи|шолом|бодікамер|ближн|стрілец|бій|бою|посадк|засідк", re.I)
DRONE = re.compile(r"dron|bpla|fpv|pilot|udar|urazh|znyshh.*(tank|bmp|gauby)|дрон|бпла|пілот|удар", re.I)
CACHE = os.path.join(WORK, 'armyinform_pages.jsonl')


def listing():
    links = {}
    for n in range(1, PAGES + 1):
        u = 'https://armyinform.com.ua/category/video/' + (f'page/{n}/' if n > 1 else '')
        try:
            s = get(u, headers={'User-Agent': 'Mozilla/5.0 (war-studio metadata research)', 'Accept-Encoding': 'identity'})
        except Exception as e:
            print('  list', n, e); break
        for href, txt in re.findall(r'<a[^>]+href="(https://armyinform\.com\.ua/20\d\d/\d\d/\d\d/[^"#?]+)"[^>]*>(.*?)</a>', s, re.S):
            t = html.unescape(re.sub(r'<[^>]+>', ' ', txt)).strip()
            if len(t) > len(links.get(href, '')):
                links[href] = t
        print(f'  page {n}: {len(links)} articles', flush=True)
        time.sleep(DELAY)
    return links


def article(u):
    s = get(u, headers={'User-Agent': 'Mozilla/5.0 (war-studio metadata research)', 'Accept-Encoding': 'identity'})
    og = lambda k: html.unescape((re.search(r'property="og:%s" content="([^"]*)"' % k, s) or [None, ''])[1])
    vids = sorted(set(re.findall(r'<source src="(https://[^"]+\.mp4)"', s)))
    body = re.search(r'<div[^>]+class="[^"]*(?:entry-content|single-content|post-content)[^"]*"[^>]*>(.*?)</article>', s, re.S)
    text = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', body.group(1) if body else '')))[:1500]
    credits = sorted(set(re.findall(r'https?://(?:t\.me|www\.facebook\.com|facebook\.com|www\.youtube\.com|youtube\.com|x\.com|twitter\.com)/[\w./@-]+', body.group(1) if body else s)))[:6]
    date = (re.search(r'/(20\d\d/\d\d/\d\d)/', u) or [None, ''])[1].replace('/', '-')
    return {'link': u, 'title': og('title'), 'description': text or og('description'), 'poster': og('image').strip(),
            'videos': vids, 'credits': credits, 'date': date}


def main():
    links = listing()
    cand = {u: t for u, t in links.items() if CUE.search(u + ' ' + t) and not DRONE.search(u.split('/')[-2] if u.endswith('/') else u)}
    print(f'{len(links)} video articles, {len(cand)} with ground-combat cues', flush=True)
    cache = {r['link']: r for r in read_jsonl(CACHE)}
    with open(CACHE, 'a') as f:
        for u in cand:
            if u in cache:
                continue
            try:
                r = article(u)
            except Exception as e:
                r = {'link': u, 'error': str(e)}
            cache[u] = r
            f.write(dumps(r) + '\n'); f.flush()
            time.sleep(DELAY)
    rows = []
    for u in cand:
        r = cache.get(u, {})
        if r.get('error') or not r.get('videos'):
            continue
        rows.append({'source': 'armyinform', 'id': u.rstrip('/').split('/')[-1][:80], 'url': u, 'title': r['title'],
                     'description': r['description'], 'uploader_or_unit': 'ArmyInform (MoD Ukraine); origin: ' + ', '.join(r['credits'][:3]),
                     'date': r['date'], 'length_sec': None, 'license': 'CC BY 4.0 (ArmyInform site default; check article)',
                     'public_domain': 'no', 'video_files': r['videos'], 'frames': [r['poster']] if r['poster'] else []})
    write_jsonl(os.path.join(WORK, 'armyinform_items.jsonl'), rows)
    print(f'armyinform: {len(rows)} articles with hosted video -> armyinform_items.jsonl')


if __name__ == '__main__':
    main()
