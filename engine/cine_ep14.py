"""The Norse Saga Ep. 14 in the CINE look (test against 2026-12-23_saga_ep14_fishing_ig.mp4: same voice and music; the text ends differently since 22 Dec).
Usage: python3 cine_ep14.py <out.mp4> | python3 cine_ep14.py stills <out.jpg> <t> <t> ..."""
import sys, os
import numpy as np, cv2
import cine as c
from cine import Shot, push, flutter, sea, rock, rain, specks, spray, flash, firelight, ease, out

LINES = [
    ("Thor used an ox's head|as fishing bait.", None, 0.25),
    ("This is episode 14.|On Saturday, a god dies.", None, 0.35),
    ("Thor, disguised as a boy,|spent the night with the giant Hymir.", "Thor, disguised as a boy, spent the night with the giant Hee-mir.", 0.30),
    ("Hymir went fishing. Get your own bait, he said.|So Thor tore the head off his biggest ox.", "Hee-mir went fishing. Get your own bait, he said. So Thor tore the head off his biggest ox.", 0.45),
    ("They rowed so far out|that the giant got scared.", None, 1.10),
    ("The World Serpent bit.|Thor pulled until his feet went through the boat.", None, 0.45),
    ("He dragged its head up to the edge.|It stared at him and spat venom.", None, 0.60),
    ("Hymir turned pale,|and cut the line.", "Hee-mir turned pale, and cut the line.", 0.65),
    ("Thor threw his hammer after it.|Some say it took the serpent's head off.", None, 0.60),
    ("Snorri says|it still lives in the sea.", None, 0.50),
    ("In Sweden, a Viking carved this on stone,|foot through the boat and all.", None, 0.55),
    ("Should Hymir|have cut the line?", "Should Hee-mir have cut the line?", 0.45),
    ("On Saturday,|mistletoe kills a god. Follow to see how.", None, 0.0),
]
D = 1.2    # outline below was traced on a 2000 px wide copy
SERPENT = np.array([(1145, 30), (1130, 0), (870, 0), (760, 30), (700, 80), (640, 130), (580, 190), (520, 240), (470, 290), (430, 340), (400, 400),
    (390, 470), (400, 540), (440, 590), (350, 565), (250, 570), (150, 605), (50, 680), (0, 725), (0, 1060), (250, 1060), (290, 960), (400, 890), (520, 850),
    (650, 855), (780, 860), (880, 840), (950, 760), (975, 680), (960, 590), (930, 530), (870, 480), (800, 460), (700, 440), (665, 400), (680, 350), (740, 320),
    (820, 345), (870, 385), (900, 430), (945, 450), (990, 380), (940, 385), (915, 340), (880, 300), (850, 250), (880, 220), (930, 180), (1000, 150),
    (1050, 130), (1065, 165), (1080, 120), (1100, 160), (1120, 110), (1145, 60)]) * D
DW, DEEP = 1080, 5200          # the dive picture: boat and sea on top, dark water, the serpent at the bottom
LINE_X = 700

