"""Ragnarok as Snorri tells it (Prose Edda, Gylfaginning 40, 51 and 53). Checked 29 Dec 2026.
540 doors x 800 einherjar = 432,000. He gives no other number: "all" the frost giants, "all" of Hel's people, Muspell's sons as a host.
Six gods have a named fight, in this order: Freyr-Surt, Tyr-Garm, Thor-serpent, Odin-Fenrir (then Vidar-Fenrir), Heimdall-Loki. Then Surt burns the world; Vidar lives on."""
from battle import *
import battle as B

def coast(y): return 1215 + 45 * np.sin(y / 130) + 24 * np.sin(y / 47 + 1)
def hall(g, x0=330, x1=1170, y0=60, y1=210):
    """Valhalla: a roof of shields and a row of doors with light behind them."""
    im = Image.fromarray(g); s = TX; sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).rectangle([x0 * s - 10, y0 * s, x1 * s + 26, y1 * s + 44], fill=190)
    im.paste((8, 9, 14), (0, 0), sh.filter(ImageFilter.GaussianBlur(12))); d = ImageDraw.Draw(im); mid = (y0 + y1) / 2
    for r, y in enumerate(np.arange(y0, y1 - 8, 11)):
        for x in np.arange(x0 + (r % 2) * 7, x1, 14):
            c = (1.12 if y < mid else 0.74) * R.uniform(0.82, 1.12); d.ellipse([(x - 8) * s, (y - 8) * s, (x + 8) * s, (y + 8) * s], fill=tuple(int(min(255, v * c)) for v in (176, 128, 52)), outline=(62, 40, 18), width=2)
            d.ellipse([(x - 2) * s, (y - 2) * s, (x + 2) * s, (y + 2) * s], fill=(236, 206, 140))
    d.rectangle([(x0 - 10) * s, (mid - 4) * s, (x1 + 10) * s, (mid + 4) * s], fill=(92, 58, 28)); d.rectangle([(x0 - 4) * s, (y1 - 6) * s, (x1 + 4) * s, (y1 + 26) * s], fill=(44, 29, 18))
    for x in np.arange(x0 + 12, x1 - 8, 24): d.rectangle([x * s, y1 * s, (x + 12) * s, (y1 + 26) * s], fill=(255, 206, 112))
    return np.asarray(im)

