#!/usr/bin/env python3
"""Make voice clips louder for phone and tablet speakers (about +4 dB, with a limiter so nothing distorts).
Each clip is processed once; processed names are kept in audio/boosted.json. Needs ffmpeg."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLIPS = os.path.join(ROOT, "audio", "clips"); LOG = os.path.join(ROOT, "audio", "boosted.json")
done = set(json.load(open(LOG))) if os.path.exists(LOG) else set()
todo = [f for f in sorted(os.listdir(CLIPS)) if f.endswith(".mp3") and f not in done]
def boost(f):
    src = os.path.join(CLIPS, f); tmp = src + ".tmp.mp3"
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", "volume=8dB,alimiter=limit=0.89:attack=1:release=50:level=disabled",
                        "-ac", "1", "-ar", "22050", "-b:a", "40k", tmp])
    if r.returncode == 0 and os.path.getsize(tmp) > 200: os.replace(tmp, src); return f
    if os.path.exists(tmp): os.remove(tmp)
    return None
with ThreadPoolExecutor(os.cpu_count() or 2) as ex:
    for f in ex.map(boost, todo):
        if f: done.add(f)
done &= set(os.listdir(CLIPS))
json.dump(sorted(done), open(LOG, "w"), separators=(",", ":"))
print(f"Boosted {len(todo)} clips ({len(done)} total)")
