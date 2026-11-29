"""VIKING NEWS — monthly round-up, November 2026 (published Tue 1 Dec 2026, 12:00).

Sources (checked 29 Nov 2026):
1. Isle of Man: Viking Age treasure (sword, three bronze brooches, weights and scales, ladle, axehead), c. 900 AD,
   probably a disturbed double burial; the two oval brooches "appear to represent our earliest known female Viking Age
   burial" (Allison Fox, Manx National Heritage). ITV News, 10 Nov 2026. On display at the Manx Museum from 11 Nov.
2. Norway: coin of Olaf Haraldsson (r. 1015-1028), ONLAF R+ NORMANORV, minted c. 1024-1028, found in the Mørstad hoard
   (Rena). Only four of this type known. Museum of Cultural History, University of Oslo; on show at the Historical
   Museum from 20 Nov 2026 (Jerusalem Post / Yahoo, 5 Nov 2026).
3. Norway: under the Grønhaug ship grave (Karmøy, ship c. AD 864) an older stone cairn with a kerb, "probably" Bronze
   Age; samples still being dated. University of Stavanger Museum of Archaeology (HeritageDaily, 13 Nov 2026).
4. Ancient DNA (Nature, 4 Nov 2026; Leiden Univ. and Univ. of Copenhagen, McColl, Willerslev et al.): 712 new ancient
   genomes; c. AD 400-500 a migration from northern Germany / southern Jutland into Denmark and southern Sweden;
   "many Danish and Swedish Vikings had common roots with the Anglo-Saxons"; Norway largely unchanged.
No figures drawn by code: only objects (brooches, sword, coin, ship, mound) and a DNA helix.
Soundtrack: Forge of Svartalfheim (metal, treasure)."""
import math, sys
from PIL import Image, ImageDraw, ImageFilter
import nr
from nr import Card, T, B, GOLD, LIGHT, MIST, STEEL, W, H, ease, window

DUR = 29.5
SILVER = (196, 204, 214)

def _fade(lay, op):
    if op < 1:
        a = lay.getchannel("A").point(lambda v: int(v * op))
        lay.putalpha(a)
    return lay

def _glow(img, lay, op, blur=18):
    g = lay.filter(ImageFilter.GaussianBlur(blur))
    img.alpha_composite(_fade(g, 0.55 * op))
    img.alpha_composite(_fade(lay, op))

def brooches(img, t, t0, op):
    """Two oval 'tortoise' brooches and a sword between them (objects of the Isle of Man find)."""
    if op <= 0:
        return
    k = (t - t0)
    s = 1.0 + 0.02 * k
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    cy = 1000
    # sword (vertical, centre)
    sx = W / 2
    top, bot = cy - 420 * s, cy + 400 * s
    d.polygon([(sx - 16 * s, top + 150 * s), (sx + 16 * s, top + 150 * s), (sx + 9 * s, bot - 30 * s), (sx, bot), (sx - 9 * s, bot - 30 * s)],
              fill=SILVER + (235,))
    d.line([(sx, top + 160 * s), (sx, bot - 40 * s)], fill=(140, 150, 162, 255), width=4)
    d.rectangle([sx - 70 * s, top + 128 * s, sx + 70 * s, top + 150 * s], fill=GOLD + (255,))
    d.rectangle([sx - 11 * s, top + 40 * s, sx + 11 * s, top + 128 * s], fill=(92, 70, 48, 255))
    d.ellipse([sx - 38 * s, top, sx + 38 * s, top + 46 * s], fill=GOLD + (255,))
    # brooches
    for i, bx in enumerate((W / 2 - 290, W / 2 + 290)):
        bx += math.sin(k * 0.6 + i) * 6
        rx, ry = 150 * s, 220 * s
        d.ellipse([bx - rx, cy - ry, bx + rx, cy + ry], fill=(150, 104, 44, 255), outline=GOLD + (255,), width=8)
        d.ellipse([bx - rx * 0.72, cy - ry * 0.72, bx + rx * 0.72, cy + ry * 0.72], outline=GOLD + (230,), width=5)
        for j in range(8):
            a = j * math.pi / 4 + 0.3 * i
            d.line([(bx + math.cos(a) * rx * 0.2, cy + math.sin(a) * ry * 0.2),
                    (bx + math.cos(a) * rx * 0.68, cy + math.sin(a) * ry * 0.68)], fill=GOLD + (210,), width=5)
        for j in range(6):
            a = j * math.pi / 3 + 0.5
            px, py = bx + math.cos(a) * rx * 0.86, cy + math.sin(a) * ry * 0.86
            d.ellipse([px - 12, py - 12, px + 12, py + 12], fill=GOLD + (255,))
        d.ellipse([bx - 26, cy - 26, bx + 26, cy + 26], fill=GOLD + (255,))
    _glow(img, lay, op)

