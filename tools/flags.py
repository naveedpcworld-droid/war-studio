"""Simple vector flags drawn with Pillow (no image files needed).
draw_flag(code, w, h) -> RGBA image.  Codes: ua ru us pl de fr it nl co br ge il kp by gb ca au se lt lv ee fi
Shapes for overlays: flag_badge(code, size, shape='rect'|'circle'|'pin')."""
from PIL import Image, ImageDraw

def _h(img, colors):  # horizontal stripes
    d = ImageDraw.Draw(img); w, h = img.size; n = len(colors)
    for i, c in enumerate(colors): d.rectangle([0, i*h//n, w, (i+1)*h//n], fill=c)
def _v(img, colors):  # vertical stripes
    d = ImageDraw.Draw(img); w, h = img.size; n = len(colors)
    for i, c in enumerate(colors): d.rectangle([i*w//n, 0, (i+1)*w//n, h], fill=c)

def draw_flag(code, w=300, h=200):
    code = code.lower(); img = Image.new('RGBA', (w, h), 'white'); d = ImageDraw.Draw(img)
    if code == 'ua': _h(img, ['#0057B7', '#FFD700'])
    elif code == 'ru': _h(img, ['#FFFFFF', '#0039A6', '#D52B1E'])
    elif code == 'pl': _h(img, ['#FFFFFF', '#DC143C'])
    elif code == 'de': _h(img, ['#000000', '#DD0000', '#FFCE00'])
    elif code == 'nl': _h(img, ['#AE1C28', '#FFFFFF', '#21468B'])
    elif code == 'by': _h(img, ['#C8313E', '#C8313E', '#4AA657'])
    elif code == 'co': d.rectangle([0,0,w,h//2], fill='#FCD116'); d.rectangle([0,h//2,w,3*h//4], fill='#003893'); d.rectangle([0,3*h//4,w,h], fill='#CE1126')
    elif code == 'lt': _h(img, ['#FDB913', '#006A44', '#C1272D'])
    elif code == 'lv': _h(img, ['#9E3039', '#9E3039', '#FFFFFF', '#9E3039', '#9E3039'])
    elif code == 'ee': _h(img, ['#0072CE', '#000000', '#FFFFFF'])
    elif code == 'fr': _v(img, ['#002395', '#FFFFFF', '#ED2939'])
    elif code == 'it': _v(img, ['#009246', '#FFFFFF', '#CE2B37'])
    elif code in ('se', 'fi'):
        bg, cr = ('#006AA7', '#FECC00') if code == 'se' else ('#FFFFFF', '#002F6C')
        d.rectangle([0,0,w,h], fill=bg); t = h//5
        d.rectangle([0, h//2-t//2, w, h//2+t//2], fill=cr); d.rectangle([w*5//16-t//2, 0, w*5//16+t//2, h], fill=cr)
    elif code == 'us':
        for i in range(13): d.rectangle([0, i*h/13, w, (i+1)*h/13], fill='#B22234' if i % 2 == 0 else '#FFFFFF')
        cw, ch = int(w*0.4), int(h*7/13); d.rectangle([0,0,cw,ch], fill='#3C3B6E')
        for r in range(5):
            for c in range(6):
                x, y = (c+0.5)*cw/6, (r+0.5)*ch/5; s = max(1, h//60); d.ellipse([x-s, y-s, x+s, y+s], fill='white')
    elif code == 'gb':
        d.rectangle([0,0,w,h], fill='#012169'); t = h//6
        d.line([0,0,w,h], fill='white', width=t); d.line([0,h,w,0], fill='white', width=t)
        d.line([0,0,w,h], fill='#C8102E', width=t//3); d.line([0,h,w,0], fill='#C8102E', width=t//3)
        d.rectangle([0, h//2-t, w, h//2+t], fill='white'); d.rectangle([w//2-t, 0, w//2+t, h], fill='white')
        d.rectangle([0, h//2-t//2, w, h//2+t//2], fill='#C8102E'); d.rectangle([w//2-t//2, 0, w//2+t//2, h], fill='#C8102E')
    elif code == 'ca':
        _v(img, ['#D80621', '#FFFFFF', '#FFFFFF', '#D80621']); d.regular_polygon((w//2, h//2, h//4), 5, fill='#D80621')
    elif code == 'au':
        d.rectangle([0,0,w,h], fill='#012169'); d.regular_polygon((w//4, 3*h//4, h//10), 7, fill='white')
    elif code == 'ge':
        d.rectangle([0,0,w,h], fill='white'); t = h//6
        d.rectangle([0, h//2-t//2, w, h//2+t//2], fill='#FF0000'); d.rectangle([w//2-t//2, 0, w//2+t//2, h], fill='#FF0000')
        for cx, cy in [(w/4, h/4), (3*w/4, h/4), (w/4, 3*h/4), (3*w/4, 3*h/4)]:
            s = h/14; d.rectangle([cx-s/3, cy-s, cx+s/3, cy+s], fill='#FF0000'); d.rectangle([cx-s, cy-s/3, cx+s, cy+s/3], fill='#FF0000')
    elif code == 'il':
        d.rectangle([0,0,w,h], fill='white'); d.rectangle([0, h//8, w, h//4], fill='#0038B8'); d.rectangle([0, 3*h//4, w, 7*h//8], fill='#0038B8')
        r = h//6; d.regular_polygon((w//2, h//2, r), 3, outline='#0038B8', width=max(2,h//40)); d.regular_polygon((w//2, h//2, r), 3, rotation=180, outline='#0038B8', width=max(2,h//40))
    elif code == 'kp':
        _h(img, ['#024FA2', '#FFFFFF', '#ED1C27', '#ED1C27', '#ED1C27', '#FFFFFF', '#024FA2'])
        d.ellipse([w*0.22, h*0.32, w*0.22+h*0.36, h*0.68], fill='white'); d.regular_polygon((w*0.22+h*0.18, h/2, h*0.15), 5, rotation=0, fill='#ED1C27')
    elif code == 'br':
        d.rectangle([0,0,w,h], fill='#009C3B'); d.polygon([(w/2, h*0.1), (w*0.92, h/2), (w/2, h*0.9), (w*0.08, h/2)], fill='#FFDF00'); d.ellipse([w/2-h/4, h/4, w/2+h/4, 3*h/4], fill='#002776')
    else:
        d.rectangle([0,0,w,h], fill='#777777')
    return img

def flag_badge(code, size=90, shape='rect', border=4):
    """rect = 3:2 flag with dark border + shadow; circle = round flag; pin = map-pin with round flag."""
    from PIL import ImageFilter
    if shape == 'rect':
        w, h = size, int(size*2/3); f = draw_flag(code, w, h)
        out = Image.new('RGBA', (w+2*border+8, h+2*border+8), (0,0,0,0)); sh = Image.new('RGBA', out.size, (0,0,0,0))
        ImageDraw.Draw(sh).rectangle([6, 6, w+2*border+6, h+2*border+6], fill=(0,0,0,140)); sh = sh.filter(ImageFilter.GaussianBlur(3))
        out.alpha_composite(sh); ImageDraw.Draw(out).rectangle([0,0,w+2*border-1,h+2*border-1], fill=(20,20,20,255))
        out.alpha_composite(f, (border, border)); return out
    f = draw_flag(code, int(size*1.5), size).crop((int(size*0.25), 0, int(size*1.25), size))
    mask = Image.new('L', (size, size), 0); ImageDraw.Draw(mask).ellipse([0,0,size-1,size-1], fill=255)
    circ = Image.new('RGBA', (size+2*border, size+2*border), (0,0,0,0)); ImageDraw.Draw(circ).ellipse([0,0,size+2*border-1,size+2*border-1], fill='white')
    fl = Image.new('RGBA', (size, size)); fl.paste(f, (0,0), mask); circ.alpha_composite(fl, (border, border))
    if shape == 'circle': return circ
    # pin: circle + downward triangle
    W = circ.width; out = Image.new('RGBA', (W, int(W*1.45)), (0,0,0,0)); d = ImageDraw.Draw(out)
    d.polygon([(W*0.18, W*0.75), (W*0.82, W*0.75), (W/2, W*1.42)], fill='#E8202A')
    d.ellipse([0,0,W-1,W-1], fill='#E8202A'); out.alpha_composite(circ.resize((int(W*0.8), int(W*0.8))), (int(W*0.1), int(W*0.1)))
    return out

if __name__ == '__main__':
    import sys
    codes = 'ua ru us gb pl de fr it nl co br ge il kp by ca au se lt lv ee fi'.split()
    sheet = Image.new('RGBA', (len(codes)*110, 300), (40,40,40,255))
    for i, c in enumerate(codes):
        sheet.alpha_composite(flag_badge(c, 90, 'rect'), (i*110+5, 10)); sheet.alpha_composite(flag_badge(c, 80, 'circle'), (i*110+10, 100)); sheet.alpha_composite(flag_badge(c, 60, 'pin'), (i*110+20, 195))
    sheet.convert('RGB').save(sys.argv[1] if len(sys.argv) > 1 else 'flags_preview.jpg', quality=90)
