"""Reel covers (1080x1920) and Instagram stories for the scheduled videos.
One template for the whole grid: series label, a painting (or the rune slab), a big two-line title, the handle.
The Instagram grid shows the centre 3:4 (y 240-1680), so everything important lives there.
Usage:  python3 covers.py            -> ../<month>/covers/<date>_cover.jpg and <date>_story.jpg
"""
import os
import numpy as np
from PIL import Image, ImageDraw
import nr
from nr import T, B, GOLD, LIGHT, MIST, W, H

nr.RUNES.setdefault("algiz", [[(0.5, 0), (0.5, 1)], [(0.5, 0.45), (0.18, 0.05)], [(0.5, 0.45), (0.82, 0.05)]])
I = "../images/"
ROSEN, BAGGE, WINGE = I + "rosen_odin_wanderer_1886.jpg", I + "bagge_yggdrasil_1847.jpg", I + "winge_thor_giants_1872.jpg"

# date, series label, (title line 1, title line 2 in gold), art: painting path | ("runes", [rune names])
COVERS = [
    ("2026-11-16", "RUNE  2 / 24", ("URUZ", "Ox, slag or rain?"), ("runes", ["uruz"])),
    ("2026-11-17", "YOUR NAME IN RUNES", ("SIGRID", "in Elder Futhark"), ("name", "Sigrid")),
    ("2026-11-18", "THE NORSE SAGA  ·  EP. 4", ("The first humans", "were made of wood"), I + "froelich_ask_embla_1895.jpg"),
    ("2026-11-19", "WORDS FROM THE NORTH", ("This god's name", "just means “god”"), I + "bauer_tyr_fenrir_1911.jpg"),
    ("2026-11-20", "MYTH vs HISTORY", ("Vikings had a day", "just for bathing"), WINGE),
    ("2026-11-21", "THE NORSE SAGA  ·  EP. 5", ("The first war", "in the world"), I + "froelich_aesir_vanir_war_1895.jpg"),
    ("2026-11-22", "HÁVAMÁL  ·  55", ("Odin's advice:", "don't be too wise"), ROSEN),
    ("2026-11-23", "RUNE  3 / 24", ("THURISAZ", "Giant or thorn?"), ("runes", ["thurisaz"])),
    ("2026-11-24", "YOUR NAME IN RUNES", ("FREYA", "in Elder Futhark"), ("name", "Freya")),
    ("2026-11-25", "THE NORSE SAGA  ·  EP. 6", ("Nine nights", "on the tree"), BAGGE),
    ("2026-11-26", "WORDS FROM THE NORTH", ("“Rune”", "first meant secret"), ("name", "Runa")),
    ("2026-11-27", "REAL VIKINGS", ("A warrior's grave.", "Then came the DNA."), I + "stolpe_birka_bj581_1889.jpg"),
    ("2026-11-28", "THE NORSE SAGA  ·  EP. 7", ("Odin's eye", "and the two ravens"), I + "engels_odin_mimir_well_1903.jpg"),
    ("2026-11-29", "HÁVAMÁL  ·  47", ("Odin's cure", "for loneliness"), I + "engels_odin_mimir_well_1903.jpg"),
    ("2026-11-30", "RUNE  4 / 24", ("ANSUZ", "Odin's own rune"), ("runes", ["ansuz"])),
    ("2026-12-01", "YOUR NAME IN RUNES", ("INGRID", "in Elder Futhark"), ("name", "Ingrid")),
    ("2026-12-02", "THE NORSE SAGA  ·  EP. 8", ("Poetry was made", "from spit"), ROSEN),
    ("2026-12-03", "WORDS FROM THE NORTH", ("Odin's name", "means fury"), I + "doepler_ragnarok_1905.jpg"),
    ("2026-12-04", "MYTH vs HISTORY", ("Berserkers on", "magic mushrooms?"), WINGE),
    ("2026-12-05", "THE NORSE SAGA  ·  EP. 9", ("Odin's horse was", "born from a lie"), BAGGE),
    ("2026-12-06", "HÁVAMÁL  ·  1", ("Odin's first rule:", "check the doors"), ROSEN),
    ("2026-12-07", "RUNE  5 / 24", ("RAIDHO", "The rider's rune"), ("runes", ["raidho"])),
    # semana 23-29 dic; "_tk" = portada de TikTok los dias en que la saga sale solo en Instagram
    ("2026-12-23", "THE NORSE SAGA  ·  EP. 14", ("Thor fished with", "an ox's head"), ("crop", (I + "doepler_thor_serpent_1905.jpg", (1076, 0, 2400, 1272)))),
    ("2026-12-24", "WORDS FROM THE NORTH", ("Your Christmas", "speaks Old Norse"), I + "smith_thor_bride_1902.jpg"),
    ("2026-12-25", "REAL VIKINGS", ("She gave birth", "in America"), I + "rasmussen_greenland_1875.jpg"),
    ("2026-12-26", "THE NORSE SAGA  ·  EP. 15", ("The gods shot", "at Baldr for fun"), I + "smith_baldr_arrow_1902.jpg"),
    ("2026-12-27", "THE NORSE SAGA  ·  EP. 16", ("How the gods", "tied Loki down"), I + "winge_loki_sigyn_1863.jpg"),
    ("2026-12-28", "MYTH vs HISTORY", ("Skull cups?", "A mistranslation"), ("crop", (I + "hamiltonsmith_aurochs_1827.jpg", (0, 0, 1300, 1250)))),
    ("2026-12-29", "SHOW vs SAGAS", ("God of War's", "Heimdall"), I + "doepler_heimdall_1905.jpg"),
    ("2026-12-30", "THE NORSE SAGA  ·  EP. 17", ("The wolf", "swallows the sun"), I + "pogany_wolf_sun_cover.jpg"),
    ("2026-12-31", "WORDS FROM THE NORTH", ("Your scale was", "a drinking bowl"), ("crop", (I + "engels_odin_mimir_well_1903.jpg", (0, 900, 1250, 2200)))),
    ("2027-01-01", "MYTH vs HISTORY", ("The smith who", "made skull cups"), ("crop", (I + "rackham_buzzing_fly_1901.jpg", (100, 1000, 1400, 2180)))),
    ("2027-01-02", "THE NORSE SAGA  ·  EP. 18", ("The wolf", "swallows Odin"), ROSEN),
    ("2027-01-03", "THE NORSE SAGA  ·  EP. 19", ("Thor takes", "his last nine steps"), ("crop", (I + "doepler_thor_serpent_1905.jpg", (1076, 0, 2400, 1272)))),
    ("2027-01-04", "REAL VIKINGS", ("Two women,", "one ship grave"), I + "rasmussen_greenland_1875.jpg"),
    ("2027-01-04_ig", "NORSE MYTHS", ("Thor has a stone", "stuck in his head"), WINGE),
    ("2027-01-05", "SHOW vs SAGAS", ("A giant stole", "Thor's hammer"), ("crop", (WINGE, (200, 0, 1100, 864)))),
    ("2026-12-23_tk", "WORDS FROM THE NORTH", ("Husband is", "a Viking word"), I + "froelich_thyre_1855.jpg"),
    ("2026-12-26_tk", "NORSE MYTHS", ("Thor needed", "gloves"), WINGE),
    ("2026-12-27_tk", "REAL VIKINGS", ("Saved his head", "with a poem"), ("crop", (I + "egil_manuscript_17c.jpg", (60, 30, 1060, 990)))),
    # extras: key "<date>_<slug>" -> <date>_<slug>_cover.jpg (no story)
    ("2026-12-01_news", "VIKING NEWS  ·  NOV 2026", ("A king's coin,", "a lost grave"), ("coin", None)),
]

