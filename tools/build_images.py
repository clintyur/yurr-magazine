"""Convert final issue folders into web-sized slides + issues.js.
Edit ISSUES below to change lineup/numbers, delete issues/<slug>/ for any issue whose
source changed, then: python3 tools/build_images.py"""
import json, os, re, shutil
from PIL import Image

V2 = "/Users/clinthall/Desktop/Yurr Magazine Master Prompt Vol. 2"
DL = "/Users/clinthall/Downloads"
IG = "/Users/clinthall/Desktop/Yurr Magazine Instagram Pulls"  # pulled from @yurrmagazine posts
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "issues")

# posted = date it went up on @yurrmagazine (sort order, newest first)
ISSUES = [
  # ---------------- VOL. 02 ----------------
  dict(vol="02", number="020", slug="max", name="Max", handle="max.a_mil", posted="2026-12-07", date="Dec '26",
       tagline="Founder of Wasted Youth Crew. Upcycled 1 of 1's, films, and a kickball game for the community.",
       src=[f"{V2}/yurr_max_issue020_final"]),
  dict(vol="02", number="019", slug="rio", name="Rio", handle="dior333rio", posted="2026-10-16", date="Oct '26",
       tagline="From a Texas backyard to New York Fashion Week.", src=[f"{DL}/yurr_issue_019"]),
  dict(vol="02", number="016", slug="sara", name="Sara", handle="sara.kolli", posted="2026-07-05", date="July '26",
       tagline="Call it curiosity.", src=[f"{V2}/yurr_sara_issue016_final"]),
  dict(vol="02", number="015", slug="harry", name="Harry", handle="harryjjenko", posted="2026-07-04", date="July '26",
       tagline="He doesn't make the music. He makes the career.", src=[f"{V2}/yurr_harry_issue015_final"]),
  dict(vol="02", number="014", slug="drew", name="Drew", handle="drewtubed", posted="2026-07-01", date="July '26",
       tagline="One great guy. Dozens of characters.", src=[f"{V2}/yurr_drew_issue014_final"]),
  dict(vol="02", number="013", slug="armaan", name="Armaan", handle="foreigncrush", posted="2026-06-30", date="June '26",
       tagline="The search for complete creative control.", src=[f"{V2}/yurr_armaan_issue013_final"]),
  dict(vol="02", number="012", slug="42", name="42", handle="42ceo", posted="2026-06-29", date="June '26",
       tagline="You're honestly cooked if you're not passionate about it.", src=[f"{V2}/yurr_magazine_issue012_final"]),
  dict(vol="02", number="011", slug="jaden", name="Jaden", handle="jadentillou", posted="2026-06-28", date="June '26",
       tagline="He'd be creating even if nobody was watching.", src=[f"{V2}/yurr_jaden_issue011_final"]),
  dict(vol="02", number="009", slug="aurel", name="Aurel", handle="aurel_sex", posted="2026-06-26", date="June '26",
       tagline="Chaos, garbage, and genius.", src=[f"{V2}/yurr_issue_009"]),
  dict(vol="02", number="007", slug="veda", name="Veda", handle="vedarth__", posted="2026-06-24", date="June '26",
       tagline="Slope style champion. Street legend. World traveler. Earth lover.", src=[f"{V2}/@vedarth_ interview"]),
  dict(vol="02", number="004", slug="david", name="David", handle="david.turner_", posted="2026-06-20", date="June '26",
       tagline="He let the clothes do the talking.", src=[f"{V2}/yurr_david_issue004_final"]),
  dict(vol="02", number="003", slug="blazen", name="Blazen", handle="blazen.psd", posted="2026-06-19", date="June '26",
       tagline="Creating for the culture.", src=[f"{V2}/yurr_blazen_issue003_final"]),
  dict(vol="02", number="002", slug="mena", name="Mena", handle="menanados", posted="2026-06-18", date="June '26",
       tagline="The munchies never looked this good.", src=[f"{V2}/yurr_mena_issue002_final"]),
  dict(vol="02", number="001", slug="trap", name="Trap", handle="trapbeforeyourap", posted="2026-06-17", date="June '26",
       tagline="Creative. Nurse. One-man brand.", src=[f"{V2}/yurr_trap_issue001_final 2"]),
  dict(vol="02", number="018", slug="jaren", name="Jaren", handle="ohthatsjuice__", posted="2026-07-29", date="July '26",
       tagline="Small-town America's funniest export.", src=[f"{IG}/jaren"]),
  dict(vol="02", number="017", slug="amon", name="Amon", handle="amoninsta", posted="2026-07-28", date="July '26",
       tagline='Never knowing what he wants to be — and calling it the reward.', src=[f"{IG}/amon"]),
  dict(vol="02", number="010", slug="jared", name="Jared", handle="jwesttttttttt", posted="2026-06-27", date="June '26",
       tagline='Bringing back the good old days of the internet.', src=[f"{IG}/jared"]),
  dict(vol="02", number="008", slug="oliver", name="Oliver", handle="ollyybee", posted="2026-06-25", date="June '26",
       tagline='Actor, creative director, and full-time menace out of Jersey.', src=[f"{IG}/oliver"]),
  dict(vol="02", number="006", slug="luv", name="Luv", handle="luvstruck", posted="2026-06-23", date="June '26",
       tagline='She turned a Twitch stream into a life built around cars.', src=[f"{IG}/luv"]),
  dict(vol="02", number="005", slug="leallicna", name="Leallicna", handle="leallicna", posted="2026-06-22", date="June '26",
       tagline='Artist. Illustrator. Worldbuilder.', src=[f"{IG}/leallicna"]),
  # ---------------- VOL. 01 ----------------
  dict(vol="01", number="020", slug="lyric", name="Lyric", handle="bestfilmer", posted="2026-06-12", date="June '26",
       tagline="The handle isn't a flex. It's a fact.", src=[f"{IG}/lyric"]),
  dict(vol="01", number="018", slug="asher", name="Asher", handle="asherhyde", posted="2026-06-10", date="June '26",
       tagline="The brands didn't hire him. They should have.", src=[f"{IG}/asher"]),
  dict(vol="01", number="017", slug="taylor", name="Taylor", handle="taylor.malone", posted="2026-06-09", date="June '26",
       tagline='Most people pick a lane. Taylor built her own highway.', src=[f"{IG}/taylor"]),
  dict(vol="01", number="015", slug="andy", name="Andy", handle="waitimgoatd", posted="2026-06-08", date="June '26",
       tagline="Wait… he's goated.", src=[f"{IG}/andy"]),
  dict(vol="01", number="007", slug="tim", name="Tim", handle="cxsmo", posted="2026-06-03", date="June '26",
       tagline='Every shot has a reason. Every cut has a feeling.', src=[f"{IG}/tim"]),
  dict(vol="01", number="006", slug="jesse", name="Jesse", handle="fitsofjesse", posted="2026-06-03", date="June '26",
       tagline='Meet the face of the Houston fashion scene.', src=[f"{IG}/jesse"]),
  dict(vol="01", number="003", slug="benecio", name="Benecio", handle="bennythelifter", posted="2026-05-31", date="May '26",
       tagline='Funnier than your favorite comedian. More jacked than your favorite athlete.', src=[f"{IG}/benecio"]),
  dict(vol="01", number="019", slug="rei", name="Rei", handle="rei.vax__", posted="2026-06-11", date="June '26",
       tagline="Some people collect culture. Rei crochets it.", src=[f"{DL}/yurr_rei_final"]),
  dict(vol="01", number="012", slug="halley", name="Halley", handle="halleyz", posted="2026-06-08", date="June '26",
       tagline="Chef. Stylist. Photographer. Pick one — she'll do all four.", src=[f"{DL}/yurr_halley_final"]),
  dict(vol="01", number="014", slug="corbin", name="Corbin", handle="corbo.jpg", posted="2026-06-07", date="June '26",
       tagline="Your favorite sales rep has better fits than your favorite influencer.", src=[f"{DL}/yurr_corbin_014_final final"]),
  dict(vol="01", number="013", slug="rayan", name="Rayan", handle="clovercashelle", posted="2026-06-07", date="June '26",
       tagline="She doesn't play what you want. She plays what you need.", src=[f"{DL}/yurr_rayan_final"]),
  dict(vol="01", number="010", slug="luke", name="Luke", handle="sendy_mcgee", posted="2026-06-06", date="June '26",
       tagline="Six titles. One jersey. Zero doubts.", src=[f"{DL}/yurr_luke_final"]),
  dict(vol="01", number="009", slug="sky", name="Sky", handle="skysixhardy", posted="2026-06-06", date="June '26",
       tagline="He doesn't just wear art — he puts it on you.", src=[f"{DL}/yurr_sky_final"]),
  dict(vol="01", number="011", slug="dan-bowers", name="Dan Bowers", handle="danbowers65", posted="2026-06-05", date="June '26",
       tagline="Everybody's chronically online. He's just chronically in love.", src=[f"{DL}/yurr_danbowers_final"]),
  dict(vol="01", number="008", slug="rylan", name="Rylan", handle="rylanholmes", posted="2026-06-04", date="June '26",
       tagline="The algorithm didn't push him. It had no choice.", src=[f"{DL}/yurr_rylan_final"]),
  dict(vol="01", number="005", slug="daeker", name="Daeker", handle="daekerdenim", posted="2026-06-02", date="June '26",
       tagline="He doesn't follow denim trends — he sets them.", src=[f"{DL}/yurr_daeker_final"]),
  dict(vol="01", number="004", slug="julia", name="Julia", handle="juultje.sb", posted="2026-06-01", date="June '26",
       tagline="Meet the new face of women's skateboarding.", src=[f"{DL}/yurr_julia_final"]),
  dict(vol="01", number="002", slug="henry", name="Henry", handle="henryvaler", posted="2026-05-30", date="May '26",
       tagline="He didn't wait for a seat at the table — he built his own.", src=[f"{DL}/yurr_henry_final"]),
  dict(vol="01", number="001", slug="icaro", name="Ícaro", handle="icarotoca", posted="2026-05-29", date="May '26",
       tagline="Meet your new favorite comedian.", src=[f"{DL}/yurr_icaro_final"]),
]

