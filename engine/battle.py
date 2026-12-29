"""BATTLE MAP: a myth told as a battle seen from above. Thousands of little soldiers, troop counters, no narrator.

2D only (numpy + OpenCV): no 3D render, no photos, no pictures of other people. Test of 29 Dec 2026, see PLAYBOOK.
Usage: python3 battle.py out.mp4            the whole video
       python3 battle.py out.jpg 2 6 11     contact sheet of those seconds
"""
import os, sys, subprocess
import numpy as np, cv2
import multiprocessing as mp
import scipy.io.wavfile as wavfile
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(0)
W, H, FPS, DUR = 1080, 1920, 30, 17.0
HERE = os.path.dirname(os.path.abspath(__file__))
WS, TX = 1500, 1.5                                  # world is WS x WS units; the ground is painted at TX pixels per unit
GOLD, DEAD, ICE, FIRE = (226, 168, 60), (112, 190, 128), (110, 168, 226), (232, 84, 40)      # RGB
R = np.random.default_rng(7)

def ss(a, b, x):
    k = np.clip((x - a) / (b - a), 0, 1); return k * k * (3 - 2 * k)
def noise(n, cells, seed, octs=5):
    r = np.random.default_rng(seed); o = np.zeros((n, n), np.float32); a = 1.0; tot = 0
    for i in range(octs):
        g = r.random((cells * 2 ** i + 3,) * 2).astype(np.float32)
        o += a * cv2.resize(g, (n, n), interpolation=cv2.INTER_CUBIC); tot += a; a *= 0.52
    return o / tot

# ---------------- ground ----------------
N = int(WS * TX); yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) / TX
def coast(y): return 1215 + 45 * np.sin(y / 130) + 24 * np.sin(y / 47 + 1)
def ground():
    h = noise(N, 5, 1, 7); fine = noise(N, 60, 2, 4)
    e = h * 260 + fine * 26
    gx, gy = cv2.Sobel(e, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(e, cv2.CV_32F, 0, 1, ksize=3) / 8
    lit = np.clip(0.80 - (gx + gy) * 0.42, 0.25, 1.25)[..., None]
    snow = ss(0.42, 0.56, h + 0.30 * (fine - 0.5))[..., None]
    rock = np.array([66, 60, 56], np.float32) + (fine[..., None] - 0.5) * 60; white = np.array([196, 206, 220], np.float32)
    g = (rock * (1 - snow) + white * snow) * lit
    p = np.exp(-((xx - 750 - 14 * np.sin(yy / 60)) / 60) ** 2)[..., None] * 0.55 * ss(1500, 300, yy)[..., None]
    g = g * (1 - p) + np.array([92, 78, 64], np.float32) * lit * p                     # trodden road
    d = xx - coast(yy) + 26 * (fine - 0.5)                                              # sea to the east
    sea = ss(-4, 6, d)[..., None]; deep = ss(0, 190, d)[..., None]
    w = (np.array([52, 104, 122], np.float32) * (1 - deep) + np.array([14, 38, 58], np.float32) * deep) * (0.8 + 0.5 * noise(N, 40, 5, 3)[..., None])
    g = g * (1 - sea) + w * sea
    foam = np.exp(-((d - 6) / 7) ** 2)[..., None] * 0.75; g = g * (1 - foam) + 225 * foam
    return hall(np.clip(g, 0, 255).astype(np.uint8))

def hall(g):
    """Valhalla: a roof of shields and a row of doors with light behind them."""
    im = Image.fromarray(g); s = TX; x0, x1, y0, y1 = 330, 1170, 60, 210
    sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).rectangle([x0 * s - 10, y0 * s, x1 * s + 26, y1 * s + 44], fill=190)
    im.paste((8, 9, 14), (0, 0), sh.filter(__import__("PIL.ImageFilter", fromlist=["x"]).GaussianBlur(12)))
    d = ImageDraw.Draw(im); mid = (y0 + y1) / 2
    for r, y in enumerate(np.arange(y0, y1 - 8, 11)):
        k = 1.12 if y < mid else 0.74
        for x in np.arange(x0 + (r % 2) * 7, x1, 14):
            c = k * R.uniform(0.82, 1.12); a = [(x - 8) * s, (y - 8) * s, (x + 8) * s, (y + 8) * s]
            d.ellipse(a, fill=tuple(int(min(255, v * c)) for v in (176, 128, 52)), outline=(62, 40, 18), width=2)
            d.ellipse([(x - 2) * s, (y - 2) * s, (x + 2) * s, (y + 2) * s], fill=(236, 206, 140))
    d.rectangle([(x0 - 10) * s, (mid - 4) * s, (x1 + 10) * s, (mid + 4) * s], fill=(92, 58, 28))
    d.rectangle([(x0 - 4) * s, (y1 - 6) * s, (x1 + 4) * s, (y1 + 26) * s], fill=(44, 29, 18))
    for x in np.arange(x0 + 12, x1 - 8, 24): d.rectangle([x * s, y1 * s, (x + 12) * s, (y1 + 26) * s], fill=(255, 206, 112))
    return np.asarray(im)

