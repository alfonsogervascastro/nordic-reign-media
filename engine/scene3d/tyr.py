"""Tyr and Fenrir in 3D: John Bauer's picture (1911, images/bauer_tyr_fenrir_1911.jpg) rebuilt as a scene (sample for the 3D saga, 22 Dec 2026).

The wolf's outline, the bound legs, the winged helmet, the domed stone and the big empty sky follow the picture; one unit of the wolf = 285 px of it.
Same tools and renderer as fimbulvetr.py:  python3 tyr.py <out dir> [--size 720x1280] [--spp 12] [--frames 0,40 | --range a:b:step]"""
import math, numpy as np
import fimbulvetr as fv
from fimbulvetr import bpy, D, Vector, mesh, gridfaces, Bag, NT, material, bsdf, smooth, fbm, SNOW

SHOTS = [("wide", 0.0, 3.0), ("pledge", 3.0, 6.5), ("bonds", 6.5, 10.6), ("jaws", 10.6, 13.85), ("after", 13.85, 17.6)]
BITE = 13.45                                                                 # the jaws close on the hand
S0, HINGE = .85, (.39, 1.16)                                                  # metres per unit; jaw hinge (x, z) in the world
AZ, EL = math.radians(2.6), math.radians(6.2)
fv.SUN = np.array([math.sin(AZ) * math.cos(EL), math.cos(AZ) * math.cos(EL), math.sin(EL)])
rng = np.random.default_rng(11)
u = lambda P: [((1265 - x) / 285 - 1.345, (370 - y) / 285 + .14) for x, y in P]          # picture pixels (crop at 1500 px) -> wolf units, facing left

BODY = u([(800, 285), (760, 256), (700, 240), (640, 236), (560, 232), (460, 224), (345, 245), (290, 268), (225, 300), (170, 345), (135, 390), (100, 430), (72, 480), (40, 540), (17, 600), (12, 660), (22, 720), (45, 768), (90, 795), (200, 806), (300, 808), (388, 802),
          (385, 772), (330, 755), (272, 742), (235, 718), (208, 690), (198, 655), (222, 632), (265, 616), (310, 588), (335, 550), (343, 512), (328, 484), (308, 455), (320, 430), (345, 424), (372, 442), (405, 458), (450, 468), (500, 492), (548, 522),
          (545, 560), (520, 600), (512, 690), (545, 712), (575, 760), (598, 797), (670, 800), (742, 796), (738, 752), (690, 738), (640, 712), (608, 688), (602, 650), (612, 600), (632, 560), (652, 535), (700, 528), (750, 510), (790, 470), (815, 380)])
FARLEG = u([(560, 480), (600, 560), (640, 610), (650, 690), (690, 730), (720, 790), (850, 796), (848, 750), (790, 735), (745, 690), (735, 610), (740, 540), (740, 470), (650, 430)])
FARHIND = u([(250, 480), (300, 580), (280, 650), (300, 710), (360, 760), (380, 800), (500, 802), (496, 760), (430, 742), (380, 700), (362, 650), (400, 590), (410, 500), (350, 420)])
HEAD = fv.UPPER[:23] + [(.55, .60), (.80, .585), (1.05, .55), (1.32, .42), (1.40, .10), (1.25, -.22), (.95, -.36), (.62, -.40), (.36, -.37), (.12, -.36), (-.06, -.30), (-.17, -.21), (-.27, -.12)] + fv.UPPER[36:]

def blades(name, ob, n, length, flow, mat, width=.0062, seed=0, keep=None):
    """Real hair on top of a body: thin curved blades on random faces, combed along `flow` (x, z)."""
    r = np.random.default_rng(seed); me = ob.data; V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3); F = np.empty(len(me.polygons) * 4, int); me.polygons.foreach_get("vertices", F); F = F.reshape(-1, 4)
    P = V[F]; N = np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 1]); A = np.linalg.norm(N, axis=1); N /= A[:, None] + 1e-12; N *= -np.sign(N[:, 1:2] + 1e-9)
    c = P.mean(1); w = A * (keep(c[:, 0], c[:, 2]) if keep else 1.0); i = r.choice(len(F), n, p=w / w.sum()); c, N = c[i] + r.normal(0, .004, (n, 3)), N[i]
    L = (length(c[:, 0], c[:, 2]) * r.uniform(.55, 1.25, n))[:, None]; fl = np.array([flow[0], 0, flow[1]]) + r.normal(0, .22, (n, 3)); fl /= np.linalg.norm(fl, axis=1)[:, None]
    d0 = fl + .75 * N; d0 /= np.linalg.norm(d0, axis=1)[:, None]; d1 = fl + .15 * N + np.array([0, 0, -.35]); d1 /= np.linalg.norm(d1, axis=1)[:, None]
    side = np.cross(d0, N); side /= np.linalg.norm(side, axis=1)[:, None] + 1e-9; W = width * r.uniform(.6, 1.4, (n, 1))
    p0 = c - N * .01; p1 = c + d0 * L * .5; p2 = p1 + d1 * L * .5
    v = np.stack([p0 - side * W, p0 + side * W, p1 + side * W * .7, p1 - side * W * .7, p2], 1).reshape(-1, 3); k = np.arange(n)[:, None] * 5
    f = np.concatenate([k + [0, 1, 2, 3]]).tolist() + np.concatenate([k + [3, 2, 4]]).tolist(); return mesh(name, v, f, mat)

