"""CINE: second-generation look for the narrated videos (test, 22 Dec 2026; see PLAYBOOK before using it).

What changes against short.py: every shot fills the screen, the paintings keep their own colour, the camera travels to
what the voice is naming (several shots per sentence, cut on the word), water / cloth / fire move, captions are large and
come in short groups, and there are sound effects. Same voice, same text, figures still only from public-domain paintings.

A script defines LINES (display, say), a function shots(cue, line) -> [Shot], and sfx(cue) -> [(time, kind, gain)], and calls main().
Cameras are (centre x, centre y, width) in the picture's pixels; the height follows from 9:16.
"""
import os, sys, subprocess, pickle, hashlib
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import scipy.io.wavfile as wavfile
from scipy.signal import butter, sosfilt
import nr, narrate
from nr import Card, B, GOLD, LIGHT

cv2.setNumThreads(0)      # OpenCV threads started before the render forks would hang its workers
W, H, FPS = nr.W, nr.H, nr.FPS
HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "..", "images")
SR = 44100
G = 8                                              # the camera/warp grid is computed at 1/G and enlarged
CAP_Y = 1290                                       # centre of the captions (above the app buttons and text)

def ease(k):
    k = min(1.0, max(0.0, k)); return k * k * (3 - 2 * k)
def out(k):
    k = min(1.0, max(0.0, k)); return 1 - (1 - k) ** 3

# ---------------- pictures ----------------
def load(name):
    return cv2.imread(os.path.join(IMG, name + ".jpg"))