def is_slide(f):
    return f.lower().endswith(".png") and "overlay" not in f.lower()

def order_named(files):
    """yurr_cover / yurr_qa_..._qNN / yurr_outfit_..._NN / yurr_outro style folders."""
    get = lambda pat: sorted(f for f in files if re.search(pat, f))
    cover, outro = get(r"cover"), get(r"outro")
    qas, fits = get(r"_qa_.*q\d+\.png$"), get(r"_outfit_\d+_\d+\.png$")
    seq = cover[:1]
    for i in range(max(len(qas), len(fits))):
        seq += qas[i:i+1] + fits[i:i+1]
    return seq + outro[:1]

def order_folder(d):
    allf = os.listdir(d)
    pulled = sorted({f[:2] for f in allf if re.match(r"\d\d\.(jpg|mp4)$", f)})
    if pulled:
        return [f"{k}.mp4" if f"{k}.mp4" in allf else f"{k}.jpg" for k in pulled]
    files = [f for f in allf if is_slide(f)]
    numbered = sorted(f for f in files if re.match(r"\d\d_", f))
    return numbered if numbered else order_named([f for f in files if f.startswith("yurr_")])

data = []
SOURCES = {}
for it in ISSUES:
    od = os.path.join(OUT, it["slug"]); os.makedirs(od, exist_ok=True)
    seq = [os.path.join(d, f) for d in it["src"] for f in order_folder(d)]
    slides = []
    for i, path in enumerate(seq, 1):
        SOURCES[f"issues/{it['slug']}/{i:02d}.jpg"] = path
        if path.endswith(".mp4"):
            dst = os.path.join(od, f"{i:02d}.mp4"); slides.append(f"issues/{it['slug']}/{i:02d}.mp4")
            if not os.path.exists(dst): shutil.copyfile(path, dst)
            poster = path[:-4] + ".jpg"; pdst = dst[:-4] + ".jpg"
            if os.path.exists(poster) and not os.path.exists(pdst):
                im = Image.open(poster).convert("RGB"); im.thumbnail((1080, 1350)); im.save(pdst, "JPEG", quality=84, optimize=True)
            continue
        dst = os.path.join(od, f"{i:02d}.jpg"); slides.append(f"issues/{it['slug']}/{i:02d}.jpg")
        if not os.path.exists(dst):
            im = Image.open(path).convert("RGB")
            im.thumbnail((1080, 1350)); im.save(dst, "JPEG", quality=84, optimize=True, progressive=True)
    entry = {k: v for k, v in it.items() if k != "src"}; entry["slides"] = slides
    # cache-buster: changes whenever any of this issue's files change
    stamp = sum(int(os.path.getmtime(os.path.join(OUT, "..", x))) + os.path.getsize(os.path.join(OUT, "..", x)) for x in slides)
    entry["v"] = format(stamp % 0xFFFFFF, "x")
    data.append(entry)
    print(it["vol"], it["number"], it["slug"], len(slides), "slides")

json.dump(SOURCES, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".sources.json"), "w"), indent=0)
with open(os.path.join(OUT, "..", "issues.js"), "w") as fh:
    fh.write("window.YURR_ISSUES = " + json.dumps(data, indent=1, ensure_ascii=False) + ";\n")
