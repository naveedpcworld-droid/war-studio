# videos_all: single source of truth = sources/videos_all.csv (videos_all.json dropped 2027-01: it hit 67 MB).
# load_all() returns the same list of dicts the old JSON gave (int fields back to int / None).
import csv, os
SRC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'sources'))
INTS = ('views', 'length_sec', 'pov_share', 'combat_share', 'longest_pov_run', 'commentary_score')
csv.field_size_limit(10**8)

def _int(v):
    if v in (None, ''): return None
    try: return int(float(v))
    except ValueError: return None

def load_all(src=SRC):
    p = os.path.join(src, 'videos_all.csv')
    rows = list(csv.DictReader(open(p, newline='', encoding='utf-8')))
    for r in rows:
        for k in INTS:
            if k in r: r[k] = _int(r[k])
    return rows