def pictures():
    doe, ras = c.painting("doepler_thor_serpent_1905"), c.painting("rasmussen_greenland_1875")
    doe[:16] = doe[16:32][::-1]                              # the scan has a white strip along the top edge
    # deep water
    y = np.linspace(0, 1, DEEP, dtype=np.float32)[:, None, None]
    top, bot = np.array([66, 54, 20], np.float32), np.array([20, 11, 4], np.float32)
    deep = np.repeat(top * (1 - y) ** 1.6 + bot * (1 - (1 - y) ** 1.6), DW, 1)
    X = np.arange(DW, dtype=np.float32)[None, :, None]; Yp = np.arange(DEEP, dtype=np.float32)[:, None, None]
    rays = np.clip(np.sin((X + Yp * 0.22) / 71) + np.sin((X + Yp * 0.22) / 43 + 1), 0, 2) * np.exp(-((Yp - 1500) / 1100) ** 2) * 11
    deep += rays * np.array([1.0, 0.9, 0.4], np.float32)
    # serpent, lit from above, cold
    m = np.zeros(doe.shape[:2], np.uint8); cv2.fillPoly(m, [SERPENT.astype(np.int32)], 255)
    m = cv2.GaussianBlur(cv2.erode(m, np.ones((5, 5), np.uint8)), (0, 0), 4)[:, :1400]
    s = doe[:, :1400].astype(np.float32); g = s.mean(2, keepdims=True)
    s = (s * 0.45 + g * 0.55) * np.array([1.0, 0.90, 0.58], np.float32) * 1.75
    k = 0.98; sz = (int(1400 * k), int(1272 * k)); s = cv2.resize(s, sz); m = cv2.resize(m, sz).astype(np.float32)[..., None] / 255
    x0, y0 = -330, DEEP - 1500; sx = slice(-x0, min(sz[0], -x0 + DW)); w = sx.stop - sx.start
    fade = np.clip(1.25 - np.linspace(0, 1, sz[1], dtype=np.float32)[:, None, None] * 1.1, 0.1, 1)
    cv2.line(deep, (LINE_X, 1330), (870, DEEP - 1125), (190, 196, 170), 3, cv2.LINE_AA)   # behind the head, into the open mouth
    m[:40] *= np.linspace(0, 1, 40, dtype=np.float32)[:, None, None]
    r = deep[y0:y0 + sz[1], :w]; r[:] = r * (1 - m[:, sx]) + (s * fade)[:, sx] * m[:, sx]
    # boat and surface on top
    b = ras[0:1721, 520:520 + DW].astype(np.float32); a = np.clip((1700 - np.arange(1721, dtype=np.float32)) / 330, 0, 1)[:, None, None]; a = a * a * (3 - 2 * a)
    deep[:1721] = b * a + deep[:1721] * (1 - a)
    cv2.line(deep, (LINE_X, 1330), (LINE_X + int(170 * 600 / (DEEP - 2455)), 1930), (190, 196, 170), 3, cv2.LINE_AA)
    dive = np.clip(deep, 0, 255).astype(np.uint8)
    wa = np.zeros((1920, 1080, 3), np.uint8); wa[:] = dive[2300:2301]
    return dict(doe=doe, ras=ras, dive=dive, dark=wa, win=c.painting("winge_thor_giants_1872"),
                hua=c.engraving("huard_skrymir_thor", (10, 13, 24), (132, 150, 176)),
                pale=c.engraving("huard_skrymir_thor", (14, 18, 24), (214, 224, 226)),
                ox=c.engraving("hamiltonsmith_aurochs_1827", (16, 9, 8), (206, 128, 74)),
                bal=c.engraving("smith_baldr_arrow_1902", (12, 9, 10), (214, 178, 122)))

def rope(at):
    """A taut line that trembles, then parts at `at` and whips away."""
    def d(f, t, k, cam):
        lay = f.copy(); u = t - at
        def draw(p): cv2.polylines(lay, [np.int32(p)], False, (30, 40, 48), 20, cv2.LINE_AA); cv2.polylines(lay, [np.int32(p)], False, (150, 190, 214), 12, cv2.LINE_AA)
        s = np.linspace(0, 1, 40)
        if u < 0:
            draw(np.stack([900 - 640 * s, 160 + 1500 * s + 0 * s], 1) + np.stack([7 * np.sin(np.pi * s) * np.sin(t * 95), 0 * s], 1))
        elif u < 0.36:
            v = 1 - np.exp(-u * 7)
            for sgn, (ax, ay), (bx, by) in ((1, (900, 160), (590, 890)), (-1, (260, 1660), (570, 930))):
                L = max(0.0, 1 - 0.75 * v - 1.2 * max(0, u - 0.15)); curl = 150 * v * np.sin(s * 7 - u * 16) * s
                draw(np.stack([ax + (bx - ax) * s * L + curl, ay + (by - ay) * s * L], 1))
        return lay
    return d

