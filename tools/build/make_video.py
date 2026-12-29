#!/usr/bin/env python3
"""War Studio — FINAL VIDEO FFmpeg se (koi editor nahi chahiye).

  python3 tools/build/make_video.py projects/<naam>/edit.json            # final_<lang>.mp4
  python3 tools/build/make_video.py projects/<naam>/edit.json --preview  # 540p jaldi wala check

edit.json (Claude banata hai, sab waqt SOURCE video ke "mm:ss" mein):
{
  "source": "https://www.youtube.com/watch?v=...",      # ya local .mp4
  "template": "W01",  "lang": "en",  "format": "16:9",   # "9:16" = Shorts
  "channel_name": "FRONTLINE FILES",
  "credit": "Original footage: 3rd Assault Brigade",      # chhota text, poori video
  "cold_open": [ {"in":"12:03","out":"12:06","sub":"F*CK! GRENADE!","flag":"ua"}, ... ],   # 20-45s highlights
  "title_card": {"text":"8:30 AM — Near Bakhmut", "secs":2.5},
  "segments":  [ {"in":"00:20","out":"03:40"}, {"in":"05:10","out":"09:55"} ],
  "narration": [ {"src":"00:24","text":"The squad moves out before dawn..."}, ... ],  # video ki zabaan mein likho
  "subs": "subs_en.srt",                                  # tools/subs/soldier_subs.py ka output (source timeline)
  "labels": [ {"src":"02:01","dur":2,"text":"(grenade)"} ],
  "flags":  [ {"src":"02:10","dur":3,"code":"ru","x":0.62,"y":0.30} ],   # x,y = 0-1 screen par
  "blur":   [ {"src":"07:12","dur":4,"box":[0.40,0.35,0.25,0.30]} ],    # lashen / chehre (x,y,w,h 0-1)
  "outro": {"text":"They all made it back. Subscribe for the next mission.", "secs":4},
  "voice": "en-US-ChristopherNeural",  "music": "music.mp3"              # optional
}
Sirf usi aik source video ko download karta hai (projects/<naam>/src.mp4).
"""
import os as _o, sys as _s; _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), '..')); import _gate  # noqa  license (HARD) — kabhi hatao mat
import argparse, asyncio, glob, json, os, re, shutil, subprocess, sys

TOOLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
ROOT = os.path.abspath(os.path.join(TOOLS, '..'))
FONTS = os.path.join(ROOT, 'assets', 'fonts')
sys.path.insert(0, TOOLS)
from flags import flag_badge  # noqa: E402

VOICES = {'en': 'en-US-ChristopherNeural', 'es': 'es-MX-JorgeNeural', 'de': 'de-DE-ConradNeural', 'fr': 'fr-FR-HenriNeural',
          'pt': 'pt-BR-AntonioNeural', 'hi': 'hi-IN-MadhurNeural', 'ur': 'ur-PK-AsadNeural', 'ar': 'ar-SA-HamedNeural',
          'id': 'id-ID-ArdiNeural', 'tr': 'tr-TR-AhmetNeural', 'ru': 'ru-RU-DmitryNeural', 'it': 'it-IT-DiegoNeural',
          'pl': 'pl-PL-MarekNeural', 'nl': 'nl-NL-MaartenNeural', 'ja': 'ja-JP-KeitaNeural', 'ko': 'ko-KR-InJoonNeural'}
SWEAR = [(r'mother\s*fuck', 'motherf*ck'), (r'fuck', 'f*ck'), (r'shit', 'sh*t'), (r'bitch', 'b*tch'), (r'cunt', 'c*nt'),
         (r'asshole', 'assh*le'), (r'bastard', 'b*stard')]


def die(m):
    sys.exit('❌ ' + m)


def run(cmd, quiet=True):
    r = subprocess.run(cmd, capture_output=quiet, text=True)
    if r.returncode != 0:
        die('ffmpeg/yt-dlp fail:\n' + ' '.join(map(str, cmd))[:400] + '\n' + (r.stderr or '')[-1500:])
    return r


def tsec(x):
    if x is None:
        return None
    if isinstance(x, (int, float)):
        return float(x)
    p = [float(v) for v in str(x).strip().split(':')]
    s = 0.0
    for v in p:
        s = s * 60 + v
    return s


