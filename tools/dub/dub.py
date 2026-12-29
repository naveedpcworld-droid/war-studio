#!/usr/bin/env python3
"""War Studio dubbing + captions tool.

English narration SRT -> translated SRT + dubbed narration track (+ optional burned video).

  python3 tools/dub/dub.py --srt narration_en.srt --lang es --out projects/x/dub_es/
  python3 tools/dub/dub.py --srt narration_en.srt --subs subs_en.srt --lang ur \
          --out projects/x/dub_ur/ --burn projects/x/video.mp4
  python3 tools/dub/dub.py --full-dub projects/x/video.mp4 --lang es --out projects/x/dub_es/

Keys only from env vars (never in files):
  LLM_API_KEY  (+ LLM_URL, LLM_MODEL)   translation, OpenAI-compatible chat endpoint
  ELEVENLABS_API_KEY                     --engine eleven  and  --full-dub
Needs: ffmpeg + ffprobe on PATH, `pip install edge-tts` for the free engine.
"""
import os as _o, sys as _s; _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), '..')); import _gate  # noqa  license (HARD) — kabhi hatao mat
import argparse
import asyncio
import concurrent.futures as cf
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import uuid
from array import array
from pathlib import Path

SR = 44100  # final track sample rate (mono)
MAX_TEMPO = 1.35

# lang -> (name, default edge voice (male), script)
LANGS = {
    "es": ("Spanish", "es-MX-JorgeNeural", "latin"),
    "hi": ("Hindi", "hi-IN-MadhurNeural", "devanagari"),
    "ur": ("Urdu", "ur-PK-AsadNeural", "arabic"),
    "ar": ("Arabic", "ar-SA-HamedNeural", "arabic"),
    "pt": ("Portuguese (Brazil)", "pt-BR-AntonioNeural", "latin"),
    "de": ("German", "de-DE-ChristophNeural", "latin"),
    "fr": ("French", "fr-FR-YvesNeural", "latin"),
    "ru": ("Russian", "ru-RU-DmitryNeural", "latin"),
    "id": ("Indonesian", "id-ID-ArdiNeural", "latin"),
    "tr": ("Turkish", "tr-TR-AhmetNeural", "latin"),
    "it": ("Italian", "it-IT-DiegoNeural", "latin"),
    "pl": ("Polish", "pl-PL-MarekNeural", "latin"),
    "nl": ("Dutch", "nl-NL-MaartenNeural", "latin"),
    "uk": ("Ukrainian", "uk-UA-OstapNeural", "latin"),
    "vi": ("Vietnamese", "vi-VN-NamMinhNeural", "latin"),
    "fa": ("Persian (Farsi)", "fa-IR-FaridNeural", "arabic"),
    "bn": ("Bengali", "bn-BD-PradeepNeural", "bengali"),
    "ja": ("Japanese", "ja-JP-KeitaNeural", "cjk"),
    "ko": ("Korean", "ko-KR-InJoonNeural", "cjk"),
    "zh": ("Chinese (Simplified)", "zh-CN-YunjianNeural", "cjk"),
    "en": ("English", "en-US-GuyNeural", "latin"),
}
RTL = {"ar", "ur", "fa", "he"}

SCRIPT_RULES = {
    "ur": "Write Urdu in Urdu (Perso-Arabic) script, NOT Roman Urdu. Use everyday spoken Urdu, not heavy Persian/Arabic words.",
    "hi": "Write Hindi in Devanagari script, NOT Roman. Everyday spoken Hindi (Hindustani), not heavy Sanskrit words.",
    "ar": "Use Modern Standard Arabic in Arabic script, plain and clear.",
    "fa": "Use Persian script.",
    "bn": "Use Bengali script.",
    "pt": "Use Brazilian Portuguese.",
    "es": "Use neutral Latin-American Spanish.",
    "zh": "Use Simplified Chinese.",
}

# caption font candidates per script (first installed wins)
FONTS = {
    "latin": ["Noto Sans", "Arial", "Helvetica", "DejaVu Sans"],  # Latin + Cyrillic
    "devanagari": ["Noto Sans Devanagari", "Kohinoor Devanagari", "Devanagari Sangam MN", "Nirmala UI", "Mangal"],
    "arabic": ["Noto Naskh Arabic", "Noto Nastaliq Urdu", "Geeza Pro", "Segoe UI", "Arial"],
    "bengali": ["Noto Sans Bengali", "Kohinoor Bangla", "Bangla Sangam MN", "Nirmala UI", "Vrinda"],
    "cjk": ["Noto Sans CJK SC", "Noto Sans SC", "PingFang SC", "Hiragino Sans", "Microsoft YaHei"],
}

REPO = Path(__file__).resolve().parents[2]


def log(*a):
    print(*a, flush=True)


def die(msg):
    print(f"\n[ERROR] {msg}\n", file=sys.stderr, flush=True)
    sys.exit(1)


