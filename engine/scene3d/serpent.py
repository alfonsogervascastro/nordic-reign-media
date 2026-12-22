"""A painting that comes alive (test, 22 Dec 2026): the Midgard Serpent leaves Doepler's canvas (c. 1905, public domain).

The figures are cut out of the real painting (assets/*_mask.png, 1800x954), given volume and moved in a 3D hall. Where the serpent was,
bare linen is left. Same tools as fimbulvetr.py.   python3 serpent.py <out dir> [--size 720x1280] [--spp 16] [--frames 0,40 | --range a:b:step]
"""
import sys, os, math, json, argparse
import numpy as np, cv2, bpy, addon_utils
from mathutils import Vector
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
import fimbulvetr as F
from fimbulvetr import mesh, gridfaces, Bag, NT, smooth, fbm, vnoise
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, "assets"); TMP = "/tmp/serpent_tex"; D = bpy.data
FPS, DUR = 24, 14.4
WAKE, STRIKE, BACK = 1.85, 9.0, 9.25             # it moves / it hits the lens / the hall is quiet again
K = .002; W, H, PAD = 1800, 954, 60                         # metres per pixel; the painting is 3.6 m wide
X = lambda px: (np.asarray(px) - W / 2) * K
Z = lambda py: (H / 2 - np.asarray(py)) * K

def textures():
    os.makedirs(TMP, exist_ok=True); im = cv2.resize(cv2.imread(os.path.join(HERE, "../../images/doepler_thor_serpent_1905.jpg")), (W, H), interpolation=cv2.INTER_AREA)
    S, T = (cv2.imread(os.path.join(A, f"{n}_mask.png"), 0) for n in ("serpent", "thor"))
    S0 = S; dome = np.zeros((PAD, W), np.uint8); xs = np.arange(740, 1034); top = 24 * np.clip(1 - ((xs - 835) / np.where(xs < 835, 95, 199)) ** 2, 0, 1) ** .8      # the canvas cuts the skull: close it
    for x, h in zip(xs, top): dome[PAD - int(h):, x] = 255
    S = np.vstack([dome, S]); S[PAD - 1:PAD + 14, 752:1028] = 255; q = im[14:14 + PAD + 14].astype(np.float32); crown = cv2.GaussianBlur(im[20:26].mean(0, keepdims=True).astype(np.float32), (31, 1), 0)
    red = cv2.GaussianBlur(((q[..., 2] - q[..., 0] > 75) & (np.arange(W) > 868)).astype(np.float32), (0, 0), 3)[..., None]; q = q * (1 - red) + crown * red      # sky seen through the cut edge
    tall = np.vstack([(q[::-1] * np.linspace(.55, 1, PAD + 14)[:, None, None]).astype(np.uint8), im[14:]])
    for n, m, im_ in (("serpent", S, tall), ("thor", T, im)):        # colour carried past the edge, so the cut-out has no halo
        c = im_.copy(); inner = cv2.erode(m, np.ones((5, 5))); ring = ((cv2.dilate(m, np.ones((23, 23))) > 0) & (inner == 0)).astype(np.uint8)
        c = cv2.inpaint(c, ring, 5, cv2.INPAINT_TELEA); cv2.imwrite(f"{TMP}/{n}.png", c); cv2.imwrite(f"{TMP}/{n}_a.png", cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3))), (0, 0), 1.1))
    S1, S = S, S0; r = np.random.default_rng(2); yy, xx = np.mgrid[0:H, 0:W]; weave = 9 * np.sin(xx * 2.1) * (r.random((H, W)) * .5 + .7) + 9 * np.sin(yy * 2.1) * (r.random((H, W)) * .5 + .7)
    lin = np.array([118, 150, 172.]) + (weave + r.normal(0, 5, (H, W)) + 46 * (fbm(xx / 150, yy / 150, 5) - .5))[..., None]
    a = cv2.GaussianBlur(((cv2.erode(S, np.ones((5, 5))) > 0) & (vnoise(xx / 5., yy / 5.) + .25 * r.random((H, W)) > .06)).astype(np.float32), (0, 0), .9)[..., None]
    hole = im * (1 - a) + lin * a; edge = np.clip(cv2.GaussianBlur(a[..., 0], (0, 0), 5) * (1 - a[..., 0]) * 1.6, 0, 1)[..., None]; hole = hole * (1 - .55 * edge)
    cv2.imwrite(f"{TMP}/canvas.png", np.clip(hole, 0, 255)); return S1, T, S0