def wolf(M):
    empties = [D.objects.new(n, None) for n in ("wolf", "head", "jaw")]; root, head, jaw = empties
    for o in empties: bpy.context.scene.collection.objects.link(o)
    root.location = (HINGE[0], 0, HINGE[1]); root.scale = (-S0, S0, S0); head.parent = root; head.scale = (.84, 1, 1.12); jaw.parent = head
    def both(name, outline, par, depth, n, length, flow, y=0.0, x=0.0, z=0.0, feats=None, fur=1.0, keep=None, seed=0):
        a = fv.inflate(name, outline, M["fur"], res=.0135, depth=depth, fur=fur, feats=feats); h = blades(name + "hair", a, n, length, flow, M["hair"], seed=seed, keep=keep)
        for o in (a, h):
            o.parent = par; o.location = (x, y, z); b = D.objects.new(o.name + "back", o.data); b.parent = par; b.location = (x, y, z); b.scale = (1, -1, 1); bpy.context.scene.collection.objects.link(b)
    leg = lambda X, Z: .055 + .13 * smooth(-.75, -.15, Z)
    both("body", BODY, root, .50, 95000, leg, (.9, -.45), seed=1)
    both("farleg", FARLEG, root, .17, 15000, lambda X, Z: .05 + 0 * X, (.3, -.9), y=.42, seed=2); both("farhind", FARHIND, root, .20, 15000, lambda X, Z: .05 + 0 * X, (.3, -.9), y=.42, seed=3)
    g = lambda X, Y, x, y, a, b, r=0.0: np.exp(-((((X - x) * math.cos(r) + (Y - y) * math.sin(r)) / a) ** 2 + ((-(X - x) * math.sin(r) + (Y - y) * math.cos(r)) / b) ** 2))
    feats = lambda X, Y: .10 * g(X, Y, -.42, .43, .17, .045, .5) - .10 * g(X, Y, -.42, .385, .085, .045, .4) + .07 * g(X, Y, -.20, .20, .24, .18) - .06 * g(X, Y, -1.24, .20, .035, .03) + .05 * g(X, Y, -1.0, .17, .3, .05) - .16 * g(X, Y, -.07, .87, .045, .14, -.1)
    face = lambda X, Z: .034 + .15 * smooth(-.45, .5, X)
    noeye = lambda X, Z: 1 - np.exp(-(((X + .44) / .10) ** 2 + ((Z - .385) / .06) ** 2) ** 2)
    both("upper", HEAD, head, .36, 60000, face, (.95, -.30), feats=feats, keep=noeye, seed=4); both("lower", fv.LOWER, jaw, .24, 14000, lambda X, Z: .04 + .10 * smooth(-.9, -.1, X), (.9, -.5), z=.03, fur=.6, seed=5)
    a = np.linspace(-1, 1, 14); top = .024 * (1 - a * a); th = .5; ey = Bag()
    pts = [(x * .062, z) for x, z in zip(a, top)] + [(x * .062, -z * .7) for x, z in zip(a[::-1][1:-1], top[::-1][1:-1])]
    ey.add([(-.44 + x * math.cos(th) - z * math.sin(th), -.375, .385 + x * math.sin(th) + z * math.cos(th)) for x, z in pts], [list(range(len(pts)))]); e = ey.make("eye", M["eye"], smooth_=False); e.parent = head
    pu = Bag(); pu.tube([(-.447, -.379, .362), (-.444, -.381, .385), (-.441, -.379, .408)], [.002, .0085, .002], 8); pu = pu.make("pupil", M["black"]); pu.parent = head
    tg = Bag(); t = np.linspace(0, 1, 16); tg.tube(np.stack([-.12 - .80 * t, 0 * t, -.105 - .015 * t + .05 * np.sin(np.pi * t)], -1), .085 * np.sqrt(np.clip(1.02 - t ** 4, 0, 1)), 14, .45, side=(0, 0, 1)); tg = tg.make("tongue", M["tongue"]); tg.parent = jaw
    def teeth(par, items, s):
        b = Bag()
        for yy in (-.13, .13):
            for x, z, l, r in items: t = np.linspace(0, 1, 7); b.tube(np.stack([x + .10 * l * t ** 2 * 1.5, np.full(7, yy), z + s * l * t], -1), r * .78 * (1 - t) ** .75 + .001, 8)
        o = b.make("teeth", M["tooth"]); o.parent = par
    teeth(head, [(-1.13, .035, .20, .042), (-1.235, .06, .09, .022), (-1.19, .045, .09, .022), (-.98, .02, .07, .024), (-.86, .025, .08, .028), (-.73, .02, .10, .036), (-.59, .0, .13, .046), (-.45, -.02, .09, .038)], -1)
    teeth(jaw, [(-1.05, -.08, .19, .038), (-1.12, -.09, .08, .02), (-.90, -.08, .07, .024), (-.78, -.085, .08, .028), (-.64, -.08, .10, .036), (-.50, -.075, .11, .040)], 1)
    # Gleipnir: the ribbon wound around the legs, and two runs down to the ground
    rb = Bag(); body, far = D.objects["body"], D.objects["farleg"]
    def wind(ob, p, q, turns, y=0.0, slant=.10, most=.5):
        """Passes across the front of a limb, laid on its surface; the ends go round behind it."""
        a, b = (np.array(v) for v in u([p, q])); ax = (b - a) / np.linalg.norm(b - a); nn = np.array([-ax[1], ax[0]])
        def hit(P): ok, loc, _, _ = ob.ray_cast((P[0], -3, P[1]), (0, 1, 0)); return loc[1] if ok else None
        def edge(c, s): return next((e for e in np.arange(0, most, .01) if hit(c + s * nn * e) is None), most)
        for i in range(turns):
            c = a + (b - a) * (i + .5) / turns; L, R = edge(c, -1), edge(c, 1); g = np.linspace(-1, 1, 34); s = slant * (-1) ** i * rng.uniform(.6, 1.3); pts = []
            for v in g: P = c + nn * (v * (L if v < 0 else R)) + ax * s * v; h = hit(P * 1.0); pts.append((P[0], (h - .055 + .16 * abs(v) ** 10 if h is not None else -.02) + y, P[1]))
            P = np.array(pts); y0 = P[:, 1].copy()
            for _ in range(12): P[1:-1, 1] = (P[:-2, 1] + 2 * P[1:-1, 1] + P[2:, 1]) / 4                                  # taut: it bridges the fur
            P[:, 1] = np.minimum(P[:, 1], y0 + .02); P[:, [0, 2]] += np.outer((1 - g ** 2) * .035, -ax if ax[1] > 0 else ax); rb.tube(P, .0075, 6)
    wind(body, (588, 565), (562, 690), 9, slant=.07); wind(body, (215, 757), (325, 780), 6, slant=.05, most=.21); wind(far, (690, 610), (695, 700), 5, .42, slant=.07)
    for p, q in (((560, 690), (430, 812)), ((225, 745), (430, 812)), ((695, 700), (430, 812))):
        (x0, z0), (x1, z1) = u([p, q]); t = np.linspace(0, 1, 20); rb.tube(np.stack([x0 + (x1 - x0) * t, -.22 * (1 - t) - .30 * t, z0 + (z1 - z0) * t - .06 * np.sin(np.pi * t)], -1), .0075, 6)
    r = rb.make("ribbon", M["ribbon"]); r.parent = root; return root, head, jaw

