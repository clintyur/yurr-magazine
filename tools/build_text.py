"""Read the Q&A text off every slide (Apple Vision OCR) and write transcripts.js.
tools/transcript_fixes.json holds hand-checked text per slide and always wins over OCR.
Needs tools/ocr.swift compiled:  swiftc -O tools/ocr.swift -o tools/.ocr
Run after build_images.py:        python3 tools/build_text.py
OCR results are cached in tools/.ocr_cache.json."""
import json, os, re, subprocess, statistics

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OCR_BIN = os.path.join(ROOT, "tools", ".ocr")
CACHE = os.path.join(ROOT, "tools", ".ocr_cache.json")
FIXES = os.path.join(ROOT, "tools", "transcript_fixes.json")

src = open(os.path.join(ROOT, "issues.js")).read()
issues = json.loads(src[src.index("["): src.rindex("]") + 1])
cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
SOURCES = json.load(open(os.path.join(ROOT, "tools", ".sources.json")))  # slide -> full-res original

import numpy as np
from PIL import Image
TMP = os.path.join(ROOT, "tools", ".ocr_tmp"); os.makedirs(TMP, exist_ok=True)
VOL = {s: i["vol"] for i in issues for s in i["slides"]}

def prep(slide):
    """Vol. 02: keep only white + orange text pixels (kills busy photo backgrounds).
    Vol. 01: crop to the cream Q&A box. Returns a temp PNG path for OCR."""
    im = Image.open(SOURCES.get(slide, os.path.join(ROOT, slide))).convert("RGB")
    a = np.asarray(im).astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    if VOL[slide] == "02":
        keep = ((r > 225) & (g > 225) & (b > 225)) | ((abs(r - 224) < 40) & (abs(g - 78) < 45) & (abs(b - 27) < 45))
        out = Image.fromarray(np.where(keep, 0, 255).astype(np.uint8))
    else:
        cream = (r > 225) & (g > 210) & (b > 180) & (r - b > 12) & (r - b < 60)
        rows, cols = np.where(cream.sum(1) > a.shape[1] * 0.35)[0], np.where(cream.sum(0) > a.shape[0] * 0.12)[0]
        if len(rows) > 50 and len(cols) > 50:
            out = im.crop((cols.min(), rows.min(), cols.max(), rows.max()))
        else:
            out = im
    path = os.path.join(TMP, slide.replace("/", "_") + ".png"); out.save(path); return path

todo = [s for i in issues for s in i["slides"] if s.endswith(".jpg") and s not in cache]
for k in range(0, len(todo), 40):
    batch = todo[k:k + 40]
    out = subprocess.run([OCR_BIN] + [prep(p) for p in batch], capture_output=True, text=True).stdout
    for line, p in zip(out.strip().split("\n"), batch):
        cache[p] = json.loads(line).get("lines", [])
    json.dump(cache, open(CACHE, "w"))
    print(f"ocr {min(k + 40, len(todo))}/{len(todo)}")

def body(lines):
    """Drop the logo/issue header and the footer bar (Vol. 01 crops have neither)."""
    lo, hi = (0.09, 0.95) if CUR_VOL == "02" else (-1, 2)
    return sorted([l for l in lines if lo < l["y"] < hi], key=lambda l: (round(l["y"], 3), l["x"]))

def join(ls):
    txt = ""
    for l in ls:
        t = l["t"].strip()
        if not t: continue
        if txt.endswith("-") and t[:1].islower(): txt = txt[:-1] + t
        else: txt = (txt + " " + t).strip()
    txt = re.sub(r"\s+", " ", txt)
    txt = re.sub(r"^(?:[leI1&]\s?\.|[QA]\s?\.)\s+", "", txt)               # misread "Q." / "A." labels
    txt = re.sub(r"(?<![A-Za-z])l(?=['’](m|d|ll|ve)\b)", "I", txt)   # l'm -> I'm
    txt = re.sub(r"(?<= )l(?= )", "I", txt)                          # lone l -> I
    return txt

