"""10-14 s cuts of the 21:00 shorts, TikTok only (test 24 Dec 2026 - 10 Jan 2027, approved by Alfonso on 22 Dec).

Same look, voice and music as short.py. What changes against the YouTube version:
  - one idea in 3-4 lines, with the outcome already in the hook (before second 3)
  - opening B (tight crop, fast push-in, cut at 0.7 s)
  - no fade to black: the last LOOP seconds dissolve into frame 0, so the replay joins up

Usage: NR_ASR=<parakeet dir>/ python3 tiktok_short.py <name> <out.mp4> [stills]
"""
import os, subprocess, sys
os.environ["NR_OPEN_B"] = "1"
from PIL import Image
import narrate, nr, short
from nr import W, H, ease

LOOP = 0.25
PAD = 0.5      # rendered past the end and cut off, so nr.render's fade to black never shows

BOAR, LITR, BALDR = "smith_third_gift_hammer_1902", "doepler_thor_litr_1905", "smith_baldr_arrow_1902"
ODIN, SHIP = "rosen_odin_wanderer_1886", "rasmussen_greenland_1875"

CUTS = {
    "yuleboar": dict(open_b=(BOAR, (500, 1570, 800, 2103), "full"), end_text=("What would you", "swear tonight?"), scenes=[
        ("On Yule Eve, men swore oaths|on a boar.", None, BOAR, (120, 1090, 857, 2400), "full"),
        ("Hands on its bristles,|each man made his vow.", None, BOAR, (180, 1720, 830, 2160), "fit"),
        ("One man, Hedin, swore to take|his own brother's bride.", "One man, Hay-thin, swore to take his own brother's bride.", "smith_thor_bride_1902", (350, 250, 1000, 1100), "fit"),
    ]),
    "litr": dict(open_b=(LITR + "_tall", (990, 1645, 1430, 2427), "full"), scenes=[
        ("Thor kicked a dwarf|into a funeral fire.", None, LITR + "_tall", (900, 1000, 1700, 2422), "full"),
        ("It was Baldr's funeral.|The dwarf ran in front of his feet.", "It was Bal-der's funeral. The dwarf ran in front of his feet.", LITR, (0, 0, 2400, 1756), "fit"),
        ("Snorri names him, Litr,|and gives no reason.", "Snorri names him, Litter, and gives no reason.", LITR, (600, 650, 1500, 1300), "fit"),
    ]),
    "thokk": dict(open_b=(BALDR + "_tall", (958, 1364, 1258, 1897), "full"), end_text=("Would you", "have cried?"), end_say="Would you have cried?", scenes=[
        ("One old woman refused to cry,|and a god stayed dead.", None, BALDR + "_tall", (760, 1180, 1460, 2424), "full"),
        ("If everything wept,|Baldr could go home.", "If everything wept, Bal-der could go home.", "pogany_children_of_loki_1920", (1750, 0, 2400, 1326), "fit"),
        ("Only she said no.|People think she was Loki.", None, BALDR, (860, 980, 1320, 1600), "fit"),
    ]),
    "havamal36": dict(open_b=(ODIN + "_tall", (540, 955, 1000, 1773), "full"), scenes=[
        ("Odin's rule|about your own home.", None, ODIN + "_tall", (650, 640, 1550, 2240), "full"),
        ("Better a house,|though a hut it be,", None, "froelich_thyre_1855", (0, 0, 1957, 1106), "fit"),
        ("a man is master|at home.", None, ODIN, (0, 0, 1637, 2400), "fit"),
    ]),
    "pocketship": dict(open_b=(SHIP + "_tall", (800, 1310, 1320, 2234), "full"), scenes=[
        ("This ship|fits in a pocket.", None, SHIP + "_tall", (560, 500, 1560, 2277), "full"),
        ("It holds all the gods,|with their weapons.", None, SHIP, (500, 200, 1600, 1350), "fit"),
        ("On land, Freyr folds it like a cloth|and puts it in his pouch.", "On land, Frayr folds it like a cloth and puts it in his pouch.", BOAR, (700, 1650, 1462, 2400), "fit"),
    ]),
    # 30 Dec - 5 Jan
    "logi": dict(open_b=(BOAR, (780, 790, 1230, 1590), "full"), scenes=[
        ("Loki lost an eating contest|to fire.", None, BOAR, (380, 250, 1180, 1672), "full"),
        ("Loki ate all the meat.|Logi ate the meat, the bones and the trough.", "Loki ate all the meat. Loyi ate the meat, the bones and the trough.", "huard_skrymir_thor", (150, 200, 1500, 2300), "fit"),
        ("Logi was wildfire.", "Loyi was wildfire.", "doepler_ragnarok_1905", (0, 0, 2400, 1895), "fit"),
    ]),
    "einherjar": dict(open_b=("arbo_valkyrie_1869_tall", (480, 530, 1127, 1680), "full"), scenes=[
        ("In Valhalla, you fight|to the death every day.", None, "arbo_valkyrie_1869_tall", (290, 145, 1415, 2145), "full"),
        ("It is not a punishment.|Snorri calls it their sport.", None, "arbo_hervor_1880", (0, 0, 2400, 1511), "fit"),
        ("Then they ride home|and drink together.", None, "arbo_valkyrie_1869", (0, 0, 1704, 2088), "fit"),
    ]),
    "idunn": dict(open_b=(ODIN + "_tall", (540, 955, 1000, 1773), "full"), end_text=("What age", "would you stay?"), scenes=[
        ("The Norse gods|grow old.", None, ODIN + "_tall", (650, 640, 1550, 2240), "full"),
        ("The goddess Idunn has a box of apples.|One bite, and they are young again.", "The goddess Ee-thoon has a box of apples. One bite, and they are young again.", "dollman_frigg_1909", (600, 0, 2000, 1000), "fit"),
        ("Even Odin|depends on her.", None, ODIN, (0, 0, 1637, 2400), "fit"),
    ]),
    "whetstone": dict(open_b=("winge_thor_giants_1872_tall", (480, 600, 860, 1276), "full"), end_text=("Would you", "tell her?"), scenes=[
        ("Thor has a stone|stuck in his head.", None, "winge_thor_giants_1872_tall", (350, 262, 1050, 1506), "full"),
        ("A healer was singing it loose.|He told her that her husband was coming home.", None, "dollman_frigg_1909", (600, 0, 2000, 1000), "fit"),
        ("She was so happy|that she forgot the spell.", None, "winge_thor_giants_1872", (250, 0, 1050, 1000), "fit"),
    ]),
    "havamal68": dict(open_b=(ODIN + "_tall", (540, 955, 1000, 1773), "full"), scenes=[
        ("Odin's list of the best things|you can have.", None, ODIN + "_tall", (650, 640, 1550, 2240), "full"),
        ("Fire, the sun,|and your health.", None, "krohg_leiv_1893", (0, 0, 3840, 2552), "fit"),
        ("And a life|not stained with sin.", None, ODIN, (0, 0, 1637, 2400), "fit"),
    ]),
    "toe": dict(open_b=("dollman_frigg_1909_tall", (760, 330, 1322, 1330), "full"), scenes=[
        ("One of the stars|is a frozen toe.", None, "dollman_frigg_1909_tall", (550, 15, 1506, 1715), "full"),
        ("Thor carried a man through an icy river.|One toe stuck out, and it froze.", None, SHIP, (0, 0, 2735, 1721), "fit"),
        ("He broke it off|and threw it into the sky.", None, "winge_thor_giants_1872", (250, 0, 1050, 1000), "fit"),
    ]),
}
for _name, _cut in CUTS.items():
    short.SHORTS[_name] = {**short.SHORTS[_name], **_cut}