def need_env(name, why):
    v = os.environ.get(name, "").strip()
    if not v:
        die(f"Env var {name} missing ({why}).\n  Set it in your shell only, e.g.:  export {name}=...\n"
            f"  Never put keys in a file inside the repo.")
    return v


def need_bin(b):
    if not shutil.which(b):
        die(f"'{b}' not found on PATH. Install ffmpeg (Mac: brew install ffmpeg, Windows: winget install ffmpeg).")


# ---------------------------------------------------------------- SRT
def parse_ts(s):
    s = s.strip().replace(".", ",")
    h, m, rest = s.split(":")
    sec, ms = (rest.split(",") + ["0"])[:2]
    return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms.ljust(3, "0")[:3]) / 1000.0


def fmt_ts(t):
    t = max(0.0, t)
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def read_srt(path):
    txt = Path(path).read_text(encoding="utf-8-sig", errors="replace").replace("\r\n", "\n").replace("\r", "\n")
    cues = []
    for block in re.split(r"\n\s*\n", txt.strip()):
        lines = [l for l in block.split("\n")]
        ti = next((i for i, l in enumerate(lines) if "-->" in l), None)
        if ti is None:
            continue
        a, b = lines[ti].split("-->")
        b = b.strip().split(" ")[0]
        text = "\n".join(l.strip() for l in lines[ti + 1:] if l.strip())
        text = re.sub(r"<[^>]+>", "", text)  # strip <i> etc
        cues.append({"start": parse_ts(a), "end": parse_ts(b), "text": text})
    cues.sort(key=lambda c: c["start"])
    for i, c in enumerate(cues):
        c["i"] = i + 1
    return cues


def write_srt(path, cues, key="text"):
    out = []
    for n, c in enumerate(cues, 1):
        out.append(f"{n}\n{fmt_ts(c['start'])} --> {fmt_ts(c['end'])}\n{c.get(key) or ''}\n")
    Path(path).write_text("\n".join(out), encoding="utf-8")


# ---------------------------------------------------------------- translation
def llm_call(messages, retries=3):
    key = need_env("LLM_API_KEY", "needed for translation; or use --no-translate for testing")
    url = os.environ.get("LLM_URL", "https://api.openlux.ai/v1/chat/completions")
    model = os.environ.get("LLM_MODEL", "gemini-3.8-flash")
    body = json.dumps({"model": model, "messages": messages, "temperature": 0.3}).encode()
    last = None
    for attempt in range(retries):
        req = urllib.request.Request(url, data=body, headers={
            "Content-Type": "application/json", "Authorization": f"Bearer {key}"})
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                data = json.loads(r.read().decode("utf-8"))
            content = data["choices"][0]["message"]["content"]
            if isinstance(content, list):  # some routers return parts
                content = "".join(p.get("text", "") for p in content if isinstance(p, dict))
            return content
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}: {e.read()[:300].decode('utf-8', 'replace')}"
            if e.code in (401, 403):
                die(f"Translation endpoint refused the key ({last}). Check LLM_API_KEY / LLM_URL.")
        except Exception as e:  # network, bad JSON
            last = repr(e)
        time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"LLM call failed: {last}")


def parse_json_obj(s):
    s = s.strip()
    s = re.sub(r"^```(?:json)?\s*|\s*```$", "", s)
    a, b = s.find("{"), s.rfind("}")
    if a < 0 or b < 0:
        raise ValueError("no JSON object in reply")
    return json.loads(s[a:b + 1])


def translate_batch(items, lang, kind, context):
    name = LANGS.get(lang, (lang,))[0]
    rule = SCRIPT_RULES.get(lang, "")
    if kind == "narration":
        role = ("You translate English narration of a calm war-documentary YouTube video (real helmet-cam combat "
                "footage with commentary) into a voice-over script for dubbing.")
        style = ("Natural, spoken, documentary tone, like a native narrator would say it. Each line must be speakable "
                 "in about `sec` seconds at a normal pace (time it in your head). Most languages need more syllables "
                 "than English, so be a little MORE concise than a literal translation: drop filler words, prefer "
                 "short common words, never add explanations. Shorter is fine, longer is not. Write numbers and "
                 "units the way a narrator reads them.")
    else:
        role = "You translate English subtitles of soldiers speaking in real combat footage."
        style = "Short, readable subtitles. Keep the meaning and emotion; mild wording for strong swearing is fine."
    sys_msg = (f"{role} Target language: {name} ({lang}). {rule}\n{style}\n"
               "Keep names of people, units, places and weapons correct (use the usual spelling in the target "
               "language). Translate every item, one output per input id, same ids, nothing merged or split, "
               "no notes. Reply with JSON only: {\"items\":[{\"id\":1,\"text\":\"...\"}]}")
    user = {"context_before (do not translate)": context, "items": items}
    reply = llm_call([{"role": "system", "content": sys_msg},
                      {"role": "user", "content": json.dumps(user, ensure_ascii=False)}])
    obj = parse_json_obj(reply)
    got = {int(x["id"]): str(x["text"]).strip() for x in obj.get("items", []) if "id" in x}
    want = [it["id"] for it in items]
    if set(got) != set(want) or any(not got[i] for i in want):
        raise ValueError(f"id mismatch: wanted {len(want)}, got {len(got)}")
    return got


