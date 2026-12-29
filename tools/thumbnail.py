#!/usr/bin/env python3
"""War Studio thumbnail renderer (Pillow only).

  python3 tools/thumbnail.py job.json            # render one thumbnail
  python3 tools/thumbnail.py --demo OUTDIR FRAME # render every style on one frame (previews)

job.json (all coordinates are 0-1 fractions of the 1280x720 canvas):
{
  "style": "T1",                      # T1..T6, see thumbnails/THUMBNAIL-STYLES.md
  "frame": "path/to/frame.jpg",       # a real frame from the source video (best: a POV frame)
  "out": "out/thumb.jpg",
  "text": "THEY FOUND THIS",          # optional (T1/T2 usually no text)
  "flags":  [{"code":"us","x":0.30,"y":0.18}, {"code":"ru","x":0.62,"y":0.40}],
  "labels": [{"text":"T-90M","x":0.35,"y":0.30,"flag":"ru"}],
  "arrow":  {"from":[0.86,0.10],"to":[0.70,0.34]},
  "circle": {"x":0.70,"y":0.42,"r":0.09},
  "censor": [{"box":[0.55,0.45,0.75,0.95]}],        # red silhouette-style block over a body
  "zoom":   {"src":[0.62,0.45,0.06],"dst":[0.82,0.30,0.15]},  # magnifier inset
  "time":   "08:30",                   # T6 time card
  "badge":  "PART 1"
}
"""
import os as _o, sys as _s; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); import _gate  # noqa  license (HARD) — kabhi hatao mat
import json, os, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flags import flag_badge

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, 'assets', 'fonts')
W, H = 1280, 720
STYLES = json.load(open(os.path.join(ROOT, 'thumbnails', 'styles.json')))

def font(name, size):
    p = {'anton': 'Anton-Regular.ttf', 'bebas': 'BebasNeue-Regular.ttf', 'oswald': 'Oswald-Variable.ttf'}.get(name, 'Anton-Regular.ttf')
    return ImageFont.truetype(os.path.join(FONTS, p), size)

def P(x, y): return int(x*W), int(y*H)

