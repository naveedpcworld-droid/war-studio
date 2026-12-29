# sources/videos_usable.csv → theme tags (title + judge reason keywords) → sources/compilation_picks.csv
# Har theme se compilation (long 15-25 min ya Shorts) ke liye clips chuno. Usage: python3 tools/compile/themes.py
import csv,os,re,collections
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
U=list(csv.DictReader(open(os.path.join(ROOT,'sources','videos_usable.csv'))))
T={
 'close_call':r'close call|near[- ]miss|narrowly|almost (died|killed|hit)|nearly|miracul|lucky|inches|bullet (hit|struck)|hit (the|his) helmet|saved (his|by)|survive[sd]?|1 second|one second|чудом|ледь|вижив',
 'grenade':r'grenade|гранат',
 'surrender_prisoners':r'surrender|prisoner|captur|pow\b|полон|здал|сдал',
 'armor_tank':r'\btank|bmp|bradley|btr|apc|armou?r|ifv|mrap|stryker|abrams|leopard|танк|бмп|бтр',
 'trench_clearing':r'trench|dugout|bunker|окоп|блиндаж|бліндаж|траншей',
 'urban_house':r'house|building|village|urban|street|city|здани|будин|село',
 'wounded_evac':r'wounded|injur|medic|evac|tourniquet|"?i.?m hit|поранен|ранен|евакуац|300',
 'drone_threat':r'fpv|drone (attack|hunt|strike)|under drone|kamikaze|дрон|fpv',
 'sniper':r'sniper|снайпер',
 'night_thermal':r'night|thermal|nvg|нічн|ночн|тепловіз',
 'foreigners':r'american|british|canadian|georgian|colombian|brazil|foreign|legion|volunteer|mercenar|international|french|polish|легіон|іноземн',
 'ambush':r'ambush|засад',
 'artillery_shelling':r'artillery|shell(ing|ed)|mortar|grad|обстріл|артилер|міномет',
}
rows=[]; cnt=collections.Counter()
for r in U:
    txt=(r['title']+' '+r['reason']).lower()
    tags=[k for k,p in T.items() if re.search(p,txt)]
    for t in tags: cnt[t]+=1
    rows.append({**{k:r[k] for k in ('decision','use_as','url','title','channel','credit_original','length','length_sec','views','commentary_score','side','en_subs')},'themes':' '.join(tags)})
rows.sort(key=lambda r:(-len(r['themes'].split()),-(float(r['commentary_score'] or 0)),-int(float(r['views'] or 0))))
with open(os.path.join(ROOT,'sources','compilation_picks.csv'),'w',newline='') as f:
    w=csv.DictWriter(f,list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print('rows',len(rows)); [print(f'{k:22} {v}') for k,v in cnt.most_common()]
