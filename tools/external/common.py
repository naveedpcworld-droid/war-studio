"""Shared helpers for the external (non-YouTube) source finders.
Sirf metadata + thumbnails. Koi video file download nahi hoti."""
import gzip, json, os, re, time, urllib.request, urllib.parse

WORK = os.environ.get('EXT_WORK', os.path.expanduser('~/Documents/Remotion/war-studio-work/external'))
os.makedirs(WORK, exist_ok=True)
UA = 'war-studio-research/0.2 (metadata+thumbnail lookup only; no video downloads)'

MIL = re.compile(r"soldier|troop|marine|army|taliban|afghan|iraq|ukrain|russia|donbas|bakhmut|avdiivka|kherson|kharkiv|"
                 r"combat|firefight|fire fight|gunfight|gun battle|battle|assault|infantry|squad|platoon|ambush|trench|"
                 r"insurgent|military|warfare|frontline|front line|helmet ?cam|headcam|gopro.{0,30}(war|combat|soldier)|"
                 r"war\b|wagner|azov|special forces|spetsnaz|syria|mosul|fallujah|helmand|kunar|korengal|"
                 r"штурм|бой|бойов|зсу|всу|атака|окоп|війн|войн|солдат|бійц|боец|штурмов|позиц", re.I)
NEG = re.compile(r"airsoft|paintball|motorcycl|motocross|\bbike|biking|\bski\b|skiing|snowboard|racing|iracing|"
                 r"gameplay|video game|\barma ?3?\b|call of duty|battlefield [0-9v]|milsim|tarkov|squad game|"
                 r"firefighter|fire department|fire dept|wildfire|swat\b|police|sheriff|demolition derby|"
                 r"skydiv|surf|wakeboard|kayak|mountain bik|trail ride|dirt bike|reenact|re-enact|cosplay|lego|"
                 r"trailer|movie clip|film clip|hollywood|nerf", re.I)
# Hard drop = clearly extremist PRODUCTION markers. (ISIS/Hamas sirf mention ho, jaise "Kurds vs ISIS",
# to judge_external.py ka LLM `extremist_produced` flag deta hai aur REJECT karta hai.)
EXTREMIST = re.compile(r"qassam|\bamaq\b|al-?hayat media|mujahid|jihad|daesh media|islamic state media|"
                       r"al-?shabaab|boko haram|hezbollah media|saraya al-?quds", re.I)

PD_LIC = re.compile(r"publicdomain|/zero/|pdm|public domain|cc0|pd-usgov|pd-ua|pd-russia", re.I)


def get(url, headers=None, timeout=60, tries=4, raw=False):
    h = {'User-Agent': UA}
    h.update(headers or {})
    last = None
    for a in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=timeout) as r:
                b = r.read()
                if r.headers.get('Content-Encoding') == 'gzip' or b[:2] == b'\x1f\x8b':
                    b = gzip.decompress(b)
                return b if raw else b.decode('utf-8', 'replace')
        except urllib.error.HTTPError as e:
            last = e
            if e.code in (429, 503, 502, 504):
                time.sleep(15 * (a + 1)); continue
            if e.code in (404, 403, 410):
                raise
            time.sleep(3 * (a + 1))
        except Exception as e:
            last = e
            time.sleep(3 * (a + 1))
    raise last


def getjson(url, **kw):
    return json.loads(get(url, **kw))


def parse_len(v):
    if v is None or v == '':
        return None
    s = str(v).strip()
    try:
        if ':' in s:
            p = [float(x) for x in s.split(':')]
            t = 0
            for x in p:
                t = t * 60 + x
            return t
        return float(s)
    except ValueError:
        return None


def is_pd(lic_text):
    return 'yes' if lic_text and PD_LIC.search(lic_text) else ('unknown' if not lic_text else 'no')


EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")


def scrub(v):
    """Public descriptions mein emails hote hain — kabhi store mat karo. (Python values par, JSON text par nahi.)"""
    if isinstance(v, str):
        return v if v.startswith(('http://', 'https://', 'File:')) else EMAIL.sub('[email]', v)
    if isinstance(v, dict):
        return {k: scrub(x) for k, x in v.items()}
    if isinstance(v, list):
        return [scrub(x) for x in v]
    return v


def dumps(r):
    return json.dumps(scrub(r), ensure_ascii=False)


def write_jsonl(path, rows):
    with open(path, 'w') as f:
        for r in rows:
            f.write(dumps(r) + '\n')


def read_jsonl(path):
    if not os.path.exists(path):
        return []
    return [json.loads(l) for l in open(path) if l.strip()]


def text_ok(title, desc, subject=''):
    """Cheap text prefilter: military context, no obvious non-war noise, no extremist-produced material."""
    t = f"{title} {subject}"
    full = f"{title} {desc} {subject}"
    if EXTREMIST.search(full):
        return False, 'extremist-keyword'
    if NEG.search(t):
        return False, 'non-war keyword'
    if not MIL.search(full):
        return False, 'no military context'
    return True, ''
