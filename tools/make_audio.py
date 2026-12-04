#!/usr/bin/env python3
"""Record every line Kannada Kicks can speak, using ElevenLabs.

Runs inside the "Record voices" GitHub Action. It needs no extra packages.
  ELEVENLABS_API_KEY  repo secret (never printed)
  KN_VOICE_ID         voice for Kannada lines
  EN_VOICE_ID         voice for English lines (blank = same as Kannada)
  MODEL_ID            default eleven_v3
  LIMIT               record only the first N new lines (for a test run); 0 = all

Clips already recorded are kept, so re-running only records new or changed lines.
Output: audio/clips/<hash>.mp3 and audio/index.json (which the app reads).
"""
import hashlib, json, os, sys, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIST = os.path.join(ROOT, "tools", "speech_list.json")
CLIPS = os.path.join(ROOT, "audio", "clips")
INDEX = os.path.join(ROOT, "audio", "index.json")

KEY = os.environ.get("ELEVENLABS_API_KEY", "").strip()
KN = os.environ.get("KN_VOICE_ID", "").strip()
EN = os.environ.get("EN_VOICE_ID", "").strip() or KN
MODEL = os.environ.get("MODEL_ID", "").strip() or "eleven_v3"
LIMIT = int(os.environ.get("LIMIT", "0") or 0)

if not KEY:
    sys.exit("ELEVENLABS_API_KEY secret is missing. Add it under Settings > Secrets and variables > Actions.")
if not KEY.startswith("sk_"):
    sys.exit("The ELEVENLABS_API_KEY secret does not look like an API key (it should start with 'sk_'). "
             "In ElevenLabs > Developers > API Keys, create a new key and copy the full key shown once at creation, not the Key ID.")
if not KN:
    sys.exit("Please enter a Kannada voice ID when you run the workflow.")

def fname(lang, text, voice):
    h = hashlib.sha1(f"{lang}|{text}|{voice}|{MODEL}".encode("utf-8")).hexdigest()[:16]
    return f"{lang}-{h}.mp3"

def record(lang, text, path):
    voice = KN if lang == "kn" else EN
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice}?output_format=mp3_22050_32"
    body = json.dumps({"text": text, "model_id": MODEL}).encode("utf-8")
    err = ""
    for attempt in range(6):
        req = urllib.request.Request(url, data=body, method="POST", headers={
            "xi-api-key": KEY, "Content-Type": "application/json", "Accept": "audio/mpeg"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            if len(data) < 200:
                raise RuntimeError("empty audio")
            with open(path + ".tmp", "wb") as f:
                f.write(data)
            os.replace(path + ".tmp", path)
            return True, ""
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "ignore")[:300]
            if e.code in (429, 500, 502, 503, 504):
                time.sleep(2 ** attempt + 1)
                continue
            return False, f"HTTP {e.code}: {msg}"
        except Exception as e:  # network hiccup
            time.sleep(2 ** attempt + 1)
            err = str(e)
    return False, "gave up after retries " + err

def main():
    lines = json.load(open(LIST, encoding="utf-8"))
    os.makedirs(CLIPS, exist_ok=True)
    jobs, mapping = [], {}
    for lang, text in lines:
        text = text.strip()
        if not text:
            continue
        voice = KN if lang == "kn" else EN
        f = fname(lang, text, voice)
        mapping[f"{lang}|{text}"] = f
        if not os.path.exists(os.path.join(CLIPS, f)):
            jobs.append((lang, text, f))
    if LIMIT:  # test run: a mix of Kannada and English lines
        kn = [j for j in jobs if j[0] == "kn"]; en = [j for j in jobs if j[0] == "en"]
        jobs = (kn[:LIMIT - LIMIT // 3] + en[:LIMIT // 3])[:LIMIT]
    chars = sum(len(t) for _, t, _ in jobs)
    print(f"{len(lines)} lines in total, {len(jobs)} to record now (~{chars} characters of credit).", flush=True)

    done = failed = 0
    errors = []
    with ThreadPoolExecutor(max_workers=3) as pool:
        futs = {pool.submit(record, l, t, os.path.join(CLIPS, f)): (l, t) for l, t, f in jobs}
        for fut in as_completed(futs):
            ok, msg = fut.result()
            if ok:
                done += 1
            else:
                failed += 1
                errors.append(f"{futs[fut][0]} | {futs[fut][1][:40]} -> {msg}")
                if failed == 1:
                    print("First error:", errors[0], flush=True)
                if failed >= 15 and done == 0:
                    print("Stopping: every request is failing. Check the API key, voice ID and model.", flush=True)
                    pool.shutdown(cancel_futures=True)
                    break
            if (done + failed) % 50 == 0:
                print(f"  {done + failed}/{len(jobs)} …", flush=True)

    present = {k: f for k, f in mapping.items() if os.path.exists(os.path.join(CLIPS, f))}
    json.dump({"v": 2, "model": MODEL, "map": present}, open(INDEX, "w", encoding="utf-8"), ensure_ascii=False)
    # remove clips no longer used (old voice or deleted lines)
    keep = set(present.values())
    removed = 0
    for f in os.listdir(CLIPS):
        if f.endswith(".mp3") and f not in keep:
            os.remove(os.path.join(CLIPS, f)); removed += 1
    print(f"Recorded {done}, failed {failed}, removed {removed} old clips. Clips available: {len(present)}/{len(mapping)}.")
    for e in errors[:10]:
        print("  error:", e)
    if failed and done == 0:
        sys.exit(1)

if __name__ == "__main__":
    main()
