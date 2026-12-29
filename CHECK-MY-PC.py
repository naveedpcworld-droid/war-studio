#!/usr/bin/env python3
"""War Studio: PC check.  python3 CHECK-MY-PC.py [--fix]   (Windows: py CHECK-MY-PC.py --fix)
Zaroori: ffmpeg, yt-dlp, edge-tts (free awaaz), faster-whisper (soldiers ki baat), pillow (flags)."""
import importlib, platform, shutil, subprocess, sys
FIX = '--fix' in sys.argv
PIP = {'yt_dlp': 'yt-dlp', 'edge_tts': 'edge-tts', 'faster_whisper': 'faster-whisper', 'PIL': 'pillow'}
bad = []
for mod, pkg in PIP.items():
    try:
        importlib.import_module(mod); print('✅', pkg)
    except ImportError:
        if FIX:
            subprocess.run([sys.executable, '-m', 'pip', 'install', '-U', pkg]); print('📦 installed', pkg)
        else:
            bad.append(pkg); print('❌', pkg)
for b in ('ffmpeg', 'ffprobe'):
    if shutil.which(b):
        print('✅', b)
    else:
        if FIX:
            if platform.system() == 'Darwin' and shutil.which('brew'):
                subprocess.run(['brew', 'install', 'ffmpeg'])
            elif platform.system() == 'Windows':
                subprocess.run(['winget', 'install', '-e', '--id', 'Gyan.FFmpeg'])
            else:
                print('   ffmpeg install karo (apt install ffmpeg)')
        bad.append(b); print('❌', b)
if not shutil.which('yt-dlp') and FIX:
    print('   yt-dlp command PATH mein nahi — `python3 -m yt_dlp` bhi chalta hai')
print('\nSab ✅ — "war video banao" likho.' if not bad else '\nKuch missing hai: python3 CHECK-MY-PC.py --fix  (ffmpeg ke baad terminal dobara kholo)')