def translate_cues(cues, lang, kind, slots, batch=25, workers=4):
    """Fill c['tr'] for each cue. Keeps count + timing."""
    jobs = []
    for s in range(0, len(cues), batch):
        chunk = cues[s:s + batch]
        items = [{"id": c["i"], "en": c["text"], "sec": round(slots[c["i"]], 1)} for c in chunk]
        ctx = [c["text"] for c in cues[max(0, s - 3):s]]
        jobs.append((items, ctx))

    def run(items, ctx, depth=0):
        try:
            return translate_batch(items, lang, kind, ctx)
        except Exception as e:
            if len(items) == 1 and depth >= 2:
                raise RuntimeError(f"cue {items[0]['id']} could not be translated: {e}")
            if len(items) == 1:
                return run(items, ctx, depth + 1)
            log(f"   batch of {len(items)} failed ({e}); splitting")
            h = len(items) // 2
            out = run(items[:h], ctx, depth)
            out.update(run(items[h:], ctx + [x["en"] for x in items[:h]][-3:], depth))
            return out

    res = {}
    with cf.ThreadPoolExecutor(workers) as ex:
        futs = [ex.submit(run, it, ctx) for it, ctx in jobs]
        for n, f in enumerate(cf.as_completed(futs), 1):
            res.update(f.result())
            log(f"   translated batch {n}/{len(futs)}")
    for c in cues:
        c["tr"] = res[c["i"]]


# ---------------------------------------------------------------- audio helpers
def run(cmd, quiet=True):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode != 0:
        raise RuntimeError(f"command failed: {' '.join(map(str, cmd[:6]))}...\n{p.stderr.decode('utf-8', 'replace')[-1500:]}")
    return p.stdout


def probe_duration(path):
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)])
    return float(out.decode().strip())


def probe_video(path):
    out = run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height", "-of", "json", str(path)])
    st = json.loads(out)["streams"]
    v = next((s for s in st if s.get("codec_type") == "video"), None)
    has_audio = any(s.get("codec_type") == "audio" for s in st)
    if not v:
        die(f"No video stream in {path}")
    return int(v["width"]), int(v["height"]), has_audio


TRIM = ("silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.03,"
        "areverse,silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.05,areverse")


