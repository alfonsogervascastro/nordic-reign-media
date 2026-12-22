"""DISCARDED (22 Dec: Alfonso does not want 3D and paintings in the same video). Kept for `Clip`, which plays the 3D frames at any speed. The Ep. 17 to publish is cine_ep17.py.

The 3D frames are not in the repository (about 260 MB). Render them first (about an hour, free): cd scene3d && python3 fimbulvetr.py /tmp/r/full --size 720x1280 --spp 12
    NR_3D=/tmp/r/full NR_ASR=<Parakeet model>/ python3 cine_ep17_3d.py stills sheet.jpg   |   python3 cine_ep17_3d.py out.mp4"""
import os, sys, json
import numpy as np, cv2
import cine as c
from cine import Shot, W, H, flutter, push, specks, flash, ease, out
sys.path.insert(0, os.path.join(c.HERE, "scene3d"))
import film as f3
cv2.setNumThreads(0)
D3 = os.environ.get("NR_3D", "/tmp/r/full"); CAMS = json.load(open(os.path.join(D3, "camera.json")))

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

class Clip:
    """A piece of the 3D render: source second s0 at the start, played at `speed` (the snow always falls at real speed); gain lifts the dark shots; zoom z0 -> z1 around (cx, cy) of the frame (0..1)."""
    def __init__(self, a, b, s0, speed=1.0, z=(1.0, 1.0), at=(.5, .5), shake=(), air=(), gain=1.0):
        self.gain = gain; self.a, self.b, self.s0, self.speed, self.z, self.at, self.shake, self.air = a, b, s0, speed, z, at, shake, air
    def picture(self, x):
        """Frame at a fractional position: between two rendered frames, moved along the optical flow."""
        lim = [0, 99, 173, 279, len(CAMS)]; k = next(i for i in range(4) if x < lim[i + 1] or i == 3); x = min(max(x, lim[k]), lim[k + 1] - 1); i, j = int(np.floor(x)), int(np.ceil(x))
        while f3.shot(D3, i) is None: i -= 1
        while f3.shot(D3, j) is None: j += 1
        p = f3.shot(D3, i)
        if j > i and x - i > .02:
            q = f3.shot(D3, j); u = (x - i) / (j - i); ga, gb = cv2.cvtColor(p, cv2.COLOR_BGR2GRAY), cv2.cvtColor(q, cv2.COLOR_BGR2GRAY); h, w = ga.shape; X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
            fw, bw = f3._dis.calc(ga, gb, None), f3._dis.calc(gb, ga, None); r = lambda im, fl, s: cv2.remap(im, X - fl[..., 0] * s, Y - fl[..., 1] * s, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
            p = cv2.addWeighted(r(p, fw, u), 1 - u, r(q, bw, 1 - u), u, 0)
        return p
    def frame(self, T, pics):
        t = T - self.a; k = min(1, max(0, t / (self.b - self.a))); x = (self.s0 + t * self.speed) * f3.FPS; big = cv2.resize(self.picture(x), (W, H), interpolation=cv2.INTER_LANCZOS4)
        big = cv2.addWeighted(big, 1.35, cv2.GaussianBlur(big, (0, 0), 1.6), -.35, 0); fr = f3.finish(f3.snow(cv2.convertScaleAbs(big, alpha=self.gain) if self.gain != 1 else big, CAMS, min(x, len(CAMS) - 1), self.s0 + t), int(T * 30), vig=False)
        z = self.z[0] + (self.z[1] - self.z[0]) * ease(k); dx = dy = 0.0
        for at, st in self.shake:
            u = t - at
            if 0 <= u < .6: q = st * (1 - u / .6) ** 2; dx += q * np.sin(u * 71); dy += q * np.cos(u * 89); z *= 1 + .05 * (1 - u / .6) ** 3
        if z > 1.001 or dx or dy:
            z = max(z, 1 + 2.2 * (abs(dx) + abs(dy)) / W); cx = min(max(self.at[0] * W + dx, W / 2 / z), W - W / 2 / z); cy = min(max(self.at[1] * H + dy, H / 2 / z), H - H / 2 / z)
            fr = cv2.warpAffine(fr, np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        for g in self.air: fr = g(fr, t, k, None)
        return fr

def stars_out(n=190, seed=5, dur=1.2):
    """Stars over the dark village that go out one by one."""
    r = np.random.default_rng(seed); P = r.random((n, 4))
    def d(f, t, k, cam):
        lay = np.zeros((H // 2, W // 2, 3), np.uint8)
        for x, y, s, q in P:
            b = 255 * (.35 + .65 * s) * min(1, max(0, (.15 + q * dur - t) / .12))
            if b > 2: cv2.circle(lay, (int(x * W / 2), int((y ** 1.2) * H * .27)), 1 if s < .85 else 2, (b, b * .95, b * .85), -1, cv2.LINE_AA)
        return cv2.add(f, cv2.addWeighted(cv2.resize(lay, (W, H)), 1, cv2.resize(cv2.GaussianBlur(lay, (0, 0), 3), (W, H)), 1.2, 0))
    return d

def moon(im, x=225, y=505, r=185):
    """A moon behind the wolf's open jaws: only on the paper outside the drawing, so the head stays in front."""
    g = cv2.threshold(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), 110, 255, cv2.THRESH_BINARY)[1]; m = np.zeros((g.shape[0] + 2, g.shape[1] + 2), np.uint8); cv2.floodFill(g, m, (100, 380), 128)
    cv2.fillPoly(g, [np.array([(150, 474), (240, 410), (326, 352), (520, 330), (520, 600), (330, 545), (285, 500), (175, 492)])], 0)    # the snout is open line work: close it by hand
    disc = np.zeros(im.shape[:2], np.uint8); cv2.circle(disc, (x, y), r, 255, -1, cv2.LINE_AA); halo = cv2.GaussianBlur(disc, (0, 0), 60)
    free = cv2.GaussianBlur((g == 128).astype(np.uint8) * 255, (0, 0), .8)
    a = (cv2.max(disc, cv2.convertScaleAbs(halo, alpha=.45)) / 255.0 * (free / 255.0))[..., None]
    return np.clip(im * (1 - a) + np.array([206, 232, 246]) * a, 0, 255).astype(np.uint8)

def pictures():
    lo = cv2.cvtColor(c.load("winge_loki_sigyn_1863"), cv2.COLOR_BGR2GRAY); x = (np.arange(256, dtype=np.float32) / 255)[:, None]; lut = np.clip(np.array([34, 16, 8]) * (1 - x) + np.array([226, 206, 176]) * x ** 1.15, 0, 255).astype(np.uint8)
    return dict(hervor=c.painting("arbo_hervor_1880"), loki=cv2.LUT(cv2.cvtColor(lo, cv2.COLOR_GRAY2BGR), lut[None]), wolf=c.border(c.painting("bauer_tyr_fenrir_1911")[:2235], 24),
                fire=c.painting("doepler_ragnarok_1905"), jaws=moon(c.engraving("pogany_children_of_loki_1920", (6, 9, 18), (112, 138, 178), edge=34)), mount=c.engraving("rackham_mighty_swing_1901", (10, 16, 30), (182, 204, 230), edge=34))

def build():
    S, E, w, disp, caps, voice, dur = c.timeline(LINES); L = []; add = lambda *a, **k: L.append(Shot(*a, **k)); cg = lambda *a, **k: L.append(Clip(*a, **k))
    snow = lambda n=130, v=300: specks(n, 7, (215, 208, 196), v, -90, 2.4, 0.8)
    bite = w(0, 6) + .30; s0 = f3.BITE - bite                                         # the jaws close as the voice says "sun"
    cg(0, S[1], s0, 1.0, (1.0, 1.06), (.55, .36), [(bite, 14)])
    x = w(1, 4); cg(S[1], x, f3.DARK + .1, .8, (1.22, 1.12), (.40, .55), gain=1.6)
    add(x, S[2], "fire", (1080, 900, 1000), (1080, 600, 640), [flutter(1080, 250, 1100, 420, 12, 230, 5)], [specks(120, 9, (90, 170, 255), -260, 60, 2.4, 0.9)], [(w(1, 6) - x, 24), (w(1, 7) - x, 30)], ease)
    cg(S[2], S[3], .05, 4.0 / (S[3] - S[2]), (1.0, 1.0)); cg(S[3], S[4], 4.15, 3.0 / max(3.0, S[4] - S[3]), (1.0, 1.05), (.6, .45))
    x = w(4, 6); add(S[4], x, "hervor", (560, 1180, 660), (760, 1010, 520), [], [snow(90)], [(0, 14)], out); add(x, S[5], "hervor", (1290, 700, 560), (980, 930, 640), [flutter(1330, 760, 160, 200, 4, 90, 2.4)], [snow(90)], curve=ease)
    x = w(5, 6); b2 = w(5, 5) + .20 - S[5]; cg(S[5], x, f3.BITE - b2, 1.0, (1.5, 1.9), (.46, .34), [(b2, 30)]); add(x, S[6], "jaws", (560, 520, 760), (380, 420, 430), [], [snow(60, 120), flash(w(5, 10) - x, (120, 90, 60), .5, .4, False)], [(w(5, 10) - x, 34)], out)
    x = w(6, 3); cg(S[6], x, f3.DARK + 2.6, .7, (1.12, 1.0), (.5, .2), gain=1.5, air=[stars_out(dur=max(.5, x - S[6] - .35))]); add(x, S[7], "mount", (900, 560, 700), (900, 840, 980), [], [specks(110, col=(150, 160, 170), vy=520)], [(i * .15, 52 - 2 * i) for i in range(10)], ease)
    x = w(7, 3); add(S[7], x, "loki", (560, 1660, 420), (500, 1700, 330), [], [specks(40), flash(w(7, 2) - S[7], peak=.6)], [(w(7, 2) - S[7], 44)], out)
    add(x, S[8], "wolf", (1300, 1640, 1100), (1500, 1610, 430), [], [snow(110, 200)], [(w(7, 4) - x, 26)], out)
    cg(S[8], S[9], 13.0, 2.75 / (S[9] - S[8]), (1.0, 1.12), (.62, .60), gain=1.4); cg(S[9], 999, 15.75, 1.4 / (dur - S[9]), (1.0, 1.08), (.5, .4), gain=1.4)
    L[-1].b = dur + .1
    film = c.Film("THE NORSE SAGA", "EP. 17", pictures(), L, caps, (S[1], disp[0], 3), (S[9], [("On Saturday,", False), ("the giants march.", False), ("Follow to see", True), ("who falls.", True)]), dur)
    fx = [(max(0, bite - 1.5), "deep", .7), (bite, "boom", 1.0), (bite, "thunder", .55), (w(1, 4), "whoosh", .4), (w(1, 6), "deep", .6), (w(1, 7), "boom", .5), (S[2], "whoosh", .5), (S[3], "whoosh", .7), (S[3] + .3, "crack", .25), (S[4], "clang", .6), (w(4, 3), "clang", .35), (w(4, 6), "deep", .6),
          (S[5] + b2, "boom", .9), (w(5, 6), "whoosh", .5), (w(5, 10), "boom", .7), (S[6], "hiss", .25), (w(6, 3), "rumble", 1), (w(6, 5), "boom", .8), (w(7, 2), "snap", .8), (w(7, 2), "clang", .7), (w(7, 4), "boom", .8), (S[8], "deep", .6), (S[9] - .55, "hiss", .35), (S[9], "whoosh", .5)]
    env = [(0, .28), (bite, .30), (bite + .1, .05), (S[1], .14), (S[2], .30), (S[3], .55), (S[4], .30), (S[4] + .3, .10), (S[5], .25), (S[6], .14), (S[7], .10), (S[8], .22), (S[9] - .5, .45), (dur, .30)]
    return film, voice, fx, env, "before-the-end-begins.mp3", 0.0

if __name__ == "__main__": c.main(build)