def tyr(M):
    """The god in profile towards the wolf: winged helmet, beard, cloak. No face on purpose."""
    R = D.objects.new("tyr", None); bpy.context.scene.collection.objects.link(R); out = []
    z = np.linspace(0, 1, 60); th = np.linspace(0, 2 * np.pi, 96, endpoint=False); Z, T = np.meshgrid(z, th, indexing="ij")
    prof = np.interp(z, [0, .12, .45, .75, .90, .96, 1], [.44, .40, .33, .31, .27, .17, .09])[:, None]; fold = 1 + .10 * np.sin(T * 11 + 2.2 * np.sin(Z * 4)) * np.clip(1.05 - Z * 1.1, 0, 1); lee = (1 - Z) ** 1.5
    V = np.stack([prof * fold * np.cos(T) * .92 + .10 * lee * (np.cos(T) > 0) * np.cos(T) * 3, prof * fold * np.sin(T) * 1.0, .02 + Z * 1.56 - .05 * lee * np.sin(T * 5)], -1); out.append(mesh("mantle", V.reshape(-1, 3), gridfaces(60, 96, True), M["cloak"]))
    ruff = Bag()                                                             # fur collar
    for _ in range(1500):
        a = rng.uniform(0, 6.283); q = rng.uniform(.13, .27); p = np.array([q * math.cos(a), q * 1.05 * math.sin(a), 1.60 - q * .62]); d = np.array([math.cos(a), math.sin(a), rng.uniform(-1.1, .1)]) * rng.uniform(.05, .10); ruff.tube([p, p + d * .6, p + d + (0, 0, -.02)], [.008, .005, .001], 4)
    out.append(ruff.make("ruff", M["hair"]))
    hd = Bag(); a, b = np.meshgrid(np.linspace(0, np.pi, 24), np.linspace(0, 2 * np.pi, 32, endpoint=False), indexing="ij"); ball = lambda c, r: (np.stack([c[0] + r[0] * np.sin(a) * np.cos(b), c[1] + r[1] * np.sin(a) * np.sin(b), c[2] + r[2] * np.cos(a)], -1).reshape(-1, 3), gridfaces(24, 32, True))
    hd.add(*ball((-.015, 0, 1.70), (.098, .082, .125))); hd.tube([(-.105, 0, 1.715), (-.125, 0, 1.69), (-.105, 0, 1.672)], [.012, .018, .010], 8); hd.tube([(0, 0, 1.50), (0, 0, 1.64)], .065, 12); out.append(hd.make("headball", M["skin"]))
    be = Bag()
    for _ in range(900): p = np.array([rng.uniform(-.115, .01), rng.uniform(-.07, .07), rng.uniform(1.62, 1.67)]); d = np.array([rng.uniform(-.07, .02), p[1] * .2, -rng.uniform(.10, .22)]); be.tube([p, p + d * .5 + (-.015, 0, 0), p + d], [.006, .005, .001], 4)
    for _ in range(700): t = rng.uniform(-1, 1); p = np.array([rng.uniform(.03, .092), .080 * t, 1.735]); d = np.array([rng.uniform(.0, .06), .02 * t, -rng.uniform(.17, .29)]); be.tube([p, p + d * .5 + (.02, 0, 0), p + d], [.007, .006, .001], 4)
    out.append(be.make("beard", M["beard"]))
    he = Bag(); k = np.linspace(0, 1, 22); rr = np.interp(k, [0, .1, .5, .8, 1], [.112, .112, .100, .062, .004]); T2 = th[::4]; V = np.stack([-.012 + rr[:, None] * 1.05 * np.cos(T2), rr[:, None] * .93 * np.sin(T2), np.repeat((1.735 + .165 * k)[:, None], len(T2), 1)], -1); he.add(V.reshape(-1, 3), gridfaces(22, len(T2), True))
    he.tube(np.stack([-.012 + .119 * np.cos(np.append(T2, T2[:1])), .108 * np.sin(np.append(T2, T2[:1])), np.full(len(T2) + 1, 1.742)], -1), .012, 8); he.tube([(-.124, 0, 1.745), (-.132, 0, 1.70), (-.126, 0, 1.675)], [.012, .011, .006], 6); out.append(he.make("helmet", M["iron"]))
    wg = Bag()
    for s in (-1, 1):                                                        # wings: overlapping feathers
        for i in range(9):
            q = i / 8; L = .30 - .17 * q; ang = math.radians(66 - 44 * q); t = np.linspace(0, 1, 9); base = np.array([.015 + .035 * q, s * .098, 1.79 - .035 * q]); d = np.array([math.cos(ang), s * .16, math.sin(ang)])
            wg.tube(base + np.outer(t * L, d) + np.outer(t ** 2 * .05, (-.25, 0, 1)), .026 * np.sin(np.pi * np.clip(t * .85 + .14, 0, 1)) ** .6 + .001, 8, .22, side=(0, 1, 0))
    out.append(wg.make("wings", M["feather"]))
    lg = Bag()
    for s in (-1, 1): lg.tube([(.02 + .03 * s, .12 * s, .5), (.02 + .03 * s, .13 * s, .10), (-.02, .13 * s, .05), (-.17, .14 * s, .035)], [.085, .062, .06, .035], 10)
    out.append(lg.make("boots", M["beard"]))
    sw = Bag(); sw.tube([(.16, -.30, 1.02), (.36, -.36, .22)], [.030, .016], 8, .4); out.append(sw.make("scabbard", M["wood"])); sw = Bag(); sw.tube([(.10, -.285, 1.24), (.15, -.298, 1.05)], .014, 8); sw.tube([(.07, -.30, 1.02), (.23, -.30, 1.08)], .015, 8); sw.tube([(.092, -.284, 1.245), (.09, -.283, 1.275)], [.028, .016], 8); out.append(sw.make("hilt", M["iron"]))
    for o in out: o.parent = R
    R.location = (1.96, 0, -.02)
    arm = D.objects.new("arm", None); bpy.context.scene.collection.objects.link(arm); arm.location = (1.79, -.02, 1.40); P = []        # shoulder; the hand reaches the back teeth
    s = Bag(); s.tube([(.06, 0, .0), (-.10, 0, -.10), (-.26, 0, -.20), (-.33, 0, -.245)], [.115, .092, .072, .064], 14); P.append(s.make("sleeve", M["cloak"]))
    s = Bag(); s.tube([(-.28, 0, -.215), (-.50, 0, -.335), (-.64, 0, -.375), (-.70, 0, -.385)], [.050, .042, .030, .030], 14); s.tube([(-.69, 0, -.383), (-.76, 0, -.39), (-.83, 0, -.40)], [.030, .046, .036], 12, .55)
    for i in range(4): s.tube([(-.81, -.030 + .02 * i, -.385 - .009 * i), (-.875, -.034 + .022 * i, -.365 - .021 * i), (-.93, -.034 + .022 * i, -.372 - .033 * i)], [.013, .011, .006], 8)
    s.tube([(-.73, -.03, -.375), (-.79, -.065, -.35), (-.83, -.07, -.355)], [.014, .012, .007], 8); P.append(s.make("hand", M["skin"]))
    s = Bag(); 
    for i in range(5): t = i / 4; s.tube([(-.36 - .15 * t - .012, 0, -.262 - .078 * t), (-.36 - .15 * t + .012, 0, -.250 - .078 * t)], .054 - .006 * t, 16)
    P.append(s.make("bracer", M["gold"]))
    for o in P: o.parent = arm
    return R, arm