def shots(S, E, w):
    """S/E = line starts/ends, w(i, n) = time the n-th word of line i is spoken."""
    N = lambda i: S[i + 1]                                          # a line lasts until the next one starts
    L = []; add = lambda *a, **k: L.append(Shot(*a, **k))
    head = lambda f, dx=60, dy=20: push(1230, 170, 330, 260, dx, dy, f)
    beard = flutter(1500, 280, 420, 170, 9); cloak = flutter(2060, 800, 260, 420, 7, 240, 3.2)
    # 0 hook
    x = w(0, 2); add(0, x, "doe", (1975, 440, 640), (1960, 360, 500), [beard, cloak], [specks()], curve=out)
    add(x, N(0), "ox", (520, 420, 700), (430, 380, 520), [], [specks(col=(60, 120, 255))], [(0, 30)], out)
    # 1
    x = w(1, 4); add(N(0), x, "doe", (1900, 636, 715), (1080, 636, 715), [beard, head(lambda t: np.sin(t * 2.4))], [specks()])
    add(x, N(1), "bal", BAL0, BAL1, [], [specks(n=40)], [(w(1, 8) - x, 16)], out)
    # 2 Thor small, then the giant
    x = w(2, 5); add(N(1), x, "hua", (300, 1840, 560), (340, 1800, 680), [], [firelight(500, 1500)])
    add(x, N(2), "hua", (420, 1650, 760), (640, 1130, 1130), [], [firelight(300, 1700), specks(n=40)])
    # 3
    x, y, z = w(3, 3), w(3, 9), w(3, 11); add(N(2), x, "hua", (620, 900, 860), (580, 850, 720), [], [firelight(200, 1500)])
    add(x, y, "hua", (560, 830, 620), (510, 780, 500), [], [firelight(200, 1500)], [(0, 8)], out)
    add(y, z, "ox", (1150, 716, 805), (900, 700, 805), [], [specks(n=40, col=(60, 120, 255))])
    add(z, N(3), "ox", (470, 420, 600), (400, 370, 430), [], [flash(0, (30, 30, 200), 0.8, 0.45, False), specks(n=60, col=(60, 100, 255))], [(0, 55), (0.18, 30)], out)
    # 4 out to sea, then down the line
    dive0 = S[4] + (E[4] - S[4]) * 0.62
    add(N(3), dive0, "ras", (1500, 860, 960), (1010, 860, 960), [sea(1010), rock(1010, 960, 520, 520)], [rain(), flash(0.7)])
    add(dive0, N(4), "dive", (540, 960, 1060), (560, DEEP - 1500, 1000), [sea(1000, 8)], [specks(n=60, col=(150, 130, 70), vy=-150, vx=5)], curve=lambda k: ease(k) ** 1.25)
    # 5
    x, y = w(5, 4), w(5, 8); bite = w(5, 3) - N(4)
    add(N(4), x, "dive", (560, DEEP - 1330, 1000), (640, DEEP - 1180, 700), [push(740, DEEP - 1320, 300, 260, 110, -40, lambda t: out((t - bite) / 0.16) * 1.0)],
        [specks(n=120, col=(190, 170, 100), vy=-420, vx=10), flash(bite, (120, 160, 90), 0.5, 0.3, False)], [(bite, 60)])
    add(x, y, "doe", (1850, 560, 640), (1890, 600, 715), [beard, cloak], [rain(), specks(n=40)], [(0, 26), (0.45, 20), (0.9, 24)])
    hit = w(5, 9) - y; add(y, N(5), "doe", (1850, 640, 640), (1790, 1010, 440), [cloak], [rain(), spray(1660, 1180, -1.7, hit + 0.05, col=(225, 220, 200), spread=0.6), spray(1870, 1200, -1.4, hit + 0.1, col=(225, 220, 200), spread=0.6, seed=9)], [(hit, 60), (hit + 0.2, 30)], out)
    # 6
    x, y, z = w(6, 8), w(6, 10), w(6, 13); add(N(5), x, "doe", (820, 800, 680), (1130, 420, 470), [push(1000, 400, 500, 500, 0, -34, lambda t: np.sin(t * 2))], [rain()])
    add(x, y, "doe", (1140, 170, 300), (1140, 170, 235), [head(lambda t: np.sin(t * 1.5), 10, 6)], [rain(60)], curve=lambda k: k)
    add(y, z, "doe", (1965, 330, 330), (1965, 325, 270), [beard], [rain(60)], curve=lambda k: k)
    add(z, N(6), "doe", (1290, 330, 560), (1330, 330, 500), [head(lambda t: out(t / 0.15), 60, 24)], [spray(1370, 70, 0.55, 0.0, 200), rain(80)], [(0.05, 30)], out)
    # 7
    x = w(7, 2) + 0.40; cut = w(7, 4) - x; add(N(6), x, "pale", (570, 850, 660), (520, 780, 500), [], [rain(90), flash(0.15)], [(0.15, 12)])
    add(x, N(7), "ras", (1500, 1330, 440), (1470, 1330, 400), [sea(900, 6)], [rain(), rope(cut), flash(cut, peak=0.6)], [(cut, 40)], tint=(0.42, 0.5, 0.6))
    # 8
    x, y, z = w(8, 1), w(8, 6), w(8, 11); add(N(7), x, "win", (640, 480, 800), (640, 470, 760), [], [specks()])
    add(x, y, "win", (620, 420, 620), (560, 260, 330), [push(540, 160, 170, 150, 26, -26, lambda t: out(t / 0.4))], [flash(0.05), flash(0.6, peak=0.4), specks()], [(0.05, 34)], out)
    add(y, z, "doe", (900, 500, 560), (1090, 330, 520), [head(lambda t: np.sin(t * 2))], [rain()])
    add(z, N(8), "doe", (1130, 260, 420), (1160, 300, 520), [head(lambda t: out(t / 0.2), -70, 60)], [flash(0.0, peak=0.95, dur=0.6), rain()], [(0, 70)], out)
    # 9
    x = w(9, 3); add(N(8), x, "ras", (1260, 880, 960), (1080, 880, 968), [sea(1010, 7), rock(1010, 960, 520, 520, 2)], [])
    add(x, N(9), "dive", (560, 2500, 1000), (600, DEEP - 1250, 900), [push(740, DEEP - 1320, 320, 300, 34, 12, lambda t: np.sin(t * 1.4))], [specks(n=60, col=(150, 130, 70), vy=-60, vx=5)], curve=lambda k: ease(k) ** 0.8)
    # 10 the runestone at Altuna (U 1161) shows the same scene; the camera stays on the painting
    x = w(10, 8); add(N(9), x, "doe", (1200, 636, 715), (1700, 636, 715), [beard, cloak], [specks(n=40)])
    add(x, N(10), "doe", (1830, 760, 560), (1790, 1020, 400), [cloak], [spray(1660, 1180, -1.7, 0.1, col=(225, 220, 200), spread=0.6)], [(0.1, 30)], out)
    # 11
    add(N(10), N(11), "doe", (1200, 636, 715), (1880, 636, 715), [beard, cloak, head(lambda t: np.sin(t * 2))], [rain(90), specks(n=40)])
    # 12
    add(N(11), 999, "bal", BAL1, BAL0, [], [specks(n=60)], curve=lambda k: ease(k * 300))
    return L