def art(img, a):
    if isinstance(a, str):
        if "bauer_tyr" in a:  # mostly empty sky: crop to the wolf and Tyr, as in v01
            P = nr.Painting(a, 1000, 590, cy=880, zoom=0.0, feather=0.10, crop=(40, 395, 733, 800))
        else:
            P = nr.Painting(a, 1000, 960, cy=860, zoom=0.04, feather=0.10, focus=(0.5, 0.4))
        P.draw(img, 2.0, 0.0, 1.0, dur=4.0)
        return
    kind, val = a
    if kind == "crop":  # (path, (x0, y0, x1, y1)): keep the face or the key object in the frame
        import tempfile
        p = os.path.join(tempfile.mkdtemp(), "crop.jpg")
        Image.open(val[0]).convert("RGB").crop(val[1]).save(p, quality=95)
        nr.Painting(p, 1000, 960, cy=860, zoom=0.04, feather=0.10).draw(img, 2.0, 0.0, 1.0, dur=4.0)
        return
    if kind == "coin":  # code-drawn Olaf Haraldsson penny from v35_news_nov
        import v35_news_nov
        v35_news_nov.coin(img, 2.0, 0.0, 1.0, cy=880, r=360)
        return
    runes = val if kind == "runes" else [r for _, r in nr.transliterate(val)]
    n = len(runes)
    sw = 520 if n == 1 else min(980, 150 * n + 120)
    sh = 760 if n == 1 else 520
    x, y = (W - sw) / 2, 900 - sh / 2
    nr.draw_slab(img, x, y, sw, sh, 1.0)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    if n == 1:
        nr.draw_rune(lay, runes[0], x + 90, y + 90, sw - 180, sh - 180, 1.0, width=38)
    else:
        step = (sw - 120) / n
        for i, r in enumerate(runes):
            nr.draw_rune(lay, r, x + 60 + i * step + step * 0.15, y + 90, step * 0.7, sh - 180, 1.0, width=18)
    img.alpha_composite(lay)

def shade(img, y0, y1, alpha=210):
    """Dark band behind the title so it reads on any painting."""
    a = np.zeros((H, W), np.float32)
    for y in range(int(y0), int(y1)):
        k = min((y - y0) / 120, (y1 - y) / 120, 1.0)
        a[y, :] = alpha * max(k, 0)
    lay = Image.new("RGBA", (W, H), (10, 12, 16, 0))
    lay.putalpha(Image.fromarray(a.astype(np.uint8)))
    img.alpha_composite(lay)

def cover(date, label, title, a, story=False):
    img = nr.Background(5).render(1.0)
    art(img, a)
    shade(img, 1160, 1580)
    nr.draw_lines(img, [T(label, 54, GOLD)], 280, 1.0)
    nr.draw_lines(img, [T(title[0], 104, LIGHT), T(title[1], 92, GOLD)], 1250, 1.0, gap=18)
    if story:
        nr.draw_lines(img, [T("NEW TODAY", 60, GOLD), B("Watch it on the profile", 44, LIGHT)], 1640, 1.0, gap=14)
    else:
        nr.draw_lines(img, [B(nr.HANDLE, 34)], 1600, 1.0)
    return img.convert("RGB")

if __name__ == "__main__":
    for date, label, title, a in COVERS:
        out = os.path.join("..", date[:7], "covers")
        os.makedirs(out, exist_ok=True)
        cover(date, label, title, a).save(os.path.join(out, f"{date}_cover.jpg"), quality=90)
        if "_" in date:
            continue
        cover(date, label, title, a, story=True).save(os.path.join(out, f"{date}_story.jpg"), quality=90)
        print(date)
