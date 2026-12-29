#!/usr/bin/env python3
"""Render a still preview of an editing template (intro card | in-video look).

  python3 tools/template_preview.py FRAME.jpg            # all templates -> templates/<ID>/preview.jpg
  python3 tools/template_preview.py FRAME.jpg W01-silent-raid
FRAME = any real POV frame. Flag/label positions are illustrative (demo frame: two Ukrainian soldiers)."""
import os as _o, sys as _s; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); import _gate  # noqa  license (HARD) — kabhi hatao mat
import json, os, sys, glob
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flags import flag_badge
from thumbnail import load_frame, font, W, H, arrow
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def graded(fr, g):
    g = g or {}; im = ImageEnhance.Color(fr).enhance(g.get('saturation', 1)); im = ImageEnhance.Contrast(im).enhance(g.get('contrast', 1))
    if g.get('tint') == 'cool': im = Image.blend(im, Image.new('RGB', im.size, (40, 70, 110)), 0.10)
    if g.get('vignette'):
        m = Image.new('L', im.size, 0); ImageDraw.Draw(m).ellipse([-W*0.15, -H*0.25, W*1.15, H*1.25], fill=255)
        im = Image.composite(im, Image.new('RGB', im.size), m.filter(ImageFilter.GaussianBlur(120)).point(lambda v: int(255-(255-v)*g['vignette'])))
    return im

def sub(im, s, text):
    if not s: return
    d = ImageDraw.Draw(im, 'RGBA'); f = font('oswald' if s.get('font') != 'bold' else 'anton', s.get('size', 44))
    t = text.upper() if s.get('case') == 'upper' else text
    bb = d.textbbox((0, 0), t, font=f); tw, th = bb[2]-bb[0], bb[3]-bb[1]; x = (W-tw)//2; y = int(s.get('y', 0.88)*H) - th
    if s.get('box'):
        c = s['box']; a = int(255*s.get('box_alpha', 0.6)); rgb = tuple(int(c[i:i+2], 16) for i in (0, 2, 4))
        d.rectangle([x-18, y-8+bb[1], x+tw+18, y+th+12+bb[1]], fill=rgb+(a,))
    d.text((x, y), t, font=f, fill='#'+s.get('color', 'FFFFFF'), stroke_width=s.get('stroke', 0), stroke_fill='black')