def _curve(img, contrast=1.10, sat=1.06, cool=6):
    """Light grade: keeps the painter's colours, a little more contrast, cooler shadows."""
    x = np.arange(256, dtype=np.float32) / 255
    y = np.clip((x - 0.5) * contrast + 0.485, 0, 1)
    lut = np.stack([np.clip(y * 255 + cool * (1 - x) ** 2, 0, 255), y * 255, np.clip(y * 255 - cool * 0.4 * (1 - x) ** 2, 0, 255)], 1)
    im = cv2.LUT(img, lut.astype(np.uint8)[None])
    g = cv2.cvtColor(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    return cv2.addWeighted(im, sat, g, 1 - sat, 0)

def border(im, m):
    """Replace the m-pixel edge (printed frame, scan border) with a mirror of what is next to it; coordinates do not move."""
    return cv2.copyMakeBorder(im[m:-m, m:-m], m, m, m, m, cv2.BORDER_REFLECT)

def painting(name):
    return _curve(load(name))

def engraving(name, dark, light, gamma=1.0, edge=0):
    """Line art on white paper: ink -> dark, paper -> light (RGB), so it does not glare next to the paintings."""
    im = load(name); im = border(im, edge) if edge else im
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    x = (np.arange(256, dtype=np.float32) / 255)[:, None] ** gamma
    lut = np.array(dark[::-1], np.float32) * (1 - x) + np.array(light[::-1], np.float32) * x
    return cv2.LUT(cv2.cvtColor(g, cv2.COLOR_GRAY2BGR), lut.astype(np.uint8)[None])

# ---------------- movement inside the picture (X, Y in picture pixels -> offsets) ----------------
def _g(X, Y, cx, cy, rx, ry):
    return np.exp(-(((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2))

def push(cx, cy, rx, ry, dx, dy, f):
    """A soft region moves by (dx, dy) * f(t): a head that lunges, a chest that breathes."""
    def w(X, Y, t):
        g = _g(X, Y, cx, cy, rx, ry) * f(t); return -dx * g, -dy * g
    return w

def flutter(cx, cy, rx, ry, amp, wl=160, speed=5.0):
    """Travelling wave in a soft region: hair, beard, cloak."""
    def w(X, Y, t):
        g = _g(X, Y, cx, cy, rx, ry) * amp; p = X * 2 * np.pi / wl
        return g * 0.5 * np.sin(p * 0.7 + t * speed), g * np.sin(p + Y / wl + t * speed)
    return w

def sea(y0, amp=9, wl=210):
    """Everything below y0 rolls like water, more the nearer it is."""
    def w(X, Y, t):
        m = np.clip((Y - y0) / 260, 0, 1) * amp
        return (m * 0.8 * np.sin(X * 6.28 / wl + t * 2.1 + Y / 90),
                m * np.sin(X * 6.28 / (wl * 1.7) - t * 1.7 + Y / 60) + m * 0.4 * np.sin(X * 6.28 / 90 + t * 3))
    return w

def rock(cx, cy, rx, ry, deg=3.0, heave=14, period=3.4):
    """A boat: turns and heaves as one piece, blending into the water around it."""
    def w(X, Y, t):
        g = np.clip(1.6 * _g(X, Y, cx, cy, rx, ry), 0, 1)
        a = np.radians(deg) * np.sin(6.28 * t / period)
        return g * a * (Y - cy), g * (-a * (X - cx) + heave * np.sin(6.28 * t / period + 1.2))
    return w

# ---------------- things in the air (drawn over the frame) ----------------
def rain(n=150, seed=1, a=70):
    r = np.random.default_rng(seed); P = r.random((n, 3))
    def d(f, t, k, cam):
        lay = np.zeros((H // 2, W // 2, 3), np.uint8)
        for x, y, s in P:
            v = 1.6 + s; yy = ((y + t * v) % 1.15 - 0.1) * H / 2; xx = ((x - t * 0.25 * v) % 1.1) * W / 2
            L = 26 + 34 * s
            cv2.line(lay, (int(xx), int(yy)), (int(xx - L * 0.16), int(yy + L)), (int(a), int(a * .92), int(a * .85)), 1, cv2.LINE_AA)
        return cv2.add(f, cv2.resize(lay, (W, H)))
    return d

def specks(n=70, seed=2, col=(90, 170, 255), vy=-90, vx=25, size=2.2, a=0.9):
    """Embers (up, warm) or bubbles / snow (other colours and speeds). col is BGR."""
    r = np.random.default_rng(seed); P = r.random((n, 4))
    def d(f, t, k, cam):
        lay = np.zeros((H // 2, W // 2, 3), np.uint8)
        for x, y, s, p in P:
            yy = (y * H + vy * (0.5 + s) * t) % H; xx = (x * W + vx * t + 22 * np.sin(t * 1.3 + p * 6.3)) % W
            b = a * (0.55 + 0.45 * np.sin(t * 4 + p * 6.3))
            cv2.circle(lay, (int(xx / 2), int(yy / 2)), max(1, int(size * (0.5 + s))), [c * b for c in col], -1, cv2.LINE_AA)
        return cv2.add(cv2.add(f, cv2.resize(cv2.GaussianBlur(lay, (0, 0), 4), (W, H))), cv2.resize(lay, (W, H)))
    return d

def spray(x, y, ang, at=0.0, n=130, seed=3, col=(70, 230, 150), speed=1500, spread=0.35, g=700):
    """Jet of drops from a point given in PICTURE pixels (venom, sea spray). at = seconds into the shot."""
    r = np.random.default_rng(seed); P = np.stack([r.random(n), r.normal(0, spread, n), r.random(n), r.random(n)], 1)
    def d(f, t, k, cam):
        cx, cy, cw = cam; s = W / cw; ox = (x - cx) * s + W / 2; oy = (y - cy) * s + H / 2
        lay = np.zeros((H // 2, W // 2, 3), np.uint8)
        for b, da, sp, q in P:
            u = t - at - b * 0.45
            if u <= 0 or u > 1.1: continue
            v = speed * (0.45 + 0.8 * sp); th = ang + da
            px, py = ox + v * u * np.cos(th), oy + v * u * np.sin(th) + g * u * u / 2
            v2 = np.array([np.cos(th) * v, np.sin(th) * v + g * u]) * 0.018
            cv2.line(lay, (int(px / 2), int(py / 2)), (int((px - v2[0]) / 2), int((py - v2[1]) / 2)),
                     [c * (1 - u / 1.1) for c in col], 2 + int(3 * q), cv2.LINE_AA)
        return cv2.add(cv2.add(f, cv2.resize(cv2.GaussianBlur(lay, (0, 0), 7), (W, H))), cv2.resize(lay, (W, H)))
    return d

def flash(at, col=(255, 245, 230), peak=0.75, dur=0.35, double=True):
    def d(f, t, k, cam):
        u = t - at
        if u < 0 or u > dur: return f
        p = peak * (1 - u / dur) ** 2 * (0.25 if double and 0.07 < u < 0.13 else 1)
        return cv2.addWeighted(f, 1 - p * 0.5, np.full_like(f, col), p, 0)
    return d

def firelight(cx, cy, r=900):
    yy, xx = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32)
    m = np.exp(-(((xx * 8 - cx) / r) ** 2 + ((yy * 8 - cy) / r) ** 2))[..., None]
    warm = np.array([8, 60, 130], np.float32)
    def d(f, t, k, cam):
        b = 0.75 + 0.15 * np.sin(t * 9) + 0.10 * np.sin(t * 23 + 1)
        return cv2.add(f, cv2.resize((m * warm * b).astype(np.uint8), (W, H)))
    return d

def arrows(times, target, seed=4, col=(40, 52, 66), ang0=0.12):
    """Arrows that fly in from the left and stop at `target` (picture pixels), one per time in `times`."""
    r = np.random.default_rng(seed); J = r.normal(0, 1, (len(times), 3))
    def d(f, t, k, cam):
        cx, cy, cw = cam; s = W / cw; f = f.copy()
        for at, (a, b, c) in zip(times, J):
            u = (t - at) / 0.16
            if u < 0: continue
            th = ang0 + 0.10 * c; ex = (target[0] + 45 * a - cx) * s + W / 2; ey = (target[1] + 90 * b - cy) * s + H / 2
            q = 1 - min(1, u); wob = 0.03 * np.exp(-(t - at) * 5) * np.sin((t - at) * 60) if u >= 1 else 0
            dx, dy = np.cos(th + wob), np.sin(th + wob); tx, ty = ex - q * 1500 * dx, ey - q * 1500 * dy; L = 430
            p = lambda m, n=0: (int(tx - m * dx - n * dy), int(ty - m * dy + n * dx))
            cv2.line(f, p(0), p(L), (225, 232, 238), 15, cv2.LINE_AA); cv2.line(f, p(0), p(L), col, 9, cv2.LINE_AA)
            cv2.fillPoly(f, [np.array([p(-26), p(26, 16), p(26, -16)])], col, cv2.LINE_AA)
            for n in (1, -1): cv2.fillPoly(f, [np.array([p(L - 90), p(L - 60, 22 * n), p(L + 10, 22 * n), p(L)])], (60, 70, 190), cv2.LINE_AA)
        return f
    return d

def drops(x, y0, y1, times, col=(80, 235, 160)):
    """Drops that fall from y0 to y1 (picture pixels) and burst."""
    def d(f, t, k, cam):
        cx, cy, cw = cam; s = W / cw; lay = np.zeros_like(f)
        px = int((x - cx) * s + W / 2); a, b = (y0 - cy) * s + H / 2, (y1 - cy) * s + H / 2
        for at in times:
            u = t - at
            if u < 0: continue
            y = a + 2600 * u * u
            if y < b: cv2.ellipse(lay, (px, int(y)), (9, 22), 0, 0, 360, col, -1, cv2.LINE_AA)
            else:
                v = u - np.sqrt(max(0, b - a) / 2600)
                if v < 0.3:
                    for q in range(9):
                        th = np.pi * (1.1 + 0.8 * q / 8); cv2.circle(lay, (int(px + 330 * v * np.cos(th)), int(b + 330 * v * np.sin(th) + 900 * v * v)), 6, [c * (1 - v / 0.3) for c in col], -1, cv2.LINE_AA)
        return cv2.add(cv2.add(f, cv2.GaussianBlur(cv2.resize(lay, (W // 4, H // 4)), (0, 0), 4).repeat(4, 0).repeat(4, 1)), lay)
    return d

def falling_water(n=420, seed=6, a=0.55):
    """A curtain of falling water: blurred vertical streaks."""
    r = np.random.default_rng(seed); tex = np.zeros((H // 2, W // 4), np.float32)
    for _ in range(n):
        x, y, L = int(r.random() * W / 4), int(r.random() * H / 2), int(60 + 260 * r.random())
        tex[np.arange(y, y + L) % (H // 2), x] += r.random()
    tex = np.clip(cv2.GaussianBlur(tex, (0, 0), 0.9, sigmaY=6) * 330, 0, 255).astype(np.uint8)
    def d(f, t, k, cam):
        l1 = np.roll(tex, int(t * 1500) % (H // 2), 0); l2 = np.roll(tex[:, ::-1], int(t * 950) % (H // 2), 0)
        m = cv2.resize(cv2.addWeighted(l1, a, l2, a * 0.7, 0), (W, H)); return cv2.add(f, cv2.merge([m, cv2.convertScaleAbs(m, alpha=.93), cv2.convertScaleAbs(m, alpha=.78)]))
    return d

def glint(at, p0, p1, dur=0.45):
    """A quick silver streak along an arc (screen pixels): something fast in the water."""
    def d(f, t, k, cam):
        u = (t - at) / dur
        if not 0 <= u <= 1: return f
        lay = np.zeros((H // 2, W // 2, 3), np.uint8); q = np.linspace(max(0, u - 0.25), u, 14)
        x = p0[0] + (p1[0] - p0[0]) * q; y = p0[1] + (p1[1] - p0[1]) * q - 420 * np.sin(np.pi * q)
        P = np.stack([x, y], 1) / 2
        for i in range(13): cv2.line(lay, tuple(int(v) for v in P[i]), tuple(int(v) for v in P[i + 1]), (235, 230, 215), 2 + i, cv2.LINE_AA)
        return cv2.add(cv2.add(f, cv2.resize(cv2.GaussianBlur(lay, (0, 0), 9), (W, H))), cv2.resize(lay, (W, H)))
    return d

# ---------------- shots ----------------
class Shot:
    """a..b on the timeline; cam c0 -> c1; warps; air; shake = [(second in shot, strength)]; dark = 0..1 overall dimming."""
    def __init__(self, a, b, pic, c0, c1, warps=(), air=(), shake=(), curve=ease, tint=None, fade=0.0):
        self.a, self.b, self.pic, self.c0, self.c1 = a, b, pic, c0, c1
        self.warps, self.air, self.shake, self.curve, self.tint, self.fade = warps, air, shake, curve, tint, fade

    def frame(self, T, pics):
        t = T - self.a; k = self.curve(t / (self.b - self.a))
        im = pics[self.pic]; ih, iw = im.shape[:2]
        lw = np.log(self.c0[2]) * (1 - k) + np.log(self.c1[2]) * k
        w = min(float(np.exp(lw)), iw, ih * W / H)
        cx = self.c0[0] * (1 - k) + self.c1[0] * k; cy = self.c0[1] * (1 - k) + self.c1[1] * k
        for at, st in self.shake:
            u = t - at
            if 0 <= u < 0.6:
                q = st * (1 - u / 0.6) ** 2 * w / W
                cx += q * np.sin(u * 71); cy += q * np.cos(u * 89); w *= 1 - 0.05 * (1 - u / 0.6) ** 3
        h = w * H / W
        cx = min(max(cx, w / 2), iw - w / 2); cy = min(max(cy, h / 2), ih - h / 2)
        gx = (np.arange(W // G + 1, dtype=np.float32) * G - W / 2) * (w / W) + cx
        gy = (np.arange(H // G + 1, dtype=np.float32) * G - H / 2) * (w / W) + cy
        X, Y = np.meshgrid(gx, gy); mx, my = X.copy(), Y.copy()
        for f in self.warps:
            dx, dy = f(X, Y, t); mx += dx; my += dy
        if self.warps:
            # bilinear enlargement that keeps the grid points where they are
            ux = np.arange(W, dtype=np.float32) / G; uy = np.arange(H, dtype=np.float32) / G
            MX, MY = np.meshgrid(ux, uy)
            mx = cv2.remap(mx.astype(np.float32), MX, MY, cv2.INTER_LINEAR); my = cv2.remap(my.astype(np.float32), MX, MY, cv2.INTER_LINEAR)
            fr = cv2.remap(im, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        else:
            s = W / w
            fr = cv2.warpAffine(im, np.float32([[s, 0, W / 2 - cx * s], [0, s, H / 2 - cy * s]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        if self.tint is not None:
            fr = cv2.multiply(fr, np.array(list(self.tint[::-1]) + [0], np.float64).reshape(4, 1), dtype=cv2.CV_8U)
        for f in self.air:
            fr = f(fr, t, k, (cx, cy, w))
        if self.fade and t < self.fade:
            fr = cv2.convertScaleAbs(fr, alpha=ease(t / self.fade))
        return fr

# ---------------- captions ----------------
def _font(size): return nr.font("title", size)

def groups(words, times, end, maxc=19):
    """Short groups (1-4 words, up to maxc characters), broken at punctuation."""
    res, cur = [], []
    for i, w in enumerate(words):
        if cur and len(" ".join(words[j] for j in cur) + " " + w) > maxc:
            res.append(cur); cur = []
        cur.append(i)
        if w[-1] in ".,:?!":
            res.append(cur); cur = []
    if cur: res.append(cur)
    # never leave a lone short word on its own unless it ends a sentence
    g = []
    for r in res:
        a = times[r[0]]; g.append([a, None, [words[i] for i in r], [times[i] for i in r]])
    for x, y in zip(g, g[1:]): x[1] = y[0]
    g[-1][1] = end
    return g

_cap = {}
def cap_layer(words, active, size, gold_from=None):
    """(rgb*alpha, 1-alpha, x, y) of one caption state; the word being spoken is gold."""
    key = (tuple(words), active, size, gold_from)
    if key in _cap: return _cap[key]
    f = _font(size); sp = size * 0.28
    d0 = ImageDraw.Draw(Image.new("L", (8, 8)))
    rows, cur = [], []
    for i, w in enumerate(words):
        ww = d0.textlength(w, font=f)
        if cur and (i == gold_from or sum(c[1] for c in cur) + sp * len(cur) + ww > 940): rows.append(cur); cur = []
        cur.append((w, ww, i))
    rows.append(cur)
    lh = int(size * 1.18); hh = lh * len(rows) + 80
    txt = Image.new("RGBA", (W, hh), (0, 0, 0, 0)); sh = Image.new("L", (W, hh), 0)
    d, ds = ImageDraw.Draw(txt), ImageDraw.Draw(sh)
    for r, row in enumerate(rows):
        x = (W - sum(c[1] for c in row) - sp * (len(row) - 1)) / 2; y = 30 + r * lh
        for w, ww, i in row:
            gold = i == active or (gold_from is not None and i >= gold_from)
            ds.text((x, y + 4), w, font=f, fill=255, stroke_width=10, stroke_fill=255)
            d.text((x, y), w, font=f, fill=((255, 190, 84) if gold else (246, 248, 250)) + (255,), stroke_width=4, stroke_fill=(8, 10, 14, 255))
            x += ww + sp
    sh = sh.filter(ImageFilter.GaussianBlur(12)).point(lambda v: int(v * 0.75))
    base = Image.new("RGBA", (W, hh), (0, 0, 0, 0)); base.putalpha(sh); base.alpha_composite(txt)
    a = np.asarray(base).astype(np.uint16); al = a[..., 3:4]
    _cap[key] = ((a[..., 2::-1] * al // 255).astype(np.uint16), 255 - al, hh)
    return _cap[key]

def put(fr, layer, y):
    rgb, inv, hh = layer; y = int(y)
    roi = fr[y:y + hh]; roi[:] = (roi.astype(np.uint16) * inv // 255 + rgb).astype(np.uint8)

_yy = np.arange(H, dtype=np.float32)
_sh = 1 - 0.55 * np.clip((330 - _yy) / 330, 0, 1) ** 1.2 - 0.42 * np.exp(-((_yy - CAP_Y - 40) / 300) ** 2) - 0.45 * np.clip((_yy - 1500) / 420, 0, 1)
_xx = np.arange(W, dtype=np.float32)
SHADE = (np.clip(_sh, 0.2, 1)[:, None] * (1 - 0.22 * ((_xx - W / 2) / (W / 2))[None] ** 2) * 255).astype(np.uint8)
SHADE = cv2.merge([SHADE] * 3)

def label_layer(series, part):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); nr.Label(series, part).draw(im, 3.0, 9.0)
    a = np.asarray(im)[170:300].astype(np.uint16); al = a[..., 3:4]
    return (a[..., 2::-1] * al // 255).astype(np.uint16), 255 - al, 130

# ---------------- narration ----------------
def narration(lines, gap=0.22, lead=0.0):
    """Speaks every line; returns (line starts, line ends, word times per line, voice track 24 kHz). Cached."""
    key = hashlib.md5(repr((lines, gap, lead, narrate.VOICE, narrate.SPEED)).encode()).hexdigest()[:10]
    p = f"/tmp/cine_{key}.pkl"
    if os.path.exists(p): return pickle.load(open(p, "rb"))
    clips = []
    for disp, say, *_ in lines:
        c = narrate.speak(say or disp.replace("|", " "))
        on = np.where(np.abs(c) > 0.01)[0]; clips.append(c[max(0, on[0] - 480): on[-1] + 1900])
    starts, t = [], lead
    for (d, s, *rest), c in zip(lines, clips):
        starts.append(t); t += len(c) / narrate.SR + (rest[0] if rest else gap)
    ends = [s + len(c) / narrate.SR for s, c in zip(starts, clips)]
    cards = [Card(s, e + 0.1, 0, [B(l[0].replace("|", " "), 50)]) for l, s, e in zip(lines, starts, ends)]
    narrate._last = (starts, clips, lambda x: x)
    narrate.attach_captions(cards)
    words = [getattr(c, "reveal", None) for c in cards]
    tr = np.zeros(int((t + 3) * narrate.SR), np.float32)
    for s, c in zip(starts, clips):
        i = int(s * narrate.SR); tr[i:i + len(c)] += c
    r = (starts, ends, words, tr); pickle.dump(r, open(p, "wb"))
    return r

# ---------------- sound effects (all synthesised) ----------------
def _bp(x, lo, hi):
    return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)
def effect(kind, rng):
    def n(d): return rng.standard_normal(int(d * SR))
    def tt(d): return np.arange(int(d * SR)) / SR
    if kind == "boom":
        t = tt(1.6); return np.sin(2 * np.pi * np.cumsum(34 + 60 * np.exp(-t * 14)) / SR) * np.exp(-t * 3.2) + _bp(n(1.6), 60, 900) * np.exp(-t * 16) * 0.8
    if kind == "thunder":
        t = tt(3.6); e = np.exp(-t * 1.3) * (0.55 + 0.45 * np.abs(np.interp(t, np.linspace(0, 3.6, 24), rng.random(24))))
        return _bp(n(3.6), 35, 420) * e * 2.2 + _bp(n(3.6), 800, 5000) * np.exp(-t * 9) * 0.5
    if kind == "whoosh":
        t = tt(0.55); return _bp(n(0.55), 300, 2600) * np.sin(np.pi * t / 0.55) ** 3 * 0.7
    if kind == "splash":
        t = tt(1.5); return (_bp(n(1.5), 500, 7000) * np.exp(-t * 3.5) + _bp(n(1.5), 90, 500) * np.exp(-t * 5) * 1.5) * np.minimum(1, t / 0.02)
    if kind == "hiss":
        t = tt(1.1); return _bp(n(1.1), 3000, 9000) * np.minimum(1, t / 0.08) * np.exp(-t * 2.6)
    if kind == "crack":
        t = tt(0.7); return _bp(n(0.7), 700, 6000) * np.exp(-t * 45) * 2 + _bp(n(0.7), 200, 1200) * np.exp(-t * 12) * 0.6
    if kind == "snap":
        t = tt(1.0); return _bp(n(1.0), 1500, 9000) * np.exp(-t * 60) * 2 + np.sin(2 * np.pi * np.cumsum(180 + 260 * np.exp(-t * 9)) / SR) * np.exp(-t * 7) * 0.5
    if kind == "tension":
        t = tt(1.6); return np.sin(2 * np.pi * np.cumsum(70 + 90 * (t / 1.6) ** 2) / SR + 2 * np.sin(2 * np.pi * 11 * t)) * (t / 1.6) ** 2 * 0.5
    if kind == "deep":
        t = tt(3.5); return (np.sin(2 * np.pi * 41 * t) + 0.6 * np.sin(2 * np.pi * 43.5 * t)) * np.sin(np.pi * t / 3.5) * 0.7
    if kind == "clang":
        t = tt(1.8); return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((311, 3), (742, 4), (1187, 6), (1893, 9))) + _bp(n(1.8), 1500, 7000) * np.exp(-t * 50)
    if kind == "drip":
        t = tt(0.35); return np.sin(2 * np.pi * np.cumsum(700 + 900 * (t / 0.35) ** 0.5) / SR) * np.exp(-t * 16)
    if kind == "arrow":
        t = tt(0.4); return _bp(n(0.4), 1500, 6000) * np.minimum(1, t / 0.15) * (t < 0.2) + _bp(n(0.4), 100, 900) * (t >= 0.2) * np.exp(-(t - 0.2) * 40) * 4
    if kind == "rumble":
        t = tt(2.2); return _bp(n(2.2), 28, 130) * np.sin(np.pi * t / 2.2)
    raise KeyError(kind)

def soundtrack(path, dur, voice, fx, music, start, sea_env=None):
    rng = np.random.default_rng(5); n = int(dur * SR); bed = np.zeros(n)
    for t, kind, gain in fx:
        e = effect(kind, rng); e = e / (np.abs(e).max() + 1e-9) * gain * (0.3 if kind in ("deep", "tension") else 1); i = max(0, int(t * SR)); e = e[:max(0, n - i)]; bed[i:i + len(e)] += e
    if sea_env:                                          # [(time, level)]: surf that comes and goes
        t = np.arange(n) / SR; w = _bp(rng.standard_normal(n), 120, 1800); w /= np.abs(w).max()
        bed += w * np.interp(t, *zip(*sea_env)) * (0.65 + 0.35 * np.sin(2 * np.pi * 0.17 * t))
    f = lambda k: path + "." + k + ".wav"
    wavfile.write(f("fx"), SR, (np.clip(bed, -1, 1) * 32767).astype(np.int16))
    v = voice[: int(dur * narrate.SR)]; wavfile.write(f("v"), narrate.SR, (v / np.abs(v).max() * 0.9 * 32767).astype(np.int16))
    fc = (f"[0:a]aresample=44100,aformat=channel_layouts=stereo,equalizer=f=140:width_type=o:width=1.2:g=2,aecho=0.8:0.5:40:0.10,apad,asplit=3[v][k1][k2];"
          f"[1:a]aformat=channel_layouts=stereo,afade=t=in:d=0.3,afade=t=out:st={dur-1.4}:d=1.4,volume=0.24,equalizer=f=2500:width_type=o:width=1.5:g=-6[m];"
          f"[m][k1]sidechaincompress=threshold=0.02:ratio=7:attack=15:release=380[md];"
          f"[2:a]aformat=channel_layouts=stereo,volume=0.30,equalizer=f=2500:width_type=o:width=1.5:g=-5[x];[x][k2]sidechaincompress=threshold=0.02:ratio=8:attack=6:release=220[xd];"
          f"[md][xd][v]amix=inputs=3:duration=first:normalize=0,atrim=0:{dur},loudnorm=I=-14:TP=-2:LRA=11,aresample=44100,alimiter=limit=0.8:level=0[a]")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", f("v"), "-ss", str(start), "-t", str(dur), "-i", music, "-i", f("fx"),
                    "-filter_complex", fc, "-map", "[a]", "-t", str(dur), path], check=True)
    for k in ("fx", "v"): os.remove(f(k))

def timeline(lines):
    """Narration plus the helpers an episode script needs: starts, ends, w(line, word) = time that word is spoken, captions."""
    S, E, words, voice = narration(lines)
    disp = [l[0].replace("|", " ").split() for l in lines]
    for i, r in enumerate(words):
        if r is None: words[i] = list(np.linspace(S[i], E[i], len(disp[i]), endpoint=False)); print("no word times, spread evenly: line", i)
    w = lambda i, n: max(S[i], words[i][n] - 0.04)
    caps = [g for i in range(1, len(lines) - 1) for g in groups(disp[i], words[i], E[i] + 0.25)]
    return S, E, w, disp, caps, voice, E[-1] + 1.3

def main(build):
    """build() -> (film, voice, fx, sea envelope, music file, music start). Args: <out.mp4> | stills <out.jpg> [t ...]"""
    film, voice, fx, env, music, start = build()
    if sys.argv[1] == "stills":
        ts = [float(x) for x in sys.argv[3:]] or [s.a + f * (min(s.b, film.dur) - s.a) for s in film.shots for f in (0.25, 0.8)]
        ims = [cv2.resize(film.frame(t), (270, 480), interpolation=cv2.INTER_AREA) for t in ts]
        for t, im in zip(ts, ims): cv2.putText(im, f"{t:.1f}", (6, 472), 0, .6, (0, 255, 255), 2)
        while len(ims) % 8: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(sys.argv[2], np.vstack([np.hstack(ims[i:i + 8]) for i in range(0, len(ims), 8)])); print("dur", round(film.dur, 1), "shots", len(film.shots))
    else:
        a = sys.argv[1] + ".wav"; soundtrack(a, film.dur, voice, fx, os.path.join(HERE, "../audio", music), start, env)
        render(film, sys.argv[1], a); os.remove(a); print(sys.argv[1], round(film.dur, 1))

# ---------------- render ----------------
class Film:
    def __init__(self, series, part, pics, shots, caps, hook, end, dur):
        self.pics, self.shots, self.caps, self.hook, self.end, self.dur = pics, shots, caps, hook, end, dur
        self.label = label_layer(series, part)

    def frame(self, T):
        s = next((s for s in self.shots if s.a <= T < s.b), self.shots[-1])
        fr = s.frame(T, self.pics)
        fr = cv2.multiply(fr, SHADE, scale=1 / 255)
        if T < self.hook[0]:                              # hook: the whole sentence, big, from frame 0
            lay = cap_layer(self.hook[1], None, 112, self.hook[2]); put(fr, lay, 1210 - lay[2] / 2 + 60)
            return fr
        put(fr, self.label, 170)
        if T >= self.end[0]:
            size = min([92] + [int(92 * 930 / ImageDraw.Draw(Image.new("L", (8, 8))).textlength(x, font=_font(92))) for x, _ in self.end[1]])
            for i, (txt, gold) in enumerate(self.end[1]):     # one row each, all the same size
                put(fr, cap_layer(txt.split(), None, size, 0 if gold else None), 1120 + i * int(size * 1.41))
            return fr
        for a, b, words, times in self.caps:
            if a <= T < b:
                act = max([i for i, x in enumerate(times) if x <= T + 0.03], default=0)
                pop = 1 - out((T - a) / 0.12)
                lay = cap_layer(words, act, 92); put(fr, lay, CAP_Y - lay[2] / 2 + 14 * pop); break
        if self.dur - T < 0.35: fr = cv2.convertScaleAbs(fr, alpha=max(0, (self.dur - T) / 0.35))
        return fr


_film = None
def _part(a):
    path, i0, i1 = a; cv2.setNumThreads(1)
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-threads", "1", "-crf", "21", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for i in range(i0, i1): p.stdin.write(_film.frame(i / FPS).tobytes())
    p.stdin.close()
    if p.wait(): raise RuntimeError("encode failed")
    return path

def render(film, out_path, audio, jobs=os.cpu_count()):
    global _film
    _film = film; n = int(film.dur * FPS); base = os.path.splitext(out_path)[0]
    step = n // (jobs * 2) + 1
    parts = [(f"{base}.p{k:02d}.mp4", a, min(n, a + step)) for k, a in enumerate(range(0, n, step))]
    with ProcessPoolExecutor(jobs, mp_context=mp.get_context("fork")) as ex: files = list(ex.map(_part, parts))
    lst = base + ".txt"; open(lst, "w").write("".join(f"file '{os.path.abspath(f)}'\n" for f in files))
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", audio, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out_path], check=True)
    for f in files + [lst]: os.remove(f)
