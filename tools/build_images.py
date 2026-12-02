"""Convert final issue folders into web-sized slides + issues.json.
Edit ISSUES below to change lineup/numbers, then: python3 tools/build_images.py"""
import json, os, re, sys
from PIL import Image

SRC = "/Users/clinthall/Desktop/Yurr Magazine Master Prompt Vol. 2"
OUT = os.path.join(os.path.dirname(__file__), "..", "issues")
ISSUES = [
  # number, slug, name, handle, folder, date, tagline
  ("001","trap","Trap","trapbeforeyourap","yurr_trap_issue001_final 2","June '26","Creative. Nurse. One-man brand."),
  ("003","blazen","Blazen","blazen.psd","yurr_blazen_issue003_final","June '26","Creating for the culture."),
  ("004","david","David","david.turner_","yurr_david_issue004_final","June '26","He let the clothes do the talking."),
  ("009","aurel","Aurel","aurel_sex","yurr_issue_009","June '26","Chaos, garbage, and genius."),
  ("011","jaden","Jaden","jadentillou","yurr_jaden_issue011_final","June '26","He'd be creating even if nobody was watching."),
  ("012","42","42","42ceo","yurr_magazine_issue012_final","June '26","You're honestly cooked if you're not passionate about it."),
  ("013","armaan","Armaan","foreigncrush","yurr_armaan_issue013_final","June '26","The search for complete creative control."),
  ("014","drew","Drew","drewtubed","yurr_drew_issue014_final","July '26","One great guy. Dozens of characters."),
  ("014","veda","Veda","vedarth_","yurr_veda_test_issue014","June '26","Skater. Builder. Red Bull athlete."),
  ("015","harry","Harry","harryjjenko","yurr_harry_issue015_final","July '26","He doesn't make the music. He makes the career."),
  ("016","sara","Sara","sara.kolli","yurr_sara_issue016_final","July '26","Call it curiosity."),
]

def order(files):
    get = lambda pat: sorted(f for f in files if re.search(pat, f))
    cover, outro = get(r"cover"), get(r"outro")
    qas = get(r"_qa_.*q\d+\.png$"); fits = get(r"_outfit_\d+_\d+\.png$")
    seq = cover[:1]
    for i in range(max(len(qas), len(fits))):
        seq += qas[i:i+1] + fits[i:i+1]
    return seq + outro[:1]

data = []
for num, slug, name, handle, folder, date, tag in ISSUES:
    d = os.path.join(SRC, folder); od = os.path.join(OUT, slug); os.makedirs(od, exist_ok=True)
    seq = order([f for f in os.listdir(d) if f.startswith("yurr_") and f.endswith(".png")])
    if not seq:  # pre-ordered folders like 01_cover.png, 02_qa_q01.png ...
        seq = sorted(f for f in os.listdir(d) if re.match(r"\d\d_.*\.png$", f))
    slides = []
    for i, f in enumerate(seq, 1):
        dst = os.path.join(od, f"{i:02d}.jpg"); slides.append(f"issues/{slug}/{i:02d}.jpg")
        if not os.path.exists(dst):
            im = Image.open(os.path.join(d, f)).convert("RGB"); im.thumbnail((1080, 1350), Image.LANCZOS)
            im.save(dst, "JPEG", quality=84, optimize=True, progressive=True)
    data.append(dict(number=num, slug=slug, name=name, handle=handle, date=date, tagline=tag, slides=slides))
    print(num, slug, len(slides), "slides")
with open(os.path.join(OUT, "..", "issues.js"), "w") as fh:
    fh.write("window.YURR_ISSUES = " + json.dumps(data, indent=1) + ";\n")