# ---------------- armies: every soldier has a place (u, v) in a block that moves by keyframes (t, cx, cy, w, h) ----------------
class Army:
    def __init__(s, n, col, keys, lag, dies, seed, turn=False):
        r = np.random.default_rng(seed); w, h = keys[-1][3:5]
        nx = int(np.sqrt(n * w / h)); ny = n // nx; u, v = np.meshgrid((np.arange(nx) + .5) / nx, (np.arange(ny) + .5) / ny)
        s.u, s.v = u.ravel(), v.ravel(); s.n = len(s.u); s.keys = np.array(keys, float); s.lag = lag(s.u, s.v) + r.random(s.n) * 0.18
        s.j = r.normal(0, 1.5, (s.n, 2)); s.ph = r.random(s.n) * 6.28; s.die = dies(s.u, s.v, r)
        s.col = np.clip(np.array(col) * r.uniform(0.72, 1.2, (s.n, 1)), 0, 255).astype(np.float32)
    def at(s, t):
        k = s.keys; q = t - s.lag; o = []
        for c in range(1, 5):
            y = np.zeros(s.n); y[:] = k[0, c]
            for a, b in zip(k[:-1], k[1:]): y += (b[c] - a[c]) * ss(a[0], b[0], q)
            o.append(y)
        cx, cy, w, h = o
        return (cx + (s.u - .5) * w + s.j[:, 0] + 1.4 * np.sin(t * 9 + s.ph) + 7 * np.sin(s.v * 9 + t * 1.4),
                cy + (s.v - .5) * h + s.j[:, 1] + 1.4 * np.cos(t * 8 + s.ph) + 7 * np.sin(s.u * 11 + t * 1.2))

T_CLASH, T_BURN = 8.6, 12.6
edge = lambda u, v: np.minimum(np.minimum(u, 1 - u) * 1.5, (1 - v))                      # 0 at the attacked sides of the gold block
ARMIES = [
    Army(9000, GOLD, [(-1.6, 750, 236, 800, 8), (2.4, 750, 560, 700, 270)], lambda u, v: (1 - v) * 1.3,
         lambda u, v, r: T_CLASH + 0.2 + edge(u, v) * 7.2 + r.random(len(u)) * 0.9, 1),
    Army(5200, ICE, [(2.6, 1480, 560, 60, 420), (5.2, 1235, 560, 190, 420), (T_CLASH, 1165, 560, 200, 420), (12.5, 1000, 560, 240, 360)], lambda u, v: u * 0.9,
         lambda u, v, r: np.where(r.random(len(u)) < 0.45, T_CLASH + u * 3 + r.random(len(u)), 99), 2),
    Army(5600, DEAD, [(4.4, -140, 560, 200, 520), (7.0, 190, 560, 250, 480), (T_CLASH, 285, 560, 240, 450), (12.5, 480, 560, 260, 380)], lambda u, v: (1 - u) * 0.8,
         lambda u, v, r: np.where(r.random(len(u)) < 0.45, T_CLASH + (1 - u) * 3 + r.random(len(u)), 99), 3),
    Army(7600, FIRE, [(5.6, 750, 1600, 900, 260), (T_CLASH, 750, 818, 800, 250), (12.5, 750, 740, 640, 250)], lambda u, v: v * 0.5,
         lambda u, v, r: np.where(r.random(len(u)) < 0.3, T_CLASH + v * 3 + r.random(len(u)), 99), 4)]
