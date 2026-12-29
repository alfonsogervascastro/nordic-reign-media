"""Hild and the battle that starts again every day (Prose Edda, Skaldskaparmal 62 in the numbering of voluspa.org; Hjadningavig). Checked 29 Dec 2026.
Hedinn took Hild, Hogni's daughter; Hogni caught up with him on Hoy, in Orkney. Hedinn offers peace and gold; Hogni has already drawn Dainsleif, which must kill each time it is bared.
They fight all day. At night Hild wakes the dead. The fallen, weapons and shields turn to stone, and at dawn they rise. So until Ragnarok. No numbers in the text, none here."""
from battle import *
import battle as B
RED, BLUE, GREEN = (206, 66, 48), (92, 140, 214), (120, 226, 160)
T = dict(took=2.4, gold=4.6, fight=7.2, night=10.0, dawn=13.0, ever=15.2)
DAYS = [(7.2, 5.8), (13.0, 2.9), (15.9, 1.7), (17.6, 1.1), (18.7, .8), (19.5, .7), (20.2, .7), (20.9, .7)]      # start, length
def day(t):
    i = max([k for k, d in enumerate(DAYS) if t >= d[0]], default=-1)
    return (0, 0.0) if i < 0 else (i + 1, min(1.0, (t - DAYS[i][0]) / DAYS[i][1]))
def shore(x, y): return np.hypot((x - 750) / 560, (y - 760) / 400)
class Host(Army):
    """Charges at dawn, falls during the day, the living go back to the ships at dusk, and the dead get up before the next dawn."""
    def __init__(s, n, col, side, seed):
        super().__init__(n, col, [(-5, 0, 0, 300, 430)], lambda u, v: u * 0, None, seed, size=6.5); s.side = side; r = np.random.default_rng(seed + 50); s.kill = np.clip(.14 + s.u * .30 + r.random(s.n) * .22, 0, .62); s.kill[r.random(s.n) < .15] = 9
        s.sc = r.normal(0, 9, (s.n, 2)); s.die[:] = -99
    def dead(s, p):
        x, y = 750 + s.side * (12 + s.u * 230), 760 + (s.v - .5) * 430; wake = .70 + .20 * np.hypot(x - 750, y - 760) / 330; return (p > s.kill) & (p < wake), wake
    def at(s, t):
        d, p = day(t); land = ss(-1.5, 1.8, t - s.u * .8); far = 300 - 90 * ss(4.8, 6.6, t)
        if d == 0: gap = 460 * (1 - land) + far * land
        else:
            home = 210; gap = home * (1 - ss(0, .12, p)) + home * ss(.62, .72, p); isd = p > s.kill; back = ss(0, .10, p - s.dead(p)[1]); gap = np.where(isd, home * back, gap)
        sc = s.sc * (ss(0, .1, p - s.kill) if d else 0)[..., None] if d else 0 * s.sc
        push = 0 if d == 0 else 16 * np.sin(p * 40 + s.v * 7) * (p > .12) * (p < .62) * (p < s.kill)
        return 750 + s.side * (12 + gap + s.u * 230) + s.j[:, 0] + sc[:, 0] + push, 760 + (s.v - .5) * 430 + s.j[:, 1] + sc[:, 1] + 1.3 * np.sin(t * 9 + s.ph)
dark = lambda t: float(ss(.58, .70, day(t)[1]) * ss(1.0, .92, day(t)[1])) if day(t)[0] else 0.0

