#!/usr/bin/env python3
"""Draw the Kannada Kicks pictures with OpenAI. Runs inside the "Draw pictures" GitHub Action.
  OPENAI_API_KEY  repo secret (never printed)
  MODEL           default gpt-image-2.5-flare
  QUALITY         low | medium | high (default medium)
  LIMIT           draw only N new pictures (a mixed sample, for a test run); 0 = all
Pictures already drawn are kept, so re-running only draws new or changed ones.
Output: img/<hash>.webp (384 px) and img/index.json (which the app reads).
"""
import base64, io, json, os, sys, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor, as_completed
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ITEMS = json.load(open(os.path.join(ROOT, "tools", "image_list.json"), encoding="utf-8"))
OUT = os.path.join(ROOT, "img")
KEY = os.environ.get("OPENAI_API_KEY", "").strip()
MODEL = os.environ.get("MODEL", "").strip() or "gpt-image-2.5-flare"
QUALITY = os.environ.get("QUALITY", "").strip() or "medium"
LIMIT = int(os.environ.get("LIMIT", "0") or 0)

if not KEY:
    sys.exit("OPENAI_API_KEY secret is missing. Add it under Settings > Secrets and variables > Actions.")
if not KEY.startswith("sk-"):
    sys.exit("The OPENAI_API_KEY secret does not look like an OpenAI key (it should start with 'sk-').")
os.makedirs(OUT, exist_ok=True)

def draw(prompt, path):
    body = json.dumps({"model": MODEL, "prompt": prompt, "size": "1024x1024", "quality": QUALITY, "n": 1}).encode()
    err = ""
    for attempt in range(5):
        req = urllib.request.Request("https://api.openai.com/v1/images/generations", data=body, method="POST",
                                     headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                d = json.load(r)["data"][0]
            raw = base64.b64decode(d["b64_json"]) if d.get("b64_json") else urllib.request.urlopen(d["url"], timeout=60).read()
            im = Image.open(io.BytesIO(raw)).convert("RGB").resize((384, 384), Image.LANCZOS)
            im.save(path + ".tmp", "WEBP", quality=80, method=6)
            os.replace(path + ".tmp", path)
            return True, ""
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "ignore")[:400]
            if "does not exist" in msg or "model_not_found" in msg:
                print(f"STOP: OpenAI does not offer the model '{MODEL}' to this account. Run again with model = gpt-image-2.5-flare.")
                os._exit(1)
            if "insufficient_quota" in msg or "billing" in msg.lower():
                print("STOP: your OpenAI account has no credit. Add credit at platform.openai.com > Settings > Billing, then run again.")
                os._exit(1)
            if e.code in (429, 500, 502, 503, 504):
                time.sleep(2 ** attempt * 3); err = f"{e.code} {msg}"; continue
            return False, f"{e.code} {msg}"
        except Exception as e:
            err = str(e); time.sleep(3)
    return False, err

# unique pictures still to draw, in priority order
todo, seen = [], set()
for it in ITEMS:
    f = it["file"]
    if f in seen or os.path.exists(os.path.join(OUT, f)): continue
    seen.add(f); todo.append(it)
if LIMIT:
    # mixed sample: round-robin over textbook / words / letters / covers / heroes
    groups = {}
    for it in todo: groups.setdefault(it["id"][0], []).append(it)
    pick, k = [], 0
    while len(pick) < LIMIT and any(groups.values()):
        for g in list(groups):
            if groups[g] and len(pick) < LIMIT: pick.append(groups[g].pop(0))
    todo = pick
print(f"Drawing {len(todo)} pictures with {MODEL} ({QUALITY})")

ok = fail = 0
with ThreadPoolExecutor(3) as ex:
    futs = {ex.submit(draw, it["prompt"], os.path.join(OUT, it["file"])): it for it in todo}
    for fu in as_completed(futs):
        good, msg = fu.result()
        if good: ok += 1
        else:
            fail += 1; print("FAILED", futs[fu]["id"], msg)
            if "organization must be verified" in msg.lower():
                print("Your OpenAI organisation needs verifying for this model (platform.openai.com > Settings > Organization > Verify).")
        if fail >= 8 and ok == 0:
            ex.shutdown(cancel_futures=True); sys.exit("Stopping: nothing is working. See the first error above.")
        if (ok + fail) % 20 == 0: print(f"{ok + fail}/{len(todo)}")

files = {it["file"] for it in ITEMS}
for f in os.listdir(OUT):
    if f.endswith(".webp") and f not in files: os.remove(os.path.join(OUT, f))
m = {it["id"]: it["file"] for it in ITEMS if os.path.exists(os.path.join(OUT, it["file"]))}
json.dump({"v": 1, "map": m}, open(os.path.join(OUT, "index.json"), "w"), separators=(",", ":"))
print(f"Done: {ok} drawn, {fail} failed, {len(m)} of {len(ITEMS)} items have a picture")
if fail and not ok: sys.exit(1)
