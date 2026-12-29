"""BATTLE MAP: a myth or a battle seen from above. Little soldiers, named heroes, counters, one line of text per phase, no narrator.

2D only (numpy + OpenCV): no 3D render, no photos. The engine is here; each story is a module battle_<name>.py that defines a Scene.
Usage: python3 battle.py <name> out.mp4            the whole video
       python3 battle.py <name> out.jpg 2 6 11     contact sheet of those seconds
Rule: figures and numbers only if a source gives them; the source is written on screen.
"""
import os, sys, subprocess, importlib
import numpy as np, cv2
import multiprocessing as mp
import scipy.io.wavfile as wavfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter
cv2.setNumThreads(0)
W, H, FPS, MID = 1080, 1920, 30, 850
HERE = os.path.dirname(os.path.abspath(__file__))
WS, TX = 1500, 1.5                                  # world is WS x WS units; the ground is painted at TX pixels per unit
GOLD, DEAD, ICE, FIRE = (226, 168, 60), (112, 190, 128), (120, 178, 236), (232, 84, 40)      # RGB
R = np.random.default_rng(7)

def ss(a, b, x):
    k = np.clip((x - a) / (b - a), 0, 1); return k * k * (3 - 2 * k)
def keys(K, t):
    """Smooth value of keyframes [(t, a, b, ...)] at time t."""
    K = np.asarray(K, float); return K[0, 1:] + sum((q[1:] - p[1:]) * ss(p[0], q[0], t) for p, q in zip(K[:-1], K[1:]))
def noise(n, cells, seed, octs=5):
    r = np.random.default_rng(seed); o = np.zeros((n, n), np.float32); a = 1.0; tot = 0
    for i in range(octs):
        g = r.random((cells * 2 ** i + 3,) * 2).astype(np.float32)
        o += a * cv2.resize(g, (n, n), interpolation=cv2.INTER_CUBIC); tot += a; a *= 0.52
    return o / tot