def load_frame(path):
    im = Image.open(path).convert('RGB'); w, h = im.size
    if abs(w/h - 4/3) < 0.05: im = im.crop((0, int(h*0.125), w, int(h*0.875)))  # YouTube hq letterbox
    w, h = im.size; r = W/H
    if w/h > r: nw = int(h*r); im = im.crop(((w-nw)//2, 0, (w-nw)//2+nw, h))
    else: nh = int(w/r); im = im.crop((0, (h-nh)//2, w, (h-nh)//2+nh))
    return im.resize((W, H), Image.LANCZOS)

def grade(im, g):
    im = ImageEnhance.Contrast(im).enhance(g.get('contrast', 1.0))
    im = ImageEnhance.Color(im).enhance(g.get('saturation', 1.0))
    im = ImageEnhance.Brightness(im).enhance(g.get('brightness', 1.0))
    im = ImageEnhance.Sharpness(im).enhance(g.get('sharpen', 1.0))
    if g.get('vignette'):
        m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse([-W*0.15, -H*0.25, W*1.15, H*1.25], fill=255)
        m = m.filter(ImageFilter.GaussianBlur(120)); dark = Image.new('RGB', (W, H), (0, 0, 0))
        im = Image.composite(im, dark, m.point(lambda v: int(255 - (255-v)*g['vignette'])))
    return im

def arrow(d, a, color='#E8202A', width=26):
    (x1, y1), (x2, y2) = P(*a['from']), P(*a['to'])
    ang = math.atan2(y2-y1, x2-x1); head = width*2.6
    bx, by = x2 - head*math.cos(ang), y2 - head*math.sin(ang)
    for col, extra in (('white', 10), (color, 0)):
        d.line([x1, y1, bx, by], fill=col, width=width+extra)
        pts = [(x2+extra*math.cos(ang), y2+extra*math.sin(ang)),
               (bx + (head*0.75+extra)*math.cos(ang+math.pi/2), by + (head*0.75+extra)*math.sin(ang+math.pi/2)),
               (bx + (head*0.75+extra)*math.cos(ang-math.pi/2), by + (head*0.75+extra)*math.sin(ang-math.pi/2))]
        d.polygon(pts, fill=col)

def text_block(im, txt, st):
    d = ImageDraw.Draw(im); f = font(st.get('font', 'anton'), st.get('size', 120))
    lines = txt.upper().split('\n') if st.get('upper', True) else txt.split('\n')
    y = int(st.get('y', 0.06)*H)
    for ln in lines:
        bb = d.textbbox((0, 0), ln, font=f); tw, th = bb[2]-bb[0], bb[3]-bb[1]
        pos = st.get('align', 'right')
        x = {'left': int(0.04*W), 'center': (W-tw)//2, 'right': W-tw-int(0.04*W)}[pos]
        if st.get('box'):
            pad = 18; d.rectangle([x-pad, y-pad+bb[1], x+tw+pad, y+th+pad+bb[1]], fill=st['box'])
        d.text((x, y), ln, font=f, fill=st.get('color', 'white'), stroke_width=st.get('stroke', 8), stroke_fill=st.get('stroke_color', 'black'))
        y += th + int(st.get('gap', 0.02)*H) + 18

def render(job):
    st = STYLES[job['style']]; im = grade(load_frame(job['frame']), st.get('grade', {}))
    # censor blocks (San-English style red silhouette, or blur)
    for c in job.get('censor', []):
        x1, y1 = P(*c['box'][:2]); x2, y2 = P(*c['box'][2:])
        if st.get('censor', 'red') == 'red':
            m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rounded_rectangle([x1, y1, x2, y2], radius=int((x2-x1)*0.35), fill=210)
            im = Image.composite(Image.new('RGB', (W, H), '#C8102E'), im, m.filter(ImageFilter.GaussianBlur(6)))
        else:
            reg = im.crop((x1, y1, x2, y2)).filter(ImageFilter.GaussianBlur(25)); im.paste(reg, (x1, y1))
    if job.get('zoom'):
        sx, sy, sr = job['zoom']['src']; dx, dy, dr = job['zoom']['dst']
        cx, cy = P(sx, sy); r = int(sr*W); crop = im.crop((cx-r, cy-r, cx+r, cy+r)); R = int(dr*W)
        crop = crop.resize((2*R, 2*R), Image.LANCZOS); mask = Image.new('L', (2*R, 2*R), 0); ImageDraw.Draw(mask).ellipse([0, 0, 2*R-1, 2*R-1], fill=255)
        ox, oy = P(dx, dy); d0 = ImageDraw.Draw(im); d0.ellipse([ox-R-8, oy-R-8, ox+R+8, oy+R+8], fill='white'); im.paste(crop, (ox-R, oy-R), mask)
        if st.get('crosshair'):
            d0.line([ox-R, oy, ox+R, oy], fill='black', width=4); d0.line([ox, oy-R, ox, oy+R], fill='black', width=4)
        d0.line([cx, cy, ox, oy], fill='white', width=5); d0.ellipse([cx-r, cy-r, cx+r, cy+r], outline='white', width=6)
    im = im.convert('RGBA'); d = ImageDraw.Draw(im)
    if job.get('circle'):
        c = job['circle']; cx, cy = P(c['x'], c['y']); r = int(c['r']*W)
        d.ellipse([cx-r, cy-r, cx+r, cy+r], outline='white', width=16); d.ellipse([cx-r, cy-r, cx+r, cy+r], outline='#E8202A', width=9)
    for lb in job.get('labels', []):
        f = font('anton', 44); x, y = P(lb['x'], lb['y']); off = 0
        if lb.get('flag'): fb = flag_badge(lb['flag'], 56, 'rect', 3); im.alpha_composite(fb, (x, y)); off = fb.width + 4
        bb = d.textbbox((0, 0), lb['text'], font=f); d.rectangle([x+off, y, x+off+bb[2]+16, y+bb[3]+10], fill='black')
        d.text((x+off+8, y), lb['text'], font=f, fill='white')
    for fl in job.get('flags', []):
        size = int(fl.get('size', st.get('flag_size', 84))); b = flag_badge(fl['code'], size, fl.get('shape', st.get('flag_shape', 'circle')))
        x, y = P(fl['x'], fl['y']); im.alpha_composite(b, (x - b.width//2, y - b.height//2))
    if job.get('arrow'): arrow(d, job['arrow'], st.get('arrow_color', '#E8202A'))
    if job.get('time'):
        f = font('bebas', 120); bb = d.textbbox((0, 0), job['time'], font=f)
        d.rectangle([40, 40, 40+bb[2]+50, 40+bb[3]+40], fill=(0, 0, 0, 220)); d.text((65, 45), job['time'], font=f, fill='white')
    if job.get('badge'):
        f = font('oswald', 56); x, y = 40, H - 120; bb = d.textbbox((0, 0), job['badge'], font=f)
        d.rectangle([x, y, x+bb[2]+30, y+bb[3]+24], fill='white', outline='black', width=4); d.text((x+15, y+2), job['badge'], font=f, fill='black')
    if job.get('text') and st.get('text'): text_block(im, job['text'], st['text'])
    out = job.get('out', 'thumb.jpg'); os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    im.convert('RGB').save(out, quality=92); print('SAVED', out); return out

DEMO = {  # illustrative positions for the bundled demo frame (two Ukrainian soldiers, green tape)
 'T1': dict(flags=[{'code': 'ua', 'x': 0.31, 'y': 0.10}, {'code': 'ua', 'x': 0.88, 'y': 0.14}]),
 'T2': dict(flags=[{'code': 'ua', 'x': 0.31, 'y': 0.10}, {'code': 'ru', 'x': 0.10, 'y': 0.22}], censor=[{'box': [0.00, 0.30, 0.20, 0.85]}]),
 'T3': dict(text='THEY FOUND\nTHIS INSIDE', flags=[{'code': 'ua', 'x': 0.31, 'y': 0.10}], arrow={'from': [0.36, 0.55], 'to': [0.22, 0.86]}),
 'T4': dict(zoom={'src': [0.89, 0.30, 0.05], 'dst': [0.76, 0.33, 0.15]}, arrow={'from': [0.48, 0.12], 'to': [0.62, 0.24]}),
 'T5': dict(text='MY MOST INTENSE\nGOPRO FOOTAGE', badge='PART 1'),
 'T6': dict(time='08:30', labels=[{'text': '3RD ASSAULT BDE', 'x': 0.04, 'y': 0.80, 'flag': 'ua'}], flags=[{'code': 'ua', 'x': 0.31, 'y': 0.10}]),
}

if __name__ == '__main__':
    if len(sys.argv) >= 4 and sys.argv[1] == '--demo':
        outdir, frame = sys.argv[2], sys.argv[3]
        for sid, extra in DEMO.items(): render(dict(style=sid, frame=frame, out=os.path.join(outdir, f'{sid}-{STYLES[sid]["name"].lower().replace(" ", "-")}.jpg'), **extra))
    elif len(sys.argv) == 2:
        render(json.load(open(sys.argv[1])))
    else:
        print(__doc__)