def censor(t):
    for pat, rep in SWEAR:
        t = re.sub(pat, lambda m: rep.upper() if m.group(0).isupper() else rep, t, flags=re.I)
    return t


def probe(path):
    j = json.loads(run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', path]).stdout)
    has_a = any(s['codec_type'] == 'audio' for s in j['streams'])
    return float(j['format']['duration']), has_a


def load_template(tid):
    for d in sorted(glob.glob(os.path.join(ROOT, 'templates', (tid or 'W01') + '*'))):
        f = os.path.join(d, 'template.json')
        if os.path.exists(f):
            return json.load(open(f))
    return {}


def read_srt(path):
    cues = []
    if not path or not os.path.exists(path):
        return cues
    for block in re.split(r'\n\s*\n', open(path, encoding='utf-8', errors='ignore').read().strip()):
        ls = block.strip().splitlines()
        for i, l in enumerate(ls):
            m = re.match(r'(\S+)\s*-->\s*(\S+)', l)
            if m:
                a, b = [tsec(x.replace(',', '.')) for x in m.groups()]
                txt = ' '.join(ls[i + 1:]).strip()
                txt = re.sub(r'<[^>]+>', '', txt)
                if txt:
                    cues.append((a, b, txt))
                break
    return cues


def ass_color(hexrgb, alpha=0.0):
    h = (hexrgb or 'FFFFFF').lstrip('#')
    return f'&H{int(round(alpha * 255)):02X}{h[4:6]}{h[2:4]}{h[0:2]}'


def ass_t(t):
    t = max(0.0, t)
    return f'{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}'


def ass_txt(s):
    return s.replace('\\', '\\\\').replace('{', '(').replace('}', ')').replace('\n', '\\N')


# ------------------------------------------------------------------ build
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('edit')
    ap.add_argument('--preview', action='store_true', help='540p, tez')
    a = ap.parse_args()
    E = json.load(open(a.edit))
    P = os.path.dirname(os.path.abspath(a.edit))
    W, H = (1080, 1920) if E.get('format') == '9:16' else (1920, 1080)
    if a.preview:
        W, H = W // 2, H // 2
    vert = H > W
    lang = E.get('lang', 'en')
    T = load_template(E.get('template'))
    work = os.path.join(P, '_build')
    shutil.rmtree(work, ignore_errors=True)
    os.makedirs(work)

    # 1. source (sirf yahi aik video)
    src = E['source']
    if re.match(r'https?://', src):
        dst = os.path.join(P, 'src.mp4')
        if not os.path.exists(dst):
            print('⬇️  source video download ...', flush=True)
            ok = False
            for extra in ([], ['--extractor-args', 'youtube:player_client=default,web_safari'],
                          ['--extractor-args', 'youtube:player_client=tv,mweb']):   # YouTube 403 de to doosra client
                r = subprocess.run(['yt-dlp', '-f', 'bv*[height<=1080]+ba/b[height<=1080]/b', '--merge-output-format', 'mp4',
                                    '-o', dst, src] + extra, capture_output=True, text=True)
                if r.returncode == 0 and os.path.exists(dst):
                    ok = True; break
            if not ok:
                die('source download nahi hui (yt-dlp update karo: pip install -U yt-dlp):\n' + (r.stderr or '')[-600:])
        src = dst
    elif not os.path.isabs(src):
        src = os.path.join(P, src)
    dur, has_a = probe(src)

    # 2. clip list (+ source->output time map)
    g = T.get('grade') or {}
    vf_grade = f"eq=saturation={g.get('saturation', 1.0)}:contrast={g.get('contrast', 1.0)}"
    if g.get('vignette'):
        vf_grade += ',vignette=PI/5'
    fit = (f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}' if vert
           else f'scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2')
    enc = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p', '-r', '30',
           '-c:a', 'aac', '-ar', '48000', '-ac', '2', '-b:a', '192k']
    clips, tmap, cold_subs, t = [], [], [], 0.0

    def add_src(i, o, tag):
        nonlocal t
        i, o = max(0, tsec(i)), min(dur, tsec(o))
        if o - i < 0.2:
            return None
        f = os.path.join(work, f'c{len(clips):03d}.mp4')
        cmd = ['ffmpeg', '-y', '-ss', f'{i:.3f}', '-t', f'{o - i:.3f}', '-i', src]
        if not has_a:
            cmd += ['-f', 'lavfi', '-t', f'{o - i:.3f}', '-i', 'anullsrc=r=48000:cl=stereo']
        cmd += ['-vf', f'{fit},{vf_grade},fps=30', '-af', 'aresample=48000']
        if not has_a:
            cmd += ['-map', '0:v', '-map', '1:a']
        run(cmd + enc + ['-shortest', f])
        clips.append(f)
        start = t
        tmap.append((start, i, o, tag))
        t += o - i
        return start

    def add_card(text, secs, bg='black', size=0.075, font='BebasNeue-Regular.ttf'):
        nonlocal t
        f = os.path.join(work, f'c{len(clips):03d}.mp4')
        vf = f'color=c={bg}:s={W}x{H}:d={secs}:r=30'
        filt = 'null'
        if text:
            tf = os.path.join(work, f'card{len(clips)}.txt')
            open(tf, 'w', encoding='utf-8').write(text)
            fs = int(H * size) if not vert else int(W * 0.09)
            filt = (f"drawtext=fontfile='{os.path.join(FONTS, font)}':textfile='{tf}':fontcolor=white:fontsize={fs}:"
                    f"x=(w-tw)/2:y=(h-th)/2:line_spacing=10")
        run(['ffmpeg', '-y', '-f', 'lavfi', '-i', vf, '-f', 'lavfi', '-i', f'anullsrc=r=48000:cl=stereo', '-t', str(secs),
             '-vf', filt] + enc + [f])
        clips.append(f)
        t += secs

    print('✂️  clips ...', flush=True)
    for k, c in enumerate(E.get('cold_open') or []):
        st = add_src(c['in'], c['out'], 'cold')
        if st is not None:
            cold_subs.append((st, t, censor(c.get('sub', '')), c.get('flag')))
        if k < len(E['cold_open']) - 1:
            add_card('', 0.1, bg='white')
    if E.get('cold_open'):
        add_card((E.get('channel_name') or '').upper(), 1.6, size=0.11)
    tc = E.get('title_card') or (T.get('intro') if (T.get('intro') or {}).get('type') == 'time_card' else None)
    if tc and tc.get('text'):
        add_card(tc['text'], float(tc.get('secs', 2.5)))
    for s in E.get('segments') or []:
        add_src(s['in'], s['out'], 'body')
    if E.get('outro'):
        add_card(E['outro'].get('text', ''), float(E['outro'].get('secs', 4)), size=0.05, font='Oswald-Variable.ttf')
    if not tmap:
        die('edit.json mein segments / cold_open khaali hain')
    total = t

    def to_out(x, body_only=True):
        x = tsec(x)
        for st, i, o, tag in tmap:
            if body_only and tag != 'body':
                continue
            if i <= x < o:
                return st + (x - i)
        return None

    # 3. concat
    lst = os.path.join(work, 'list.txt')
    open(lst, 'w').write(''.join(f"file '{c}'\n" for c in clips))
    body = os.path.join(work, 'body.mp4')
    run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', body])

    # 4. narration (edge-tts, free)
    nar = []
    for n in E.get('narration') or []:
        o = tsec(n['out']) if 'out' in n else to_out(n['src'])
        if o is None:
            print('   ⚠️ narration ka waqt kisi segment mein nahi:', n.get('src'), n['text'][:40])
            continue
        nar.append((o, n['text']))
    voice = E.get('voice') or VOICES.get(lang, VOICES['en'])
    nfiles = []
    if nar:
        print(f'🎙️  narration {len(nar)} lines ({voice}) ...', flush=True)
        import edge_tts

        async def tts():
            for k, (o, txt) in enumerate(nar):
                f = os.path.join(work, f'n{k:03d}.mp3')
                for att in range(4):
                    try:
                        await edge_tts.Communicate(txt, voice, rate=E.get('rate', '+0%')).save(f)
                        break
                    except Exception:
                        await asyncio.sleep(3 * (att + 1))
                nfiles.append((o, f, probe(f)[0]))
        asyncio.run(tts())
        for k in range(len(nfiles) - 1):              # overlap warning
            if nfiles[k][0] + nfiles[k][2] > nfiles[k + 1][0] + 0.05:
                print(f'   ⚠️ narration line {k + 1} agli line se takra rahi hai ({nfiles[k][2]:.1f}s) — text chhota karo ya waqt aage')

    # 5. subtitles (ASS)
    S = T.get('subtitles') or {}
    upper = S.get('case') == 'upper'
    fs = int((S.get('size') or 44) * H / 1080) if not vert else int(W * 0.065)
    box = S.get('box')
    bstyle, back = (3, ass_color(box, 1 - float(S.get('box_alpha', 0.55)))) if box else (1, '&H80000000')
    mv = int(H * (1 - float(S.get('y', 0.88)))) if not vert else int(H * 0.28)
    outline = max(2, fs // 12) if not box else 6
    font = 'Oswald' if not upper else 'Anton'
    styles = [
        f'Style: Subs,{font},{fs},&H00FFFFFF,&H00FFFFFF,&H00000000,{back},1,0,0,0,100,100,0,0,{bstyle},{outline},1,2,80,80,{mv},1',
        f'Style: Cold,Anton,{int(fs * 1.25)},&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,1,0,1,{max(3, fs // 10)},2,2,80,80,{mv},1',
        f'Style: Narr,Oswald,{int(fs * 0.9)},&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,1,0,0,0,100,100,0,0,1,{max(2, fs // 14)},1,2,80,80,{int(mv + fs * 2.4)},1',
        f'Style: Label,Oswald,{int(fs * 0.8)},&H0000D7FF,&H0000D7FF,&H00000000,&H90000000,1,1,0,0,100,100,0,0,1,3,1,8,40,40,{int(H * 0.08)},1',
        f'Style: Brand,BebasNeue,{int(fs * 0.7)},&H40FFFFFF,&H40FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,2,0,1,2,0,7,{int(W * 0.03)},40,{int(H * 0.04)},1',
        f'Style: Credit,Oswald,{int(fs * 0.45)},&H60FFFFFF,&H60FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,1,0,3,40,{int(W * 0.03)},{int(H * 0.03)},1',
    ]
    ev = []

    def dlg(style, a_, b_, txt):
        if b_ - a_ > 0.05 and txt:
            ev.append(f'Dialogue: 0,{ass_t(a_)},{ass_t(b_)},{style},,0,0,0,,{ass_txt(txt.upper() if upper and style in ("Subs", "Cold") else txt)}')

    sub_path = E.get('subs')
    if sub_path and not os.path.isabs(sub_path):
        sub_path = os.path.join(P, sub_path)
    for a_, b_, txt in read_srt(sub_path):
        for st, i, o, tag in tmap:
            if tag == 'body' and b_ > i and a_ < o:
                dlg('Subs', st + max(a_, i) - i, st + min(b_, o) - i, censor(txt))
    for a_, b_, txt, _ in cold_subs:
        dlg('Cold', a_, b_, txt)
    if E.get('narration_captions', vert):
        for k, (o, f, d) in enumerate(nfiles):
            dlg('Narr', o, o + d, nar[k][1])
    for lb in E.get('labels') or []:
        o = to_out(lb['src'])
        if o is not None:
            dlg('Label', o, o + float(lb.get('dur', 2)), lb['text'])
    body_start = min(st for st, i, o, tag in tmap if tag == 'body') if any(x[3] == 'body' for x in tmap) else 0
    if E.get('channel_name'):
        dlg('Brand', body_start, total, E['channel_name'].upper())
    if E.get('credit'):
        dlg('Credit', body_start, total, E['credit'])
    ass = os.path.join(work, 'subs.ass')
    open(ass, 'w', encoding='utf-8').write('\n'.join(
        ['[Script Info]', 'ScriptType: v4.00+', f'PlayResX: {W}', f'PlayResY: {H}', 'WrapStyle: 0', 'ScaledBorderAndShadow: yes', '',
         '[V4+ Styles]', 'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, '
         'Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding']
        + styles + ['', '[Events]', 'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text'] + ev) + '\n')

    # 6. final pass: blur + flags + subs, audio duck + mix
    print('🎬  final render ...', flush=True)
    inputs = ['-i', body]
    vchain, last, k_in = [], '0:v', 1
    for k, b in enumerate(E.get('blur') or []):
        o = to_out(b['src'])
        if o is None:
            continue
        x, y, w, h = b['box']
        bw, bh, bx, by = max(16, int(w * W)) // 2 * 2, max(16, int(h * H)) // 2 * 2, int(x * W), int(y * H)
        e = f"between(t,{o:.2f},{o + float(b.get('dur', 3)):.2f})"
        vchain.append(f'[{last}]split[bb{k}a][bb{k}b];[bb{k}b]crop={bw}:{bh}:{bx}:{by},boxblur=20:5[bb{k}c];'
                      f"[bb{k}a][bb{k}c]overlay={bx}:{by}:enable='{e}'[bv{k}]")
        last = f'bv{k}'
    fl_items = [(a_, b_, c) for a_, b_, _, c in cold_subs if c]
    for f_ in E.get('flags') or []:
        o = to_out(f_['src'])
        if o is not None:
            fl_items.append((o, o + float(f_.get('dur', 3)), f_['code'], f_.get('x'), f_.get('y')))
    for k, it in enumerate(fl_items):
        a_, b_, code = it[0], it[1], it[2]
        png = os.path.join(work, f'flag{k}.png')
        flag_badge(code, int(H * 0.07), 'rect').save(png)
        inputs += ['-i', png]
        if len(it) > 3 and it[3] is not None:
            px, py = f'{int(it[3] * W)}', f'{int(it[4] * H)}'
        else:                                            # cold open: subtitle ke upar, beech mein
            px, py = '(W-w)/2', f'{int(H - mv - fs * 2.9)}'
        vchain.append(f"[{last}][{k_in}:v]overlay={px}:{py}:enable='between(t,{a_:.2f},{b_:.2f})'[fv{k}]")
        last, k_in = f'fv{k}', k_in + 1
    ass_esc = ass.replace('\\', '/').replace(':', r'\:').replace("'", r"\'")
    fdir = FONTS.replace('\\', '/').replace(':', r'\:')
    vchain.append(f"[{last}]ass='{ass_esc}':fontsdir='{fdir}'[vout]")

    achain, nar_in = [], []
    for o, f, d in nfiles:
        inputs += ['-i', f]
        ms = int(o * 1000)
        achain.append(f'[{k_in}:a]aresample=48000,adelay={ms}|{ms},apad[n{k_in}]')
        nar_in.append(f'[n{k_in}]')
        k_in += 1
    music = E.get('music')
    if music and not os.path.isabs(music):
        music = os.path.join(P, music)
    duck = float((T.get('original_audio') or {}).get('duck_under_vo', 0.2))
    if nar_in:
        achain.append(f"{''.join(nar_in)}amix=inputs={len(nar_in)}:normalize=0:duration=longest,atrim=0:{total:.2f}[nar]")
        achain.append('[nar]asplit[nar1][nar2]')
        achain.append(f'[0:a][nar1]sidechaincompress=threshold=0.02:ratio={max(4, int(1 / max(duck, 0.05)))}:attack=15:release=450[duck]')
        mix = ['[duck]', '[nar2]']
    else:
        mix = ['[0:a]']
    if music and os.path.exists(music):
        inputs += ['-stream_loop', '-1', '-i', music]
        vol = float((T.get('music') or {}).get('volume', 0.08))
        achain.append(f'[{k_in}:a]volume={vol},atrim=0:{total:.2f}[mus]')
        mix.append('[mus]')
        k_in += 1
    achain.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
    graph = os.path.join(work, 'graph.txt')
    open(graph, 'w').write(';\n'.join(vchain + achain))
    out = os.path.join(P, f"final_{lang}{'_preview' if a.preview else ''}{'_shorts' if vert else ''}.mp4")
    vv = re.search(r'version n?(\d+)', subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True).stdout)
    fc = ['-/filter_complex', graph] if (vv and int(vv.group(1)) >= 7) else ['-filter_complex_script', graph]  # ffmpeg 7+ naya option
    run(['ffmpeg', '-y'] + inputs + fc + [ '-map', '[vout]', '-map', '[aout]',
         '-c:v', 'libx264', '-preset', 'veryfast' if a.preview else 'medium', '-crf', '24' if a.preview else '19',
         '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', f'{total:.2f}', out])
    m, s = divmod(int(total), 60)
    print(f'✅ {out}  ({m}:{s:02d}, {W}x{H})')
    try:
        import license as _lic
        if not a.preview:
            _lic.count_video(total, 'shorts' if vert else 'long')
    except Exception:
        pass


if __name__ == '__main__':
    main()