def gz(x, y):
    """The knoll of the picture: flat where they stand, falling away behind them, then a white hill."""
    n = .16 * fbm(x * .35, y * .35, 4) + .04 * fbm(x * 2.2, y * 2.2, 3); k = smooth(1.6, 7, y); far = smooth(9, 30, y) * (3.0 + 1.3 * fbm(x * .05 + 3, y * .02, 3)); return n - .10 - 1.5 * k + far - .5 * smooth(-3, -11, y)

def world(M):
    def sheet(name, xs, ys, zf, mat): X, Y = np.meshgrid(xs, ys, indexing="ij"); mesh(name, np.stack([X, Y, zf(X, Y)], -1).reshape(-1, 3), gridfaces(len(xs), len(ys)), mat)
    sheet("near", np.linspace(-9, 9, 420), np.linspace(-13, 8, 460), gz, M["snow"]); sheet("mid", np.linspace(-60, 60, 300), np.linspace(7.8, 60, 160), gz, M["snow"])
    def ridge(h, y0, dy, seed): return lambda X, Y: h * np.exp(-((Y - y0) / dy) ** 2) * (.45 + .8 * smooth(60, 520, np.abs(X - 30))) * (.3 + fbm(X * .0042 + seed, Y * .0042, 7, True)) - 8
    sheet("ridge1", np.linspace(-900, 900, 420), np.linspace(430, 1000, 150), ridge(120, 720, 170, 3.1), M["rock"]); sheet("ridge2", np.linspace(-1500, 1500, 420), np.linspace(1500, 2300, 130), ridge(210, 1900, 260, 8.4), M["rock"]); sheet("plain", np.linspace(-1500, 1500, 4), np.linspace(50, 1500, 4), lambda x, y: x * 0 + .2, M["snow"])
    n = 15000; x = rng.uniform(-5.5, 5.5, n); y = rng.uniform(-6.5, 2.5, n); m = fbm(x * .9 + 5, y * .9, 3) > .50; x, y = x[m], y[m]; n = len(x); z = gz(x, y); h = rng.uniform(.05, .20, n); a = rng.uniform(0, 6.28, n); lean = rng.normal(.05, .05, (n, 2)); w = .0045      # heather through the snow
    p = np.stack([x, y, z - .02], -1); s = np.stack([np.cos(a), np.sin(a), 0 * a], -1) * w; mid = p + np.stack([lean[:, 0] * .4, lean[:, 1] * .4, h * .6], -1); tip = p + np.stack([lean[:, 0], lean[:, 1], h], -1)
    k = np.arange(n)[:, None] * 5; mesh("heather", np.stack([p - s, p + s, mid + s * .8, mid - s * .8, tip], 1).reshape(-1, 3), (k + [0, 1, 2, 3]).tolist() + (k + [3, 2, 4]).tolist(), M["heather"])
    # the domed stone, now carved with Tyr's rune
    t = np.linspace(0, np.pi, 26); prof = [(-.36, -.2)] + [(-.36 * math.cos(q), .46 + .36 * math.sin(q)) for q in t] + [(.36, -.2)]; m = len(prof); v = [(px, yy, pz) for yy in (-.09, .09) for px, pz in prof]; st = mesh("stone", v, [list(range(m)), list(range(m, 2 * m))[::-1]] + [(i, i + m, (i + 1) % m + m, (i + 1) % m) for i in range(m)], M["stone"], smooth_=False)
    ru = Bag(); 
    for P in ([(0, .14), (0, .68)], [(-.15, .53), (0, .68)], [(.15, .53), (0, .68)]): ru.tube([(px, -.092, pz) for px, pz in P], .017, 6, .5)
    ru.tube([(-.30 * math.cos(q), -.092, .46 + .30 * math.sin(q)) for q in t], .008, 6); r = ru.make("rune", M["rune"]); r.parent = st; st.location = (1.02, 1.5, float(gz(np.array(1.02), np.array(1.5))) - .02); st.rotation_euler = (.05, .03, .10)