def decode_pcm(path, tempo=1.0):
    """-> array('h') mono SR, leading/trailing silence trimmed, optional atempo."""
    af = TRIM + (f",atempo={tempo:.4f}" if tempo > 1.001 else "")
    raw = run(["ffmpeg", "-v", "error", "-i", str(path), "-af", af, "-ac", "1", "-ar", str(SR),
               "-f", "s16le", "-"])
    a = array("h")
    a.frombytes(raw[: len(raw) // 2 * 2])
    if sys.byteorder != "little":
        a.byteswap()
    return a


# ---------------------------------------------------------------- TTS engines
async def _edge_try(text, voice, path, rate, attempts):
    import edge_tts
    err = "empty audio"
    for attempt in range(attempts):
        try:
            await edge_tts.Communicate(text, voice, rate=rate).save(str(path))
            if path.exists() and path.stat().st_size > 500:
                return None
        except Exception as e:
            err = repr(e)
        await asyncio.sleep(min(8, 1.0 + 1.5 * attempt))
    return err


_ALT = {}


async def _alt_voices(voice):
    """Other voices of the same language AND gender (never swap a male narrator for a female one)."""
    if voice not in _ALT:
        import edge_tts
        try:
            vs = await edge_tts.list_voices()
        except Exception:
            vs = []
        me = next((v for v in vs if v["ShortName"] == voice), None)
        lang = voice.split("-")[0]
        _ALT[voice] = [v["ShortName"] for v in vs if me and v["ShortName"] != voice
                       and v["ShortName"].split("-")[0] == lang and v.get("Gender") == me.get("Gender")][:3]
    return _ALT[voice]


async def _edge_one(text, voice, path, rate, sem, used):
    # edge-tts sometimes returns "No audio was received" for a line (server side, comes and goes).
    # Order: retry with backoff -> tiny text variants -> another voice of same language + gender.
    async with sem:
        err = await _edge_try(text, voice, path, rate, 8)
        if err is None:
            return
        base = text.rstrip(" .\u06d4\u0964!?\u061f")
        for variant in (base, base + ",", "... " + base):
            if variant and variant != text and await _edge_try(variant, voice, path, rate, 3) is None:
                return
        for alt in await _alt_voices(voice):
            if await _edge_try(text, alt, path, rate, 3) is None:
                used[str(path)] = alt
                return
        raise RuntimeError(f"edge-tts failed for: {text[:60]!r} ({err}). Try again in a few minutes "
                           f"(already-made clips are kept) or pass another --voice.")


def tts_edge(jobs, voice, rate):
    """-> {clip_path: fallback_voice} for clips the main voice refused."""
    try:
        import edge_tts  # noqa: F401
    except ImportError:
        die("edge-tts not installed:  pip install edge-tts")
    used = {}

    async def main():
        sem = asyncio.Semaphore(3)
        await asyncio.gather(*[_edge_one(t, voice, p, rate, sem, used) for t, p in jobs])
    asyncio.run(main())
    return used


def tts_eleven(jobs, voice_id, lang, model="eleven_multilingual_v2"):
    key = need_env("ELEVENLABS_API_KEY", "needed for --engine eleven")

    def one(job):
        text, path = job
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}?output_format=mp3_44100_128"
        body = {"text": text, "model_id": model,
                "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}}
        last = None
        for attempt in range(4):
            req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={
                "xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"})
            try:
                with urllib.request.urlopen(req, timeout=120) as r:
                    Path(path).write_bytes(r.read())
                return
            except urllib.error.HTTPError as e:
                last = f"HTTP {e.code}: {e.read()[:300].decode('utf-8', 'replace')}"
                if e.code in (401, 403, 404, 422):
                    raise RuntimeError(f"ElevenLabs TTS: {last}")
            except Exception as e:
                last = repr(e)
            time.sleep(2 * (attempt + 1))
        raise RuntimeError(f"ElevenLabs TTS failed: {last}")

    with cf.ThreadPoolExecutor(3) as ex:
        list(ex.map(one, jobs))


# ---------------------------------------------------------------- track build
def build_track(cues, clip_dir, total, on_overflow, report):
    n = int(total * SR) + 1
    try:
        import numpy as np
        buf = np.zeros(n, dtype=np.int32)
    except ImportError:
        np = None
        buf = array("i", bytes(4 * n))
    prev_end = 0.0
    for k, c in enumerate(cues):
        path = clip_dir / f"cue_{c['i']:04d}.mp3"
        if not c.get("tr") or not path.exists():
            continue
        nxt = cues[k + 1]["start"] if k + 1 < len(cues) else total
        slot = max(0.2, nxt - c["start"])
        pcm = decode_pcm(path)
        dur = len(pcm) / SR
        tempo = 1.0
        if dur > slot:
            tempo = min(MAX_TEMPO, dur / slot * 1.01)
            pcm = decode_pcm(path, tempo)
            dur = len(pcm) / SR
        start = c["start"]
        warn = None
        if on_overflow == "push" and start < prev_end:
            warn = f"cue {c['i']}: pushed {prev_end - start:.2f}s later (previous line ran long)"
            start = prev_end + 0.04
        if dur > slot + 0.02:
            w2 = f"cue {c['i']}: {dur:.2f}s audio > {slot:.2f}s slot even at {tempo:.2f}x, runs {dur - slot:.2f}s into next"
            warn = f"{warn}; {w2}" if warn else w2
        if warn:
            report["warnings"].append(warn)
            log("   WARN " + warn)
        s0 = int(start * SR)
        if s0 + len(pcm) > n:
            pcm = pcm[: max(0, n - s0)]
            report["warnings"].append(f"cue {c['i']}: cut at end of track")
        if np is not None:
            buf[s0:s0 + len(pcm)] += np.frombuffer(pcm.tobytes(), dtype=np.int16).astype(np.int32)
        else:
            for j, v in enumerate(pcm):
                buf[s0 + j] += v
        prev_end = start + dur
        report["cues"].append({"i": c["i"], "start": round(c["start"], 3), "placed_at": round(start, 3),
                               "slot": round(slot, 3), "audio_sec": round(dur, 3), "speedup": round(tempo, 3),
                               "en": c["text"], "text": c["tr"]})
    if np is not None:
        out = np.clip(buf, -32768, 32767).astype("<i2").tobytes()
    else:
        out = array("h", (max(-32768, min(32767, v)) for v in buf))
        if sys.byteorder != "little":
            out.byteswap()
        out = out.tobytes()
    return out


def encode_track(pcm_bytes, path):
    fmt = ["-c:a", "libmp3lame", "-b:a", "192k"] if str(path).endswith(".mp3") else ["-c:a", "pcm_s16le"]
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-",
                        *fmt, str(path)], input=pcm_bytes, stderr=subprocess.PIPE)
    if p.returncode != 0:
        die("encoding track failed: " + p.stderr.decode()[-800:])


