import sys,os,urllib.request,concurrent.futures as cf
ids=[l.strip() for l in open(sys.argv[1]) if l.strip()]
def g(i):
    for k in (1,2,3):
        p=f'frames3/{i}_{k}.jpg'
        if os.path.exists(p): continue
        try: urllib.request.urlretrieve(f'https://i.ytimg.com/vi/{i}/hq{k}.jpg',p)
        except Exception: pass
with cf.ThreadPoolExecutor(24) as ex: list(ex.map(g,ids))
print('ok')
