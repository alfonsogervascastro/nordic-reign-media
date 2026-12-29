"""The siege of Paris, 885-886, with the numbers of Abbo, a monk who was inside (Bella Parisiacae urbis): 700 ships, 40,000 Vikings, 200 men-at-arms.
Historians think he exaggerates, and the video says so. Two bridges, fire ships (Jan 886), bridge washed away and 12 men cut off (6 Feb 886), Charles the Fat (Oct 886),
700 pounds of silver, ships dragged overland. Checked 29 Dec 2026. All 700 ships are really drawn."""
from battle import *
import battle as B
RED, BLUE = (206, 66, 48), (96, 142, 214)
river = lambda x: 750 + 30 * np.sin((x - 800) / 260)
halfw = lambda x: 92 + 78 * np.exp(-((x - 800) / 250) ** 2)
isl = lambda x, y: ((x - 800) / 232) ** 2 + ((y - 752) / 84) ** 2                      # < 1 is the island
T = dict(block=3.0, count=5.2, fire=7.6, flood=10.2, king=13.2, pay=15.4, drag=17.4)
bump = lambda x: ss(430, 600, x) * ss(1190, 1010, x)

class Fleet(Army):
    """Ships in a queue on the river; at the end the queue leaves the water, goes round the city and comes back to it."""
    def __init__(s, n, seed):
        super().__init__(n, (255, 255, 255), [(-9, 0, 0, 1, 1)], lambda u, v: u * 0, None, seed, size=19, pic=longship())
        r = np.random.default_rng(seed); k = int(np.ceil(n / 17)); s.u = np.repeat(np.arange(k), 17)[:n] * 17.5 + r.normal(0, 2, n); s.v = np.tile(np.arange(17), k)[:n] / 16 * 2 - 1; s.n = n
        s.col = 200 * r.uniform(.8, 1.15, (n, 1)) * np.ones((1, 3)); s.ph = r.random(n) * 6.28; s.die = np.full(n, 99.)
    def along(s, t):
        x = keys([(-1, 400), (2.8, 535), (T["drag"], 535), (20.6, 1340)], t)[0] - s.u; return np.where(x > -400, x, -400)
    def at(s, t):
        x = s.along(t); b = bump(x) * ss(T["drag"] - .1, T["drag"] + .1, t); w = (halfw(x) - 13) * (1 - .5 * b)
        return x, river(x) + s.v * w - 340 * b + 1.5 * np.sin(t * 3 + s.ph)
    def heading(s, t):
        x = s.along(t); f = lambda q: river(q) - 340 * bump(q) * (t > T["drag"]); return np.degrees(np.arctan2(f(x + 10) - f(x - 10), 20))