# ---------------------------------------------------------------- fonts + ASS
def installed_families():
    fams = set()
    if shutil.which("fc-list"):
        try:
            out = subprocess.run(["fc-list", ":", "family"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                 timeout=60).stdout.decode("utf-8", "replace")
            for line in out.splitlines():
                for f in line.split(","):
                    fams.add(f.strip().lower())
        except Exception:
            pass
    return fams


def font_dirs(extra):
    dirs = [d for d in extra if d] + [REPO / "assets" / "fonts", Path(__file__).parent / "fonts",
                                      Path.home() / "Library/Fonts", Path("/Library/Fonts"),
                                      Path("/System/Library/Fonts"), Path("/System/Library/Fonts/Supplemental"),
                                      Path.home() / ".local/share/fonts", Path("/usr/share/fonts"),
                                      Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts",
                                      Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft/Windows/Fonts"]
    return [Path(d) for d in dirs if Path(d).is_dir()]


def find_font_file(family, dirs):
    key = family.replace(" ", "").lower()
    for d in dirs:
        for f in d.rglob("*"):
            if f.suffix.lower() in (".ttf", ".otf", ".ttc") and f.stem.split("-")[0].lower() == key:
                return f
    return None


def pick_font(lang, override, fontsdir):
    """-> (family, fontsdir or None, how)"""
    script = LANGS.get(lang, ("", "", "latin"))[2]
    dirs = font_dirs([fontsdir] if fontsdir else [])
    if override:
        f = find_font_file(override, dirs)
        return override, (str(f.parent) if f else fontsdir), "--font override"
    fams = installed_families()
    for fam in FONTS[script]:
        f = find_font_file(fam, dirs)
        if f:
            return fam, str(f.parent), f"file {f}"
        if fam.lower() in fams:
            return fam, fontsdir, "installed (fontconfig)"
    return "Arial", fontsdir, "no preferred font found -> libass default fallback"


def ass_text(s):
    s = s.replace("\\", "/").replace("{", "(").replace("}", ")")
    return s.replace("\r", "").replace("\n", "\\N")


def ass_time(t):
    cs = int(round(max(0.0, t) * 100))
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def write_ass(path, w, h, font, lang, nar, subs):
    enc = -1 if lang in RTL else 1  # -1 = libass auto base direction (needed for RTL punctuation)
    k = 1.3 if "nastaliq" in font.lower() else 1.0  # Nastaliq draws small at the same point size
    fs = max(18, int(h * 0.052 * k))
    fs2 = max(16, int(h * 0.046 * k))
    mv = int(h * 0.06)
    lines = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {w}", f"PlayResY: {h}",
        "WrapStyle: 0", "ScaledBorderAndShadow: yes", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
        "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, "
        "MarginR, MarginV, Encoding",
        f"Style: Narr,{font},{fs},&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,"
        f"{max(2, fs // 14)},1,2,{int(w * 0.08)},{int(w * 0.08)},{mv},{enc}",
        # soldier speech: yellow, sits higher so it never collides with narration captions
        f"Style: Subs,{font},{fs2},&H0000E6FF,&H0000E6FF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,"
        f"{max(2, fs2 // 14)},1,2,{int(w * 0.08)},{int(w * 0.08)},{mv + int(fs * 2.6)},{enc}",
        "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    for style, cues in (("Narr", nar), ("Subs", subs)):
        for c in cues or []:
            if c.get("tr"):
                lines.append(f"Dialogue: 0,{ass_time(c['start'])},{ass_time(c['end'])},{style},,0,0,0,,{ass_text(c['tr'])}")
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def ff_escape(p):
    # escape a path for use inside an ffmpeg filter argument
    return str(p).replace("\\", "/").replace(":", "\\:").replace("'", "\\'").replace(",", "\\,")


def burn(video, track, ass_path, fontsdir, nar_cues, out_path, duck=0.25):
    w, h, has_audio = probe_video(video)
    # merge narration intervals so the duck does not pump between close lines
    iv = []
    for c in nar_cues:
        if not c.get("tr"):
            continue
        a, b = c["start"], max(c["end"], c["start"] + 0.3)
        if iv and a - iv[-1][1] < 0.5:
            iv[-1][1] = max(iv[-1][1], b)
        else:
            iv.append([a, b])
    r = 0.15
    terms = "+".join(f"clip(min((t-{a - r:.3f})/{r},({b + r:.3f}-t)/{r}),0,1)" for a, b in iv) or "0"
    sub = f"ass='{ff_escape(ass_path)}'" + (f":fontsdir='{ff_escape(fontsdir)}'" if fontsdir else "")
    if has_audio:
        fc = (f"[0:v]{sub}[v];"
              f"[0:a]aresample={SR},volume='1-{1 - duck:.2f}*({terms})':eval=frame[bg];"
              f"[1:a]aresample={SR},aformat=channel_layouts=stereo[nar];"
              f"[bg][nar]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]")
    else:
        fc = f"[0:v]{sub}[v];[1:a]aresample={SR},aformat=channel_layouts=stereo[a]"
    script = Path(out_path).with_suffix(".filter.txt")
    script.write_text(fc, encoding="utf-8")
    tail = ["-map", "[v]", "-map", "[a]",
            "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart"]
    if not has_audio:
        tail += ["-t", f"{probe_duration(video):.3f}"]
    tail.append(str(out_path))
    head = ["ffmpeg", "-v", "error", "-stats", "-y", "-i", str(video), "-i", str(track)]
    # ffmpeg 7+: "-/filter_complex file"; older builds: "-filter_complex_script file"
    for opt in (["-/filter_complex", str(script)], ["-filter_complex_script", str(script)]):
        p = subprocess.run(head + opt + tail, stderr=subprocess.PIPE)
        err = p.stderr.decode("utf-8", "replace")
        if p.returncode == 0 or not re.search(r"Unrecognized option|Option not found|No such file or directory: .?-/", err):
            break
    if p.returncode != 0:
        die("burn failed:\n" + err[-2000:])
    script.unlink(missing_ok=True)


# ---------------------------------------------------------------- ElevenLabs full dub (UNTESTED)
def multipart(fields, files):
    bnd = "----wardub" + uuid.uuid4().hex
    parts = []
    for k, v in fields.items():
        parts.append(f"--{bnd}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode())
    for k, (fname, data, ctype) in files.items():
        parts.append(f"--{bnd}\r\nContent-Disposition: form-data; name=\"{k}\"; filename=\"{fname}\"\r\n"
                     f"Content-Type: {ctype}\r\n\r\n".encode() + data + b"\r\n")
    parts.append(f"--{bnd}--\r\n".encode())
    return b"".join(parts), f"multipart/form-data; boundary={bnd}"


def full_dub(video, lang, out, speakers, watermark):
    """ElevenLabs Dubbing API (legacy /v1/dubbing endpoints). UNTESTED - written from the public docs."""
    key = need_env("ELEVENLABS_API_KEY", "needed for --full-dub")
    base = "https://api.elevenlabs.io/v1/dubbing"
    video = Path(video)
    log(f"[full-dub] uploading {video.name} ({video.stat().st_size / 1e6:.1f} MB) ...")
    body, ctype = multipart(
        {"target_lang": lang, "source_lang": "en", "num_speakers": str(speakers),
         "watermark": "true" if watermark else "false", "name": f"{video.stem}_{lang}"},
        {"file": (video.name, video.read_bytes(), "video/mp4")})
    req = urllib.request.Request(base, data=body, headers={"xi-api-key": key, "Content-Type": ctype})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            info = json.loads(r.read())
    except urllib.error.HTTPError as e:
        die(f"ElevenLabs dubbing create failed: HTTP {e.code} {e.read()[:500].decode('utf-8', 'replace')}")
    did = info["dubbing_id"]
    log(f"[full-dub] dubbing_id={did}  expected ~{info.get('expected_duration_sec', '?')}s")
    t0 = time.time()
    while True:
        time.sleep(15)
        req = urllib.request.Request(f"{base}/{did}", headers={"xi-api-key": key})
        with urllib.request.urlopen(req, timeout=60) as r:
            st = json.loads(r.read())
        status = st.get("status")
        log(f"[full-dub] status={status}  ({int(time.time() - t0)}s)")
        if status == "dubbed":
            break
        if status == "failed" or st.get("error"):
            die(f"ElevenLabs dubbing failed: {st.get('error')}")
        if time.time() - t0 > 3 * 3600:
            die(f"Gave up after 3h. dubbing_id={did} (check it in the ElevenLabs dashboard)")
    req = urllib.request.Request(f"{base}/{did}/audio/{lang}", headers={"xi-api-key": key})
    with urllib.request.urlopen(req, timeout=600) as r:
        ctype = r.headers.get("Content-Type", "")
        data = r.read()
    ext = ".mp3" if "audio" in ctype and "mp4" not in ctype else ".mp4"
    dst = out / f"video_{lang}_elevenlabs{ext}"
    dst.write_bytes(data)
    log(f"[full-dub] saved {dst}")
    try:  # transcript as SRT (best effort)
        req = urllib.request.Request(f"{base}/{did}/transcript/{lang}?format_type=srt", headers={"xi-api-key": key})
        with urllib.request.urlopen(req, timeout=120) as r:
            (out / f"subs_{lang}_elevenlabs.srt").write_bytes(r.read())
        log(f"[full-dub] saved subs_{lang}_elevenlabs.srt")
    except Exception as e:
        log(f"[full-dub] transcript not fetched ({e}); download captions from the ElevenLabs dashboard")
    (out / "dub_report.json").write_text(json.dumps({"mode": "elevenlabs_full_dub", "dubbing_id": did,
                                                     "lang": lang, "output": str(dst)}, indent=2))


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description="Dub an English narration SRT into another language + captions.")
    ap.add_argument("--srt", help="English narration SRT (gets translated + voiced)")
    ap.add_argument("--subs", help="English soldier-speech subtitle SRT (translated only, never voiced)")
    ap.add_argument("--subs-only", metavar="SRT", help="sirf soldiers ke subtitles translate karo (koi narration / awaaz nahi) -> subs_<lang>.srt")
    ap.add_argument("--lang", required=True, help="target language code: " + ",".join(LANGS))
    ap.add_argument("--out", required=True, help="output folder, e.g. projects/x/dub_es/")
    ap.add_argument("--engine", choices=["edge", "eleven"], default="edge")
    ap.add_argument("--voice", help="edge-tts voice name (default per language)")
    ap.add_argument("--rate", default="+0%", help="edge-tts speaking rate, e.g. +5%% or -5%%")
    ap.add_argument("--voice-id", default="pNInz6obpgDQGcFmaJgB",
                    help="ElevenLabs voice id for --engine eleven (default: premade 'Adam')")
    ap.add_argument("--burn", metavar="VIDEO", help="also make video_<lang>.mp4 (ducked original + dub + burned captions)")
    ap.add_argument("--duck", type=float, default=0.25, help="original audio level under narration (default 0.25)")
    ap.add_argument("--duration", type=float, help="total track length in s (default: video length, else last cue end)")
    ap.add_argument("--on-overflow", choices=["push", "mix"], default="push",
                    help="line still too long after 1.35x: push next line later (default) or let them overlap")
    ap.add_argument("--font", help="caption font family override")
    ap.add_argument("--fontsdir", help="extra folder with .ttf/.otf fonts for captions")
    ap.add_argument("--wav", action="store_true", help="also write narration_<lang>.wav")
    ap.add_argument("--no-translate", action="store_true", help="testing: keep SRT text as-is")
    ap.add_argument("--reuse", action="store_true", help="keep the translation already in --out (narration_<lang>.srt / subs_<lang>.srt, incl. your hand edits); unchanged clips are always reused")
    ap.add_argument("--full-dub", metavar="VIDEO", help="ElevenLabs Dubbing API: full automatic dub incl. soldier voices")
    ap.add_argument("--speakers", type=int, default=0, help="--full-dub: number of speakers (0 = auto)")
    ap.add_argument("--watermark", action="store_true", help="--full-dub: allow watermark (cheaper on some plans)")
    a = ap.parse_args()

    need_bin("ffmpeg")
    need_bin("ffprobe")
    lang = a.lang.lower()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    if a.full_dub:
        full_dub(a.full_dub, lang, out, a.speakers, a.watermark)
        return
    if a.subs_only:
        need_env("LLM_API_KEY", "needed for translation")
        cues = read_srt(a.subs_only)
        if not cues:
            die(f"No cues found in {a.subs_only}")
        total = max(c["end"] for c in cues) + 0.5
        slots = {c["i"]: max(0.2, (cues[k + 1]["start"] if k + 1 < len(cues) else total) - c["start"]) for k, c in enumerate(cues)}
        translate_cues(cues, lang, "subs", slots)
        write_srt(out / f"subs_{lang}.srt", cues, key="tr")
        log(f"✓ {out / f'subs_{lang}.srt'}")
        return
    if not a.srt:
        die("--srt is required (or use --full-dub VIDEO)")
    if lang not in LANGS:
        log(f"[note] '{lang}' not in the built-in list; pass --voice (edge) and check the font yourself.")
    if a.engine == "edge" and not a.voice and lang not in LANGS:
        die("unknown language for edge: pass --voice (see: edge-tts --list-voices)")
    if a.engine == "eleven":
        need_env("ELEVENLABS_API_KEY", "needed for --engine eleven")
    if not a.no_translate and not a.reuse:
        need_env("LLM_API_KEY", "needed for translation; or use --no-translate for testing")

    nar = read_srt(a.srt)
    subs = read_srt(a.subs) if a.subs else []
    if not nar:
        die(f"No cues found in {a.srt}")
    total = a.duration or (probe_duration(a.burn) if a.burn else max(c["end"] for c in nar) + 0.5)
    report = {"lang": lang, "engine": a.engine, "source_srt": str(a.srt), "total_sec": round(total, 3),
              "cues": [], "warnings": []}

    def slots_for(cues):
        return {c["i"]: max(0.2, (cues[k + 1]["start"] if k + 1 < len(cues) else total) - c["start"])
                for k, c in enumerate(cues)}

    # 1. translate
    cache = out / f".translation_{lang}.json"
    cached = json.loads(cache.read_text(encoding="utf-8")) if (a.reuse and cache.exists()) else {}
    for kind, cues in (("narration", nar), ("subs", subs)):
        if not cues:
            continue
        prev = cached.get(kind)
        own = out / f"{'narration' if kind == 'narration' else 'subs'}_{lang}.srt"
        mine = read_srt(own) if (a.reuse and own.exists()) else []
        if mine and len(mine) == len(cues) and all(abs(m["start"] - c["start"]) < 0.01 for m, c in zip(mine, cues)):
            for c, m in zip(cues, mine):
                c["tr"] = m["text"]
            log(f"[1] {kind}: using existing {own.name} ({len(cues)} cues, your edits kept)")
        elif prev and len(prev) == len(cues) and [p["en"] for p in prev] == [c["text"] for c in cues]:
            for c, p in zip(cues, prev):
                c["tr"] = p["tr"]
            log(f"[1] {kind}: reused cached translation ({len(cues)} cues)")
        elif a.no_translate:
            for c in cues:
                c["tr"] = c["text"]
            log(f"[1] {kind}: --no-translate, text kept as-is")
        else:
            log(f"[1] translating {len(cues)} {kind} cues -> {LANGS.get(lang, (lang,))[0]}")
            translate_cues(cues, lang, kind, slots_for(cues))
        cached[kind] = [{"en": c["text"], "tr": c["tr"]} for c in cues]
    cache.write_text(json.dumps(cached, ensure_ascii=False, indent=1), encoding="utf-8")
    write_srt(out / f"narration_{lang}.srt", nar, "tr")
    if subs:
        write_srt(out / f"subs_{lang}.srt", subs, "tr")

    # 2. TTS
    clip_dir = out / f".clips_{lang}_{a.engine}"
    clip_dir.mkdir(exist_ok=True)
    meta_p = clip_dir / "meta.json"
    meta = json.loads(meta_p.read_text()) if meta_p.exists() else {}
    voice = a.voice or (LANGS[lang][1] if a.engine == "edge" else a.voice_id)
    vkey = f"{a.engine}|{voice if a.engine == 'edge' else a.voice_id}|{a.rate}"
    jobs = []
    for c in nar:
        p = clip_dir / f"cue_{c['i']:04d}.mp3"
        sig = f"{vkey}|{c['tr']}"
        if c["tr"] and not (p.exists() and meta.get(str(c["i"])) == sig):
            jobs.append((c["tr"], p))
            meta[str(c["i"])] = sig
    log(f"[2] TTS {a.engine} voice={voice if a.engine == 'edge' else a.voice_id}: {len(jobs)} new clips "
        f"({len(nar) - len(jobs)} reused)")
    if jobs:
        if a.engine == "edge":
            for clip, alt in tts_edge(jobs, voice, a.rate).items():
                cid = int(Path(clip).stem.split("_")[1])
                meta.pop(str(cid), None)  # retry the main voice next run
                w = (f"cue {cid}: edge voice {voice} kept refusing this line, used {alt} instead. "
                     f"Re-run (it is often temporary) or pass --voice {alt} for one consistent voice.")
                report["warnings"].append(w)
                log("   WARN " + w)
        else:
            tts_eleven(jobs, a.voice_id, lang)
    meta_p.write_text(json.dumps(meta, ensure_ascii=False))
    report["voice"] = voice if a.engine == "edge" else a.voice_id

    # 3. fit + build track
    log("[3] fitting timing + building track")
    pcm = build_track(nar, clip_dir, total, a.on_overflow, report)
    track = out / f"narration_{lang}.mp3"
    encode_track(pcm, track)
    if a.wav:
        encode_track(pcm, out / f"narration_{lang}.wav")
    sp = [c for c in report["cues"] if c["speedup"] > 1.0]
    report["speedups"] = len(sp)
    report["max_speedup"] = max([c["speedup"] for c in sp], default=1.0)
    log(f"    {track}  ({probe_duration(track):.2f}s, {len(sp)} cues sped up, {len(report['warnings'])} warnings)")

    # 4. burn
    if a.burn:
        font, fdir, how = pick_font(lang, a.font, a.fontsdir)
        report["caption_font"] = {"family": font, "how": how, "fontsdir": fdir}
        log(f"[4] burning captions, font: {font} ({how})")
        w, h, _ = probe_video(a.burn)
        ass_path = out / f"captions_{lang}.ass"
        write_ass(ass_path, w, h, font, lang, nar, subs)
        vid = out / f"video_{lang}.mp4"
        burn(a.burn, track, ass_path, fdir, nar, vid, a.duck)
        report["video"] = str(vid)
        log(f"    {vid}  ({probe_duration(vid):.2f}s)")

    (out / "dub_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    log(f"[done] {out}/  narration_{lang}.mp3, narration_{lang}.srt"
        + (f", subs_{lang}.srt" if subs else "") + ", dub_report.json")


if __name__ == "__main__":
    main()