def mat(name, build):
    m = D.materials.new(name); m.use_nodes = True; m.node_tree.nodes.clear(); q = NT(m.node_tree); q.t.links.new(build(q), q.n("ShaderNodeOutputMaterial").inputs[0]); return m
def img(q, path, data=False):
    i = D.images.load(path); n = q.n("ShaderNodeTexImage", image=i, extension="EXTEND")
    if data: i.colorspace_settings.name = "Non-Color"
    return n.outputs[0]
def cutout(n):
    def b(q):
        c = img(q, f"{TMP}/{n}.png"); s = F.bsdf(q, c, .55, c, .25, .004, Specular_IOR_Level=.28); return q.mixsh(img(q, f"{TMP}/{n}_a.png", True), q.n("ShaderNodeBsdfTransparent").outputs[0], s)
    return mat(n, b)

def volume(m, step=4, depth=1.0):
    """Mask -> rounded height (metres) by solving a membrane, on a grid of `step` pixels."""
    g = cv2.resize(m, (W // step, m.shape[0] // step), interpolation=cv2.INTER_AREA) > 127; idx = -np.ones(g.shape, int); idx[g] = np.arange(g.sum()); n = g.sum(); y, x = np.nonzero(g); r, c = [np.arange(n)], [np.arange(n)]; v = [np.full(n, 4.)]
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        yy, xx = np.clip(y + dy, 0, g.shape[0] - 1), np.clip(x + dx, 0, g.shape[1] - 1); j = np.where(y + dy < 0, -1, idx[yy, xx]); k = j >= 0; r.append(np.nonzero(k)[0]); c.append(j[k]); v.append(np.full(k.sum(), -1.))
    u = spsolve(coo_matrix((np.concatenate(v), (np.concatenate(r), np.concatenate(c))), (n, n)).tocsr(), np.ones(n)); z = np.zeros(g.shape); z[g] = np.sqrt(np.maximum(u, 0) * 2) * step * K * depth
    return cv2.GaussianBlur(z, (0, 0), 1.0) * (cv2.GaussianBlur(g.astype(np.float32), (0, 0), .8) ** .5)

def sheet(name, m, step, depth, material, back=True, pad=0):
    z = volume(m, step, depth); h, w = z.shape; keep = cv2.dilate((cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA) > 20).astype(np.uint8), np.ones((3, 3))) > 0
    q = keep[:-1, :-1] & keep[1:, :-1] & keep[1:, 1:] & keep[:-1, 1:]; use = np.zeros_like(keep)
    for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)): use[a:a + h - 1, b:b + w - 1] |= q
    idx = -np.ones(z.shape, int); idx[use] = np.arange(use.sum()); i, j = np.nonzero(q); f = np.stack([idx[i, j], idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1]], -1); y, x = np.nonzero(use); px, py = (x + .5) * step, (y + .5) * step - pad; t = z[use]
    if back: n = len(px); f = np.concatenate([f, f[:, ::-1] + n]); px, py, t = np.tile(px, 2), np.tile(py, 2), np.r_[t, -t * .8]
    ob = mesh(name, np.stack([X(px), -t, Z(py)], -1), f, material); uv = ob.data.uv_layers.new(); li = np.empty(len(ob.data.loops), int); ob.data.loops.foreach_get("vertex_index", li)
    uv.data.foreach_set("uv", np.stack([px[li] / W, 1 - (py[li] + pad) / (H + pad)], -1).astype(np.float32).ravel()); return ob, px, py, t