class Hild(Scene):
    title = "THE BATTLE THAT NEVER ENDS"; title_size = 50; dur = 21.6; source = "Snorri Sturluson, Prose Edda: Skáldskaparmál"; music = ("nine-days-below.mp3", 20); grade = (1.02, 1, .96); embers = (99, 100)
    steps = [(0, "Two kings, one island", "Hogni has chased Hedinn|all the way to Orkney."), (T["took"], "Hedinn took his daughter", "Her name is Hild."), (T["gold"], "Hedinn offers gold for peace", "Too late. Hogni has drawn a sword|that must kill every time."),
             (T["fight"], "They fight all day", "The fallen turn to stone."), (T["night"], "At night, Hild wakes them", "She walks among the dead|and uses her magic."), (T["dawn"], "At dawn, they all rise", "And the battle starts again."), (T["ever"], "Every single day", "Until Ragnarök.")]
    cam = [(0, 750, 760, .84), (2.4, 750, 760, .90), (3.2, 960, 740, 1.7), (4.4, 960, 740, 1.8), (5.2, 750, 760, 1.75), (7.0, 750, 760, 1.85), (8.0, 750, 760, 1.05), (9.8, 750, 760, 1.12), (10.8, 750, 760, 1.6), (12.6, 750, 760, 1.35), (13.6, 750, 760, 1.05), (21.6, 750, 760, .82)]
    shake = [(7.9, 6), (13.3, 5), (16.1, 4)]
    fx = [(0, "deep", .7), (.2, "splash", .6), (2.4, "boom", .6), (4.6, "tension", .7), (6.3, "clang", .6), (7.2, "rumble", .8), (7.9, "boom", 1.0)] + [(8.0 + i * .17, "clang", .14 + .1 * (i % 3)) for i in range(11)] + [(10.0, "deep", 1.0), (10.4, "hiss", .3), (11.6, "tension", .9), (12.6, "whoosh", .7), (13.0, "boom", .9)] + \
         [(13.4 + i * .16, "clang", .14 + .1 * (i % 3)) for i in range(8)] + [(d + l * .12, "boom", .9) for d, l in DAYS[2:]] + [(d + l * (.2 + .1 * i), "clang", .2) for d, l in DAYS[2:] for i in range(4)] + [(d + l * .75, "whoosh", .5) for d, l in DAYS[1:]]
    def __init__(s):
        s.armies = [Host(4600, RED, -1, 2), Host(4600, BLUE, 1, 3)]
        s.hogni = hero((150, 40, 34), (206, 172, 84), "sword", blade=(235, 246, 255), seed=1); s.hedinn = hero((48, 84, 160), (190, 196, 206), "sword", seed=2); s.hild = hero((36, 116, 84), (232, 206, 120), None, seed=3); s.ship = longship((206, 70, 52)); s.ship2 = longship((86, 128, 200))
    def ground(s):
        h, fine, lit = relief(31, 240, 5); d = shore(xx, yy) - 1 + .16 * (h - .5) + .05 * (fine - .5); land = ss(.012, -.012, d)[..., None]
        g = np.array([86, 108, 62], np.float32) * (1 - ss(.42, .6, h)[..., None]) + np.array([122, 112, 74], np.float32) * ss(.42, .6, h)[..., None]; g += (fine[..., None] - .5) * 60; rock = ss(.60, .68, h + .2 * (fine - .5))[..., None]; g = g * (1 - rock) + np.array([112, 108, 104], np.float32) * rock
        g *= lit; sand = np.exp(-((d + .03) / .032) ** 2)[..., None] * .8; g = g * (1 - sand) + np.array([196, 178, 136], np.float32) * lit * sand; deep = ss(0, .32, d)[..., None]
        w = (np.array([66, 128, 138], np.float32) * (1 - deep) + np.array([20, 56, 84], np.float32) * deep) * (.8 + .45 * noise(N, 40, 35, 3)[..., None]); g = g * land + w * (1 - land); foam = np.exp(-((d - .015) / .010) ** 2)[..., None] * .7
        return np.clip(g * (1 - foam) + 232 * foam, 0, 255).astype(np.uint8)
    def world(s, fr, t, cam, warp): return fr
    def alive(s, a, i, t, gi): d, p = day(t); return ~a.dead(p)[0] if d else np.ones(a.n, bool)
    def corpse(s, a, t): return np.repeat(a.col.mean(1, keepdims=True), 3, 1) * .35 + np.array([92, 92, 96], np.float32) * (.5 + a.sc[:, :1] / 40)
    def frame_night(s, fr, t, cam):
        k = dark(t)
        if k > 0:
            fr *= 1 - k * np.array([.76, .66, .42]); d, p = day(t); r = 330 * np.clip((p - .70) / .20, 0, 1)
            if 0 < r:                                                                       # ring of light that wakes them
                X, Y = scr(cam, 750, 760); lay = np.zeros((H // 4, W // 4), np.float32); cv2.circle(lay, (int(X / 4), int(Y / 4)), int(r * cam[2] / 4), 1.0, max(2, int(9 * cam[2] / 4)), cv2.LINE_AA)
                fr += cv2.resize(cv2.GaussianBlur(lay, (0, 0), 5) * 1.6 + lay * .35, (W, H))[..., None] * np.array([90, 230, 150]) * k
            X, Y = scr(cam, *s.where(t)); g = np.exp(-(((np.arange(W) - X) / (120 * cam[2])) ** 2)[None] - (((np.arange(H) - Y) / (120 * cam[2])) ** 2)[:, None])[..., None]; fr += g * np.array([60, 170, 110]) * k
    def where(s, t):
        d, p = day(t); base = keys([(-1, 1290, 760), (1.6, 1000, 640), (4.6, 1000, 640), (5.4, 900, 640), (7.4, 1010, 560), (10.0, 860, 640), (10.9, 750, 740)], t)
        return base if d < 2 else np.array([750 + 90 * np.sin(p * 6.28), 560 + 200 * float(ss(.6, .72, p) * ss(1, .9, p))])
    def kings(s, t):
        d, p = day(t); a = keys([(-1, 300, 760), (1.8, 480, 760), (4.8, 480, 760), (5.8, 715, 760), (7.2, 712, 760)], t)[0] if d < 1 else 712 - 190 * float(ss(.62, .72, p) * ss(1.0, .92, p)); return a, 1500 - a
    def above(s, fr, t, cam):
        c = cam[2]
        for i, y in enumerate(np.linspace(520, 1000, 9)):
            for sd, pic in ((-1, s.ship), (1, s.ship2)): x = 750 + sd * (545 * np.sqrt(max(.05, 1 - ((y - 760) / 420) ** 2)) + 34 + 220 * float(ss(1.2, -1.2, t - .1 * i))); paste(fr, pic, *scr(cam, x, y), 0 if sd < 0 else 180, c * 1.5, high=3)
        a, b = s.kings(t); d, p = day(t); f = 11 * np.sin(t * 15) * (d > 0) * (.1 < p < .62)
        paste(fr, s.hogni, *scr(cam, a, 760), f, c * 1.25, high=5); paste(fr, s.hedinn, *scr(cam, b, 760), 180 + f, c * 1.25, high=5); s.frame_night(fr, t, cam); x, y = s.where(t); paste(fr, s.hild, *scr(cam, x, y), 180 if t < 7 else 90 + 40 * np.sin(t), c * 1.15, high=5)
        if 5.3 < t < 7.1:                                                                     # Dainsleif catches the light
            X, Y = scr(cam, a + 56, 773); k = float(ss(6.0, 6.3, t) * ss(7.1, 6.6, t)); L = int(150 * k); [cv2.line(fr, (int(X - L * dx), int(Y - L * dy)), (int(X + L * dx), int(Y + L * dy)), (255, 255, 255), 3, cv2.LINE_AA) for dx, dy in ((1, 0), (0, 1), (.4, .4), (.4, -.4))] if L > 4 else None
            for i in range(9): u, v = scr(cam, b - 34 - (i % 3) * 9, 812 + (i // 3) * 9); cv2.circle(fr, (int(u), int(v)), int(5 * c), (244, 200, 84), -1, cv2.LINE_AA)
    def heat(s, t, h):
        d, p = day(t)
        if d and .1 < p < .62: r = np.random.default_rng(int(t * FPS)); g = np.zeros_like(h); np.add.at(g, ((r.uniform(550, 970, 60) * G / WS).astype(int), (r.normal(750, 16, 60) * G / WS).astype(int)), r.random(60) * 4); h += cv2.GaussianBlur(g, (0, 0), 1.4)
    def clear(s, t):
        a, b = s.kings(t); x, y = s.where(t); d, p = day(t); return [(a, 760, 46), (b, 760, 46), (x, y, 36)]
    def cells(s, t):
        d, p = day(t); return [("HOGNI", RED, "THE FATHER", 1), ("DAY", GOLD, str(max(1, d)), 1), ("HEDINN", BLUE, "THE KIDNAPPER", ss(.2, .5, t) if t < 1 else 1)]
    def labels(s, t):
        a, b = s.kings(t); x, y = s.where(t); f = lambda p, q: float(ss(p, p + .3, t) * ss(q + .2, q, t))
        return [("HOGNI", a, 712, (240, 120, 104), 0, f(.6, 7.4)), ("HEDINN", b, 712, (150, 190, 250), 0, f(.6, 7.4)), ("HILD", x, y - 46, GREEN, 0, max(f(2.4, 5.0), f(10.0, 12.8))), ("DÁINSLEIF", a + 30, 812, (235, 246, 255), 0, f(6.0, 7.1))]
def scene(): return Hild()
