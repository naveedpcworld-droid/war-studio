#!/usr/bin/env python3
"""Soldiers ki baat (Ukrainian / Russian / koi bhi zabaan) -> video ki zabaan mein subtitles (SRT).

  python3 tools/subs/soldier_subs.py <youtube-url | video.mp4> --out projects/x/            # English (default)
  python3 tools/subs/soldier_subs.py <youtube-url | video.mp4> --out projects/x/ --lang de  # German video -> German subs

Tareeqa (sabse acha pehle):
  1. YouTube par insaan ke likhe English subtitles hon (ab3army, Azov, UNITED24 aksar dete hain) -> wahi lo.
  2. Na hon -> audio se Whisper (faster-whisper, task=translate) -> seedha English.
  3. --lang en ke ilawa -> English SRT ko tools/dub/dub.py se us zabaan mein translate (sirf captions, awaaz nahi).
Gaaliyan khud stars ke saath likhi jati hain (F*CK, SH*T, B*TCH, MOTHERF*CKER) — audio beep nahi.
Output: subs_en.srt (+ subs_<lang>.srt). Inhe video par jalane ke liye: dub.py --subs ... --burn, ya editor mein lagao.
Sirf usi aik video ki audio download hoti hai jis par kaam ho raha hai.
"""
import os as _o, sys as _s; _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), '..')); import _gate  # noqa  license (HARD) — kabhi hatao mat
import argparse, glob, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
DUB = os.path.join(HERE, '..', 'dub', 'dub.py')

SWEAR = [(r'mother\s*fuck', 'motherf*ck'), (r'fuck', 'f*ck'), (r'shit', 'sh*t'), (r'bitch', 'b*tch'), (r'cunt', 'c*nt'),
         (r'asshole', 'assh*le'), (r'dick', 'd*ck'), (r'bastard', 'b*stard'), (r'whore', 'wh*re')]


def censor(t):
    for pat, rep in SWEAR:
        t = re.sub(pat, lambda m: rep.upper() if m.group(0).isupper() else (rep.capitalize() if m.group(0)[0].isupper() else rep), t, flags=re.I)
    return t


def ts(x):
    h, x = divmod(x, 3600); m, s = divmod(x, 60)
    return f'{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1) * 1000)) % 1000:03d}'


def write_srt(path, cues):
    with open(path, 'w', encoding='utf-8') as f:
        for i, (a, b, t) in enumerate(cues, 1):
            f.write(f'{i}\n{ts(a)} --> {ts(b)}\n{censor(t.strip())}\n\n')


def censor_file(path):
    s = open(path, encoding='utf-8').read()
    open(path, 'w', encoding='utf-8').write(censor(s))


def youtube_human_subs(url, tmp):
    """sirf insaan ke likhe English subs (auto-generated nahi)."""
    if not shutil.which('yt-dlp'):
        return None
    subprocess.run(['yt-dlp', '--skip-download', '--write-subs', '--no-write-auto-subs', '--sub-langs', 'en.*,en',
                    '--convert-subs', 'srt', '-o', os.path.join(tmp, 'v.%(ext)s'), url], capture_output=True, text=True)
    got = sorted(glob.glob(os.path.join(tmp, 'v*.srt')))
    return got[0] if got else None


def whisper_english(src, tmp, model):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit('❌ faster-whisper chahiye:  pip install faster-whisper')
    audio = src
    if re.match(r'https?://', src):
        audio = os.path.join(tmp, 'a.m4a')
        r = subprocess.run(['yt-dlp', '-f', 'bestaudio[ext=m4a]/bestaudio', '-o', audio, src], capture_output=True, text=True)
        if r.returncode != 0 or not os.path.exists(audio):
            sys.exit('❌ audio download nahi hui: ' + (r.stderr or '')[-300:])
    print('🎧 Whisper: soldiers ki baat sun kar English mein likh raha hai ...', flush=True)
    m = WhisperModel(model, device='auto', compute_type='int8')
    segs, info = m.transcribe(audio, task='translate', vad_filter=True, beam_size=5)
    cues = [(s.start, s.end, s.text) for s in segs if s.text.strip()]
    print(f'   zabaan: {info.language} → English, {len(cues)} lines')
    return cues


def main():
    ap = argparse.ArgumentParser(description='Soldier speech -> subtitles in the video language')
    ap.add_argument('src', help='YouTube URL ya local video/audio file')
    ap.add_argument('--out', required=True, help='output folder')
    ap.add_argument('--lang', default='en', help='video ki zabaan (en default; de, es, fr, ur, hi, ar ...)')
    ap.add_argument('--model', default='small', help='Whisper model: small (tez) / medium / large-v3 (behtar)')
    ap.add_argument('--whisper', action='store_true', help='YouTube subs chhod kar hamesha Whisper')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    en = os.path.join(a.out, 'subs_en.srt')
    with tempfile.TemporaryDirectory() as tmp:
        got = None
        if re.match(r'https?://', a.src) and not a.whisper:
            got = youtube_human_subs(a.src, tmp)
        if got:
            shutil.copy(got, en); censor_file(en)
            print('✅ YouTube ke English subtitles (insaan ke likhe) mile →', en)
        else:
            write_srt(en, whisper_english(a.src, tmp, a.model))
            print('✅ English subtitles →', en, '(ek dafa parh kar naam / unit / jagah theek kar lo)')
    if a.lang.lower() not in ('en', 'english'):
        r = subprocess.run([sys.executable, DUB, '--subs-only', en, '--lang', a.lang, '--out', a.out])
        if r.returncode != 0:
            sys.exit('❌ translation fail (LLM_API_KEY export kiya? tools/dub/README.md)')
        print(f'✅ {a.lang} subtitles →', os.path.join(a.out, f'subs_{a.lang}.srt'))


if __name__ == '__main__':
    main()