def hall():
    q_gold = lambda q: F.bsdf(q, q.mix(q.ramp(q.noise(9., 6, q.pos()), .35, .7), (.20, .095, .022, 1), (.78, .47, .15, 1)), .30, q.noise(38., 4, q.pos()), .35, .006, Metallic=1.0); gold = mat("gold", q_gold)
    def wood(q, st=(7, 7, .55), d=(.010, .0065, .0045, 1), l=(.060, .034, .020, 1), rough=.5):
        p = q.pos(); g = q.noise(1.5, 8, q.n("ShaderNodeMapping", {0: p, 3: st}).outputs[0], .65); return F.bsdf(q, q.mix(q.ramp(g, .3, .75), d, l), rough, g, .7, .012)
    wall, floor, beam = mat("wall", lambda q: wood(q, d=(.005, .0035, .0028, 1), l=(.026, .015, .010, 1), rough=.6)), mat("floor", lambda q: wood(q, (.6, 7, 7), (.016, .009, .005, 1), (.085, .045, .022, 1), .22)), mat("beam", lambda q: wood(q, (5, 5, .8), (.020, .011, .006, 1), (.12, .065, .032, 1), .5))
    r = np.random.default_rng(4); b = Bag(); x = -5.
    while x < 5: w = r.uniform(.24, .36); b.box((x + w / 2, .16 + r.uniform(-.012, .012), 1.5), (w - .012, .1, 10)); x += w
    b.make("planks", wall, smooth_=False); b = Bag(); y = .2
    while y > -13: w = r.uniform(.2, .3); b.box((0, y - w / 2, -2.25 + r.uniform(-.004, .004)), (10, w - .008, .1)); y -= w
    b.make("boards", floor, smooth_=False); b = Bag()
    for s in (-1, 1): b.tube([(s * 2.62, -.05, -2.3), (s * 2.62, -.05, 5.5)], .24, 20)
    for z in (2.55, 4.0): b.box((0, -.08, z), (10, .36, .30))
    b.make("beams", beam); b = Bag()
    prof = [(0, .00), (.0, .055), (.025, .075), (.05, .06), (.075, .10), (.12, .145), (.165, .135), (.19, .10), (.215, .115), (.24, .09), (.25, 0)]   # frame moulding: distance from the picture, height
    a, c = X(W), Z(0); per = []
    for (d, h) in prof:
        q = [(-a - d, -c - d), (a + d, -c - d), (a + d, c + d), (-a - d, c + d)]; line = []
        for (x0, z0), (x1, z1) in zip(q, q[1:] + q[:1]): t = np.linspace(0, 1, 160, endpoint=False); line.append(np.stack([x0 + (x1 - x0) * t, np.full(160, -h), z0 + (z1 - z0) * t], -1))
        per.append(np.concatenate(line))
    P = np.stack(per, 1); s = np.arange(640); P[:, 4:7, 1] -= .016 * np.abs(np.sin(s * np.pi / 5))[:, None]; b.add(P.reshape(-1, 3), [[(i * 11 + j) % 7040, (i * 11 + j + 1) % 7040, ((i + 1) * 11 + j + 1) % 7040, ((i + 1) * 11 + j) % 7040] for i in range(640) for j in range(10)]); b.make("frame", gold)
    wax = mat("wax", lambda q: F.bsdf(q, (.72, .60, .42, 1), .5, Emission_Color=(1, .42, .12, 1), Emission_Strength=.10)); fl = mat("flame", lambda q: q.n("ShaderNodeEmission", {0: (1, .50, .14, 1), 1: 14.}, name="glow").outputs[0]); b, f = Bag(), Bag(); L = []
    for i in range(17):
        s = (-1, 1)[i % 2]; x, y, h, rr = s * r.uniform(.75, 2.15), -r.uniform(.45, 1.5), r.uniform(.14, .62), r.uniform(.035, .06); b.tube([(x, y, -2.2), (x, y, -2.2 + h - .012), (x, y, -2.2 + h)], [rr, rr, rr * .8], 14); t = np.linspace(0, 1, 9)
        f.tube(np.stack([np.full(9, x), np.full(9, y), -2.18 + h + .13 * t], -1), .021 * np.sin(np.pi * t ** .6) + .0006, 8)
        if i < 6: l = D.lights.new("c", "POINT"); l.color = (1, .50, .18); l.shadow_soft_size = .05; o = D.objects.new("c", l); o.location = (x, y, -2.1 + h); bpy.context.scene.collection.objects.link(o); L.append(l)
    b.make("candles", wax); o = f.make("flames", fl); o.visible_shadow = False; return L

def area(name, loc, to, size, power, col):
    l = D.lights.new(name, "AREA"); l.size = size; l.energy = power; l.color = col; o = D.objects.new(name, l); o.location = loc; o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False; bpy.context.scene.collection.objects.link(o); return l