def birds(M):
    """The few birds of Bauer's sky."""
    out = []
    for i, (x, y, z, s) in enumerate(((-3.6, 26, 13.4, 1.0), (-1.4, 28, 12.2, .8), (-2.3, 27, 10.6, .9), (-5.0, 30, 12.0, .7))):
        w = []
        for side in (-1, 1): o = mesh(f"wing{i}{side}", [(0, -.10, 0), (0, .12, 0), (side * .42, .10, .05), (side * .42, -.06, .05), (side * .95, .16, -.02)], [(0, 1, 2, 3), (3, 2, 4)], M["black"]); w.append(o)
        b = Bag(); b.tube([(0, -.24, 0), (0, -.1, .01), (0, .12, 0), (0, .30, 0)], [.01, .06, .05, .03], 8); o = b.make(f"bird{i}", M["black"]); [setattr(k, "parent", o) for k in w]; o.location = (x, y, z); o.scale = (s * .62,) * 3; o.rotation_euler = (0, 0, -1.1); out.append((o, w, (x, y, z), i))
    return out

def materials():
    M = fv.make_materials()
    def coat(q): p = q.pos(); n = q.noise(5.0, 6, p, .7); return bsdf(q, q.mix(q.ramp(n, .3, .75), (0.010, 0.011, 0.015, 1), (0.050, 0.052, 0.062, 1)), 0.7, q.noise(40.0, 4, p), 0.6, .02)
    M["fur"] = material("coat", coat); M["hair"] = material("hair", lambda q: bsdf(q, q.mix(q.noise(3.0, 3, q.pos()), (0.022, 0.022, 0.028, 1), (0.13, 0.125, 0.14, 1)), 0.42)); M["beard"] = material("beard", lambda q: bsdf(q, (0.10, 0.055, 0.028, 1), 0.6))
    M["tooth"] = material("tooth2", lambda q: bsdf(q, (0.62, 0.55, 0.44, 1), 0.3)); M["skin"] = material("skin", lambda q: bsdf(q, (0.42, 0.24, 0.17, 1), 0.55, q.noise(60.0, 3, q.pos()), .2, .004)); M["tongue"] = material("tongue", lambda q: bsdf(q, (0.30, 0.055, 0.05, 1), 0.28, q.noise(50.0, 3, q.pos()), .3, .004)); M["gold"] = material("gold", lambda q: bsdf(q, (0.80, 0.52, 0.20, 1), 0.3, Metallic=1.0)); M["feather"] = material("feather", lambda q: bsdf(q, q.mix(q.noise(18.0, 3, q.pos()), (0.05, 0.05, 0.06, 1), (0.42, 0.42, 0.44, 1)), 0.6))
    M["cloak"] = material("mantle", lambda q: bsdf(q, q.mix(q.ramp(q.noise(2.0, 4, q.pos()), .3, .7), (0.075, 0.012, 0.010, 1), (0.16, 0.026, 0.018, 1)), 0.92, q.noise(70.0, 3, q.pos()), 0.5, 0.01)); M["heather"] = material("heather", lambda q: bsdf(q, (0.055, 0.040, 0.028, 1), 0.8))
    M["stone"] = material("stone", lambda q: bsdf(q, q.mix(q.ramp(q.m("ADD", q.nz(), q.m("MULTIPLY", q.noise(6.0, 5, q.pos()), .7)), .9, 1.2), q.mix(q.noise(9.0, 6, q.pos()), (0.09, 0.095, 0.105, 1), (0.30, 0.30, 0.31, 1)), SNOW), 0.85, q.noise(14.0, 7, q.pos()), 0.9, 0.03))
    for n, c in (("ribbon", (1.0, .74, .36, 1)), ("rune", (1.0, .45, .10, 1))):
        def b(q, c=c, n=n): e = q.n("ShaderNodeEmission", {0: c, 1: 0.0}); e.name = "glow"; return q.n("ShaderNodeAddShader", {0: bsdf(q, (0.62, 0.46, 0.24, 1) if n == "ribbon" else (.05, .04, .035, 1), .35), 1: e.outputs[0]}).outputs[0]
        M[n] = material(n, b)
    return M