T = dict(sea=2.4, beasts=4.7, sky=6.7, freyr=8.7, tyr=10.5, thor=12.2, odin=14.1, loki=16.4, burn=18.2)
BURN0 = T["burn"] + .3
FIELD = np.hypot(gx - 750, (gy - 900) * .95) + (NZ - .5) * 520
rad = lambda t: -200 + 1500 * ss(BURN0 - .3, BURN0 + 2.6, t)
late = lambda t0, p: (lambda u, v, r: np.where(r.random(len(u)) < p, t0 + r.random(len(u)) * 9, 99))
# hero: colour of the name, picture arguments, path (t, x, y), angle path (t, deg), moment of death
HEROES = {
    "ODIN": ((255, 214, 110), dict(cloak=(42, 62, 116), helm=(238, 190, 72), weapon="spear"), [(-1, 696, 320), (2.2, 696, 745), (6.6, 696, 745), (8.6, 640, 470)], [(0, 90), (7, 90), (8.4, 180)], 14.9, 1.25),
    "THOR": ((255, 214, 110), dict(cloak=(150, 40, 34), helm=(150, 156, 166), weapon="hammer"), [(-1, 804, 320), (2.2, 804, 745), (6.6, 804, 745), (8.4, 1010, 790), (T["thor"] + .5, 1040, 800), (T["thor"] + .7, 1040, 800), (T["thor"] + 1.5, 985, 762)], [(0, 90), (7, 90), (8.4, 42)], T["thor"] + 1.35, 1.3),
    "FREYR": ((255, 214, 110), dict(cloak=(70, 122, 66), helm=(206, 160, 70), weapon="antler"), [(-1, 588, 320), (2.2, 588, 735), (6.6, 588, 735), (8.4, 750, 770)], [(0, 90)], T["freyr"] + 1.05, 1.15),
    "TYR": ((255, 214, 110), dict(cloak=(104, 72, 126), helm=(168, 172, 180), weapon="sword"), [(-1, 912, 320), (2.2, 912, 735), (6.6, 912, 735), (8.4, 960, 520)], [(0, 90), (7, 90), (8.4, 0)], T["tyr"] + 1.0, 1.15),
    "HEIMDALL": ((255, 214, 110), dict(cloak=(206, 204, 196), helm=(232, 196, 96), weapon="sword"), [(-1, 480, 320), (2.2, 480, 722), (6.6, 480, 722), (8.4, 505, 660)], [(0, 90), (7, 90), (8.4, 180)], T["loki"] + 1.0, 1.15),
    "VIDAR": ((255, 214, 110), dict(cloak=(74, 78, 74), helm=(142, 128, 104), weapon="sword"), [(-1, 1020, 320), (2.2, 1020, 722), (6.6, 1020, 722), (9, 1000, 700), (13.9, 760, 560), (14.95, 740, 540), (15.55, 566, 486), (17.8, 560, 492), (20.6, 750, 640)], [(0, 90), (13.5, 180), (18, 180), (20, 90)], 99, 1.15),
    "SURT": ((255, 122, 60), dict(cloak=(46, 22, 16), helm=(66, 34, 24), weapon="sword", skin=(90, 40, 24), blade=(255, 236, 170)), [(6.2, 750, 1500), (8.3, 750, 890), (18, 750, 890)], [(0, -90)], 99, 2.7),
    "LOKI": ((150, 224, 160), dict(cloak=(38, 92, 60), helm=(120, 88, 48), weapon="sword"), [(2.2, -60, 560), (4.8, 300, 640), (8.4, 405, 660)], [(0, 0)], T["loki"] + 1.0, 1.15),
    "HRYM": ((160, 210, 255), dict(cloak=(70, 112, 158), helm=(196, 220, 240), weapon="axe", skin=(150, 190, 220)), [(2.2, 1560, 600), (4.6, 1190, 600), (8.4, 1120, 600)], [(0, 180)], 99, 2.0)}
GIANT = hero((92, 138, 186), (214, 232, 246), "axe", skin=(150, 190, 222), seed=41)
MUSPELL = hero((150, 46, 18), (255, 170, 70), "sword", skin=(120, 50, 26), blade=(255, 232, 160), seed=42)
MONSTERS = {"FENRIR": T["odin"] + 1.75, "GARM": T["tyr"] + 1.0, "SERPENT": T["thor"] + .6}