BURN = 0.0
def sprite(px):
    """A soldier from above: shadow to the lower right, shield lit from the upper left. Returns alpha, light, shadow masks."""
    r = px / 2; m = int(px) + 3; y, x = np.mgrid[0:m, 0:m] - (m - 1) / 2 + 0.0
    a = np.clip(r + .5 - np.hypot(x + .8, y + .8), 0, 1); sh = np.clip(r + .7 - np.hypot(x - 1, y - 1), 0, 1) * 0.6
    return a, np.clip(1.0 - 0.34 * (x + y) / r, 0.45, 1.6), sh, m

def stamp(fr, X, Y, col, spr):
    a, li, sh, m = spr; ok = (X > m) & (X < W - m) & (Y > m + 250) & (Y < 1450); X, Y, col = X[ok].astype(int) - m // 2, Y[ok].astype(int) - m // 2, col[ok]
    for q in range(2):
        for i in range(m):
            for j in range(m):
                al = (sh if q == 0 else a)[i, j]
                if al < 0.03: continue
                p = fr[Y + i, X + j]; fr[Y + i, X + j] = p * (1 - al) if q == 0 else p * (1 - al) + col * (li[i, j] * al)

# ---------------- beasts ----------------
def serpent(t):
    """Points (x, y, radius) from tail to head: out of the sea, along the shore, head on the plain."""
    k = ss(2.9, 5.0, t); s = np.linspace(0, 1, 260); reach = 0.10 + 0.90 * k
    x = 1480 - 400 * np.sin(s * reach * 2.15) * s ** .7 + 34 * np.sin(s * 15 - t * 2.6) * (1 - s * .5) * k
    y = 1420 - 560 * s * reach + 40 * np.cos(s * 9 - t * 2)
    return x + (1 - k) * 220, y, 58 * np.clip(s * 5, 0.1, 1) * (1 - 0.42 * ss(.55, 1, s))

def draw_serpent(fr, t, cam):
    if t < 2.9 or t > T_BURN + 2.2: return
    x, y, r = serpent(t); s = cam[2]; X, Y = (x - cam[0]) * s + W / 2, (y - cam[1]) * s + MID; rr = r * s; n = len(X) - 14
    tx, ty = np.gradient(X), np.gradient(Y); l = np.hypot(tx, ty) + 1e-6; tx, ty = tx / l, ty / l
    ln = np.cumsum(l); C = lambda px, py, q, c: cv2.circle(fr, (int(px * 8), int(py * 8)), max(4, int(q * 8)), [float(v) for v in c], -1, cv2.LINE_AA, 3)
    for i in range(n): C(X[i] + 14 * s, Y[i] + 20 * s, rr[i], (9, 12, 17))
    body = np.array([44, 66, 54.]); r0 = np.random.default_rng(4)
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
    if np.sin(t * 5) > -.2: 
        for sg in (-1, 1): cv2.polylines(fr, I(P([(2.6, 0), (3.2, .04 * sg), (3.6, .22 * sg)])), False, (150, 30, 34), max(2, int(q * .07)), cv2.LINE_AA)
    cv2.fillPoly(fr, I(P(full, 14 * s, 20 * s)), (9, 12, 17), cv2.LINE_AA)
    for f, k in ((1, .6), (.88, .9), (.7, 1.12), (.45, 1.3)): cv2.fillPoly(fr, I(P((full - [1, 0]) * f + [1, 0], -q * (1 - f) * .2, -q * (1 - f) * .35)), (body * k).tolist(), cv2.LINE_AA)
    for sg in (-1, 1):
        cv2.polylines(fr, I(P([(-.6, .5 * sg), (.5, .78 * sg), (1.7, .5 * sg)])), False, (16, 24, 20), max(2, int(q * .12)), cv2.LINE_AA)
        e = P([(1.45, .60 * sg)])[0]; C(e[0], e[1], q * .12, (236, 176, 40)); C(e[0], e[1], q * .05, (10, 8, 6))
        e = P([(2.45, .16 * sg)])[0]; C(e[0], e[1], q * .04, (8, 10, 9))

