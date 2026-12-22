"""The Norse Saga Ep. 17 (Fimbulwinter) in the CINE look, paintings only. Source: Gylfaginning 51.
    NR_ASR=<Parakeet model>/ python3 cine_ep17.py stills sheet.jpg   |   python3 cine_ep17.py out.mp4"""
import numpy as np, cv2
import cine as c
from cine import Shot, W, H, flutter, push, sea, specks, flash, firelight, ease, out

LINES = [
    ("One day, the wolf|catches the sun.", None, 0.75),
    ("This is episode 17.|On Saturday, the giants march.", None, 0.40),
    ("First comes Fimbulwinter.|Three winters, and no summer between them.", "First comes Fimbul-winter. Three winters, and no summer between them.", 0.35),
    ("Snow drives in|from every side.", None, 0.40),
    ("Brothers kill each other for greed.|No father spares his son.", None, 0.45),
    ("Then one wolf swallows the sun,|and the other takes the moon.", None, 0.45),
    ("The stars vanish.|The mountains fall.", None, 0.40),
    ("Every chain breaks,|and Fenrir runs free.", "Every chain breaks, and Fenreer runs free.", 0.55),
    ("The last winter is coming.|Who do you want by your fire?", None, 0.50),
    ("On Saturday,|the giants march. Follow to see who falls.", None, 0.0),
]

INK, PAPER = (6, 9, 18), (112, 138, 178)

def ball(im, x, y, r, col, free=None, halo=.5, wide=70):
    """A sun or a moon painted into a picture; `free` = mask of the places where it may show."""
    disc = np.zeros(im.shape[:2], np.uint8); cv2.circle(disc, (x, y), r, 255, -1, cv2.LINE_AA)
    a = cv2.max(disc, cv2.convertScaleAbs(cv2.GaussianBlur(disc, (0, 0), wide), alpha=halo)) / 255.0
    if free is not None: a = a * (cv2.GaussianBlur(free, (0, 0), .8) / 255.0)
    a = a[..., None]; return np.clip(im * (1 - a) + np.array(col[::-1]) * a, 0, 255).astype(np.uint8)

PAD = 300                                                                             # extra paper in front of the wolf, so that the whole sun fits
def jaws(paper, col=None, halo=.5):
    """Pogany's wolf with a sun or moon behind the open jaws. The snout is open line work, so it is closed by hand."""
    im = cv2.copyMakeBorder(c.engraving("pogany_children_of_loki_1920", INK, paper, edge=34), 0, 0, PAD, 0, cv2.BORDER_CONSTANT, value=paper[::-1])
    if col is None: return im
    g = cv2.threshold(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), sum(paper) // 4, 255, cv2.THRESH_BINARY)[1]
    cv2.floodFill(g, np.zeros((g.shape[0] + 2, g.shape[1] + 2), np.uint8), (100, 380), 128)
    cv2.fillPoly(g, [np.array([PAD, 0]) + np.array([(150, 474), (240, 410), (326, 352), (520, 330), (520, 600), (330, 545), (285, 500), (175, 492)])], 0)
    return ball(im, PAD + 225, 505, 185, col, (g == 128).astype(np.uint8) * 255, halo)