def looped(frame, warp, dur):
    """frame() on the output timeline, dissolving into frame 0 over the last LOOP seconds."""
    first = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    frame(first, 0.0)
    def draw(img, t):
        frame(img, warp(min(t, dur)))
        k = ease((t - (dur - LOOP)) / LOOP)
        if k > 0:
            img.paste(Image.blend(img, first, min(1.0, k)))
    return draw

def render(name, out):
    cfg, segs, dur, frame, cards = short.build(name)
    new_dur, warp, track = narrate.plan(segs, dur, lead=0.15, tail=0.30)
    new_dur -= 0.3                                   # shorter hold on the question than in short.py
    narrate.attach_captions(cards)
    base = os.path.splitext(out)[0]
    silent, full = base + ".music.mp4", base + ".full.mp4"
    music, start = cfg["music"]
    nr.render(silent, new_dur + PAD, looped(frame, warp, new_dur), seed=cfg["seed"], bpm=cfg["bpm"], music=music, music_start=start)
    narrate.mix_voice(silent, track, full)
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", full, "-t", f"{new_dur:.3f}",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy",
                    "-movflags", "+faststart", out], check=True)
    os.remove(silent); os.remove(full)
    return new_dur

if __name__ == "__main__":
    name, out = sys.argv[1], sys.argv[2]
    if sys.argv[3:] == ["stills"]:
        cfg, segs, dur, frame, cards = short.build(name)
        os.makedirs(out, exist_ok=True)
        for k, t in enumerate([0.0, 0.5] + [(a + b) / 2 for a, b, _ in segs]):
            nr.still(os.path.join(out, f"{name}_{k}.png"), t, frame, seed=cfg["seed"])
        print(name, round(dur, 2))
    else:
        print(out, round(render(name, out), 2))