# ------------------------------------------------------------ the serpent
class Serpent:
    """Vertices bent out of the canvas: the neck follows an S-curve towards the room, the head turns to the lens, the jaw is hinged."""
    def __init__(self, m):
        self.ob, self.px, self.py, self.t = sheet("serpent", m, 4, .74, cutout("serpent"), pad=PAD); self.v = np.clip((655 - self.py) / 655, 0, 1.05); x, y = self.px, self.py
        self.jaw = smooth(725, 800, x + .35 * (y - 260)) * smooth(212, 262, y - .20 * (x - 760)) * smooth(430, 405, y - .0 * x) * (x > 690) * (y < 412)
        self.head = smooth(640, 750, x) * (y < np.interp(x, [740, 830], [340, 440]))                       # moves as one piece
    def pose(self, out, yaw, grow, jaw, t):
        x, y0, z = X(self.px), -self.t, Z(self.py); hx, hz = X(757), Z(262); c, s = math.cos(-jaw), math.sin(-jaw); w = self.jaw; zb = Z(655); span = Z(0) - zb
        v = np.clip((z - zb) / span, 0, 1.05); v = v * (1 - self.head) + (Z(200) - zb) / span * self.head
        jx, jz = hx + (x - hx) * c - (z - hz) * s, hz + (x - hx) * s + (z - hz) * c; x, z = x + (jx - x) * w, z + (jz - z) * w; rest = np.where(z < zb, 0, z - zb - v * span)
        g = np.linspace(0, 1.05, 220); th = out * math.radians(62) * smooth(0, .28, g) * (1 - .95 * smooth(.45, .95, g)) + out * .10 * np.sin(g * 5 - t * 2.1) * g
        L = (Z(0) - zb) * (1 + (grow - 1) * smooth(0, .5, g)); dz = np.r_[0, np.cumsum((np.cos(th) * L)[:-1] * np.diff(g))]; dy = np.r_[0, np.cumsum((np.sin(th) * L)[:-1] * np.diff(g))]
        w = smooth(0, .45, v); gg = 1 + (grow - 1) * w; a = np.interp(v, g, th); cz, cy = np.interp(v, g, dz), np.interp(v, g, dy); n = -y0 * gg + .015 * smooth(0, .02, out) * w   # n = thickness, towards the room
        X_ = X(600) + (x - X(600)) * gg + out * .16 * np.sin(v * 3.4 - t * 1.5) * w; up = np.where(z < zb, z, zb + cz) + rest * gg * np.cos(a) - n * np.sin(a); room = cy + rest * gg * np.sin(a) + n * np.cos(a)
        ya = yaw * smooth(.30, .85, v); px = X(640); mid = np.interp(np.clip(v, .3, 1.05), g, dy); dx, dr = X_ - px, room - mid; X2, R2 = px + dx * np.cos(ya) - dr * np.sin(ya), mid + dx * np.sin(ya) + dr * np.cos(ya)
        k = smooth(0, .05, out); base = np.maximum(room, 0) ; R = R2 * (ya > 0) + base * (ya <= 0)
        co = np.stack([np.where(ya > 0, X2, X_), -(R * k + (.004 + .12 * -y0) * (1 - k)), up], -1); self.ob.data.vertices.foreach_set("co", co.astype(np.float32).ravel()); self.ob.data.update()

def serpent_state(t):
    """(out of the canvas 0-1, turn of the head, growth, jaw) at second t."""
    f = lambda a, b: float(smooth(a, b, t)); tw = .04 * math.exp(-((t - 1.62) / .10) ** 2); s = f(STRIKE - .36, STRIKE + .04)
    o = tw + .90 * f(WAKE, 5.2) - .22 * f(7.7, 8.6) + .42 * s; yaw = math.radians(13 * f(3.0, 5.4) + 5 * math.sin(t * 1.1) * f(4.5, 6) + 13 * s); grow = 1 + 1.05 * f(WAKE + .3, 5.6) + .45 * s
    jaw = math.radians(-11 * f(1.5, 1.85) + 9 * f(2.2, 2.9) + 5 * math.sin(t * 2.3) * f(3, 5) - 8 * f(7.6, 8.4) + 50 * f(8.45, STRIKE - .08)); return o, yaw, grow, jaw