def stars(n=190, seed=5, start=0.15, dur=1.2):
    """Stars that go out one by one."""
    P = np.random.default_rng(seed).random((n, 4))
    def d(f, t, k, cam):
        lay = np.zeros((H // 2, W // 2, 3), np.uint8)
        for x, y, s, q in P:
            b = 255 * (.35 + .65 * s) * min(1, max(0, (start + q * dur - t) / .12))
            if b > 2: cv2.circle(lay, (int(x * W / 2), int((y ** 1.2) * H * .27)), 1 if s < .85 else 2, (b, b * .95, b * .85), -1, cv2.LINE_AA)
        return cv2.add(f, cv2.addWeighted(cv2.resize(lay, (W, H)), 1, cv2.resize(cv2.GaussianBlur(lay, (0, 0), 3), (W, H)), 1.2, 0))
    return d

def toned(name, dark, light):
    x = (np.arange(256, dtype=np.float32) / 255)[:, None]; lut = np.clip(np.array(dark[::-1]) * (1 - x) + np.array(light[::-1]) * x ** 1.15, 0, 255).astype(np.uint8)
    return cv2.LUT(cv2.cvtColor(cv2.cvtColor(c.load(name), cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR), lut[None])

def pictures():
    bauer = c.border(c.painting("bauer_tyr_fenrir_1911")[:2235], 24)
    amber = cv2.multiply(bauer, np.array([.55, .80, 1.0, 0]).reshape(4, 1), dtype=cv2.CV_8U)
    return dict(sun=jaws((196, 128, 62), (255, 240, 196), .75), gone=jaws((44, 56, 88)), skygone=cv2.multiply(bauer, np.array([.52, .36, .27, 0]).reshape(4, 1), dtype=cv2.CV_8U), moon=cv2.flip(jaws(PAPER, (246, 232, 206), .45), 1), wolf=bauer, sky=ball(amber, 1330, 900, 190, (255, 238, 190), halo=.8, wide=150),
                odin=c.painting("rosen_odin_wanderer_1886"), thor=c.painting("winge_thor_giants_1872"), sea=c.painting("rasmussen_greenland_1875"), leif=c.painting("krohg_leiv_1893"), hervor=c.painting("arbo_hervor_1880"),
                mount=c.engraving("rackham_mighty_swing_1901", (10, 16, 30), (182, 204, 230), edge=34), chain=toned("winge_loki_sigyn_1863", (8, 16, 34), (176, 206, 226)), hearth=toned("winge_loki_sigyn_1863", (24, 10, 6), (255, 206, 150)), fire=c.painting("doepler_ragnarok_1905"))

def build():
    S, E, w, disp, caps, voice, dur = c.timeline(LINES); L = []; add = lambda *a, **k: L.append(Shot(*a, **k))
    blow = lambda n=220, v=300, x=-420, s=7: specks(n, s, (228, 220, 208), v, x, 3.0, .95); COLD = (.74, .86, 1.0); NIGHT = (.26, .36, .62)
    bite = w(0, 6) + .20
    lunge = push(PAD + 300, 480, 260, 160, -34, 8, lambda t: ease(min(1, max(0, (t - bite + .35) / .3))))
    add(0, bite, "sun", (PAD + 420, 600, 745), (PAD + 270, 500, 560), [lunge], [specks(60)]); add(bite, S[1], "gone", (PAD + 270, 500, 560), (PAD + 290, 490, 520), [lambda X, Y, t: lunge(X, Y, 99)], [specks(40, col=(160, 130, 110)), flash(0, (120, 200, 255), .6, .3, False)], [(0, 44)], out)
    x = w(1, 4); add(S[1], x, "odin", (790, 900, 1100), (760, 720, 760), [], [blow(120)], tint=COLD)
    add(x, S[2], "thor", (700, 760, 900), (1010, 1330, 520), [], [specks(110)], [(w(1, 6) - x, 24), (w(1, 7) - x, 34)], ease)
    x = w(2, 3); add(S[2], x, "sea", (1180, 760, 700), (1080, 800, 880), [sea(1050)], [blow()], tint=COLD); add(x, S[3], "sea", (700, 860, 420), (980, 860, 900), [sea(1050)], [blow(300, 340)], tint=COLD)
    add(S[3], S[4], "leif", (1500, 1000, 1100), (1640, 900, 640), [], [blow(420, 260, -900, 3), blow(260, 420, -1300, 9)], tint=COLD, curve=out)
    x = w(4, 6); add(S[4], x, "hervor", (560, 1180, 660), (760, 1010, 520), [], [blow(90)], [(0, 14)], out); add(x, S[5], "hervor", (1290, 700, 560), (980, 930, 640), [flutter(1330, 760, 160, 200, 4, 90, 2.4)], [blow(90)])
    x = w(5, 6); b = w(5, 5) + .15 - S[5]; add(S[5], S[5] + b, "sky", (1180, 1300, 1200), (1330, 1230, 930), [], [specks(60)]); add(S[5] + b, x, "skygone", (1330, 1230, 930), (1330, 1240, 900), [], [flash(0, (120, 200, 255), .5, .3, False)], [(0, 30)], out)
    q = w(5, 10) - x; add(x, S[6], "moon", (2400 - 560, 520, 760), (2400 - 380, 420, 430), [], [blow(60, 120, 60), flash(q, (120, 90, 60), .5, .4, False)], [(q, 34)], out)
    x = w(6, 3); add(S[6], x, "sea", (1250, 700, 900), (1250, 620, 800), [sea(1050)], [stars(dur=max(.5, x - S[6] - .35))], tint=NIGHT)
    add(x, S[7], "mount", (900, 560, 700), (900, 840, 980), [], [specks(110, col=(150, 160, 170), vy=520)], [(i * .15, 52 - 2 * i) for i in range(10)])
    x = w(7, 3); q = w(7, 2) - S[7]; add(S[7], x, "chain", (560, 1660, 420), (500, 1700, 330), [], [specks(40), flash(q, peak=.6)], [(q, 44)], out)
    add(x, S[8], "wolf", (1300, 1640, 1100), (1500, 1610, 430), [], [blow(110, 200)], [(w(7, 4) - x, 26)], out)
    add(S[8], S[9], "hearth", (820, 640, 760), (790, 420, 480), [flutter(480, 900, 200, 420, 7, 300, 1.6)], [firelight(700, 1000), specks(50)])
    add(S[9], dur + .1, "fire", (1080, 640, 640), (1080, 860, 1000), [flutter(1080, 250, 1100, 420, 12, 230, 5)], [specks(120, 9, (90, 170, 255), -260, 60, 2.4, .9)])
    film = c.Film("THE NORSE SAGA", "EP. 17", pictures(), L, caps, (S[1], disp[0], 3), (S[9], [("On Saturday,", False), ("the giants march.", False), ("Follow to see", True), ("who falls.", True)]), dur)
    fx = [(max(0, bite - 1.5), "deep", .7), (bite, "snap", .5), (bite, "boom", 1.0), (bite, "thunder", .55), (w(1, 4), "whoosh", .4), (w(1, 6), "deep", .6), (w(1, 7), "boom", .5), (S[2], "whoosh", .5), (S[3], "whoosh", .7), (S[4], "clang", .6), (w(4, 3), "clang", .35), (w(4, 6), "deep", .6),
          (S[5] + b, "boom", .9), (w(5, 6), "whoosh", .5), (w(5, 10), "boom", .7), (S[6], "hiss", .25), (w(6, 3), "rumble", 1), (w(6, 5), "boom", .8), (w(7, 2), "snap", .8), (w(7, 2), "clang", .7), (w(7, 4), "boom", .8), (S[8], "deep", .6), (S[9], "whoosh", .5)]
    env = [(0, .28), (bite, .30), (bite + .1, .05), (S[1], .14), (S[2], .30), (S[3], .55), (S[4], .30), (S[4] + .3, .10), (S[5], .25), (S[6], .14), (S[7], .10), (S[8], .22), (S[9] - .5, .40), (dur, .30)]
    return film, voice, fx, env, "before-the-end-begins.mp3", 0.0

if __name__ == "__main__": c.main(build)