def draw_wolf(fr, t, cam):
    """Fenrir running, from above. Built from fur strokes, not from flat shapes."""
    if t < 5.0 or t > T_BURN + 2.2: return
    s = cam[2] * 1.35; k = ss(5.0, 7.4, t) * .8 + ss(8.4, 9.6, t) * .2; x, y = -110 + 590 * k, 345 + 75 * k + 4 * np.sin(t * 13)
    X, Y = (x - cam[0]) * cam[2] + W / 2, (y - cam[1]) * cam[2] + MID; g = np.sin(t * 13) * 16; r = np.random.default_rng(3)
    # spines: (points, half widths, strokes, stroke length, brightness)
    legs = [([(42, 15 * q), (70 + g * q, 27 * q), (96 + g * q, 27 * q)], (9, 6, 6), 120, 7, .75) for q in (-1, 1)] + [([(-52, 14 * q), (-72 - g * q, 26 * q), (-94 - g * q, 25 * q)], (11, 6, 5), 120, 7, .75) for q in (-1, 1)]
    parts = legs + [([(-66, 0), (-104, 6 + g * .3), (-146, 10 + g * .8)], (6, 12, 3), 320, 15, .9), ([(-74, 0), (-40, 0), (0, 0), (40, 0), (68, 0)], (15, 23, 21, 29, 19), 1500, 14, 1),
                    ([(60, 0), (84, 0), (104, 0), (138, 0)], (20, 21, 13, 6), 700, 7, 1.12)]
    def path(p, wd, m):
        u = r.random(m) * (len(p) - 1); i = u.astype(int); f = u - i; p, wd = np.array(p, float), np.array(wd, float); d = p[i + 1] - p[i]; d /= np.hypot(*d.T)[:, None]
        v = np.clip(r.normal(0, .5, m), -1, 1); w_ = wd[i] * (1 - f) + wd[i + 1] * f; return p[i] + (p[i + 1] - p[i]) * f[:, None] + np.stack([-d[:, 1], d[:, 0]], 1) * (v * w_)[:, None], d, v, w_
    for shadow in (1, 0):
        for p, wd, m, ln, br in parts:
            q, d, v, w_ = path(p, wd, m); o = np.array([12, 17]) * shadow
            for (a, b), (dx, dy), vv in zip(q, d, v):
                c = br * r.uniform(.45, 1.5) * (1.25 - .55 * vv * np.sign(dx or 1)) * (.62 if abs(vv) < .22 else 1); e = (a - (dx * .9 - dy * vv * .45) * ln, b - (dy * .9 + dx * vv * .45) * ln * np.sign(-1))
                cv2.line(fr, (int(X + (a + o[0]) * s), int(Y + (b + o[1]) * s)), (int(X + (e[0] + o[0]) * s), int(Y + (e[1] + o[1]) * s)), (8, 9, 12) if shadow else (62 * c, 62 * c, 68 * c), 3 if shadow else 1 + (r.random() < .4), cv2.LINE_AA)
    P = lambda pts: [np.array([[X + a * s, Y + b * s] for a, b in pts], np.int32)]
    for q in (-1, 1):
        cv2.fillPoly(fr, P([(72, 9 * q), (58, 27 * q), (82, 19 * q)]), (48, 47, 52), cv2.LINE_AA); cv2.fillPoly(fr, P([(73, 12 * q), (63, 23 * q), (79, 17 * q)]), (18, 17, 20), cv2.LINE_AA)
        cv2.circle(fr, P([(103, 9 * q)])[0][0].tolist(), max(2, int(2.4 * s)), (255, 184, 50), -1, cv2.LINE_AA)
    cv2.circle(fr, P([(138, 0)])[0][0].tolist(), max(3, int(4 * s)), (12, 11, 13), -1, cv2.LINE_AA)

# ---------------- frame ----------------
MID = 830
CAM = np.array([(0, 750, 420, 1.12), (2.5, 750, 480, 1.10), (4.6, 960, 700, .98), (6.6, 560, 600, .98), (8.4, 750, 760, .92), (11.6, 750, 640, 1.12), (14.6, 750, 740, .80), (17, 750, 740, .77)], float)
def camera(t):
    c = [CAM[0, i] + sum((b[i] - a[i]) * ss(a[0], b[0], t) for a, b in zip(CAM[:-1], CAM[1:])) for i in (1, 2, 3)]
    if t > T_CLASH: c[0] += 2.5 * np.sin(t * 47) * np.exp(-(t - T_CLASH) * 1.5); c[1] += 3 * np.sin(t * 53) * np.exp(-(t - T_CLASH) * 1.5)
    return c