def parse(lines):
    b = body(lines)
    label = next((i for i, l in enumerate(b) if re.match(r"^QUESTION\s*\d+", l["t"].strip(), re.I)), None)
    if label is not None:  # Vol. 02 style
        rest = b[label + 1:]
        if len(rest) < 2: return None
        hs = [l["h"] for l in rest]
        big = max(hs); cut = big * 0.8
        q = [l for l in rest if l["h"] >= cut]
        if len(q) == len(rest):  # same size: split at the biggest vertical gap
            gaps = [(rest[i + 1]["y"] - rest[i]["y"], i) for i in range(len(rest) - 1)]
            g = max(gaps)[1]; q = rest[:g + 1]
        qy = max(l["y"] for l in q)
        a = [l for l in rest if l not in q and l["y"] > qy - 0.005]
        return join(q), join(a)
    qi = next((i for i, l in enumerate(b) if re.match(r"^Q\s*\.?$", l["t"].strip())), -1)
    ai = next((i for i, l in enumerate(b) if re.match(r"^A\s*\.?$", l["t"].strip())), None)
    if ai is not None and ai > qi + 1:  # Vol. 01 style ("Q." label is often too small to read)
        return join(b[qi + 1:ai]), join(b[ai + 1:])
    return None

# Q&A slides whose labels OCR can't read: split by font size, then by the biggest gap
KNOWN_QA = {"issues/amon/02.jpg", "issues/amon/06.jpg", "issues/amon/14.jpg", "issues/jared/02.jpg",
            "issues/lyric/12.jpg", "issues/benecio/02.jpg", "issues/benecio/06.jpg"}

def parse_generic(lines):
    rest = [l for l in body(lines) if not re.match(r"^(QUESTION\s*\d+|Q\s*\.?|A\s*\.?|next question.*)$", l["t"].strip(), re.I)]
    if len(rest) < 2: return None
    big = max(l["h"] for l in rest)
    q = [l for l in rest if l["h"] >= big * 0.8]
    if len(q) == len(rest) or len(q) > len(rest) * 0.6:
        gaps = [(rest[i + 1]["y"] - rest[i]["y"], i) for i in range(len(rest) - 1)]
        g = max(gaps)[1]; q = rest[:g + 1]
    qy = max(l["y"] for l in q)
    a = [l for l in rest if l not in q and l["y"] > qy - 0.005]
    return join(q), join(a)

def repair(q, a):
    """Questions sometimes spill their last words into the answer: move them back."""
    if not q.rstrip().endswith(("?", '?"', "?”")):
        m = re.match(r"^([^.!?]{0,90}\?)\s+(.*)$", a)
        if m and m.group(1)[:1].islower() or (m and len(m.group(1)) < 40):
            q, a = q.rstrip() + " " + m.group(1), m.group(2)
    return q.strip(), a.strip()

fixes = json.load(open(FIXES)) if os.path.exists(FIXES) else {}  # per slide: {"q","a"} or {"skip": true}
text = {}
CUR_VOL = "02"
for it in issues:
    CUR_VOL = it["vol"]
    qa = []
    for s in it["slides"]:
        if s in fixes:
            if not fixes[s].get("skip"): qa.append({"q": fixes[s]["q"], "a": fixes[s]["a"], "slide": s})
            continue
        if s in cache:
            r = parse(cache[s])
            if not (r and r[0] and r[1]) and (s in KNOWN_QA or "qa" in os.path.basename(SOURCES.get(s, "")).lower()):
                r = parse_generic(cache[s])
            if r and r[0] and r[1]:
                q, a = repair(*r); qa.append({"q": q, "a": a, "slide": s})
            elif any(re.match(r"^(QUESTION\s*\d+|A\s*\.?)$", l["t"].strip(), re.I) for l in cache[s]):
                print("   could not split", s)
    text[it["slug"]] = qa
    print(f"{it['slug']:12} {len(qa)} Q&A")

with open(os.path.join(ROOT, "transcripts.js"), "w") as fh:
    fh.write("window.YURR_TEXT = " + json.dumps(text, indent=1, ensure_ascii=False) + ";\n")