def coin(img, t, t0, op, cy=1010, r=330):
    """A silver penny with a cross and the legend +ONLAF R+ NORMANORV, slowly turning."""
    if op <= 0:
        return
    k = t - t0
    size = 2 * r + 40
    lay = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    c = size / 2
    d.ellipse([c - r, c - r, c + r, c + r], fill=(150, 158, 170, 255), outline=SILVER + (255,), width=10)
    d.ellipse([c - r * 0.70, c - r * 0.70, c + r * 0.70, c + r * 0.70], outline=(222, 228, 236, 255), width=6)
    # long cross with pellets
    w = r * 0.09
    d.rectangle([c - w, c - r * 0.62, c + w, c + r * 0.62], fill=(222, 228, 236, 255))
    d.rectangle([c - r * 0.62, c - w, c + r * 0.62, c + w], fill=(222, 228, 236, 255))
    for a in range(4):
        ang = a * math.pi / 2 + math.pi / 4
        px, py = c + math.cos(ang) * r * 0.36, c + math.sin(ang) * r * 0.36
        d.ellipse([px - 18, py - 18, px + 18, py + 18], fill=(222, 228, 236, 255))
    # legend around the rim
    text = "+ONLAF R+ NORMANORV "
    f = nr.font("title", 56)
    n = len(text)
    for i, ch in enumerate(text):
        ang = -math.pi / 2 + i * 2 * math.pi / n
        gl = Image.new("RGBA", (80, 80), (0, 0, 0, 0))
        ImageDraw.Draw(gl).text((40, 40), ch, font=f, fill=(232, 236, 242, 255), anchor="mm")
        gl = gl.rotate(-math.degrees(ang) - 90, resample=Image.BICUBIC)
        px, py = c + math.cos(ang) * r * 0.85, c + math.sin(ang) * r * 0.85
        lay.alpha_composite(gl, (int(px - 40), int(py - 40)))
    # knife cuts (the coin was used commercially)
    d.line([(c + r * 0.25, c - r * 0.95), (c + r * 0.38, c - r * 0.55)], fill=(90, 96, 106, 255), width=5)
    lay = lay.rotate(-6 * k, resample=Image.BICUBIC)
    sc = 1.0 + 0.025 * k
    lay = lay.resize((int(size * sc), int(size * sc)), Image.BICUBIC)
    full = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    full.alpha_composite(lay, (int(W / 2 - lay.width / 2), int(cy - lay.height / 2)))
    _glow(img, full, op, blur=26)

def ship_mound(img, t, t0, op):
    """Cross-section: a ship on top of a mound, an older stone cairn with a kerb revealed underneath."""
    if op <= 0:
        return
    k = t - t0
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    ground = 1300
    d.rectangle([0, ground, W, ground + 260], fill=(20, 23, 29, 255))
    d.line([(0, ground), (W, ground)], fill=MIST + (180,), width=3)
    # mound
    d.chord([90, ground - 330, W - 90, ground + 330], 180, 360, fill=(34, 39, 47, 255), outline=MIST + (150,), width=3)
    # older cairn inside, revealed over time
    rv = ease((k - 1.2) / 1.6)
    if rv > 0:
        a = int(255 * rv)
        d.chord([300, ground - 150, W - 300, ground + 150], 180, 360, fill=(52, 46, 38, a))
        for i in range(15):
            ang = math.pi + i * math.pi / 14
            px, py = W / 2 + math.cos(ang) * 245, ground + math.sin(ang) * 150
            d.ellipse([px - 17, py - 13, px + 17, py + 13], fill=GOLD + (a,))
        for i in range(-6, 7):
            px = W / 2 + i * 38
            d.ellipse([px - 15, ground - 11, px + 15, ground + 11], fill=GOLD + (a,))
    # ship hull on the mound (an object, not a figure)
    sy = ground - 330 - 8 + math.sin(k * 0.9) * 3
    hull = []
    for i in range(41):
        x = 250 + i * 14.5
        u = (i - 20) / 20
        hull.append((x, sy + 70 * (1 - u * u) ** 0.6))
    deck = [(250, sy - 10), (W - 250, sy - 10)]
    d.polygon([deck[0]] + hull + [deck[1]], fill=(10, 12, 16, 255), outline=GOLD + (220,))
    d.line([(250, sy - 10), (226, sy - 90), (244, sy - 130), (270, sy - 118)], fill=GOLD + (255,), width=9, joint="curve")
    d.line([(W - 250, sy - 10), (W - 226, sy - 90), (W - 244, sy - 130), (W - 270, sy - 118)], fill=GOLD + (255,), width=9, joint="curve")
    for i in range(9):
        x = 300 + i * 60
        d.ellipse([x - 18, sy - 28, x + 18, sy + 8], outline=GOLD + (200,), width=4)
    _glow(img, lay, op, blur=14)