def intro_panel(t):
    it = t.get('intro') or {}; p = Image.new('RGB', (W, H), 'black'); d = ImageDraw.Draw(p); ty = it.get('type')
    if ty in ('time_card', 'chapter_card', 'hook_text', 'date_time_banner'):
        f = font('bebas', 150 if ty == 'time_card' else 110); txt = it.get('text', '')
        bb = d.textbbox((0, 0), txt, font=f); d.text(((W-bb[2])//2, (H-bb[3])//2 - 40), txt, font=f, fill='white')
        if it.get('sub'):
            f2 = font('bebas', 90); bb2 = d.textbbox((0, 0), it['sub'], font=f2); d.text(((W-bb2[2])//2, H//2 + 60), it['sub'], font=f2, fill='#E8E8E8')
    elif ty == 'number_card' or t.get('number_card'):
        f = font('anton', 260); d.text((W//2-150, H//2-200), '#7', font=f, fill='white'); d.rectangle([W//2-160, H//2+130, W//2+180, H//2+150], fill='#E10600')
    else:
        f = font('oswald', 54); msg = {'cold_open_action': 'COLD OPEN: sabse intense 3-5 sec action, koi card nahi',
             'hook_line_over_footage': 'HOOK LINE over footage (first 5s)', 'hook_clip_then_title': 'HOOK CLIP -> title',
             'fast_montage': 'FAST MONTAGE (8s) of best moments'}.get(ty, ty or '')
        d.text((60, H//2-30), msg, font=f, fill='white')
    d.text((24, H-60), 'INTRO', font=font('oswald', 36), fill='#888888'); return p

def video_panel(fr, t):
    im = graded(fr, t.get('grade')).convert('RGBA'); d = ImageDraw.Draw(im)
    marks = t.get('marks') or []
    if 'freeze_frame' in marks:
        im = ImageEnhance.Color(im.convert('RGB')).enhance(0.35).convert('RGBA'); d = ImageDraw.Draw(im)
        d.line([(200, 600), (420, 380), (700, 300)], fill='#FFD400', width=8); d.text((W-300, 30), '|| PAUSED', font=font('oswald', 48), fill='white')
    if 'map_arrows' in marks:
        mp = Image.new('RGBA', (460, 300), (34, 46, 34, 235)); md = ImageDraw.Draw(mp)
        md.line([(20, 250), (200, 140), (420, 60)], fill='#4FA3FF', width=10); md.polygon([(420, 60), (380, 60), (405, 95)], fill='#4FA3FF')
        md.line([(440, 280), (300, 200)], fill='#E8202A', width=10); md.text((30, 20), 'BERDYCHI', font=font('oswald', 34), fill='white')
        md.ellipse([250, 150, 290, 190], outline='white', width=4); im.alpha_composite(mp, (W-490, 30))
    if 'circle_zoom' in marks or 'circular_pip_zoom' in marks:
        cx, cy, r, R, ox, oy = 1140, 220, 40, 120, 980, 470
        crop = im.crop((cx-r, cy-r, cx+r, cy+r)).resize((2*R, 2*R)); m = Image.new('L', (2*R, 2*R), 0); ImageDraw.Draw(m).ellipse([0, 0, 2*R-1, 2*R-1], fill=255)
        d.ellipse([ox-R-6, oy-R-6, ox+R+6, oy+R+6], fill='white'); im.paste(crop, (ox-R, oy-R), m); d.ellipse([cx-r, cy-r, cx+r, cy+r], outline='white', width=5)
    if 'red_target_circle' in marks: d.ellipse([60, 330, 260, 530], outline='#E8202A', width=8)
    if 'dashed_circle' in marks:
        for a in range(0, 360, 30): d.arc([60, 330, 260, 530], a, a+18, fill='white', width=6)
    if 'telestrator_lines' in marks: arrow(d, {'from': [0.12, 0.30], 'to': [0.27, 0.45]}, '#FFD400', 14)
    fl = t.get('flags')
    if fl:
        b = flag_badge('ua', fl.get('size', 54), fl.get('shape', 'rect')); fx = W//2 if t.get('size') == [1080, 1920] else int(0.31*W); im.alpha_composite(b, (fx-b.width//2, 30))
        if fl.get('labels'):
            d.rectangle([int(0.31*W)+b.width//2+6, 40, int(0.31*W)+b.width//2+250, 90], fill='black'); d.text((int(0.31*W)+b.width//2+16, 40), '3RD ASSAULT', font=font('anton', 40), fill='white')
    lb = t.get('labels')
    if lb: d.text((120, 300), lb['examples'][0], font=font('oswald', 30), fill='white', stroke_width=2, stroke_fill='black')
    bc = t.get('brand_chip')
    if bc:
        txt = bc.get('text', 'LOGO'); f = font('oswald', 30); bb = d.textbbox((0, 0), txt, font=f)
        x = 24 if bc.get('pos') == 'tl' else W - bb[2] - 48
        d.rectangle([x, 20, x+bb[2]+24, 20+bb[3]+16], fill=(0, 0, 0, 170)); d.text((x+12, 22), txt, font=f, fill='white')
    sub(im, t.get('subtitles'), 'Contact! Contact, left side!')
    d.text((24, H-60), 'IN-VIDEO', font=font('oswald', 36), fill='#DDDDDD', stroke_width=2, stroke_fill='black')
    return im.convert('RGB')

def highlight_panel(fr, t):
    h = t['highlight_open']; im = graded(fr, {'saturation': 1.2, 'contrast': 1.15}).convert('RGBA'); d = ImageDraw.Draw(im, 'RGBA')
    tag = f"HIGHLIGHTS 0:00-0:{h.get('secs', [20, 40])[-1]:02d}"; f = font('anton', 46); bb = d.textbbox((0, 0), tag, font=f)
    d.rectangle([24, 24, 48+bb[2], 40+bb[3]], fill=(225, 6, 0, 235)); d.text((36, 26), tag, font=f, fill='white')
    txt = h.get('sample_sub', "I'VE F*CKING TOLD YOU, GET DOWN!"); fs = font('anton', 44); bb = d.textbbox((0, 0), txt, font=fs)
    fb = flag_badge(h.get('sample_flag', 'ru'), 56, 'rect'); tw = bb[2] + fb.width + 16; x = (W - tw)//2; y = int(0.66*H)
    d.rectangle([x-16, y-10, x+tw+16, y+bb[3]+14], fill=(0, 0, 0, 150)); im.alpha_composite(fb, (x, y+4)); d.text((x+fb.width+16, y), txt, font=fs, fill='white', stroke_width=3, stroke_fill='black')
    end = h.get('end', 'glitch -> logo sting'); d.text((24, H-120), 'then: ' + end[:60], font=font('oswald', 34), fill='#FFD400', stroke_width=2, stroke_fill='black')
    d.text((24, H-60), 'COLD OPEN', font=font('oswald', 36), fill='#DDDDDD', stroke_width=2, stroke_fill='black'); return im.convert('RGB')

def render(frame, tid):
    t = json.load(open(os.path.join(ROOT, 'templates', tid, 'template.json'))); fr = load_frame(frame)
    if t.get('size') == [1080, 1920]:  # shorts: center crop to 9:16, show on 1280x720 canvas pillarboxed
        crop = fr.crop((W//2 - 203, 0, W//2 + 203, H)); fr2 = Image.new('RGB', (W, H), 'black'); fr2.paste(crop, (W//2-203, 0)); fr = fr2
    panels = ([highlight_panel(fr, t)] if t.get('highlight_open') else []) + [intro_panel(t), video_panel(fr, t)]
    out = Image.new('RGB', (W*len(panels) + 20*(len(panels)-1), H + 110), '#151515')
    for k, pn in enumerate(panels): out.paste(pn, (k*(W+20), 110))
    d = ImageDraw.Draw(out); d.text((24, 18), f"{tid}  ·  {t['name']}", font=font('anton', 54), fill='white')
    d.text((W+40, 30), 'style from: ' + t['from'][:70], font=font('oswald', 34), fill='#BBBBBB')
    p = os.path.join(ROOT, 'templates', tid, 'preview.jpg'); out.save(p, quality=85); print('SAVED', p)

if __name__ == '__main__':
    if len(sys.argv) < 2: print(__doc__); sys.exit()
    ids = sys.argv[2:] or sorted(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, 'templates', 'W*')))
    for tid in ids: render(sys.argv[1], tid)