def direct(t, S):
    name, a, b = next((s for s in SHOTS if t < s[2]), SHOTS[-1]); k = (t - a) / (b - a); e = k * .7 + .3 * k * k * (3 - 2 * k); lerp = lambda p, q: np.array(p, float) * (1 - e) + np.array(q, float) * e
    if name == "wide": pos, tgt, fov, foc, fst, wind = lerp((.10, -12.2, 1.10), (.22, -11.0, 1.12)), lerp((.18, 0, 2.55), (.22, 0, 2.35)), 47, 11.5, 4.0, (3.2, -.8, -1.3)
    elif name == "pledge": pos, tgt, fov, foc, fst, wind = lerp((.75, -4.3, 1.30), (1.15, -3.5, 1.38)), lerp((1.35, 0, 1.50), (1.52, 0, 1.52)), 38, 3.7, 2.8, (3.2, -.8, -1.0)
    elif name == "bonds": pos, tgt, fov, foc, fst, wind = lerp((-1.5, -4.6, .60), (-.45, -4.1, .62)), lerp((-1.25, 0, .86), (-.45, 0, .84)), 38, 4.0, 2.8, (3.2, -.8, -1.0)
    elif name == "jaws": pos, tgt, fov, foc, fst, wind = lerp((1.30, -4.6, 1.05), (1.12, -3.0, 1.10)), lerp((1.22, 0, 1.36), (1.04, 0, 1.24)), 38, 3.5, 2.8, (3.2, -.8, -1.0)
    else: pos, tgt, fov, foc, fst, wind = lerp((.85, -7.6, .95), (.45, -11.8, 1.15)), lerp((.85, 0, 1.75), (.25, 0, 2.45)), 47, 9.0, 4.0, (4.2, -.8, -1.5)
    hit = t - BITE; pull = smooth(7.3, 8.3, t) * (1 - smooth(BITE + .4, BITE + 1.2, t)); shake = pull * (.6 + .4 * math.sin(t * 2.3))
    if 0 <= hit < .9: j = (1 - hit / .9) ** 2; tgt = tgt + np.array([math.sin(t * 61), 0, math.cos(t * 53)]) * j * .035
    cam = S["cam"]; cam.location = pos; cam.rotation_euler = Vector(tgt - pos).to_track_quat("-Z", "Y").to_euler(); cam.data.angle_y = math.radians(fov); cam.data.dof.focus_distance = foc; cam.data.dof.aperture_fstop = fst
    f = tgt - pos; f /= np.linalg.norm(f); S["shot"] = {"pos": pos.tolist(), "fwd": f.tolist(), "fov": fov, "focus": foc, "fstop": fst, "wind": wind}
    dim = 1 - .68 * smooth(BITE, BITE + .5, t); D.node_groups["Sky"].nodes["day"].outputs[0].default_value = .45 + .55 * dim if t > BITE else 1.0
    S["sun"].energy = 3.0 * dim; S["moon"].energy = .42; D.materials["sun"].node_tree.nodes["sun"].inputs[1].default_value = 9.0 * dim; S["fill"].energy = {"wide": 110, "pledge": 60, "bonds": 60, "jaws": 60, "after": 90}[name]
    root, head, jaw = S["wolf"]; tr = lambda a, w, ph=0: a * math.sin(t * w + ph)
    root.location = (HINGE[0] - .05 * pull + shake * tr(.012, 27), 0, HINGE[1] + shake * tr(.007, 31, 1)); root.rotation_euler[1] = math.radians(.8 * pull + shake * tr(.35, 19)); root.scale = (-S0, S0 * (1 + .012 * math.sin(t * 2.6)), S0 * (1 + .006 * math.sin(t * 2.6)))
    for o, w, p, i in S["birds"]: o.location = (p[0] + .75 * t, p[1], p[2] + .25 * math.sin(t * .9 + i)); fl = .15 + .55 * math.sin(t * 9 + i * 1.7) * (.35 + .65 * (math.sin(t * .8 + i * 2) > -.2)); w[0].rotation_euler[1] = fl; w[1].rotation_euler[1] = -fl
    closed = smooth(BITE - .16, BITE + .03, t); head.rotation_euler[1] = math.radians(1.5 * math.sin(t * 1.3) + 3 * smooth(10.8, 12.8, t) - 5 * closed + shake * tr(.5, 23)); jaw.rotation_euler[1] = -math.radians(25 + 1.6 * math.sin(t * 2.6) + 4 * smooth(11.4, 13.1, t) - 20 * closed)
    S["arm"][1].rotation_euler[1] = math.radians(.6 * math.sin(t * 1.7) - 2 * closed); S["arm"][1].location = (1.79 - .03 * closed, -.02, 1.40)
    glow = lambda m, v: setattr(D.materials[m].node_tree.nodes["glow"].inputs[1], "default_value", v)
    glow("ribbon", .10 + (.50 + .22 * math.sin(t * 13)) * pull); glow("rune", .0 + 2.4 * smooth(BITE + .3, BITE + 1.3, t)); glow("eye", .7 + 1.1 * smooth(10.8, 12.6, t))