class Ragnarok(Scene):
    title = "RAGNARÖK"; dur = 22.0; source = "Snorri Sturluson, Prose Edda: Gylfaginning 40, 51, 53"; music = ("thunder-of-the-gods_inst.mp3", 30)
    steps = [(0, "432,000 dead warriors", "march out of Odin's hall."), (T["sea"], "The sea breaks open", "Hrym lands with every frost giant.|Loki leads all of Hel's dead."),
             (T["beasts"], "Three monsters are loose", "Fenrir, the World Serpent,|and the hound Garm."), (T["sky"], "The sky splits", "Surt rides first,|with fire before and behind him."),
             (T["freyr"], "Freyr falls to Surt", "He had given his sword away."), (T["tyr"], "Tyr and Garm", "They kill each other."), (T["thor"], "Thor kills the serpent", "Nine steps later,|its venom kills him."),
             (T["odin"], "Fenrir swallows Odin", "His son Vidar tears|the wolf's jaws apart."), (T["loki"], "Heimdall and Loki", "They kill each other.|Of the six gods, one is left."), (T["burn"], "Surt burns the world", "Vidar lives on,|on a new green earth.")]
    cam = [(0, 750, 470, 1.18), (2.2, 750, 540, 1.12), (3.3, 930, 640, .92), (4.7, 800, 640, .80), (6.7, 760, 680, .78), (8.4, 750, 780, .95), (8.9, 750, 822, 1.85), (10.3, 750, 822, 1.95), (10.9, 1010, 520, 1.9), (12.0, 1010, 520, 2.0),
           (12.6, 1105, 812, 1.6), (13.9, 1085, 805, 1.7), (14.5, 545, 470, 1.55), (16.2, 545, 475, 1.65), (16.8, 455, 655, 2.0), (17.9, 455, 655, 2.1), (19.2, 750, 720, .80), (22, 750, 700, .86)]
    armies = [Army(9000, GOLD, [(-1.6, 750, 236, 800, 8), (2.2, 750, 540, 700, 270)], lambda u, v: (1 - v) * 1.2, late(9.5, .35), 1),
              Army(150, ICE, [(1.9, 1500, 600, 60, 520), (4.6, 1210, 600, 190, 520), (8.4, 1140, 590, 210, 520)], lambda u, v: u * 0.7, late(9.5, .3), 2, size=42, pic=GIANT, ang=180),
              Army(5200, DEAD, [(1.9, -160, 600, 200, 560), (4.7, 215, 600, 250, 520), (8.4, 300, 600, 250, 500)], lambda u, v: (1 - u) * 0.7, late(9.5, .35), 3),
              Army(420, FIRE, [(5.9, 750, 1640, 860, 280), (8.4, 750, 960, 820, 280)], lambda u, v: v * 0.4, late(9.5, .2), 4, size=33, glow=1.6, pic=MUSPELL, ang=-90)]
    shake = [(T["sea"], 4), (T["beasts"], 3), (T["sky"] + .1, 6), (T["freyr"] + 1.05, 6), (T["tyr"] + 1, 5), (T["thor"] + .6, 9), (14.9, 8), (T["odin"] + 1.75, 7), (T["loki"] + 1, 5), (T["burn"], 7)]
    fx = [(0, "rumble", .5), (.1, "deep", .7), (2.3, "splash", .9), (2.4, "boom", .8), (4.6, "tension", .8), (4.7, "rumble", .8), (5.2, "deep", .7), (6.6, "thunder", 1.0), (6.9, "whoosh", .6), (9.1, "clang", .4), (9.4, "clang", .5), (9.75, "boom", .9),
          (10.8, "whoosh", .5), (11.1, "clang", .4), (11.5, "crack", .7), (12.5, "whoosh", .5), (12.8, "thunder", 1.0), (12.85, "boom", 1.0), (13.0, "hiss", .7), (14.4, "rumble", .7), (14.9, "boom", .9), (15.85, "crack", 1.0), (16.6, "clang", .4), (16.9, "clang", .5), (17.3, "clang", .5), (17.4, "boom", .8),
          (18.1, "whoosh", .9), (18.3, "boom", 1.0), (18.5, "rumble", 1.0), (19.8, "rumble", .6), (18.4, "hiss", .5)]
    def __init__(s):
        s.pics = {k: hero(**v[1], seed=i, shield=None) for i, (k, v) in enumerate(HEROES.items())}
        s.wolves = [wolf(p) for p in np.arange(8) * np.pi / 4]; s.dogs = [wolf(p, tint=(96, 58, 44), eye=(255, 90, 40), seed=8) for p in np.arange(8) * np.pi / 4]
    def ground(s):
        h, fine, lit = relief(); snow = ss(0.42, 0.56, h + 0.30 * (fine - 0.5))[..., None]
        g = (np.array([66, 60, 56], np.float32) + (fine[..., None] - 0.5) * 60) * (1 - snow) + np.array([196, 206, 220], np.float32) * snow; g = g * lit
        d = xx - coast(yy) + 26 * (fine - 0.5); sea = ss(-4, 6, d)[..., None]; deep = ss(0, 190, d)[..., None]
        w = (np.array([52, 104, 122], np.float32) * (1 - deep) + np.array([14, 38, 58], np.float32) * deep) * (0.8 + 0.5 * noise(N, 40, 5, 3)[..., None])
        g = g * (1 - sea) + w * sea; foam = np.exp(-((d - 6) / 7) ** 2)[..., None] * 0.75
        return hall(np.clip(g * (1 - foam) + 225 * foam, 0, 255).astype(np.uint8))
    # --- who is where
    def pos(s, k, t): v = HEROES[k]; x, y = keys(v[2], t); return x, y, keys(v[3], t)[0]
    def wolfpos(s, t):
        x, y = keys([(4.4, -200, 420), (6.4, 200, 440), (8.6, 420, 470), (14.6, 440, 470), (14.95, 505, 470), (15.5, 455, 470)], t); return x, y + 4 * np.sin(t * 13) * (t < 14)
    def dogpos(s, t):
        x, y = keys([(4.4, 1500, 430), (6.4, 1210, 500), (8.6, 1085, 520), (T["tyr"] + .6, 1085, 520), (T["tyr"] + 1, 1050, 520)], t); return x, y
    def snake(s, t):
        k = ss(4.3, 6.4, t); q = np.linspace(0, 1, 260); reach = .10 + .90 * k; live = 1 - ss(T["thor"] + .55, T["thor"] + .9, t); w = t if t < T["thor"] + .6 else T["thor"] + .6
        x = 1480 - 395 * np.sin(q * reach * 2.15) * q ** .7 + 30 * np.sin(q * 15 - w * 2.6) * (1 - q * .6) * k + (1 - k) * 260
        return x, 1480 - 620 * q * reach + 24 * np.cos(q * 9 - w * 2), 58 * np.clip(q * 5, .1, 1) * (1 - .42 * ss(.55, 1, q)), 1 - live
    def clear(s, t):
        o = [(*s.pos(k, t)[:2], 34 * HEROES[k][5]) for k in HEROES if k not in ("SURT", "HRYM") and t >= HEROES[k][2][0][0]]
        k = ss(8.0, 9.0, t); o += [(750, 820, 105 * k), (1010, 520, 105 * k), (455, 660, 95 * k), (*s.wolfpos(t), 88), (1095, 815, 135 * k)]
        o += [(*s.pos(q, t)[:2], 60) for q in ("SURT", "HRYM")] + [(*s.dogpos(t), 60)]
        if t > 4.3: x, y, r, _ = s.snake(t); o += [(x[i], y[i], r[i] * 1.15) for i in (120, 170, 200, 230, 259)]
        return [q for q in o if q[2] > 1]
    # --- drawing
    def world(s, fr, t, cam, warp):
        fr = fr * (1 - .2 * ss(6, 9, t))
        if t < BURN0 - .4: return fr
        d = FIELD - rad(t); fr = fr * (1 - .88 * warp(ss(10, -70, d))[..., None])
        if t > BURN0 + 1.7:
            gr = warp(ss(-60, -380, d) * ss(.36, .60, NZ + .5 * ss(BURN0 + 1.7, 21.4, t) - .22))[..., None] * ss(BURN0 + 1.7, 21, t)
            c = cam[2]; M = np.array([[c / TX, 0, W / 2 - cam[0] * c], [0, c / TX, MID - cam[1] * c]], np.float32); b = cv2.warpAffine(B.GND, M, (W, H), borderMode=cv2.BORDER_REFLECT).astype(np.float32).mean(2, keepdims=True) / 255
            land = warp((gx < coast(gy)))[..., None]; fr = fr * (1 - gr) + gr * (b * (np.array([122, 158, 84]) * land + np.array([70, 140, 176]) * (1 - land)) + 14)
        return fr
    def heat(s, t, h):
        if t > BURN0 - .4:
            d = FIELD - rad(t); h += (1.5 * np.exp(-((d + 15) / 34) ** 2) + .55 * ss(0, -60, d) * np.clip((NZ + .10 * np.sin(gx / 60 + t * 3) * np.sin(gy / 47 - t * 4) - .56) * 9, 0, 1) * np.exp(np.clip(d, -900, 0) / 520)) * (1 - .9 * ss(BURN0 + 1.9, BURN0 + 3, t))
        if t > 6.2:                                                                        # Surt: fire before and behind him
            x, y, _ = s.pos("SURT", t); r = np.random.default_rng(int(t * FPS)); g = np.zeros_like(h); n = 420; q = r.random(n) * 6.28; e = 34 + np.abs(r.normal(0, 26, n)); px, py = x + e * np.cos(q) * .9, y + e * np.sin(q) * 1.5
            ok = (py > 0) & (py < WS - 1); np.add.at(g, ((py[ok] * G / WS).astype(int), (px[ok] * G / WS).astype(int)), r.random(ok.sum()) * 1.6); h += cv2.GaussianBlur(g, (0, 0), 1.3) * (1 - ss(19.6, 20.4, t))
        if T["freyr"] < t < T["burn"]:                                                     # sparks along the fronts
            r = np.random.default_rng(int(t * FPS) + 1); g = np.zeros_like(h)
            for x0, y0, x1, y1, n in ((425, 420, 425, 690, 40), (1050, 420, 1050, 690, 40), (430, 760, 1060, 760, 60)):
                u = r.random(n); px = x0 + (x1 - x0) * u + r.normal(0, 13, n); py = y0 + (y1 - y0) * u + r.normal(0, 13, n); np.add.at(g, ((py * G / WS).astype(int), (px * G / WS).astype(int)), r.random(n) * 5)
            h += cv2.GaussianBlur(g, (0, 0), 1.6)
    def alive(s, a, i, t, gi): return (t < a.die) & ((FIELD[gi[0], gi[1]] > rad(t)) if t > BURN0 - .4 else True)
    def lies(s, t, gi): return FIELD[gi[0], gi[1]] > rad(t) if t > BURN0 - .4 else True
    gone = lambda s, x, y, t: t > BURN0 - .4 and FIELD[int(np.clip(y * G / WS, 0, G - 1)), int(np.clip(x * G / WS, 0, G - 1))] < rad(t) - 60
    def below(s, fr, t, cam):
        if t > 4.3:
            x, y, r, dead = s.snake(t)
            if not s.gone(x[-1], y[-1], t): draw_serpent(fr, x, y, r, t, cam, dead)
    def above(s, fr, t, cam):
        c = cam[2]
        def beast(p, pics, x, y, ang, k, dead):
            if s.gone(x, y, t): return
            paste(fr, pics[0 if dead else int(t * 13 / (np.pi / 4)) % 8], *scr(cam, x, y), ang, c * k, 1 - .55 * dead, high=9)
        if t > 4.4: beast("G", s.dogs, *s.dogpos(t), 180, .62, float(ss(0, .3, t - MONSTERS["GARM"]))); x, y = s.wolfpos(t); beast("F", s.wolves, x, y, 0, 1.25, float(ss(0, .3, t - MONSTERS["FENRIR"])))
        for k, v in HEROES.items():
            if t < v[2][0][0]: continue
            x, y, a = s.pos(k, t); dead = float(ss(0, .25, t - v[4])); sc_ = v[5]; al = 1.0
            if k == "SURT": al = 1 - float(ss(19.6, 20.2, t))
            elif k != "VIDAR" and s.gone(x, y, t): continue
            if k == "ODIN" and dead: j = ss(0, .3, t - v[4]); sc_ *= 1 - .9 * j; al = 1 - j; dead = 0; x -= 40 * j
            fight = 9 * np.sin(t * 15 + len(k)) * (8.6 < t < v[4]) * (k != "VIDAR") * (t < T["burn"])
            if al > .02: paste(fr, s.pics[k], *scr(cam, x, y), a + fight, c * sc_, 1 - .6 * dead, al, high=5)
        u = t - T["thor"] - .5                                                              # Mjollnir lands: lightning
        if 0 < u < .35:
            X, Y = scr(cam, 1085, 832); r = np.random.default_rng(int(t * 15)); p = [(X + r.normal(0, 60) * (1 - i / 9), 300 + (Y - 300) * i / 9) for i in range(10)]
            for w, col in ((22, (90, 130, 255)), (9, (190, 215, 255)), (4, (255, 255, 255))): cv2.polylines(fr, [np.array(p, np.int32)], False, col, w, cv2.LINE_AA)
            fr += 70 * (1 - u / .35)
        if 0 < t - T["sky"] < .5: fr += 90 * (1 - (t - T["sky"]) / .5) ** 2 * np.array([1, .8, .6])
    # --- words
    def cells(s, t):
        g = 6 - sum(t > HEROES[k][4] for k in ("FREYR", "TYR", "THOR", "ODIN", "HEIMDALL")); m = 3 - sum(t > v for v in MONSTERS.values())
        k = lambda q: ss(T[q], T[q] + .3, t)
        return [("GODS IN COMBAT", GOLD, str(g), 1), ("ODIN'S WARRIORS", GOLD, "432,000", 1), ("MONSTERS", (214, 96, 84), str(m), k("beasts")), ("FROST GIANTS", ICE, "ALL", k("sea")), ("HEL'S DEAD", DEAD, "ALL", k("sea")), ("SONS OF MUSPELL", FIRE, "A HOST", k("sky"))]
    def labels(s, t):
        o = []; duel = {"FREYR": ("freyr", "tyr"), "SURT": ("freyr", "tyr"), "TYR": ("tyr", "thor"), "THOR": ("thor", "odin"), "ODIN": ("odin", "loki"), "VIDAR": ("odin", "loki"), "HEIMDALL": ("loki", "burn"), "LOKI": ("loki", "burn")}
        for k, v in HEROES.items():
            x, y, _ = s.pos(k, t); z = 0.0
            if t < 8.5: z = float(ss(v[2][0][0] + (1.0 if v[2][0][0] > 0 else .2), v[2][0][0] + (1.4 if v[2][0][0] > 0 else .5), t))
            elif k in duel: z = float(ss(T[duel[k][0]] - .05, T[duel[k][0]] + .15, t) * ss(T[duel[k][1]] + .15, T[duel[k][1]] - .05, t))
            if k == "SURT" and T["burn"] < t < 19.6: z = 1.0
            if k == "VIDAR": z = z * float(ss(15, 15.2, t) if t > 8.5 else 1) if t < T["burn"] else float(ss(20, 20.4, t))
            if t < 8.5 and k not in ("SURT",): z *= float(ss(6.9, 6.5, t)) * (1 if k != "HRYM" else float(ss(5.0, 4.7, t)))
            o.append((k, x, y + (62 if k in ("SURT",) else (-38 if k in ("HEIMDALL", "ODIN", "TYR", "LOKI", "HRYM") or t > 8 else 58)) * (1 if k == "SURT" else v[5]), v[0], float(ss(0, .25, t - v[4])), z))
        red = (240, 120, 104); w, q = s.wolfpos(t); a, b = s.dogpos(t); x, y, _, _ = s.snake(t); f = lambda t0, t1: float(ss(t0, t0 + .3, t) * ss(t1 + .2, t1, t)); near = lambda k, n: float(ss(T[k] - .05, T[k] + .15, t) * ss(T[n] + .15, T[n] - .05, t))
        return o + [("FENRIR", w, q + 58, red, float(ss(0, .25, t - MONSTERS["FENRIR"])), max(f(5.0, 8.5), near("odin", "loki"))), ("GARM", a + 20, b + 40, red, float(ss(0, .25, t - MONSTERS["GARM"])), max(f(5.4, 8.5), near("tyr", "thor"))),
                    ("WORLD SERPENT", x[-30] + 40, y[-30] + 70, red, float(ss(0, .25, t - MONSTERS["SERPENT"])), max(f(5.6, 8.5), near("thor", "odin")))]

def scene(): return Ragnarok()