BAL0, BAL1 = (600, 700, 900), (640, 520, 560)

def build():
    S, E, W_, voice = c.narration(LINES)
    dur = E[-1] + 1.3
    disp = [l[0].replace("|", " ").split() for l in LINES]
    for i, (d, r) in enumerate(zip(disp, W_)):
        if r is None: W_[i] = list(np.linspace(S[i], E[i], len(d), endpoint=False)); print("line without word times:", i)
    w = lambda i, n: max(S[i], W_[i][n] - 0.04)
    caps = [g for i in range(1, 12) for g in c.groups(disp[i], W_[i], E[i] + 0.25)]
    L = shots(S, E, w)
    film = c.Film("THE NORSE SAGA", "EP. 14", pictures(), L, caps, (S[1], disp[0], 5), (S[12], [("On Saturday,", False), ("mistletoe kills a god.", False), ("Follow to see how.", True)]), dur)
    fx = [(0, "boom", .8), (w(0, 2), "whoosh", .5), (w(1, 8), "boom", .7), (w(3, 11), "crack", .9), (w(3, 11), "boom", .9),
          (S[4] + .7, "thunder", .7), (S[4] + (E[4] - S[4]) * .62 + .5, "splash", .5), (E[4], "deep", .8), (w(5, 3), "boom", 1), (w(5, 3), "splash", .7),
          (w(5, 4), "tension", .6), (w(5, 9), "crack", .9), (w(5, 9), "splash", .8), (w(6, 0), "splash", .5), (w(6, 13), "hiss", .8), (S[7] + .15, "thunder", .6),
          (w(7, 3) - .5, "tension", .5), (w(7, 4), "snap", 1), (w(8, 1), "thunder", .9), (w(8, 1), "whoosh", .8), (w(8, 11), "boom", 1), (w(8, 11), "thunder", .8), (w(9, 3), "deep", .9), (w(10, 11) + .1, "crack", .5), (w(10, 11) + .1, "splash", .4), (S[12], "boom", .6)]
    env = [(0, .10), (S[4] - .3, .05), (S[4] + .3, .45), (E[4], .4), (E[4] + .5, .04), (w(5, 4), .4), (S[8], .4), (S[9], .3), (w(9, 3), .3), (w(9, 4), .05), (S[10], .25), (dur, .1)]
    return film, voice, fx, env

if __name__ == "__main__":
    film, voice, fx, env = build()
    if sys.argv[1] == "stills":
        ts = [float(x) for x in sys.argv[3:]] or [s.a + f * (min(s.b, film.dur) - s.a) for s in film.shots for f in (0.25, 0.8)]
        ims = [cv2.resize(film.frame(t), (270, 480), interpolation=cv2.INTER_AREA) for t in ts]
        for t, im in zip(ts, ims): cv2.putText(im, f"{t:.1f}", (6, 472), 0, .6, (0, 255, 255), 2)
        while len(ims) % 8: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(sys.argv[2], np.vstack([np.hstack(ims[i:i + 8]) for i in range(0, len(ims), 8)])); print("dur", film.dur, "shots", len(film.shots))
    else:
        a = sys.argv[1] + ".wav"
        c.soundtrack(a, film.dur, voice, fx, os.path.join(c.HERE, "../audio/thunder-of-the-gods_inst.mp3"), 0.0, env)
        c.render(film, sys.argv[1], a); os.remove(a); print(sys.argv[1], round(film.dur, 1))