class Paris(Scene):
    title = "THE SIEGE OF PARIS"; title_size = 62; dur = 20.8; source = "Abbo of Saint-Germain, who was there. Soldiers not to scale."; music = ("chains-beneath-the-mountain_inst.mp3", 20); grade = (1, 1, 1.02); embers = (99, 100)
    steps = [(0, "700 ships come for Paris", "November 885.|A monk inside the city counted them."), (T["block"], "The city is an island", "Two bridges close the river.|Count Odo will not open them."),
             (T["count"], "200 men against 40,000", "That is the monk's count.|Historians think he exaggerates."), (T["fire"], "Three burning ships", "They sink|before the bridge catches fire."),
             (T["flood"], "The river breaks a bridge", "Twelve men are cut off in its tower.|They refuse to surrender."), (T["king"], "The emperor arrives", "It took him almost a year.|He does not attack."),
             (T["pay"], "He pays them to leave", "700 pounds of silver."), (T["drag"], "Paris still says no", "So the Vikings drag their ships|around the city, over land.")]
    cam = [(0, 600, 750, .90), (2.8, 640, 750, .98), (4.4, 800, 750, 1.55), (5.4, 800, 730, 1.45), (7.2, 760, 680, 1.15), (8.2, 760, 690, 1.7), (9.8, 770, 690, 1.7), (10.8, 770, 850, 1.9), (12.9, 770, 860, 2.0), (14.2, 850, 600, .95), (17.2, 820, 620, .95), (20.8, 790, 640, .86)]
    shake = [(5.4, 3), (9.2, 4), (10.4, 6), (12.4, 4)]
    fx = [(0, "deep", .7), (.2, "splash", .4), (1.6, "splash", .4), (3, "boom", .7), (5.2, "tension", .7), (5.6, "arrow", .5), (5.9, "arrow", .5), (6.2, "clang", .3), (6.5, "crack", .6), (6.9, "arrow", .5), (7.6, "whoosh", .8), (7.9, "rumble", .8), (9.1, "hiss", .9), (9.2, "splash", .8),
          (10.2, "rumble", 1.0), (10.5, "crack", 1.0), (10.7, "splash", 1.0), (11.8, "clang", .4), (12.1, "clang", .4), (12.4, "boom", .7), (13.2, "boom", .8), (13.4, "deep", .8), (15.4, "clang", .4), (17.4, "boom", .8), (17.6, "rumble", .7), (19.2, "rumble", .5)]
    def __init__(s):
        s.fleet = Fleet(700, 2); far = lambda t0, p: (lambda u, v, r: np.where(r.random(len(u)) < p, t0 + r.random(len(u)) * 3, 99))
        s.armies = [s.fleet,
            Army(5200, RED, [(2.8, 330, 610, 40, 20), (5.6, 740, 440, 560, 170), (14, 660, 440, 560, 170), (16.8, 660, 440, 560, 170), (18.6, 660, 250, 640, 130)], lambda u, v: (1 - u) * .8, far(5.6, .07), 3),
            Army(1500, RED, [(3.2, 330, 890, 40, 20), (6.2, 560, 1010, 300, 150), (10.8, 560, 1010, 300, 150), (12.2, 700, 1000, 250, 150), (17, 600, 1050, 250, 150)], lambda u, v: (1 - u) * .5, far(11.4, .06), 4),
            Army(150, BLUE, [(-1, 800, 752, 330, 60), (4.8, 800, 752, 330, 60), (5.8, 800, 705, 330, 26)], lambda u, v: u * 0, None, 5, size=7, wob=2),
            Army(38, BLUE, [(-1, 850, 600, 34, 96)], lambda u, v: u * 0, None, 6, size=8, wob=1),
            Army(12, BLUE, [(-1, 770, 958, 42, 34)], lambda u, v: u * 0, lambda u, v, r: 11.7 + np.arange(len(u)) * .09, 7, size=9, wob=1),
            Army(5600, (222, 186, 84), [(12.9, 1640, 330, 300, 380), (15, 1205, 380, 280, 400)], lambda u, v: u * .4, None, 8)]
        a = s.armies[5]; a.u, a.v = np.tile([.12, .38, .62, .88], 3), np.repeat([.1, .5, .9], 4); a.n = 12; a.j = np.zeros((12, 2)); a.ph = np.arange(12.); a.lag = np.zeros(12); a.die = 11.7 + np.arange(12) * .09; a.col = np.tile(np.array([BLUE], np.float32), (12, 1))
        s.charles = hero((92, 40, 120), (240, 200, 90), "sword", seed=2); s.odo = hero((60, 96, 170), (190, 196, 206), "axe", seed=3); s.sig = hero((150, 44, 36), (150, 150, 158), "axe", seed=4)
        s.tower, s.span = s.make_tower(), s.make_bridge(); s.ship = longship()
    def make_tower(s):
        p = Pic(70, 70); p.poly([(-24, -24), (24, -24), (24, 24), (-24, 24)], (84, 80, 76)); p.poly([(-24, -24), (24, -24), (18, -18), (-18, 18), (-24, 24)], (160, 154, 144)); p.poly([(-18, -18), (18, -18), (18, 18), (-18, 18)], (112, 92, 68))
        for v in np.arange(-17, 18, 4.4): p.line([(-18, v), (18, v)], (84, 66, 46), .8)
        for v in np.arange(-21, 22, 8.4):
            for a, b in ((v, -21), (v, 21), (-21, v), (21, v)): p.poly([(a - 2.6, b - 2.6), (a + 2.6, b - 2.6), (a + 2.6, b + 2.6), (a - 2.6, b + 2.6)], (190, 184, 172))
        return p.done()
    def make_bridge(s):
        p = Pic(130, 40); p.poly([(-60, -9), (60, -9), (60, 9), (-60, 9)], (104, 74, 46)); r = np.random.default_rng(1)
        for x in np.arange(-59, 60, 3.4): p.line([(x, -9), (x, 9)], np.array([140, 102, 64]) * r.uniform(.7, 1.15), 2)
        for q in (-9, 9): p.line([(-60, q), (60, q)], (72, 48, 28), 2.2)
        return p.done()
    def ground(s):
        h, fine, lit = relief(21, 120, 4); g = np.array([112, 112, 72], np.float32) * (1 - ss(.45, .6, h)[..., None]) + np.array([146, 128, 88], np.float32) * ss(.45, .6, h)[..., None]
        cell = (np.floor((xx + 60 * h) / 74) * 7 + np.floor((yy + 50 * h) / 58) * 13).astype(int) % 5; g = g * np.array([.82, .95, 1.05, 1.14, .9], np.float32)[cell][..., None]                 # fields
        g += (np.sin((xx * .6 + yy) * 1.1) * (cell % 2 == 0) * 7)[..., None]; snow = ss(.50, .66, fine * .5 + h * .5)[..., None] * .75; g = (g * (1 - snow) + np.array([214, 220, 228], np.float32) * snow) * lit
        d = np.abs(yy - river(xx)) - halfw(xx) + 14 * (fine - .5); w = ss(5, -5, d)[..., None]; deep = ss(0, -70, d)[..., None]
        wat = (np.array([88, 118, 116], np.float32) * (1 - deep) + np.array([38, 72, 88], np.float32) * deep) * (.82 + .4 * cv2.resize(noise(400, 6, 23, 4), (N, N))[..., None]); bank = np.exp(-((d - 6) / 7) ** 2)[..., None] * .5
        g = g * (1 - bank) + np.array([88, 72, 50], np.float32) * bank; g = g * (1 - w) + wat * w; k = ss(1.06, 1.0, isl(xx, yy) + .04 * (fine - .5))[..., None]; g = g * (1 - k) + np.array([124, 108, 82], np.float32) * lit * k
        im = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)); dr = ImageDraw.Draw(im); r = np.random.default_rng(9); X = lambda *p: [(a * TX, b * TX) for a, b in p]
        for q, c in ((1.0, (60, 56, 54)), (.965, (176, 168, 156)), (.93, (104, 98, 92))): dr.line(X(*[(800 + 228 * q * np.cos(a), 752 + 80 * q * np.sin(a)) for a in np.linspace(0, 6.3, 120)]), fill=c, width=7 if q == 1 else 5)
        def house(x, y, w, l, v, c):
            for o, f in ((4, 0), (0, 1)):
                e = [(-l, -w), (l, -w), (l, w), (-l, w)]; R_ = lambda a, b: (x + o + a * np.cos(v) - b * np.sin(v), y + o + a * np.sin(v) + b * np.cos(v))
                if not f: dr.polygon(X(*[R_(*p) for p in e]), fill=(38, 34, 32)); continue
                dr.polygon(X(R_(-l, -w), R_(l, -w), R_(l, 0), R_(-l, 0)), fill=tuple(int(q * 1.12) for q in c)); dr.polygon(X(R_(-l, 0), R_(l, 0), R_(l, w), R_(-l, w)), fill=tuple(int(q * .72) for q in c)); dr.line(X(R_(-l, 0), R_(l, 0)), fill=tuple(int(q * 1.4) for q in c), width=2)
        pts = []
        while len(pts) < 125:
            x, y = r.uniform(590, 1010), r.uniform(682, 822)
            if isl(x, y) < .74 and np.hypot(x - 930, (y - 752) * 1.4) > 52 and all(np.hypot(x - a, (y - b) * 1.5) > 16.5 for a, b in pts): pts.append((x, y)); house(x, y, r.uniform(4.5, 6), r.uniform(6.5, 10), r.choice([0, 1.57]) + r.normal(0, .12), [(134, 92, 60), (118, 84, 60), (150, 112, 70), (126, 120, 112)][r.integers(4)])
        house(930, 752, 13, 36, 0, (150, 152, 160)); house(942, 752, 9, 24, 1.57, (150, 152, 160))                       # the cathedral
        for _ in range(900):                                                                     # woods
            x, y = r.uniform(0, 1500), r.uniform(0, 1500)
            if h[int(y * TX), int(x * TX)] < .47 and abs(y - river(x)) > halfw(x) + 60 and not (420 < x < 1420 and 180 < y < 560) and not (400 < x < 900 and 890 < y < 1120): q = r.uniform(6, 11); dr.ellipse(X((x - q + 4, y - q + 5), (x + q + 4, y + q + 5)), fill=(34, 36, 28)); c = r.uniform(.8, 1.2); dr.ellipse(X((x - q, y - q), (x + q, y + q)), fill=(int(62 * c), int(76 * c), int(50 * c))); dr.ellipse(X((x - q * .7, y - q * .8), (x + q * .2, y + q * .1)), fill=(int(92 * c), int(106 * c), int(74 * c)))
        return np.asarray(im)
    def below(s, fr, t, cam):
        c = cam[2]; paste(fr, s.span, *scr(cam, 850, 606), 90, c * 1.0, high=5); k = ss(T["flood"] + .2, T["flood"] + 1.6, t)
        if t < T["flood"] + .2: paste(fr, s.span, *scr(cam, 770, 884), 90, c * .95, high=5)
        else:
            for i, (dx, a) in enumerate(((-300, 60), (-420, -80), (-360, 130))):
                h0 = s.span.shape[1] // 3; q = s.span[:, i * h0:(i + 1) * h0]; x = 770 + dx * k; paste(fr, q, *scr(cam, x, 884 + (i - 1) * 38 * (1 - k) + (river(x) + halfw(x) * .5 - 884) * k), 90 + a * k, c * .95, 1 - .3 * k, 1 - float(ss(.6, 1, k)), high=2)
        paste(fr, s.tower, *scr(cam, 850, 540), 0, c * 1.05, high=12); paste(fr, s.tower, *scr(cam, 770, 960), 0, c * 1.05, high=12)
    def firepos(s, t):
        o = []
        for i, (y, st) in enumerate(((632, 9.1), (650, 9.3), (668, 9.0))):
            x = keys([(T["fire"] - .4, 480 - 40 * i), (st, 800 - 22 * i)], t)[0]; o.append((x, river(x) - 750 + y - 0 * i, float(ss(st, st + .7, t))))
        return o
    def heat(s, t, h):
        if T["fire"] - .4 < t < 10:
            r = np.random.default_rng(int(t * FPS)); g = np.zeros_like(h)
            for x, y, k in s.firepos(t):
                if k < 1: q = np.clip(np.stack([r.normal(y, 4, 90), r.normal(x, 12, 90)]) * G / WS, 0, G - 1).astype(int); np.add.at(g, (q[0], q[1]), r.random(90) * 2.4 * (1 - k))
            h += cv2.GaussianBlur(g, (0, 0), 1.3)
    def above(s, fr, t, cam):
        c = cam[2]
        if T["fire"] - .4 < t < 10:
            for x, y, k in s.firepos(t):
                if k < 1: paste(fr, s.ship, *scr(cam, x, y), 4, c * .95 * (1 - .15 * k), .6 * (1 - k), 1 - k, high=3)
                r = np.random.default_rng(int(x)); [cv2.circle(fr, tuple(int(v) for v in scr(cam, x - 20 * u + r.normal(0, 6), y - 60 * u + r.normal(0, 6))), int((5 + 16 * u) * c), (74, 70, 68), -1, cv2.LINE_AA) if 0 < k < 1 and u < k else None for u in r.random(7)]
        for t0, t1, x0, y0, x1, y1, n in ((5.5, 7.6, 760, 480, 850, 560, 26), (5.5, 7.6, 845, 570, 780, 470, 16), (11, 12.6, 640, 980, 765, 960, 14), (11, 12.2, 768, 955, 660, 980, 8)):     # arrows
            if t0 < t < t1:
                r = np.random.default_rng(n)
                for a, b, d, e in r.random((n, 4)):
                    u = ((t - t0) * 1.7 + a) % 1; p = np.array([x0 + (b - .5) * 190 + (x1 - x0 - (b - .5) * 150) * u, y0 + (d - .5) * 60 + (y1 - y0 - (d - .5) * 40) * u]); v = np.array([x1 - x0, y1 - y0]); v = v / np.hypot(*v) * 15
                    P, Q = scr(cam, *p), scr(cam, *(p - v)); cv2.line(fr, (int(P[0]), int(P[1])), (int(Q[0]), int(Q[1])), (240, 232, 214), 2, cv2.LINE_AA)
        paste(fr, s.odo, *scr(cam, 850, 540), -90, c * .8, high=5)
        if t > 3.6: x, y = keys([(3.6, 430, 600), (5.4, 725, 540), (13, 725, 540), (14, 640, 535)], t); paste(fr, s.sig, *scr(cam, x, y), 0, c * 1.1, high=5, alpha=float(ss(13.2, 12.8, t)))
        if t > 12.9: x, y = keys([(12.9, 1480, 420), (14.9, 1040, 420)], t); paste(fr, s.charles, *scr(cam, x, y), 180, c * 1.5, high=6)
        if T["pay"] < t < 17.6:                                                               # chests of silver change hands
            for i in range(7): k = float(ss(15.7 + i * .16, 16.7 + i * .16, t)); x, y = scr(cam, 1000 - 240 * k, 420 + (i - 3) * 9); r = int(6.5 * c); fr[int(y) - r:int(y) + r, int(x) - r:int(x) + r] = (92, 60, 34); cv2.circle(fr, (int(x), int(y)), int(r * .75), (222, 228, 238), -1, cv2.LINE_AA)
    def cells(s, t):
        date = [(0, "NOV 885"), (T["fire"], "JAN 886"), (T["flood"], "FEB 886"), (T["king"], "OCT 886"), (T["drag"], "887")]
        return [("SHIPS", RED, "700", 1), ("VIKINGS", RED, "40,000", ss(5.2, 5.5, t)), ("MEN-AT-ARMS", BLUE, "200", ss(5.2, 5.5, t)), ("DATE", GOLD, [v for q, v in date if t >= q][-1], 1)]
    def labels(s, t):
        f = lambda a, b: float(ss(a, a + .3, t) * ss(b + .2, b, t)); x, y = keys([(12.9, 1480, 420), (14.9, 1040, 420)], t)
        return [("PARIS", 800, 752, (240, 232, 214), 0, f(2.2, 5.0)), ("COUNT ODO", 850, 500, BLUE, 0, f(4.0, 10)), ("SIGFRED", 690, 586, (240, 120, 104), 0, f(5.4, 7.6)), ("TWELVE MEN", 770, 1006, BLUE, float(ss(12.6, 12.9, t)), f(10.8, 13)), ("CHARLES THE FAT", x, y - 56, GOLD, 0, f(13.6, 17.4))]
def scene(): return Paris()