N = int(WS * TX); yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) / TX
def relief(seed=1, amp=260, cells=5):
    """Hill-shaded ground: returns height noise, fine noise and light."""
    h = noise(N, cells, seed, 7); fine = noise(N, 60, seed + 1, 4); e = h * amp + fine * 26
    gx, gy = cv2.Sobel(e, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(e, cv2.CV_32F, 0, 1, ksize=3) / 8
    return h, fine, np.clip(0.80 - (gx + gy) * 0.42, 0.25, 1.25)[..., None]

# ---------------- armies: every soldier has a place (u, v) in a block that moves by keyframes (t, cx, cy, w, h) ----------------
class Army:
    def __init__(s, n, col, kf, lag, dies, seed, size=6.0, glow=0.0, wob=7, pic=None, ang=0):
        s.pic, s.ang = pic, ang                             # pic: draw each one as this figure turned to ang, not as a dot
        r = np.random.default_rng(seed); w, h = kf[-1][3:5]
        nx = max(1, int(np.sqrt(n * w / h))); ny = max(1, n // nx); u, v = np.meshgrid((np.arange(nx) + .5) / nx, (np.arange(ny) + .5) / ny)
        s.u, s.v = u.ravel(), v.ravel(); s.n = len(s.u); s.keys = np.array(kf, float); s.lag = lag(s.u, s.v) + r.random(s.n) * 0.18; s.size = size; s.glow = glow; s.wob = wob
        s.j = r.normal(0, .25 * size, (s.n, 2)); s.ph = r.random(s.n) * 6.28; s.die = dies(s.u, s.v, r) if dies else np.full(s.n, 99.)
        s.col = np.clip(np.array(col) * r.uniform(0.72, 1.2, (s.n, 1)), 0, 255).astype(np.float32)
    def at(s, t):
        k = s.keys; q = t - s.lag; o = []
        for c in range(1, 5):
            y = np.full(s.n, k[0, c])
            for a, b in zip(k[:-1], k[1:]): y += (b[c] - a[c]) * ss(a[0], b[0], q)
            o.append(y)
        cx, cy, w, h = o
        return (cx + (s.u - .5) * w + s.j[:, 0] + 1.4 * np.sin(t * 9 + s.ph) + s.wob * np.sin(s.v * 9 + t * 1.4),
                cy + (s.v - .5) * h + s.j[:, 1] + 1.4 * np.cos(t * 8 + s.ph) + s.wob * np.sin(s.u * 11 + t * 1.2))

def dot(px):
    """A soldier from above: shadow to the lower right, shield lit from the upper left. Returns alpha, light, shadow masks."""
    r = px / 2; m = int(px) + 3; y, x = np.mgrid[0:m, 0:m] - (m - 1) / 2; d = np.hypot(x, y)
    a = np.clip(r + .5 - d, 0, 1); sh = np.clip(r + .7 - np.hypot(x - 1.2, y - 1.2), 0, 1) * 0.6; li = np.clip(1.0 - 0.34 * (x + y) / r, 0.45, 1.6)
    if px > 9: li = li * (1 - .45 * (np.abs(d - r * .82) < .7)) + .5 * (d < r * .28)                             # rim and boss of the shield
    return a, li, sh, m

def stamp(fr, X, Y, col, spr):
    a, li, sh, m = spr; ok = (X > m) & (X < W - m) & (Y > m + 330) & (Y < 1450); X, Y, col = X[ok].astype(int) - m // 2, Y[ok].astype(int) - m // 2, col[ok]
    for q in range(2):
        for i in range(m):
            for j in range(m):
                al = (sh if q == 0 else a)[i, j]
                if al < 0.03: continue
                p = fr[Y + i, X + j]; fr[Y + i, X + j] = p * (1 - al) if q == 0 else p * (1 - al) + col * (li[i, j] * al)

def stamp_pic(fr, X, Y, col, army, s, ang=None):
    """Like stamp, with a small figure instead of a shield. col only sets how light each one is."""
    k = army.size * s / 48; h, w = army.pic.shape[:2]; m = int(np.hypot(h, w) * k / S) + 4
    M = cv2.getRotationMatrix2D((w / 2, h / 2), -(army.ang if ang is None else ang), k / S); M[:, 2] += m / 2 - np.array([w / 2, h / 2])
    p = cv2.warpAffine(cv2.GaussianBlur(army.pic, (0, 0), max(.1, .35 * S / k)), M, (m, m), flags=cv2.INTER_LINEAR)
    ok = (X > m) & (X < W - m) & (Y > m + 330) & (Y < 1450); o = np.argsort(Y[ok]); X, Y = X[ok][o].astype(int) - m // 2, Y[ok][o].astype(int) - m // 2; g = col[ok][o].mean(1, keepdims=True) / np.mean(army.col.mean(1))
    d = max(1, int(3.5 * s)); ii, jj = np.nonzero(p[..., 3] > .04)
    for i, j in zip(ii, jj): fr[Y + i + d, X + j + d] *= 1 - .5 * p[i, j, 3]
    for i, j in zip(ii, jj): fr[Y + i, X + j] = fr[Y + i, X + j] * (1 - p[i, j, 3]) + p[i, j, :3] * g

# ---------------- pictures drawn once and pasted turned and scaled (S pixels per unit, looking to +x) ----------------
S = 6
def paste(fr, spr, X, Y, ang, scale, dark=1.0, alpha=1.0, high=10):
    """spr: float RGBA picture. X, Y screen position of its centre; ang in degrees; scale = screen pixels per unit."""
    h, w = spr.shape[:2]; k = scale / S; rad = int(np.hypot(h, w) * k / 2) + 6
    M = cv2.getRotationMatrix2D((w / 2, h / 2), -ang, k); M[:, 2] += rad - np.array([w / 2, h / 2])
    p = cv2.warpAffine(spr, M, (2 * rad, 2 * rad), flags=cv2.INTER_AREA if k < .6 else cv2.INTER_LINEAR); X, Y = int(X), int(Y); o = int(high * scale)
    def put(pic, x, y, shadow):
        x0, y0, x1, y1 = max(0, x - rad), max(0, y - rad), min(W, x + rad), min(H, y + rad)
        if x1 <= x0 or y1 <= y0: return
        q = pic[y0 - y + rad:y1 - y + rad, x0 - x + rad:x1 - x + rad]; roi = fr[y0:y1, x0:x1]; al = q[..., 3:4] * alpha
        roi *= 1 - al * (.62 if shadow else 1)
        if not shadow: roi += q[..., :3] * alpha * dark
    put(cv2.GaussianBlur(p, (0, 0), max(1, .25 * o)), X + o, Y + int(1.3 * o), True); put(p, X, Y, False)

class Pic:
    """Canvas in units, centre (0, 0); premultiplied RGBA float."""
    def __init__(s, w, h): s.w, s.h = w, h; s.rgb = np.zeros((h * S, w * S, 3), np.float32); s.a = np.zeros((h * S, w * S), np.float32)
    def _p(s, pts): return np.round((np.asarray(pts, float) + [s.w / 2, s.h / 2]) * S * 8).astype(np.int32)
    def poly(s, pts, c): q = [s._p(pts)]; cv2.fillPoly(s.rgb, q, [float(v) for v in c], cv2.LINE_AA, 3); cv2.fillPoly(s.a, q, 1.0, cv2.LINE_AA, 3)
    def line(s, pts, c, w): q = [s._p(pts)]; t = max(1, int(w * S)); cv2.polylines(s.rgb, q, False, [float(v) for v in c], t, cv2.LINE_AA, 3); cv2.polylines(s.a, q, False, 1.0, t, cv2.LINE_AA, 3)
    def disc(s, x, y, r, c): p = s._p([(x, y)])[0].tolist(); q = int(r * S * 8); cv2.circle(s.rgb, p, q, [float(v) for v in c], -1, cv2.LINE_AA, 3); cv2.circle(s.a, p, q, 1.0, -1, cv2.LINE_AA, 3)
    def ball(s, x, y, r, c, n=5):
        c = np.array(c, float)
        for i in range(n): f = 1 - i / n; s.disc(x - r * (1 - f) * .45, y - r * (1 - f) * .55, r * f, np.clip(c * (.55 + .95 * (1 - f)), 0, 255))
    def done(s): s.a = np.clip(s.a, 0, 1); return np.dstack([s.rgb, s.a]).astype(np.float32)

def hero(cloak, helm, weapon="spear", shield=None, skin=(196, 152, 118), blade=(214, 222, 232), seed=1, horns=False):
    """A warrior from above, about 40 units across, facing +x."""
    p = Pic(130, 100); r = np.random.default_rng(seed); cl = np.array(cloak, float)
    a = np.linspace(-1, 1, 25); back = -34 - 5 * np.cos(a * 9) - 4 * r.random(25)                               # cloak: wide behind, folds
    p.poly([(4, -15)] + [(b, 24 * v * (1 - .12 * abs(v))) for v, b in zip(a, back)] + [(4, 15)], cl * .62)
    for v in np.linspace(-.9, .9, 13):
        k = 1.15 - .5 * v + r.uniform(-.2, .2); p.line([(2, 13 * v), (-16, 18 * v), (-34, 22.5 * v)], np.clip(cl * k, 0, 255), 1.5)
    for q in (-1, 1): p.line([(-1, 14 * q), (10, 17 * q), (20, 11 * q)], (92, 84, 80), 6.5); p.line([(0, 13 * q), (10, 15.6 * q)], (138, 130, 126), 2.4)     # mail sleeves
    p.ball(-2, -11, 8.5, cl * 1.05); p.ball(-2, 11, 8.5, cl * .85); p.poly([(-6, -11), (5, -9), (5, 9), (-6, 11)], cl * .9)
    if weapon == "spear": p.line([(-22, 13), (50, 11)], (112, 78, 46), 2); p.poly([(48, 7.5), (62, 10.7), (48, 14)], blade); p.line([(49, 10.8), (60, 10.8)], (120, 128, 140), .7)
    if weapon == "sword": p.poly([(22, 8.6), (52, 9.4), (57, 11), (52, 12.6), (22, 13.4)], blade); p.line([(24, 11), (52, 11)], np.array(blade) * .6, .9); p.line([(22, 5), (22, 17)], (188, 146, 62), 2.4)
    if weapon == "hammer": p.line([(14, 11), (33, 11)], (110, 74, 42), 3); p.poly([(30, 0), (42, 0), (42, 22), (30, 22)], (118, 126, 138)); p.poly([(31, 1), (36, 1), (36, 21), (31, 21)], (178, 188, 200))
    if weapon == "antler": p.line([(16, 11), (44, 11)], (190, 168, 128), 2.6); [p.line([(x, 11), (x + 7, 11 + 9 * q)], (206, 186, 146), 1.8) for x, q in ((26, 1), (32, -1), (38, 1), (42, -1))]
    if weapon == "axe": p.line([(8, 11), (44, 11)], (108, 74, 44), 2.4); p.poly([(36, 11), (34, 24), (48, 24), (43, 11)], blade)
    p.disc(20, 11, 3.6, skin); p.disc(20, -11, 3.6, skin)
    if shield: p.ball(24, -14, 13, shield, 3); p.disc(24, -14, 11, np.array(shield) * .8); [p.line([(24, -14), (24 + 11 * np.cos(q), -14 + 11 * np.sin(q))], np.array(shield) * 1.25, 1) for q in np.arange(0, 6.28, .785)]; p.ball(24, -14, 4, (176, 180, 188), 3)
    p.ball(1, 0, 9.6, helm, 6); p.line([(-7, 0), (10, 0)], np.clip(np.array(helm) * .55, 0, 255), 1.5); p.disc(9.4, 0, 2.2, skin)
    if horns: [p.line([(1, 7 * q), (5, 14 * q), (13, 16 * q)], (214, 200, 170), 2.6) for q in (-1, 1)]
    return p.done()

def longship(sail=None, seed=5):
    """Longship from above, about 48 units long, bow to +x: planks, oars and a row of shields."""
    p = Pic(70, 40); r = np.random.default_rng(seed); x = np.linspace(-24, 24, 30); w = 5.6 * np.sqrt(np.clip(1 - (x / 25) ** 2, 0, 1))
    for q in np.linspace(-15, 15, 11): p.line([(q, -4), (q - 3, -13)], (150, 116, 76), .8); p.line([(q, 4), (q - 3, 13)], (120, 90, 58), .8)
    p.poly(list(zip(x, w)) + list(zip(x[::-1], -w[::-1])), (74, 48, 28)); p.poly(list(zip(x * .92, w * .72)) + list(zip(x[::-1] * .92, -w[::-1] * .72)), (128, 88, 52)); p.line([(-22, 0), (24, 0)], (84, 54, 30), .9)
    for q in np.linspace(-13, 13, 7): p.line([(q, -3.4), (q, 3.4)], (96, 64, 38), 1)
    for i, q in enumerate(np.linspace(-15, 15, 9)):
        for v in (-1, 1): p.ball(q, 5 * v, 1.9, ((196, 60, 44), (222, 180, 78))[i % 2], 3)
    if sail: p.poly([(-3, -13), (3, -14), (5, 0), (3, 14), (-3, 13), (0, 0)], sail); [p.line([(-2, v), (3.4, v)], np.array(sail) * .6, 1.6) for v in (-9, -3, 3, 9)]
    return p.done()

def wolf(phase, tint=(62, 62, 68), eye=(255, 184, 50), seed=3):
    """Wolf or hound running, from above, about 280 units long: built from fur strokes, so it has no flat edges."""
    pic = Pic(330, 130); g = np.sin(phase) * 16; r = np.random.default_rng(seed); tint = np.array(tint, float)
    legs = [([(42, 15 * q), (70 + g * q, 27 * q), (96 + g * q, 27 * q)], (9, 6, 6), 240, 7, .75) for q in (-1, 1)] + [([(-52, 14 * q), (-72 - g * q, 26 * q), (-94 - g * q, 25 * q)], (11, 6, 5), 240, 7, .75) for q in (-1, 1)]
    parts = legs + [([(-66, 0), (-104, 6 + g * .3), (-146, 10 + g * .8)], (6, 12, 3), 700, 15, .9), ([(-74, 0), (-40, 0), (0, 0), (40, 0), (68, 0)], (15, 23, 21, 29, 19), 4200, 13, 1),
                    ([(60, 0), (84, 0), (104, 0), (138, 0)], (20, 21, 12, 5), 2200, 6, 1.12)]
    for p, wd, m, ln, br in parts:
        u = r.random(m) * (len(p) - 1); i = u.astype(int); f = u - i; p, wd = np.array(p, float), np.array(wd, float); d = p[i + 1] - p[i]; d /= np.hypot(*d.T)[:, None]
        v = np.clip(r.normal(0, .5, m), -1, 1); w_ = wd[i] * (1 - f) + wd[i + 1] * f; P = p[i] + (p[i + 1] - p[i]) * f[:, None] + np.stack([-d[:, 1], d[:, 0]], 1) * (v * w_)[:, None]
        for (a, b), (dx, dy), vv in zip(P, d, v):
            c = br * r.uniform(.45, 1.5) * (1.25 - .55 * vv) * (.62 if abs(vv) < .2 else 1)
            pic.line([(a, b), (a - (dx * .9 + dy * vv * .45) * ln, b - (dy * .9 - dx * vv * .45) * ln)], np.clip(tint * c, 0, 255), .5 + .4 * r.random())
    for q in (-1, 1):
        pic.poly([(74, 8 * q), (55, 25 * q), (84, 19 * q)], tint * .8); pic.poly([(74, 11 * q), (61, 21.5 * q), (80, 17 * q)], tint * .3)
        pic.ball(103, 8.5 * q, 2.6, eye, 3); pic.disc(103.6, 8.5 * q, .9, (20, 10, 4))
    pic.ball(139, 0, 4.4, (30, 28, 32), 3)
    return pic.done()

def draw_serpent(fr, x, y, r, t, cam, dead=0.0):
    """A giant snake along the points x, y with radius r (tail first), scales and head included."""
    s = cam[2]; X, Y = (x - cam[0]) * s + W / 2, (y - cam[1]) * s + MID; rr = r * s; n = len(X) - 14
    tx, ty = np.gradient(X), np.gradient(Y); l = np.hypot(tx, ty) + 1e-6; tx, ty = tx / l, ty / l
    ln = np.cumsum(l); C = lambda px, py, q, c: cv2.circle(fr, (int(px * 8), int(py * 8)), max(4, int(q * 8)), [float(v) for v in c], -1, cv2.LINE_AA, 3)
    for i in range(n): C(X[i] + 14 * s, Y[i] + 20 * s, rr[i], (9, 12, 17))
    body = np.array([44, 66, 54.]) * (1 - .55 * dead); r0 = np.random.default_rng(4)
    for i in range(n):
        saddle = np.sin(ln[i] / (34 * s)) > .25
        for f, k in ((1, .55), (.86, .85), (.66, 1.1), (.42, 1.35)):                      # round back, lit from the upper left
            C(X[i] - rr[i] * (1 - f) * .55, Y[i] - rr[i] * (1 - f) * .75, rr[i] * f, body * k * (.52 if saddle and f < .9 else 1))
    for i in range(0, n, 2):                                                               # rows of scales
        for v in np.linspace(-.85, .85, 11):
            o = v + (.08 if i % 4 else -.08); px, py = X[i] - ty[i] * rr[i] * o, Y[i] + tx[i] * rr[i] * o
            k = (1.2 - .9 * (tx[i] * o * .8 - ty[i] * o * .5)) * r0.uniform(.8, 1.2); C(px, py, rr[i] * .055, np.clip(body * 1.75 * k * np.sqrt(1 - .8 * o * o), 0, 255))
    hx, hy, dx, dy, q = X[n - 1], Y[n - 1], tx[n - 1], ty[n - 1], rr[n - 1] * 1.15
    P = lambda pts, ox=0, oy=0: np.array([[hx + (a * dx - b * dy) * q + ox, hy + (a * dy + b * dx) * q + oy] for a, b in pts])
    half = np.array([(-.7, .74), (-.1, .98), (.5, 1.12), (1.0, 1.0), (1.6, .72), (2.2, .52), (2.6, .30), (2.72, 0)]); full = np.vstack([half, half[::-1] * [1, -1]])
    I = lambda p: [np.round(p).astype(np.int32)]
    if np.sin(t * 5) > -.2 and dead < .1: 
        for sg in (-1, 1): cv2.polylines(fr, I(P([(2.6, 0), (3.2, .04 * sg), (3.6, .22 * sg)])), False, (150, 30, 34), max(2, int(q * .07)), cv2.LINE_AA)
    cv2.fillPoly(fr, I(P(full, 14 * s, 20 * s)), (9, 12, 17), cv2.LINE_AA)
    for f, k in ((1, .6), (.88, .9), (.7, 1.12), (.45, 1.3)): cv2.fillPoly(fr, I(P((full - [1, 0]) * f + [1, 0], -q * (1 - f) * .2, -q * (1 - f) * .35)), (body * k).tolist(), cv2.LINE_AA)
    for sg in (-1, 1):
        cv2.polylines(fr, I(P([(-.6, .5 * sg), (.5, .78 * sg), (1.7, .5 * sg)])), False, (16, 24, 20), max(2, int(q * .12)), cv2.LINE_AA)
        e = P([(1.45, .60 * sg)])[0]; C(e[0], e[1], q * .12, (236, 176, 40)); C(e[0], e[1], q * .05, (10, 8, 6))
        e = P([(2.45, .16 * sg)])[0]; C(e[0], e[1], q * .04, (8, 10, 9))


# ---------------- frame ----------------
G = 375; gy, gx = np.mgrid[0:G, 0:G].astype(np.float32) * WS / G
NZ = noise(G, 9, 11, 5)
_y = np.arange(H, dtype=np.float32); VIG = (ss(385, 505, _y) * ss(1400, 1190, _y))[:, None, None] * (1 - .20 * ((np.arange(W) - W / 2) / (W / 2)) ** 2)[None, :, None]
F = lambda s, w=600, f="Cinzel": (lambda o: (o.set_variation_by_axes([w]), o)[1])(ImageFont.truetype(f"{HERE}/fonts/{f}.ttf", s))

class Scene:
    """What a story defines. Actors are drawn over the armies; things under them go in below()."""
    title = ""; dur = 17.0; steps = []; cam = []; armies = []; clear = lambda s, t: []; source = ""; grade = (.90, .95, 1.06); title_size = 70
    shake = []; music = ("thunder-of-the-gods_inst.mp3", 30); fx = []; embers = (6.5, 9)
    def ground(s): raise NotImplementedError
    def below(s, fr, t, cam): pass
    def above(s, fr, t, cam): pass
    def heat(s, t, h): pass                                      # adds fire to the G x G map h
    def world(s, fr, t, cam, warp): return fr                    # burnt ground, new grass...
    def alive(s, a, i, t, f): return t < a.die
    def corpse(s, a, t): return a.col * .2
    def lies(s, t, gi): return True                              # are the fallen still there?
    def cells(s, t): return []                                   # [(name, colour, value text, visible 0-1)]
    def labels(s, t): return []                                  # [(name, x, y, colour, dead 0-1, visible 0-1)] in world units

def camera(sc, t):
    c = keys(sc.cam, t)
    for t0, a in sc.shake:
        if 0 < t - t0 < 2: c[0] += a * np.sin(t * 47) * np.exp(-(t - t0) * 3); c[1] += a * np.sin(t * 53) * np.exp(-(t - t0) * 3)
    return c
def scr(cam, x, y): return (x - cam[0]) * cam[2] + W / 2, (y - cam[1]) * cam[2] + MID

def frame(sc, t):
    cam = camera(sc, t); s = cam[2]; M = np.array([[s / TX, 0, W / 2 - cam[0] * s], [0, s / TX, MID - cam[1] * s]], np.float32)
    fr = cv2.warpAffine(GND, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32) * np.array(sc.grade, np.float32)
    Mg = np.array([[s * WS / G, 0, W / 2 - cam[0] * s], [0, s * WS / G, MID - cam[1] * s]], np.float32)
    warp = lambda m, f=cv2.INTER_LINEAR: cv2.warpAffine(m.astype(np.float32), Mg, (W, H), flags=f, borderMode=cv2.BORDER_REPLICATE)
    fr = sc.world(fr, t, cam, warp); heat = np.zeros((G, G), np.float32); sc.heat(t, heat); sc.below(fr, t, cam); holes = sc.clear(t)
    for i, a in enumerate(sc.armies):
        if t < a.keys[0, 0]: continue
        x, y = a.at(t)
        for hx, hy, hr in holes:                                                           # soldiers make room for the heroes
            dx, dy = x - hx, y - hy; d = np.hypot(dx, dy) + 1e-3; k = np.where(d < hr * 1.5, (hr * 1.5 - d) / 1.5 / d * 1.0, 0) * (d < hr * 1.5); x = x + dx * k; y = y + dy * k
        gi = np.clip((np.stack([y, x]) * G / WS).astype(int), 0, G - 1); on = sc.alive(a, i, t, gi); X, Y = scr(cam, x, y); spr = dot(max(4.0, a.size * s))
        z = ~on & (t >= a.die) & sc.lies(t, gi)
        put = (lambda q, k: stamp_pic(fr, X[q], Y[q], a.col[q] * k, a, s)) if a.pic is not None else (lambda q, k: stamp(fr, X[q], Y[q], a.col[q] * k, spr))
        if hasattr(a, "heading"):                                                           # each one looks its own way
            hd = np.round(a.heading(t) / 8) * 8
            put = lambda q, k: [stamp_pic(fr, X[q & (hd == v)], Y[q & (hd == v)], a.col[q & (hd == v)] * k, a, s, v) for v in np.unique(hd[q])]
        if z.any(): stamp(fr, X[z], Y[z], sc.corpse(a, t)[z], spr) if a.pic is None else put(z, .2)
        if on.any(): put(on, 1)
        if a.glow:
            hh = np.histogram2d(y[on], x[on], bins=G, range=((0, WS), (0, WS)))[0].astype(np.float32); heat += np.clip(cv2.GaussianBlur(hh, (0, 0), 4) * a.glow, 0, .5)
    sc.above(fr, t, cam)
    if heat.max() > 0:
        h = np.clip(warp(heat, cv2.INTER_CUBIC), 0, 1.6)[..., None]; glow = cv2.resize(cv2.GaussianBlur(cv2.resize(h[..., 0], (W // 8, H // 8)), (0, 0), 7), (W, H))[..., None]
        fr += h * np.array([255, 150, 48]) * .9 + h ** 3 * np.array([60, 90, 80]) + glow * np.array([200, 74, 18]) * .6
    r = np.random.default_rng(5); e = ss(*sc.embers, t)                                     # snow turns into embers
    for a, b, c, d in r.random((110, 4)):
        px, py = ((a + t * (.03 + .05 * c) + .02 * np.sin(t * 2 + d * 6)) % 1) * W, 330 + ((b + t * (.10 + .12 * c) * (1 if d > e else -1)) % 1) * 1060
        cv2.circle(fr, (int(px), int(py)), 1 + int(2.4 * c), (255, 158, 60) if d < e else (225, 232, 244), -1, cv2.LINE_AA)
    fr *= VIG
    return words(sc, np.clip(fr, 0, 255).astype(np.uint8), t, cam)

NAME, NUM, HEAD, SUB, TINY, TAG = F(23, 700), F(40, 700), F(57, 700), F(41, 500, "EBGaramond"), F(25, 500, "EBGaramond"), F(30, 800)
def words(sc, fr, t, cam):
    im = Image.fromarray(fr); d = ImageDraw.Draw(im)
    for n, x, y, c, dead, k in sc.labels(t):                                               # names over the heroes
        X, Y = scr(cam, x, y); k = k * float(ss(395, 470, Y) * ss(1290, 1210, Y))
        if k < .05 or not 0 < X < W: continue
        w = d.textlength(n, font=TAG) / 2 + 12; X = min(max(X, w + 8), W - w - 8); f = lambda q: tuple(int(v * (1 - .55 * dead)) for v in q)
        lay = Image.new("RGBA", (int(2 * w), 46), (8, 9, 13, int(190 * k))); l = ImageDraw.Draw(lay); l.text((w, 22), n, font=TAG, fill=f(c) + (int(255 * k),), anchor="mm")
        if dead > .05: l.line([8, 23, 8 + (2 * w - 16) * dead, 23], fill=(222, 58, 44, int(255 * k)), width=4)
        im.paste(lay, (int(X - w), int(Y - 23)), lay)
    d.text((W / 2, 150), sc.title, font=F(sc.title_size, 700), fill=(240, 232, 214), anchor="mm")
    cs = sc.cells(t); n = 3
    for i, (nm, c, val, k) in enumerate(cs):
        row = i // n; m = min(n, len(cs) - row * n); x = W / 2 + (i % n - (m - 1) / 2) * 318; y = 222 + row * 88; k = float(k); mix = lambda b: tuple(int(p * (1 - k) + q * k) for p, q in zip((70, 70, 76), b))
        d.text((x, y), nm if k > .5 else "?", font=NAME, fill=mix(c), anchor="mm"); d.text((x, y + 34), val if k > .5 else "—", font=NUM if len(val) < 9 else F(29, 650), fill=mix((246, 240, 228)), anchor="mm")
        d.rectangle([x - 130, y + 60, x + 130, y + 62], fill=mix(c) if k > .5 else (46, 46, 52))
    j = max(i for i, q in enumerate(sc.steps) if t >= q[0]); t0, a, b = sc.steps[j]; k = 1.0 if j == 0 else float(ss(t0, t0 + .2, t)); f = lambda c: tuple(int(v * k) for v in c)
    fs = HEAD
    while d.textlength(a, font=fs) > 960: fs = F(fs.size - 2, 700)
    d.text((W / 2, 1312 + 12 * (1 - k)), a, font=fs, fill=f((246, 238, 220)), anchor="mm", stroke_width=3, stroke_fill=(6, 7, 10))
    for q, ln in enumerate(b.split("|")): d.text((W / 2, 1376 + 46 * q + 12 * (1 - k)), ln, font=SUB, fill=f((214, 208, 196)), anchor="mm", stroke_width=2, stroke_fill=(6, 7, 10))
    m = len(sc.steps); w = 600 / m
    for i, q in enumerate(sc.steps):
        x = W / 2 - 300 + i * w; e = sc.steps[i + 1][0] if i < m - 1 else sc.dur; p = float(np.clip((t - q[0]) / (e - q[0]), 0, 1))
        d.rectangle([x, 1462, x + w - 10, 1465], fill=(58, 56, 54)); d.rectangle([x, 1462, x + (w - 10) * p, 1465], fill=GOLD)
    d.text((W / 2, 1494), sc.source, font=TINY, fill=(150, 146, 138), anchor="mm")
    return np.asarray(im)

GND = SC = None
def one(i): return frame(SC, i / FPS).tobytes()

def sound(sc, path):
    import cine
    rng = np.random.default_rng(5); n = int(sc.dur * cine.SR); bed = np.zeros(n)
    for t, k, g in sc.fx:
        e = cine.effect(k, rng); e = e / np.abs(e).max() * g * (.4 if k in ("deep", "tension") else 1); i = int(t * cine.SR); e = e[:max(0, n - i)]; bed[i:i + len(e)] += e
    wavfile.write(path + ".fx.wav", cine.SR, (np.clip(bed, -1, 1) * 32767).astype(np.int16)); m, st = sc.music
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-ss", str(st), "-t", str(sc.dur), "-i", f"{HERE}/../audio/{m}", "-i", path + ".fx.wav", "-filter_complex",
        f"[0:a]aformat=channel_layouts=stereo,volume=0.55[m];[1:a]aformat=channel_layouts=stereo,volume=0.8[x];[m][x]amix=inputs=2:normalize=0,afade=t=out:st={sc.dur - .5}:d=0.5,loudnorm=I=-14:TP=-2,aresample=44100[a]", "-map", "[a]", path], check=True)
    os.remove(path + ".fx.wav")

def main(name, out, secs):
    global GND, SC
    SC = importlib.import_module("battle_" + name).scene(); GND = SC.ground()
    if secs:
        fs = [np.frombuffer(one(int(float(t) * FPS)), np.uint8).reshape(H, W, 3)[:1560] for t in secs]; n = min(5, len(fs)); fs += [fs[0] * 0] * (-len(fs) % n)
        im = Image.fromarray(np.vstack([np.hstack(fs[i:i + n]) for i in range(0, len(fs), n)])); im.resize((400 * n, int(im.height * 400 * n / im.width)), Image.LANCZOS).save(out, quality=90); return
    sound(SC, out + ".wav")
    ff = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", out + ".wav", "-c:v", "libx264", "-crf", "25", "-preset", "medium",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", str(SC.dur), out], stdin=subprocess.PIPE)
    with mp.get_context("fork").Pool(4) as p:
        for b in p.imap(one, range(int(SC.dur * FPS)), chunksize=4): ff.stdin.write(b)
    ff.stdin.close(); ff.wait(); os.remove(out + ".wav")

if __name__ == "__main__":
    sys.modules["battle"] = sys.modules["__main__"]; main(sys.argv[1], sys.argv[2], sys.argv[3:])