def build():
    bpy.ops.wm.read_factory_settings(use_empty=True); fv.addon_utils.enable("cycles"); sc = bpy.context.scene; M = materials(); world(M); W = wolf(M); A = tyr(M); B = birds(M); SUN = fv.SUN
    def lamp(name, kind, col, rot=None, **kw):
        l = D.lights.new(name, kind); l.color = col; [setattr(l, k, v) for k, v in kw.items()]; o = D.objects.new(name, l); sc.collection.objects.link(o)
        if rot is not None: o.rotation_euler = Vector(rot).to_track_quat("Z", "Y").to_euler()
        return l, o
    sun, _ = lamp("sun", "SUN", (1.0, .66, .40), SUN, angle=math.radians(2.2)); moon, _ = lamp("moon", "SUN", (.45, .62, 1.0), (-.5, -.55, .8), angle=.3)
    fill, o = lamp("fill", "AREA", (.62, .74, 1.0), (-.55, -1, .45), shape="DISK", size=3.0); o.location = (-2.2, -4.5, 3.0)
    a, b = np.meshgrid(np.linspace(0, np.pi, 33), np.linspace(0, 2 * np.pi, 64, endpoint=False), indexing="ij"); R = 62.0; c = SUN * 1480 / SUN[1]
    ball = mesh("sunball", np.stack([c[0] + R * np.sin(a) * np.cos(b), c[1] + R * np.sin(a) * np.sin(b), c[2] + R * np.cos(a)], -1).reshape(-1, 3), gridfaces(33, 64, True), M["sun"]); ball.visible_diffuse = ball.visible_glossy = ball.visible_shadow = False
    w = D.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); q = NT(w.node_tree); s = q.n("ShaderNodeGroup"); s.node_tree = D.node_groups["Sky"]; q.t.links.new(q.n("ShaderNodeTexCoord").outputs["Generated"], s.inputs[0]); q.t.links.new(q.n("ShaderNodeBackground", {0: s.outputs[0], 1: 1.0}).outputs[0], q.n("ShaderNodeOutputWorld").inputs[0])
    cam = D.objects.new("cam", D.cameras.new("cam")); cam.data.sensor_fit = "VERTICAL"; cam.data.clip_end = 6000; cam.data.clip_start = .05; cam.data.dof.use_dof = True; sc.collection.objects.link(cam); sc.camera = cam
    return {"cam": cam, "sun": sun, "moon": moon, "fill": fill, "wolf": W, "arm": A, "birds": B}

if __name__ == "__main__":
    fv.SHOTS, fv.DUR, fv.BITE, fv.build, fv.direct = SHOTS, SHOTS[-1][2], BITE, build, direct; fv.main()