class Thor:
    def __init__(self, m):
        self.ob, self.px, self.py, self.t = sheet("thor", m, 4, .55, cutout("thor"), back=False); x, y = self.px, self.py; self.arm = smooth(330, 200, y) * smooth(1200, 1290, x) * np.clip(smooth(1520, 1440, x) + smooth(165, 120, y), 0, 1) * (1 - smooth(1385, 1440, x) * smooth(150, 185, y))
    def pose(self, t):
        x, z = X(self.px), Z(self.py); a = math.radians(1.6) * math.sin(t * 1.4) * self.arm; hx, hz = X(1290), Z(270); x, z = hx + (x - hx) * np.cos(a) - (z - hz) * np.sin(a), hz + (x - hx) * np.sin(a) + (z - hz) * np.cos(a)
        self.ob.data.vertices.foreach_set("co", np.stack([x, -(.006 + self.t * .35), z], -1).astype(np.float32).ravel()); self.ob.data.update()

class Chips:
    """Flakes of paint that jump off when the serpent tears itself loose."""
    def __init__(self, m, n=260):
        r = np.random.default_rng(6); c, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(c, key=len)[:, 0]; c = c[(c[:, 1] < 560) & (c[:, 1] > 4)]; p = c[r.integers(0, len(c), n)]
        self.p = np.stack([X(p[:, 0]), np.full(n, -.03), Z(p[:, 1])], -1); self.t0 = WAKE + .05 + 1.7 * r.random(n) ** 1.5; self.v = np.stack([r.normal(0, .35, n), -r.uniform(.25, 1.3, n), r.uniform(-.1, .9, n)], -1); self.s = r.uniform(.006, .022, n); self.w = r.normal(0, 7, (n, 3)); self.q = np.array([(-1, 0, -.7), (.8, .2, -1), (1, 0, .6), (-.6, -.2, 1)]); self.n = n
        self.ob = mesh("chips", np.zeros((n * 4, 3)), (np.arange(n * 4).reshape(-1, 4)).tolist(), mat("chip", lambda q: F.bsdf(q, q.mix(q.ramp(q.n("ShaderNodeNewGeometry").outputs["Random Per Island"], .4, .6), (.05, .03, .015, 1), (.50, .16, .04, 1)), .6)), smooth_=False)
    def pose(self, t):
        u = np.maximum(t - self.t0, 0)[:, None]; p = self.p + self.v * u * np.exp(-u * .5) + np.array([0, 0, -1.9]) * u * u; a = self.w * u; s = np.where((u[:, 0] > 0) & (p[:, 2] > -2.19) & (t < BACK), self.s, 0)[:, None, None]; q = np.repeat(self.q[None], self.n, 0)
        for i, j, k in ((0, 1, 0), (1, 2, 1)): c, d = np.cos(a[:, k])[:, None], np.sin(a[:, k])[:, None]; q0 = q[..., i] * c - q[..., j] * d; q1 = q[..., i] * d + q[..., j] * c; q = q.copy(); q[..., i], q[..., j] = q0, q1
        self.ob.data.vertices.foreach_set("co", (p[:, None] + q * s).astype(np.float32).ravel()); self.ob.data.update()

# ------------------------------------------------------------ camera
KEYS = [  # second, camera (x, y, z), target, vertical field of view
    (0.0, (1.02, -2.95, .42), (1.02, 0, .33), 40), (1.12, (1.00, -2.8, .40), (1.00, 0, .33), 40), (1.55, (.00, -2.75, .55), (-.10, 0, .50), 40), (2.3, (-.02, -2.9, .52), (-.12, 0, .50), 40),
    (5.6, (.30, -7.9, .30), (-.02, 0, .62), 46), (8.3, (.30, -7.1, .50), (.12, -.6, .74), 46), (9.24, (.62, -5.3, .72), (.55, -1.2, .92), 48)]
END = [(9.25, (0, -8.0, .0), (0, 0, .05), 46), (14.4, (-.12, -6.9, .05), (-.08, 0, .10), 46)]
def camera(t):
    K_ = KEYS if t < BACK else END; i = max(0, min(len(K_) - 2, sum(t >= k[0] for k in K_) - 1)); a, b = K_[i], K_[i + 1]; k = (t - a[0]) / (b[0] - a[0]); k = float(smooth(0, 1, k)) if K_ is KEYS else k
    m = lambda j: np.array(a[j], float) * (1 - k) + np.array(b[j], float) * k; return m(1), m(2), float(m(3))

