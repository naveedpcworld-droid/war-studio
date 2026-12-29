# download hqdefault thumbnails for unchecked entries (>=60s) of given raw file prefixes
import json,glob,os,sys,urllib.request,concurrent.futures as cf
W=os.environ.get('WORK','work')+'/'; TH=W+'thumbs/'; os.makedirs(TH,exist_ok=True)
MIN=int(os.environ.get('MINDUR','60'))
RAW=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','sources')+'/raw/'
ids=[]
for pt in sys.argv[1].split(','):
    for f in glob.glob(RAW+pt+'*.json'):
        for e in json.load(open(f)).get('entries') or []:
            if (e.get('duration') if e.get('duration') is not None else 999)>=MIN and not os.path.exists(TH+e['id']+'.jpg'): ids.append(e['id'])
print('todo',len(ids),flush=True)
def dl(i):
    try:
        d=urllib.request.urlopen(f'https://i.ytimg.com/vi/{i}/hqdefault.jpg',timeout=30).read(); open(TH+i+'.jpg','wb').write(d); return 1
    except Exception: return 0
with cf.ThreadPoolExecutor(32) as ex: print('ok',sum(ex.map(dl,ids)))