def helix(img, t, t0, op):
    """A slowly turning DNA double helix."""
    if op <= 0:
        return
    k = t - t0
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for i in range(36):
        y = 660 + i * 22
        ph = i * 0.34 + k * 1.4
        x1 = W / 2 + math.sin(ph) * 230
        x2 = W / 2 + math.sin(ph + math.pi) * 230
        z1, z2 = (math.cos(ph) + 1) / 2, (math.cos(ph + math.pi) + 1) / 2
        if i % 2 == 0:
            d.line([(x1, y), (x2, y)], fill=MIST + (110,), width=3)
        for x, z, col in ((x1, z1, GOLD), (x2, z2, LIGHT)):
            r = 7 + 9 * z
            d.ellipse([x - r, y - r, x + r, y + r], fill=col + (int(120 + 135 * z),))
    _glow(img, lay, op, blur=16)

M = __import__("scenes").Mountains(seed=7, horizon=1420)

cards = [
    Card(-0.8, 2.2, 330, [T("November's", 74), T("Viking news", 84, GOLD)]),
    # 1 Isle of Man
    Card(2.2, 5.4, 330, [B("Isle of Man, 10 Nov:", 54, LIGHT), T("a Viking grave, c. 900 AD.", 62, GOLD)]),
    Card(5.6, 8.4, 330, [B("Sword, scales, weights", 54, LIGHT), B("and two oval brooches:", 54, LIGHT), T("maybe the island's first", 56, GOLD), T("known Viking woman.", 56, GOLD)]),
    Card(2.6, 8.4, 1560, [B("Manx National Heritage, 10 Nov 2026", 32)]),
    # 2 Olaf coin
    Card(8.6, 11.6, 330, [B("Norway: a coin of", 54, LIGHT), T("King Olaf Haraldsson,", 64, GOLD), B("minted c. 1024–1028.", 50, LIGHT)]),
    Card(11.8, 14.6, 330, [T("Only four of this type", 60), T("are known.", 60, GOLD), B("Found in the Mørstad hoard.", 50, LIGHT)]),
    Card(9.0, 14.6, 1560, [B("Museum of Cultural History, Oslo · on show from 20 Nov", 30)]),
    # 3 Grønhaug
    Card(14.8, 17.8, 330, [B("Under a Viking ship grave", 54, LIGHT), B("at Grønhaug (ship c. 864):", 50, LIGHT), T("an older mound.", 66, GOLD)]),
    Card(18.0, 20.6, 330, [T("Probably Bronze Age.", 64), B("The dates are still being tested.", 50, LIGHT)]),
    Card(15.2, 20.6, 1560, [B("University of Stavanger, 13 Nov 2026", 32)]),
    # 4 DNA
    Card(20.8, 23.6, 330, [B("712 ancient genomes:", 54, LIGHT), B("c. 400–500 AD, newcomers from", 50, LIGHT), T("northern Germany", 64, GOLD), B("reached Denmark and Sweden.", 50, LIGHT)]),
    Card(23.8, 26.4, 330, [B("Many Danish and Swedish Vikings", 50, LIGHT), T("shared roots with", 60), T("the Anglo-Saxons.", 64, GOLD)]),
    Card(21.2, 26.4, 1560, [B("McColl, Willerslev et al., Nature, 4 Nov 2026", 30)]),
    # end
    Card(26.6, 29.5, 330, [T("Which one would", 66), T("you go and see?", 66), B("Grave, coin, ship or DNA?", 54, GOLD)]),
    Card(27.0, 29.5, 1600, [B(nr.HANDLE, 40)]),
]

LABEL = nr.Label("VIKING NEWS", "NOV 2026")

def frame(img, t):
    LABEL.draw(img, t, DUR)
    coin(img, t, -0.5, window(t, -1.0, 2.25, 0.3), cy=1020, r=300)
    brooches(img, t, 2.2, window(t, 2.2, 8.6, 0.5))
    coin(img, t, 8.4, window(t, 8.4, 14.8, 0.5))
    ship_mound(img, t, 14.6, window(t, 14.6, 20.8, 0.5))
    helix(img, t, 20.6, window(t, 20.6, 26.6, 0.5))
    if 26.4 <= t:
        M.draw(img, t, window(t, 26.4, 30.5, 0.6))
        coin(img, t, 26.4, window(t, 26.4, 30.5, 0.6) * 0.5, cy=1050, r=220)
    for c in cards:
        c.draw(img, t)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        for s in [0.5, 4.0, 7.0, 10.0, 13.0, 16.0, 19.5, 22.0, 25.0, 28.0]:
            nr.still(f"stills/v35_{s}.png", s, frame, seed=111)
    else:
        nr.render("out/v35_news_nov.mp4", DUR, frame, seed=111, music="../audio/forge-of-svartalfheim.mp3", music_start=4.0)