G = 375; gy, gx = np.mgrid[0:G, 0:G].astype(np.float32) * WS / G
NZ = noise(G, 9, 11, 5); FIELD = np.hypot(gx - 750, (gy - 1150) * .95) + (NZ - .5) * 520
def burn_r(t): return -200 + 1750 * ss(T_BURN - .3, 16.0, t)

def frame(t):
    cam = camera(t); s = cam[2]; M = np.array([[s / TX, 0, W / 2 - cam[0] * s], [0, s / TX, MID - cam[1] * s]], np.float32)
    fr = cv2.warpAffine(GND, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    fr *= np.array([.90, .95, 1.06]) * (1 - .22 * ss(6, 12, t))
    Mg = np.array([[s * WS / G, 0, W / 2 - cam[0] * s], [0, s * WS / G, MID - cam[1] * s]], np.float32)
    rad = burn_r(t); heat = np.zeros((G, G), np.float32)
    if t > T_BURN - .4:
        d = FIELD - rad; bur = ss(10, -70, d); fr *= 1 - .88 * cv2.warpAffine(bur, Mg, (W, H), borderMode=cv2.BORDER_REPLICATE)[..., None]
        heat += 1.5 * np.exp(-((d + 15) / 34) ** 2) + .55 * ss(0, -60, d) * np.clip((NZ + .10 * np.sin(gx / 60 + t * 3) * np.sin(gy / 47 - t * 4) - .56) * 9, 0, 1) * np.exp(np.clip(d, -900, 0) / 520)
    if t > 14.6:                                                                           # the new, green world
        gr = cv2.warpAffine(ss(-60, -420, FIELD - rad) * ss(.38, .60, NZ + .5 * ss(14.6, 16.8, t) - .22), Mg, (W, H), borderMode=cv2.BORDER_REPLICATE)[..., None] * ss(14.6, 16.4, t)
        base = cv2.warpAffine(GND, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32).mean(2, keepdims=True) / 255
        land = cv2.warpAffine((gx < coast(gy)).astype(np.float32), Mg, (W, H), borderMode=cv2.BORDER_REPLICATE)[..., None]
        fr = fr * (1 - gr) + gr * (base * (np.array([122, 158, 84]) * land + np.array([70, 150, 190]) * (1 - land)) + 14); heat *= 1 - .9 * ss(14.8, 16.2, t)
    spr = sprite(max(4.0, 6.0 * s)); draw_serpent(fr, t, cam); alive = []
    for i, a in enumerate(ARMIES):
        x, y = a.at(t); gi = np.clip((np.stack([y, x]) * G / WS).astype(int), 0, G - 1); f = FIELD[gi[0], gi[1]]
        on = (t < a.die) & ((f > rad) if t > T_BURN - .4 else True); alive.append(on.mean())
        seen = t > a.keys[0, 0] if i else np.ones(a.n, bool); X, Y = (x - cam[0]) * s + W / 2, (y - cam[1]) * s + MID
        down = ~on & seen & (f > rad)
        xd, yd = a.at(T_CLASH + 1); z = down
        if z.any(): stamp(fr, X[z] * .25 + ((xd[z] - cam[0]) * s + W / 2) * .75, Y[z] * .25 + ((yd[z] - cam[1]) * s + MID) * .75, a.col[z] * .22, spr)
        z = on & seen; stamp(fr, X[z], Y[z], a.col[z], spr)
        if i == 3 and t > 5.6:                                                             # Muspell's sons carry their own light
            hx = np.histogram2d(y[z], x[z], bins=G, range=((0, WS), (0, WS)))[0].astype(np.float32); heat += np.clip(cv2.GaussianBlur(hx, (0, 0), 5) * .45, 0, .34)
    draw_wolf(fr, t, cam)
    if T_CLASH - .2 < t < T_BURN + 1.5:                                                    # sparks along the three fronts
        k = ss(T_CLASH - .1, T_CLASH + .4, t) * ss(T_BURN + 1.5, T_BURN, t); g = np.zeros((G, G), np.float32); r = np.random.default_rng(int(t * FPS)); q = ss(T_CLASH, 12.5, t) * 110
        for x0, y0, x1, y1, n in ((400 + q, 430, 400 + q, 690, 60), (1085 - q, 430, 1085 - q, 690, 60), (430 + q, 700 - q * .5, 1070 - q, 700 - q * .5, 110)):
            u = r.random(n); px = x0 + (x1 - x0) * u + r.normal(0, 13, n); py = y0 + (y1 - y0) * u + r.normal(0, 13, n); np.add.at(g, ((py * G / WS).astype(int), (px * G / WS).astype(int)), r.random(n) * 7)
        heat += k * cv2.GaussianBlur(g, (0, 0), 1.7)
    if heat.max() > 0:
        h = np.clip(cv2.warpAffine(heat, Mg, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), 0, 1.6)[..., None]
        glow = cv2.resize(cv2.GaussianBlur(cv2.resize(h[..., 0], (W // 8, H // 8)), (0, 0), 7), (W, H))[..., None]
        fr += h * np.array([255, 150, 48]) * .9 + h ** 3 * np.array([60, 90, 80]) + glow * np.array([200, 74, 18]) * .6
    r = np.random.default_rng(5); P = r.random((110, 4)); e = ss(6.5, 9, t)                 # snow turns into embers
    for a, b, c, d in P:
        px, py = ((a + t * (.03 + .05 * c) + .02 * np.sin(t * 2 + d * 6)) % 1) * W, 260 + ((b + t * (.10 + .12 * c) * (1 if d > e else -1)) % 1) * 1130
        cv2.circle(fr, (int(px), int(py)), 1 + int(2.4 * c), (255, 158, 60) if d < e else (225, 232, 244), -1, cv2.LINE_AA)
    fr *= VIG
    return np.clip(fr, 0, 255).astype(np.uint8), alive

_y = np.arange(H, dtype=np.float32); VIG = (ss(330, 470, _y) * ss(1390, 1180, _y))[:, None, None]
VIG = VIG * (1 - .20 * ((np.arange(W) - W / 2) / (W / 2)) ** 2)[None, :, None]

# ---------------- words ----------------
F = lambda s, w=600, f="Cinzel": (lambda o: (o.set_variation_by_axes([w]), o)[1])(ImageFont.truetype(f"{HERE}/fonts/{f}.ttf", s))
TITLE, NAME, NUM, HEAD, SUB, TINY = F(84, 700), F(25, 700), F(38, 700), F(60, 700), F(41, 500, "EBGaramond"), F(24, 500, "EBGaramond")
STEPS = [(0, "432,000 dead warriors", "march out of Odin's hall."), (2.7, "The sea breaks open", "The giants land, and so does the World Serpent."),
         (4.9, "Loki brings the dead", "Hel's people follow him. Fenrir is coming too."), (6.8, "The sky splits", "The sons of Muspell ride in, burning."),
         (8.6, "Nobody wins", "Odin, Thor, Loki and Fenrir all die here."), (12.7, "Then the world burns", "And after the fire, it grows back green.")]
TEAMS = [("ODIN'S DEAD", GOLD, -1), ("GIANTS", ICE, 2.7), ("HEL'S DEAD", DEAD, 4.9), ("MUSPELL", FIRE, 6.8)]
def words(fr, t, alive):
    im = Image.fromarray(fr); d = ImageDraw.Draw(im)
    d.text((W / 2, 205), "RAGNARÖK", font=TITLE, fill=(240, 232, 214), anchor="mm")
    for i, (n, c, t0) in enumerate(TEAMS):
        x = 165 + i * 250; k = float(ss(t0, t0 + .3, t)); mix = lambda a, b: tuple(int(p * (1 - k) + q * k) for p, q in zip(a, b))
        d.text((x, 292), n if k > .5 else "?", font=NAME, fill=mix((92, 92, 98), c), anchor="mm")
        txt = (f"{int(round(432000 * alive[0] / 100) * 100):,}" if i == 0 else ("ALIVE" if alive[i] > .02 else "GONE")) if k > .5 else "—"
        if i and k > .5: txt = "NO COUNT" if alive[i] > .02 else "0"
        d.text((x, 338), txt, font=NUM if i == 0 or txt in ("0", "—") else F(27, 600), fill=mix((92, 92, 98), (245, 240, 230)), anchor="mm")
        d.rectangle([x - 92, 368, x + 92, 371], fill=(48, 48, 54)); d.rectangle([x - 92, 368, x - 92 + 184 * alive[i] * k, 371], fill=c)
    j = max(i for i, s in enumerate(STEPS) if t >= s[0]); t0, a, b = STEPS[j]; k = 1.0 if j == 0 else float(ss(t0, t0 + .22, t)); f = lambda c: tuple(int(v * k) for v in c)
    d.text((W / 2, 1300 + 14 * (1 - k)), a, font=HEAD, fill=f((246, 238, 220)), anchor="mm", stroke_width=3, stroke_fill=(6, 7, 10))
    d.text((W / 2, 1368 + 14 * (1 - k)), b, font=SUB, fill=f((214, 208, 196)), anchor="mm", stroke_width=2, stroke_fill=(6, 7, 10))
    for i, s in enumerate(STEPS):
        x = W / 2 - 270 + i * 92; e = (STEPS[i + 1][0] if i < 5 else DUR); q = float(np.clip((t - s[0]) / (e - s[0]), 0, 1))
        d.rectangle([x, 1424, x + 80, 1427], fill=(58, 56, 54)); d.rectangle([x, 1424, x + 80 * q, 1427], fill=GOLD)
    d.text((W / 2, 1466), "Number: Grímnismál 23. Losses are simulated.", font=TINY, fill=(150, 146, 138), anchor="mm")
    return np.asarray(im)

GND = None
def init(g): global GND; GND = g
def one(i): t = i / FPS; f, a = frame(t); return words(f, t, a).tobytes()

def sound(path):
    import cine
    rng = np.random.default_rng(5); n = int(DUR * cine.SR); bed = np.zeros(n)
    fx = [(0, "rumble", .5), (.1, "deep", .7), (2.6, "splash", .8), (2.7, "boom", .8), (3.0, "rumble", .6), (4.8, "tension", .7), (4.9, "deep", .8), (6.7, "thunder", .9), (T_CLASH, "boom", 1.0),
          (12.5, "whoosh", .8), (12.7, "boom", 1.0), (12.9, "rumble", .8), (14.2, "rumble", .5)] + [(T_CLASH + .1 + i * .19 + rng.random() * .12, "clang", .10 + .12 * rng.random()) for i in range(19)]
    for t, k, g in fx:
        e = cine.effect(k, rng); e = e / np.abs(e).max() * g * (.4 if k in ("deep", "tension") else 1); i = int(t * cine.SR); e = e[:n - i]; bed[i:i + len(e)] += e
    fire = cine._bp(rng.standard_normal(n), 200, 2400); tt = np.arange(n) / cine.SR; bed += fire / np.abs(fire).max() * .5 * ss(12.3, 13.5, tt)
    wavfile.write(path + ".fx.wav", cine.SR, (np.clip(bed, -1, 1) * 32767).astype(np.int16))
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-ss", "30", "-t", str(DUR), "-i", f"{HERE}/../audio/thunder-of-the-gods_inst.mp3", "-i", path + ".fx.wav", "-filter_complex",
        f"[0:a]aformat=channel_layouts=stereo,volume=0.55[m];[1:a]aformat=channel_layouts=stereo,volume=0.8[x];[m][x]amix=inputs=2:normalize=0,afade=t=out:st={DUR - .5}:d=0.5,loudnorm=I=-14:TP=-2,aresample=44100[a]", "-map", "[a]", path], check=True)
    os.remove(path + ".fx.wav")

if __name__ == "__main__":
    out = sys.argv[1]; init(ground())
    if len(sys.argv) > 2:
        fs = [np.frombuffer(one(int(float(t) * FPS)), np.uint8).reshape(H, W, 3) for t in sys.argv[2:]]
        Image.fromarray(np.hstack(fs)).resize((540 * len(fs), 960), Image.LANCZOS).save(out, quality=90); sys.exit()
    sound(out + ".wav")
    ff = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", out + ".wav", "-c:v", "libx264", "-crf", "23", "-preset", "medium",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", str(DUR), out], stdin=subprocess.PIPE)
    with mp.Pool(4) as p:
        for b in p.imap(one, range(int(DUR * FPS)), chunksize=4): ff.stdin.write(b)
    ff.stdin.close(); ff.wait(); os.remove(out + ".wav")