def direct(t, S):
    pos, tgt, fov = camera(t); f = tgt - pos; sh = .05 * math.exp(-max(0, STRIKE - t) * 9) * (t < BACK); tgt = tgt + np.array([math.sin(t * 67), 0, math.cos(t * 51)]) * sh; f = tgt - pos
    c = S["cam"]; c.location = pos; c.rotation_euler = Vector(f).to_track_quat("-Z", "Y").to_euler(); c.data.angle_y = math.radians(fov); o, yaw, grow, jaw = serpent_state(t); c.data.dof.focus_distance = float(np.linalg.norm(f)) - .75 * o * grow * (t < BACK); c.data.dof.aperture_fstop = 1.8 if t < 2.3 else 4.0
    S["serpent"].ob.hide_render = t >= BACK; S["serpent"].pose(o, yaw, grow, jaw, t) if t < BACK else None; S["thor"].pose(t); S["chips"].pose(t); fl = lambda i: 1 + .16 * math.sin(t * 11 + i * 2) + .10 * math.sin(t * 23.7 + i)
    dim = 1 - .45 * float(smooth(2.2, 4.5, t)) * (t < BACK); red = float(smooth(6.4, 8.4, t)) * (t < BACK)
    for i, l in enumerate(S["candles"]): l.energy = 11 * fl(i)
    S["key"].energy = 130 * dim; S["fill"].energy = 150 * float(smooth(1.8, 4.2, t)) * (t < BACK); S["red"].energy = 170 * red * fl(3); S["rim"].energy = 60 * float(smooth(2.0, 4, t)) * (t < BACK) + 12

def build():
    S, T, S0 = textures(); bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable("cycles"); sc = bpy.context.scene; L = hall()
    canvas = mat("canvas", lambda q: (lambda c: F.bsdf(q, c, .48, c, .3, .003, Specular_IOR_Level=.35))(img(q, f"{TMP}/canvas.png"))); o = mesh("canvas", [(X(0), 0, Z(H)), (X(W), 0, Z(H)), (X(W), 0, Z(0)), (X(0), 0, Z(0))], [(0, 1, 2, 3)], canvas); o.data.uv_layers.new().data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1])
    w = D.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); q = NT(w.node_tree); q.t.links.new(q.n("ShaderNodeBackground", {0: (.010, .014, .024, 1), 1: 1.}).outputs[0], q.n("ShaderNodeOutputWorld").inputs[0])
    cam = D.objects.new("cam", D.cameras.new("cam")); cam.data.sensor_fit = "VERTICAL"; cam.data.dof.use_dof = True; sc.collection.objects.link(cam); sc.camera = cam
    return {"cam": cam, "candles": L, "key": area("key", (.2, -3.0, 3.4), (0, 0, .1), .7, 130, (1, .86, .68)), "red": area("red", (3.2, -3.2, -.6), (-.1, -1, .7), .9, 0, (1, .13, .035)), "rim": area("rim", (-3.3, -1.3, 2.6), (0, -1, .7), .6, 12, (.42, .62, 1)), "fill": area("fill", (-1.9, -5.2, 1.9), (0, -.8, .9), 1.2, 0, (1, .80, .60)), "serpent": Serpent(S), "thor": Thor(T), "chips": Chips(S0)}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--size", default="720x1280"); ap.add_argument("--spp", type=int, default=16); ap.add_argument("--frames"); ap.add_argument("--range"); a = ap.parse_args()
    S = build(); sc = bpy.context.scene; r = sc.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y = (int(v) for v in a.size.split("x")); r.resolution_percentage = 100; r.use_persistent_data = True
    c = sc.cycles; c.samples = a.spp; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_prefilter = "ACCURATE"; c.use_light_tree = False; c.max_bounces = 3; c.diffuse_bounces = 1; c.glossy_bounces = 2; c.transparent_max_bounces = 8; c.sample_clamp_indirect = 3; c.caustics_reflective = c.caustics_refractive = False
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - High Contrast"; sc.view_settings.exposure = .3; r.image_settings.file_format = "PNG"; r.image_settings.compression = 15; os.makedirs(a.out, exist_ok=True); N = int(DUR * FPS)
    full = lambda t: 1.05 < t < 1.95 or 8.35 < t < BACK + .05
    fr = [int(v) for v in a.frames.split(",")] if a.frames else list(range(N))[slice(*[int(v) if v else None for v in a.range.split(":")])] if a.range else [f for f in range(N) if f % 2 == 0 or f == N - 1 or full(f / FPS)]
    for f in fr:
        p = os.path.join(a.out, f"{f:04d}.png")
        if os.path.exists(p): continue
        direct(f / FPS, S); r.filepath = p; bpy.ops.render.render(write_still=True)

if __name__ == "__main__": main()
