"""Fimbulvetr in 3D (test, 22 Dec 2026): a Viking village, a longship locked in the ice and the wolf that swallows the sun.

Everything is geometry made here with formulas and path-traced with Cycles. No footage, no stock models, no AI images.
Needs `pip install bpy` (Blender as a Python module, free) and numpy. CPU only.

    python3 fimbulvetr.py <out dir> [--size 720x1280] [--spp 24] [--frames 0,40,120 | --range a:b:step]

Frames that already exist are skipped, so a stopped render continues where it was. By default every second frame is
rendered (all of them around the bite); film.py fills the rest and adds the falling snow, captions, voice and sound.
"""
import sys, os, math, argparse, json
import numpy as np
import bpy, addon_utils
from mathutils import Vector, noise

FPS = 24
SHOTS = [("village", 0.0, 4.1), ("ship", 4.1, 7.2), ("wolf", 7.2, 11.6), ("dark", 11.6, 17.2)]
DUR = SHOTS[-1][2]
BITE = 10.05                                    # the jaws close on the sun
SUN_AZ, SUN_EL = math.radians(-3.0), math.radians(12.0)
SUN = np.array([math.sin(SUN_AZ) * math.cos(SUN_EL), math.cos(SUN_AZ) * math.cos(SUN_EL), math.sin(SUN_EL)])
rng = np.random.default_rng(7)
D = bpy.data


def smooth(a, b, x):
    k = np.clip((x - a) / (b - a), 0, 1); return k * k * (3 - 2 * k)

# ---------------------------------------------------------------- numpy noise and mesh helpers
_P = np.random.default_rng(3).random((256, 256))
def vnoise(x, y):
    xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = x - xi, y - yi
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    p = lambda a, b: _P[a % 256, b % 256]
    return (p(xi, yi) * (1 - fx) + p(xi + 1, yi) * fx) * (1 - fy) + (p(xi, yi + 1) * (1 - fx) + p(xi + 1, yi + 1) * fx) * fy
def fbm(x, y, o=5, ridged=False):
    s, a, t = 0, 1.0, 0
    for i in range(o):
        n = vnoise(x * 2 ** i + 17.3 * i, y * 2 ** i + 9.1 * i)
        if ridged: n = (1 - np.abs(2 * n - 1)) ** 2
        s = s + a * n; t += a; a *= 0.5
    return s / t

def mesh(name, v, f, mat=None, smooth_=True, link=True):
    me = D.meshes.new(name); me.from_pydata([tuple(p) for p in np.asarray(v, float)], [], [tuple(int(i) for i in q) for q in f]); me.update()
    if smooth_: me.shade_smooth()
    if mat: me.materials.append(mat)
    ob = D.objects.new(name, me)
    if link: bpy.context.scene.collection.objects.link(ob)
    return ob

def gridfaces(n, m, wrap=False, off=0):
    """Quads of an n x m vertex grid; wrap closes the second direction."""
    i, j = np.meshgrid(np.arange(n - 1), np.arange(m if wrap else m - 1), indexing="ij"); j2 = (j + 1) % m
    return (np.stack([i * m + j, i * m + j2, (i + 1) * m + j2, (i + 1) * m + j], -1).reshape(-1, 4) + off).tolist()

class Bag:
    """Collects many small parts into one mesh."""
    def __init__(self): self.v, self.f, self.n = [], [], 0
    def add(self, v, f):
        v = np.asarray(v, float); self.v.append(v); self.f += [[i + self.n for i in q] for q in f]; self.n += len(v)
    def box(self, c, s, rot=0.0, tilt=0.0, roll=0.0):
        p = np.array([[x, y, z] for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]) * s
        for a, (i, j) in ((roll, (1, 2)), (tilt, (0, 2)), (rot, (0, 1))):
            q = p.copy(); q[:, i] = p[:, i] * math.cos(a) - p[:, j] * math.sin(a); q[:, j] = p[:, i] * math.sin(a) + p[:, j] * math.cos(a); p = q
        self.add(p + np.asarray(c), [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    def tube(self, path, r, k=8, flat=1.0, side=None):
        """Swept tube along a path; r is a number or one radius per point; flat squeezes it sideways."""
        P = np.asarray(path, float); r = np.broadcast_to(r, len(P)); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
        ref = np.array(side if side is not None else (0.13, 0.99, 0.05)); A = np.cross(T, ref); A /= np.linalg.norm(A, axis=1)[:, None] + 1e-9; B = np.cross(T, A)
        th = np.linspace(0, 2 * np.pi, k, endpoint=False)
        V = P[:, None] + r[:, None, None] * (np.cos(th)[None, :, None] * A[:, None] + flat * np.sin(th)[None, :, None] * B[:, None])
        n = len(P); self.add(V.reshape(-1, 3), gridfaces(n, k, True) + [list(range(k))[::-1], [(n - 1) * k + i for i in range(k)]])
    def cone(self, top, length, r, k=6):
        th = np.linspace(0, 2 * np.pi, k, endpoint=False); x, y, z = top
        v = [(x + r * math.cos(a), y + r * math.sin(a), z) for a in th] + [(x + r * .55 * math.cos(a), y + r * .55 * math.sin(a), z - length * .45) for a in th] + [(x, y, z - length)]
        self.add(v, gridfaces(2, k, True) + [(k + i, k + (i + 1) % k, 2 * k) for i in range(k)])
    def make(self, name, mat, **kw): return mesh(name, np.concatenate(self.v), self.f, mat, **kw)

# ---------------------------------------------------------------- shaders
class NT:
    """Small helper to write node trees as expressions."""
    def __init__(self, tree): self.t = tree
    def n(self, kind, _in=None, **props):
        nd = self.t.nodes.new(kind)
        for k, v in props.items(): setattr(nd, k, v)
        for k, v in (_in or {}).items():
            s = nd.inputs[k]
            if isinstance(v, bpy.types.NodeSocket): self.t.links.new(v, s)
            else: s.default_value = v
        return nd
    def m(self, op, a, b=0.0, c=0.0, clamp=False):
        return self.n("ShaderNodeMath", {0: a, 1: b, 2: c}, operation=op, use_clamp=clamp).outputs[0]
    def mix(self, f, a, b): return self.n("ShaderNodeMix", {0: f, 6: a, 7: b}, data_type="RGBA").outputs[2]
    def mixsh(self, f, a, b): return self.n("ShaderNodeMixShader", {0: f, 1: a, 2: b}).outputs[0]
    def ramp(self, x, a, b): return self.n("ShaderNodeMapRange", {0: x, 1: a, 2: b, 3: 0.0, 4: 1.0}, interpolation_type="SMOOTHSTEP").outputs[0]
    def noise(self, scale, detail=4, vec=None, rough=0.55):
        i = {"Scale": scale, "Detail": detail, "Roughness": rough}
        if vec is not None: i["Vector"] = vec
        return self.n("ShaderNodeTexNoise", i).outputs[0]
    def pos(self): return self.n("ShaderNodeNewGeometry").outputs["Position"]
    def nz(self): return self.n("ShaderNodeSeparateXYZ", {0: self.n("ShaderNodeNewGeometry").outputs["Normal"]}).outputs[2]

def group(name, ins, outs):
    g = D.node_groups.new(name, "ShaderNodeTree")
    for n, t in ins: g.interface.new_socket(n, in_out="INPUT", socket_type=t)
    for n, t in outs: g.interface.new_socket(n, in_out="OUTPUT", socket_type=t)
    return g, NT(g)

def sky_group():
    """Colour of the air in a direction: cold blue, warm towards the sun. 'day' goes 1 -> 0 when the wolf eats it."""
    g, q = group("Sky", [("Dir", "NodeSocketVector")], [("Color", "NodeSocketColor")])
    d = q.n("NodeGroupInput").outputs[0]; sep = q.n("ShaderNodeSeparateXYZ", {0: d})
    c = q.n("ShaderNodeVectorMath", {0: d, 1: tuple(SUN)}, operation="DOT_PRODUCT").outputs["Value"]
    c = q.m("MAXIMUM", c, 0.0); up = q.ramp(sep.outputs[2], -0.02, 0.62)
    day = q.n("ShaderNodeValue"); day.name = "day"; day.outputs[0].default_value = 1
    base = q.mix(up, (0.120, 0.180, 0.285, 1), (0.018, 0.036, 0.080, 1))
    wide = q.m("MULTIPLY", q.m("POWER", c, 38.0), 0.55); near = q.m("POWER", c, 420.0)
    col = q.mix(wide, base, (0.60, 0.33, 0.13, 1)); col = q.mix(q.m("MULTIPLY", near, 0.8), col, (1.9, 0.98, 0.42, 1))
    night = q.mix(up, (0.020, 0.034, 0.062, 1), (0.0045, 0.009, 0.021, 1))
    q.t.links.new(q.mix(day.outputs[0], night, col), q.n("NodeGroupOutput").inputs[0]); return g

def fog_group(sky):
    """Surface -> surface seen through the air (only for camera rays)."""
    g, q = group("Air", [("Shader", "NodeSocketShader"), ("Length", "NodeSocketFloat"), ("Max", "NodeSocketFloat")], [("Shader", "NodeSocketShader")])
    i = q.n("NodeGroupInput"); geo = q.n("ShaderNodeNewGeometry"); dist = q.n("ShaderNodeCameraData").outputs["View Distance"]
    v = q.n("ShaderNodeVectorMath", {0: geo.outputs["Incoming"], 1: (-1, -1, -1)}, operation="MULTIPLY").outputs[0]
    s = q.n("ShaderNodeGroup"); s.node_tree = sky; q.t.links.new(v, s.inputs[0])
    f = q.m("SUBTRACT", 1.0, q.m("EXPONENT", q.m("DIVIDE", dist, q.m("MULTIPLY", i.outputs[1], -1.0))))
    f = q.m("MULTIPLY", q.m("MINIMUM", f, i.outputs[2]), q.n("ShaderNodeLightPath").outputs["Is Camera Ray"])
    em = q.n("ShaderNodeEmission", {0: s.outputs[0], 1: 1.0}).outputs[0]
    q.t.links.new(q.mixsh(f, i.outputs[0], em), q.n("NodeGroupOutput").inputs[0]); return g

def material(name, build, fog=620.0, fmax=0.93):
    m = D.materials.new(name); m.use_nodes = True; m.node_tree.nodes.clear(); q = NT(m.node_tree)
    sh = build(q); g = q.n("ShaderNodeGroup"); g.node_tree = D.node_groups["Air"]
    q.t.links.new(sh, g.inputs[0]); g.inputs[1].default_value = fog; g.inputs[2].default_value = fmax
    q.t.links.new(g.outputs[0], q.n("ShaderNodeOutputMaterial").inputs[0]); return m

def bsdf(q, col, rough=0.8, bump=None, strength=0.4, dist=0.05, **kw):
    i = {"Base Color": col, "Roughness": rough, **{k.replace("_", " "): v for k, v in kw.items()}}
    if bump is not None: i["Normal"] = q.n("ShaderNodeBump", {"Height": bump, "Strength": strength, "Distance": dist}).outputs[0]
    return q.n("ShaderNodeBsdfPrincipled", i).outputs[0]

SNOW = (0.80, 0.85, 0.92, 1)
def make_materials():
    fog_group(sky_group()); M = {}
    def snow(q):
        p = q.pos(); h = q.m("ADD", q.noise(1.6, 6, p), q.m("MULTIPLY", q.noise(26.0, 3, p), 0.22))
        return bsdf(q, SNOW, 0.62, h, 0.55, 0.16)
    M["snow"] = material("snow", snow)
    def wood(q, dark=(0.030, 0.018, 0.011, 1), light=(0.13, 0.075, 0.042, 1), stretch=(9, 9, 0.9), frost=0.62):
        p = q.pos(); v = q.n("ShaderNodeMapping", {0: p, 3: stretch}).outputs[0]; g = q.noise(1.6, 7, v, 0.65)
        c = q.mix(q.ramp(g, 0.32, 0.72), dark, light); snowy = q.ramp(q.m("ADD", q.nz(), q.m("MULTIPLY", q.noise(3.0, 4, p), 0.6)), frost + .28, frost + .5)
        return bsdf(q, q.mix(snowy, c, SNOW), 0.78, g, 0.8, 0.03)
    M["wood"] = material("wood", wood)
    M["hull"] = material("hull", lambda q: wood(q, (0.022, 0.013, 0.009, 1), (0.105, 0.055, 0.030, 1), (0.8, 9, 9), 0.75))
    M["carved"] = material("carved", lambda q: wood(q, (0.05, 0.026, 0.013, 1), (0.21, 0.115, 0.055, 1), (4, 4, 4), 0.7))
    def pine(q):
        p = q.pos(); s = q.ramp(q.m("ADD", q.nz(), q.m("MULTIPLY", q.noise(2.4, 5, p), 0.9)), 0.62, 0.98)
        return bsdf(q, q.mix(s, (0.012, 0.026, 0.020, 1), SNOW), 0.8, q.noise(14.0, 3, p), 0.9, 0.08)
    M["pine"] = material("pine", pine)
    def ice(q):
        p = q.pos(); big = q.noise(0.09, 6, p); vo = q.n("ShaderNodeTexVoronoi", {"Vector": q.n("ShaderNodeVectorMath", {0: p, 1: q.n("ShaderNodeTexNoise", {"Vector": p, "Scale": 0.5}).outputs[1]}, operation="ADD").outputs[0], "Scale": 0.22}, feature="DISTANCE_TO_EDGE").outputs[0]
        crack = q.m("SUBTRACT", 1.0, q.ramp(vo, 0.004, 0.035)); c = q.mix(q.m("MULTIPLY", crack, 0.7), (0.020, 0.060, 0.085, 1), (0.42, 0.58, 0.66, 1))
        drift = q.ramp(big, 0.47, 0.60); fine = q.noise(3.0, 5, p)
        return q.mixsh(drift, bsdf(q, c, 0.13, fine, 0.12, 0.03), bsdf(q, SNOW, 0.7, fine, 0.5, 0.12))
    M["ice"] = material("ice", ice)
    M["berg"] = material("berg", lambda q: bsdf(q, q.mix(q.ramp(q.m("ADD", q.nz(), q.m("MULTIPLY", q.noise(1.7, 5, q.pos()), .8)), .95, 1.25), (0.16, 0.34, 0.44, 1), SNOW), 0.25, q.noise(2.5, 6, q.pos()), 0.9, 0.2))
    M["icicle"] = material("icicle", lambda q: bsdf(q, (0.62, 0.76, 0.86, 1), 0.08, Transmission_Weight=0.6, IOR=1.31))
    def rock(q):
        p = q.pos(); n = q.noise(0.022, 8, p, 0.62); s = q.ramp(q.m("ADD", q.nz(), q.m("MULTIPLY", n, 0.55)), 0.62, 0.86)
        return bsdf(q, q.mix(s, (0.030, 0.034, 0.042, 1), (0.70, 0.77, 0.86, 1)), 0.9, q.noise(0.05, 8, p, 0.65), 1.0, 9.0)
    M["rock"] = material("rock", rock, 900.0, 0.90)
    def fur(q):
        p = q.pos(); v = q.n("ShaderNodeMapping", {0: p, 2: (0, 0.55, 0), 3: (0.05, 0.05, 0.30)}).outputs[0]; n = q.noise(1.0, 7, v, 0.7)
        return bsdf(q, q.mix(q.ramp(n, .3, .75), (0.006, 0.007, 0.010, 1), (0.040, 0.042, 0.050, 1)), 0.75, n, 1.0, 5.0)
    M["fur"] = material("fur", fur, 2600.0, 0.24)
    M["tooth"] = material("tooth", lambda q: bsdf(q, (0.55, 0.50, 0.42, 1), 0.4), 2600.0, 0.24)
    def glow(col, name, k):
        def b(q):
            n = q.n("ShaderNodeEmission", {0: col, 1: k}); n.name = "glow"; return n.outputs[0]
        M[name] = material(name, b)
    glow((1.0, 0.36, 0.05, 1), "fire", 1.2); glow((1.0, 0.36, 0.03, 1), "eye", 0.0)
    M["cloak"] = material("cloak", lambda q: bsdf(q, q.mix(q.ramp(q.nz(), .55, .9), (0.030, 0.012, 0.011, 1), (0.5, 0.55, 0.62, 1)), 0.95, q.noise(30.0, 3, q.pos()), 0.6, 0.02))
    M["iron"] = material("iron", lambda q: bsdf(q, (0.35, 0.36, 0.38, 1), 0.38, Metallic=1.0))
    for n, c in (("red", (0.20, 0.022, 0.016, 1)), ("ochre", (0.34, 0.19, 0.045, 1)), ("black", (0.020, 0.022, 0.026, 1))):
        M[n] = material(n, lambda q, c=c: bsdf(q, q.mix(q.ramp(q.noise(5.0, 5, q.pos()), .52, .7), c, (0.5, 0.55, 0.62, 1)), 0.7))
    M["sail"] = material("sail", lambda q: bsdf(q, q.mix(q.ramp(q.nz(), .2, .7), (0.17, 0.10, 0.07, 1), SNOW), 0.9, q.noise(6.0, 5, q.pos()), 0.6, 0.05))
    def sun(q): return q.n("ShaderNodeEmission", {0: (1.0, 0.72, 0.40, 1), 1: 9.0}, name="sun").outputs[0]
    M["sun"] = material("sun", sun, 1e7, 0.0)
    return M

# ---------------------------------------------------------------- the world
def shore(x): return 47 + 7 * np.sin(x * 0.045 + 0.6)
def ground_z(x, y):
    """Village ground: gentle dunes with a trodden path, sloping under the ice at the shore."""
    z = 2.0 * fbm(x * .045, y * .045, 4) + 0.28 * fbm(x * .5, y * .5, 3) + np.clip(np.abs(x) - 16, 0, 90) * 0.085
    path = np.exp(-((x - 1.5 * np.sin(y * .12)) / 1.3) ** 2); z = z - path * (0.32 + 0.10 * vnoise(x * 3.1, y * 3.1))
    return z - 0.6 - smooth(-9, 7, y - shore(x)) * 3.2

def terrain(M):
    def sheet(name, xs, ys, zf, mat):
        X, Y = np.meshgrid(xs, ys, indexing="ij"); mesh(name, np.stack([X, Y, zf(X, Y)], -1).reshape(-1, 3), gridfaces(len(xs), len(ys)), mat)
    sheet("ground", np.linspace(-90, 90, 620), np.linspace(-30, 66, 380), ground_z, M["snow"])
    sheet("ice", np.linspace(-1500, 1500, 4), np.linspace(20, 1500, 4), lambda x, y: x * 0 - 0.35, M["ice"])
    def ridge(h, y0, dy, seed, gap):
        def f(X, Y):
            e = np.exp(-((Y - y0) / dy) ** 2); n = fbm(X * .0042 + seed, Y * .0042, 7, True)
            side = 0.42 + 0.95 * smooth(gap, gap + 420, np.abs(X + 20))
            return h * e * side * (0.30 + 1.0 * n) - 6
        return f
    sheet("near", np.linspace(-900, 900, 420), np.linspace(430, 1000, 150), ridge(210, 720, 170, 3.1, 40), M["rock"])
    sheet("far", np.linspace(-1500, 1500, 420), np.linspace(1500, 2300, 130), ridge(330, 1900, 260, 8.4, 60), M["rock"])
    # ice pushed up around the ship and along the shore
    b = Bag()
    for _ in range(170):
        x = rng.uniform(-45, 40); y = shore(x) + 6 + abs(rng.normal(0, 16)); s = rng.uniform(.2, .9)
        b.box((x, y, -0.35 + s * .1), (s * 1.6, s * 1.1, .22), rng.uniform(0, 6.28), rng.normal(0, .4), rng.normal(0, .4))
    a = np.linspace(0, 2 * np.pi, 80, endpoint=False)
    for t in a:
        q = rng.uniform(1.0, 1.25); s = rng.uniform(.25, .75); x, y = 11.5 * q * math.cos(t), 2.7 * q * math.sin(t); c, d = math.cos(SHIP[2]), math.sin(SHIP[2])
        b.box((SHIP[0] + x * c - y * d, SHIP[1] + x * d + y * c, -0.25), (s * 1.5, s, .2), rng.uniform(0, 6.28), rng.normal(0, .55), rng.normal(0, .55))
    b.make("bergs", M["berg"], smooth_=False)

def pines(M):
    protos = []
    for k in range(4):
        r = np.random.default_rng(20 + k); b = Bag(); H = 9.0; b.tube([(0, 0, -1), (0, 0, H * .8)], [.24, .05])
        L = 13
        for i in range(L):
            q = i / (L - 1); R = (2.7 * (1 - q) ** .85 + .22) * r.uniform(.88, 1.1); z = 1.1 + q * (H - 1.5); n = 2 * int(9 - 4 * q)
            th = np.linspace(0, 2 * np.pi, n * 2, endpoint=False) + r.uniform(0, 6); tip = np.where(np.arange(n * 2) % 2 == 0, 1.0, .60) * r.uniform(.82, 1.12, n * 2)
            rings = [(.05, .75), (.45, .42), (.80, .05), (1.0, -.34), (.72, -.30), (.15, .15)]
            V = np.concatenate([np.stack([np.cos(th) * R * a * (tip if a > .3 else 1), np.sin(th) * R * a * (tip if a > .3 else 1), z + R * .55 * h + r.normal(0, .03, n * 2)], -1) for a, h in rings])
            b.add(V, gridfaces(len(rings), n * 2, True))
        o = b.make(f"pine{k}", M["pine"], link=False); protos.append(o.data)
    n = 0
    while n < 210:
        x, y = rng.uniform(-88, 88), rng.uniform(4, 62)
        if abs(x) < 14 + max(0, 14 - y) * .4 or y > shore(x) - 6 or (abs(x) < 24 and y < 30) or abs(x + 1 - .28 * (y + 15)) < 5: continue
        s = rng.uniform(.65, 1.45); o = D.objects.new("pine", protos[n % 4]); o.location = (x, y, float(ground_z(np.array(x), np.array(y))) - .1); o.scale = (s, s, s * rng.uniform(.95, 1.25))
        o.rotation_euler = (rng.normal(0, .03), rng.normal(0, .03), rng.uniform(0, 6.28)); bpy.context.scene.collection.objects.link(o); n += 1

def house(M, x, y, rot, L=15.0, W=6.0, H=1.7, R=4.7, seed=0, light=1.0):
    """Hall with bowed walls and ridge, plank gables, crossed carved finials and a thick coat of snow. Front gable looks at -Y."""
    r = np.random.default_rng(seed); parts = []
    half = lambda u: W / 2 * (1 - .20 * u * u); top = lambda u: R * (1 - .10 * (1 - u * u))
    hw = lambda u: half(u) + .55
    U = np.linspace(-1.03, 1.03, 70); V = np.linspace(-1, 1, 61); uu, vv = np.meshgrid(U, V, indexing="ij")
    eave = H - .30
    def roof(uu, vv, off):
        a = np.abs(vv); z = eave + (top(uu) - eave) * (1 - a) ** .94; return np.stack([vv * (hw(uu) + off * .55 * a), uu * L / 2 * (1 + off * .012), z + off], -1)
    b = Bag(); A = roof(uu, vv, .16); B = roof(uu, vv, 0.0); n, m = uu.shape
    b.add(np.concatenate([A.reshape(-1, 3), B.reshape(-1, 3)]), gridfaces(n, m) + [q[::-1] for q in gridfaces(n, m, off=n * m)]); parts.append(b.make("roof", M["wood"]))
    th = (.62 + .36 * fbm(uu * 5 + seed, vv * 2.3 + 40, 4)) * (1 - np.abs(vv) ** 9 * .75) * (1 - np.abs(uu / 1.03) ** 22 * .7)
    droop = .30 * vnoise(uu * 11 + seed * 3, vv * 0 + 5) * np.abs(vv) ** 14
    S = roof(uu, vv, .17 + th); S[..., 2] -= droop; T = roof(uu, vv, .15); b = Bag(); b.add(np.concatenate([S.reshape(-1, 3), T.reshape(-1, 3)]), gridfaces(n, m) + [q[::-1] for q in gridfaces(n, m, off=n * m)])
    e = [i * m for i in range(n)]; e2 = [i * m + m - 1 for i in range(n)]; o = n * m
    b.f += [(e[i], e[i + 1], e[i + 1] + o, e[i] + o) for i in range(n - 1)] + [(e2[i + 1], e2[i], e2[i] + o, e2[i + 1] + o) for i in range(n - 1)]
    b.f += [(j, j + 1, j + 1 + o, j + o) for j in range(m - 1)] + [((n - 1) * m + j + 1, (n - 1) * m + j, (n - 1) * m + j + o, (n - 1) * m + j + 1 + o) for j in range(m - 1)]
    parts.append(b.make("roofsnow", M["snow"]))
    b = Bag(); warm = Bag(); d = .62                                # half width of the door
    for s in (-1, 1):
        g = half(s); xs = np.linspace(-g, g, 23)
        for i in range(22):
            xm = (xs[i] + xs[i + 1]) / 2; zt = eave + (top(s) - eave) * (1 - abs(xm) / hw(s)) + .08; z0 = -1.2
            if s == -1 and abs(xm) < d + .05: z0 = 2.05
            b.box((xm, s * L / 2 * .985 + r.normal(0, .025), (z0 + zt) / 2), (xs[1] - xs[0] - .02, .12, zt - z0))
    for u0, u1 in zip(np.linspace(-1, 1, 61)[:-1], np.linspace(-1, 1, 61)[1:]):
        for s in (-1, 1):
            um = (u0 + u1) / 2; b.box((s * half(um), um * L / 2, H / 2 - .55), (.14, L / 60 - .02, H + 1.0), rot=s * .4 * um * W / L)
    F = -L / 2 * .985
    for s in (-1, 1): b.box((s * (d + .13), F - .12, .9), (.24, .26, 2.6))
    b.box((0, F - .12, 2.12), (2 * d + .8, .30, .26)); parts.append(b.make("walls", M["wood"], smooth_=False))
    warm.box((0, F + .55, .9), (2 * d, .05, 2.4)); 
    for s in (-1, 1): warm.box((s * 1.75, F - .075, 1.45), (.34, .03, .30))
    parts.append(warm.make("warm", M["fire"], smooth_=False))
    b = Bag()                                                        # barge boards that cross and curl above the ridge
    for e_ in (-1, 1):
        for s in (-1, 1):
            q = np.linspace(0, 1, 16); px = s * hw(e_) * (1 - q); pz = eave + (top(e_) - eave) * q ** .97 + .26
            t = np.linspace(0, 1, 16)[1:]; cx = -s * (.95 * t - .28 * t ** 3); cz = top(e_) + .26 + 1.25 * t - .10 * t * t + 0 * t; sp = np.linspace(0, 4.3, 14)[1:]; rr = .30 * (1 - sp / 6.2)
            ex, ez = cx[-1], cz[-1]; sx = ex - s * .30 + s * rr * np.cos(sp); sz = ez + rr * np.sin(sp)
            P = np.stack([np.r_[px, cx, sx], np.full(16 + 15 + 13, e_ * L / 2 * 1.055), np.r_[pz, cz, sz]], -1); b.tube(P, np.r_[np.full(16, .15), np.linspace(.15, .10, 15), np.linspace(.10, .05, 13)], 8, .55)
    parts.append(b.make("finials", M["carved"]))
    b = Bag()
    for s in (-1, 1):
        for u in r.uniform(-1, 1, 70): b.cone((s * (hw(u) + .10), u * L / 2, eave + .08), r.uniform(.15, .75) * r.uniform(.5, 1), .035)
    parts.append(b.make("icicles", M["icicle"]))
    z = float(ground_z(np.array(x), np.array(y - L / 2 * .8))); root = D.objects.new("house", None); root.location = (x, y, z + .12); root.rotation_euler[2] = rot; bpy.context.scene.collection.objects.link(root)
    for p in parts: p.parent = root
    l = D.lights.new("door", "AREA"); l.energy = 420 * light; l.color = (1.0, .45, .14); l.size = 1.0; l.size_y = 2.0; l.shape = "RECTANGLE"; o = D.objects.new("door", l); o.location = (0, F - .35, 1.15); o.rotation_euler = (math.radians(78), 0, math.pi); o.rotation_euler = (math.radians(-78), 0, 0); o.parent = root; bpy.context.scene.collection.objects.link(o)
    o.visible_camera = False; LIGHTS.append((l, 420 * light)); return root

LIGHTS = []
SHIP = (-9.0, 66.0, math.radians(-58))                               # x, y, heading of the longship

def ship(M):
    """Longship: clinker hull, spiral stems after the Oseberg ship, shields, mast with the yard lowered."""
    parts = []; L = 11.0
    beam = lambda s: 2.45 * np.maximum(0, 1 - np.abs(s) ** 2.7) ** .8 + .06; keel = lambda s: -.75 + 1.75 * np.abs(s) ** 5; gun = lambda s: 1.15 + 2.55 * np.abs(s) ** 3.2
    S = np.linspace(-1, 1, 121); N = 9
    def pt(s, q, out=0.0):
        x = L * s * (1 + .075 * q * np.abs(s) ** 4); y = (beam(s) + out) * np.sin(q * np.pi / 2) ** .8 + .02; return x, y, keel(s) + (gun(s) - keel(s)) * (.12 * q + .88 * q ** 1.9)
    b = Bag()
    for side in (-1, 1):
        for i in range(N):
            rows = []
            for q, o in ((i / N, .085), ((i + 1.12) / N, .02), ((i + 1.12) / N, -.03), (i / N, .02)):
                x, y, z = pt(S, min(q, 1.0), o); rows.append(np.stack([x, side * y, z], -1))
            V = np.stack(rows, 1); b.add(V.reshape(-1, 3), gridfaces(len(S), 4, True))
        x, y, z = pt(S, 1.0, .05); b.tube(np.stack([x, side * y, z + .03], -1), .075, 6)
    parts.append(b.make("hull", M["hull"]))
    b = Bag()
    for e in (-1, 1):
        t = np.linspace(0, 1, 26); cx = 9.4 + 2.55 * np.sin(t * 1.75); cz = -.55 + 6.0 * t ** 1.25; th = np.linspace(0, 3.5 * np.pi, 80)[1:]; R0 = 1.05; rr = R0 * (1 - .90 * th / (3.5 * np.pi))
        X, Z = cx[-1] - R0 + rr * np.cos(th), cz[-1] + rr * np.sin(th)
        P = np.stack([e * np.r_[cx, X], np.zeros(26 + 79), np.r_[cz, Z]], -1); b.tube(P, np.r_[np.linspace(.30, .24, 26), np.linspace(.24, .085, 79) * np.interp(np.arange(79), [0, 74, 78], [1, 1, 1.7])], 10, .62)
        for i in range(3, 74, 3):                                    # carved notches that catch the light
            p = P[i]; b.tube([p + (0, -.17, 0), p + (0, .17, 0)], .045 if i < 40 else .03, 6)
    parts.append(b.make("stems", M["carved"]))
    b = Bag(); b.tube([(0, 0, -.4), (0, 0, 9.6)], [.20, .11], 10); b.tube([(-.35, -4.6, 3.1), (-.35, 4.6, 3.5)], .11, 8)
    b.tube([(0, 0, 9.4), (11.4, 0, 3.6)], .022, 5); b.tube([(0, 0, 9.4), (-11.4, 0, 3.6)], .022, 5)
    for s in (-1, 1):
        for a in (-1.6, 0, 1.6): b.tube([(0, 0, 9.0), (a, s * 2.4, 1.2)], .018, 5)
    parts.append(b.make("mast", M["hull"]))
    y = np.linspace(-4.4, 4.4, 60); b = Bag(); b.tube(np.stack([np.full(60, -.42), y, 3.05 + y * .043 - .16 + .06 * np.sin(y * 5)], -1), .30 + .07 * np.sin(y * 5 + 1) - .015 * y ** 2 * .6, 12); parts.append(b.make("sail", M["sail"]))
    cols = {k: Bag() for k in ("red", "ochre", "black")}; iron = Bag()
    for side in (-1, 1):
        for i, s in enumerate(np.linspace(-.66, .66, 15)):
            x, y0, z = (float(v) for v in pt(np.array(s), 1.0, .13)); th = np.linspace(0, 2 * np.pi, 26, endpoint=False); tl = rng.normal(0, .06)
            disc = [np.stack([x + r * np.cos(th), side * (y0 + h) + 0 * th + r * np.sin(th) * side * -.14, z - .12 + r * np.sin(th + tl)], -1) for r, h in ((.001, .075), (.25, .065), (.47, .03), (.49, 0))]
            k = ("red", "ochre", "black")[i % 3]; cols[k].add(np.concatenate(disc), gridfaces(4, 26, True))
            for (r, w) in ((.475, .025),): iron.tube(np.stack([x + r * np.cos(np.r_[th, th[:1]]), side * (y0 + .02) - .14 * side * r * np.sin(np.r_[th, th[:1]]), z - .12 + r * np.sin(np.r_[th, th[:1]])], -1), w, 5, side=(0, 1, 0))
            iron.add(*dome((x, side * (y0 + .06), z - .12), .12, side))
    for k, c in cols.items(): parts.append(c.make("shield_" + k, M[k]))
    parts.append(iron.make("iron", M["iron"]))
    q = np.linspace(-1, 1, 25); s, w = np.meshgrid(np.linspace(-.90, .90, 100), q, indexing="ij"); z = gun(s) - .55 + .42 * fbm(s * 7, w * 2 + 9, 3) + .35 * np.abs(w) ** 3
    parts.append(mesh("deck", np.stack([L * s, w * (beam(s) - .06), z], -1).reshape(-1, 3), gridfaces(100, 25), M["snow"]))
    b = Bag()
    for side in (-1, 1):
        sn = np.linspace(-.93, .93, 90); x, y, z = pt(sn, 1.0, .04); b.tube(np.stack([x, side * y, z + .10], -1), .10 + .06 * vnoise(sn * 14, sn * 0 + side), 8)
    parts.append(b.make("railsnow", M["snow"])); b = Bag()
    for side in (-1, 1):
        for s in rng.uniform(-.97, .97, 130): x, y, z = (float(v) for v in pt(np.array(s), 1.0, .10)); b.cone((x, side * y, z), rng.uniform(.12, .75) * rng.uniform(.4, 1), .03)
    parts.append(b.make("shipice", M["icicle"]))
    root = D.objects.new("ship", None); root.location = (SHIP[0], SHIP[1], .05); root.rotation_euler = (math.radians(7), math.radians(-2.5), SHIP[2]); bpy.context.scene.collection.objects.link(root)
    for p in parts: p.parent = root

def dome(c, r, side):
    a, b = np.meshgrid(np.linspace(0, np.pi / 2, 5), np.linspace(0, 2 * np.pi, 10, endpoint=False), indexing="ij")
    return np.stack([c[0] + r * np.cos(a) * np.cos(b), c[1] + side * r * np.sin(a), c[2] + r * np.cos(a) * np.sin(b)], -1).reshape(-1, 3), gridfaces(5, 10, True)

def figure(M, x, y, rot=0.0):
    """Someone seen from behind: hooded cloak and spear. No face, on purpose."""
    z = np.linspace(0, 1, 40); th = np.linspace(0, 2 * np.pi, 56, endpoint=False); Z, T = np.meshgrid(z, th, indexing="ij")
    prof = np.interp(z, [0, .1, .45, .70, .795, .83, .87, .93, .975, 1], [.46, .43, .35, .30, .22, .135, .145, .145, .10, .005])[:, None]
    fold = 1 + .11 * np.sin(T * 9 + 2 * np.sin(Z * 4)) * np.clip(1 - Z * 1.25, 0, 1); wind = .22 * (1 - Z) ** 2 * np.clip(np.cos(T - .3), 0, 1)
    V = np.stack([prof * fold * np.cos(T) * 1.08 + wind, prof * fold * np.sin(T) * .80 + .05 * np.clip(Z - .8, 0, 1), Z * 1.84], -1)
    a = mesh("cloak", V.reshape(-1, 3), gridfaces(40, 56, True), M["cloak"]); b = Bag(); b.tube([(-.52, .08, -.1), (-.47, .03, 2.25)], .020, 7); s = b.make("spear", M["wood"])
    c = Bag(); c.tube([(-.47, .03, 2.2), (-.468, .03, 2.32), (-.462, .03, 2.62)], [.022, .055, .003], 6, .3); c = c.make("tip", M["iron"])
    d = Bag(); d.tube([(-.36, .02, 1.28), (-.47, .0, 1.18), (-.50, .05, 1.16)], [.10, .07, .05], 8); d = d.make("arm", M["cloak"])
    r = D.objects.new("figure", None); r.location = (x, y, float(ground_z(np.array(x), np.array(y))) - .06); r.rotation_euler[2] = rot; bpy.context.scene.collection.objects.link(r)
    for o in (a, s, c, d): o.parent = r
    return r

def props(M):
    b = Bag(); sn = Bag()
    for i in range(26):                                               # broken fence along the path
        for s in (-1, 1):
            y = -8 + i * 1.5; x = 1.5 * math.sin(y * .12) + s * (3.4 + .3 * math.sin(i)); 
            if rng.random() < .2 or (s > 0 and 4 < y < 14): continue
            z = float(ground_z(np.array(x), np.array(y))); h = rng.uniform(.7, 1.15); b.box((x, y, z + h / 2 - .2), (.13, .13, h + .4), rng.uniform(0, 1), rng.normal(0, .07), rng.normal(0, .07))
            t = np.linspace(0, 1, 5); sn.tube(np.stack([np.full(5, x), np.full(5, y), z + h - .04 + .17 * t], -1), .125 * np.sqrt(np.clip(1.02 - t ** 2, 0, 1)), 9)
    b.make("posts", M["wood"], smooth_=False); sn.make("postsnow", M["snow"])

# ---------------------------------------------------------------- the wolf
UPPER = [(-1.30, .075), (-1.345, .14), (-1.325, .215), (-1.25, .245), (-1.17, .232), (-1.00, .255), (-.82, .295), (-.67, .35), (-.55, .45), (-.44, .555), (-.33, .625), (-.25, .665), (-.215, .80), (-.165, .96), (-.095, 1.10), (-.02, 1.03), (.05, .91), (.10, .80),
         (.16, .765), (.21, .84), (.27, .90), (.32, .82), (.36, .73), (.50, .68), (.68, .615), (.88, .54), (1.12, .43), (1.40, .27), (1.75, .05), (2.10, -.25), (2.45, -.65), (2.6, -1.2), (2.6, -2.2), (.15, -2.2), (.10, -1.45), (.02, -.95), (-.08, -.55), (-.17, -.30), (-.27, -.12), (-.40, -.045),
         (-.60, -.01), (-.85, .015), (-1.06, .01), (-1.18, .03)]
LOWER = [(-.10, .02), (-.30, -.06), (-.50, -.095), (-.75, -.105), (-.98, -.10), (-1.10, -.085), (-1.155, -.13), (-1.13, -.205), (-1.00, -.245), (-.80, -.275), (-.58, -.32), (-.36, -.40), (-.15, -.52), (.10, -.62), (.32, -.45), (.30, -.1), (.1, .06)]

def catmull(P, k=10):
    P = np.asarray(P, float); n = len(P); t = np.linspace(0, 1, k, endpoint=False)[:, None]; out = []
    for i in range(n):
        a, b, c, d = P[i - 1], P[i], P[(i + 1) % n], P[(i + 2) % n]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.concatenate(out)

def inflate(name, outline, mat, res=.0105, depth=.34, fur=1.0, feats=None):
    """Turns a profile into a rounded body: height grows with the distance to the outline; fur is cut into the edge and the surface."""
    P = catmull(outline); lo, hi = P.min(0) - .08, P.max(0) + .08; xs, ys = np.arange(lo[0], hi[0], res), np.arange(lo[1], hi[1], res); X, Y = np.meshgrid(xs, ys, indexing="ij")
    A, B = P, np.roll(P, -1, 0); d2 = np.full(X.shape, 9.0); inside = np.zeros(X.shape, bool)
    for a, b in zip(A, B):
        e = b - a; t = np.clip(((X - a[0]) * e[0] + (Y - a[1]) * e[1]) / (e @ e + 1e-12), 0, 1); d2 = np.minimum(d2, (X - a[0] - t * e[0]) ** 2 + (Y - a[1] - t * e[1]) ** 2)
        c = (a[1] > Y) != (b[1] > Y); inside ^= c & (X < (b[0] - a[0]) * (Y - a[1]) / (b[1] - a[1] + 1e-12) + a[0])
    d = np.sqrt(d2) * np.where(inside, 1, -1)
    back = smooth(-.75, .5, X); q = X * .86 + Y * .5; w = -X * .5 + Y * .86          # locks point back and up
    lock = (fbm(q * 5, w * 34, 3) - .42) * (.012 + .085 * back) * fur * (1 - .8 * smooth(.66, .80, Y) * (1 - smooth(.3, .5, X))); d = d + lock
    h = depth * np.sqrt(np.clip(1 - (1 - np.clip(d / .42, 0, 1)) ** 2, 0, 1)); h = h + (fbm(q * 6, w * 26, 4) - .5) * .10 * fur * np.clip(d / .1, 0, 1) * (.25 + back)
    if feats: h = h + feats(X, Y) * np.clip(d / .05, 0, 1)
    keep = d > 0; idx = -np.ones(X.shape, int); quad = keep[:-1, :-1] & keep[1:, :-1] & keep[1:, 1:] & keep[:-1, 1:]
    use = np.zeros(X.shape, bool)
    for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)): use[a:a + quad.shape[0], b:b + quad.shape[1]] |= quad
    idx[use] = np.arange(use.sum()); I, J = np.nonzero(quad); F = np.stack([idx[I, J], idx[I + 1, J], idx[I + 1, J + 1], idx[I, J + 1]], -1)
    return mesh(name, np.stack([X[use], -h[use], Y[use]], -1), F.tolist(), mat)

def wolf(M):
    def feats(X, Y):
        g = lambda x, y, a, b, r=0.0: np.exp(-((((X - x) * math.cos(r) + (Y - y) * math.sin(r)) / a) ** 2 + ((-(X - x) * math.sin(r) + (Y - y) * math.cos(r)) / b) ** 2))
        return .10 * g(-.42, .43, .17, .045, .5) - .10 * g(-.42, .385, .085, .045, .4) + .07 * g(-.20, .20, .24, .18) - .06 * g(-1.24, .20, .035, .03) + .05 * g(-1.0, .17, .3, .05) - .16 * g(-.07, .87, .045, .14, -.1)
    root = D.objects.new("wolf", None); jaw = D.objects.new("jaw", None); head = D.objects.new("head", None)
    for o in (root, jaw, head): bpy.context.scene.collection.objects.link(o)
    up = inflate("upper", UPPER, M["fur"], feats=feats); up.parent = head
    lo = inflate("lower", LOWER, M["fur"], depth=.24, fur=.6); lo.parent = jaw; lo.location = (-.0, .03, 0)
    ey = Bag(); a = np.linspace(-1, 1, 14); top = .019 * (1 - a * a); th = .5
    pts = [(x * .055, z) for x, z in zip(a, top)] + [(x * .055, -z * .7) for x, z in zip(a[::-1][1:-1], top[::-1][1:-1])]
    ey.add([(-.44 + x * math.cos(th) - z * math.sin(th), -.34, .385 + x * math.sin(th) + z * math.cos(th)) for x, z in pts], [list(range(len(pts)))]); e = ey.make("eye", M["eye"], smooth_=False); e.parent = head
    def teeth(par, items, s):
        b = Bag()
        for x, z, l, r in items: t = np.linspace(0, 1, 7); b.tube(np.stack([x + .10 * l * t ** 2 * 1.5, np.full(7, -.10), z + s * l * t], -1), r * (1 - t) ** .75 + .001, 8)
        o = b.make("teeth", M["tooth"]); o.parent = par
    teeth(head, [(-1.13, .035, .24, .042), (-1.235, .06, .09, .022), (-1.19, .045, .09, .022), (-.98, .02, .07, .024), (-.86, .025, .08, .028), (-.73, .02, .10, .036), (-.59, .0, .13, .046), (-.45, -.02, .09, .038)], -1)
    teeth(jaw, [(-1.05, -.11, .21, .038), (-1.12, -.12, .08, .02), (-.90, -.11, .07, .024), (-.78, -.115, .08, .028), (-.64, -.11, .10, .036), (-.50, -.105, .11, .040)], 1)
    head.parent = root; jaw.parent = head; jaw.location = (0, 0, 0); return root, head, jaw

# ---------------------------------------------------------------- direction: camera, light and wolf for a second t
WOLF_Y, WOLF_S = 1120.0, 175.0
def wolf_pose(t):
    """(x, z, head tilt, jaw angle) of the head; the mouth ends on the sun."""
    sx, sz = SUN[0] / SUN[1] * WOLF_Y, SUN[2] / SUN[1] * WOLF_Y
    rise = smooth(7.3, 9.35, t); lunge = smooth(9.45, BITE, t); mouth = (.80 * WOLF_S, .03 * WOLF_S)       # offset from the mouth to the head's origin
    x = sx + mouth[0] + (1 - rise) * 95 + (1 - lunge) * 88; z = sz - mouth[1] - (1 - rise) * 235 - (1 - lunge) * 6 - 10 * smooth(BITE, BITE + .8, t)
    jaw = math.radians(6 + 27 * smooth(8.5, 9.6, t) - 31 * smooth(BITE - .22, BITE + .04, t)); return x, z, math.radians(7 * smooth(8.6, 9.6, t) - 9 * smooth(BITE - .2, BITE + .25, t)), jaw

def direct(t, S):
    sc = bpy.context.scene; name, a, b = next((s for s in SHOTS if t < s[2]), SHOTS[-1]); k = (t - a) / (b - a); e = k * .75 + .25 * k * k * (3 - 2 * k)
    lerp = lambda p, q: np.array(p, float) * (1 - e) + np.array(q, float) * e
    if name == "village": pos, tgt, fov, foc, fst, wind = lerp((-1.5, -17.5, 2.7), (-.5, -10.5, 2.25)), lerp((.5, 20, 5.9), (.2, 20, 5.6)), 52, 15, 1.6, (5.2, -1.6, -1.9)
    elif name == "ship": pos, tgt, fov, foc, fst, wind = lerp((-6.6, 41.5, 1.5), (-3.9, 42.3, 1.35)), lerp((-5.4, 62, 4.6), (-4.6, 62, 4.9)), 46, 14.5, 1.8, (7.5, -2.2, -2.2)
    elif name == "wolf": pos, tgt, fov, foc, fst, wind = lerp((.35, -9.5, 2.0), (.35, -7.3, 1.95)), lerp((-2, 60, 10.6), (-1.0, 60, 11.6)), 32, 60, 4.0, (4.2, -1.2, -1.7)
    else: pos, tgt, fov, foc, fst, wind = lerp((-1.0, -10.5, 2.4), (-1.6, -16.0, 3.3)), lerp((.3, 20, 5.2), (.4, 20, 6.1)), 52, 17, 1.8, (3.0, -.9, -1.4)
    hit = t - BITE
    if 0 <= hit < 1.1: j = .10 * (1 - hit / 1.1) ** 2; tgt = tgt + np.array([math.sin(t * 61), 0, math.cos(t * 53)]) * j * 4
    cam = S["cam"]; cam.location = pos; d = Vector(tgt - pos); cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); cam.data.angle_y = math.radians(fov); cam.data.dof.focus_distance = foc; cam.data.dof.aperture_fstop = fst
    f = tgt - pos; f /= np.linalg.norm(f); S["shot"] = {"pos": pos.tolist(), "fwd": f.tolist(), "fov": fov, "focus": foc, "fstop": fst, "wind": wind}
    day = 1.0 if t < BITE - .1 else 1 - smooth(BITE - .1, BITE + .55, t)
    if name == "dark": day = 0.0
    D.node_groups["Sky"].nodes["day"].outputs[0].default_value = day
    S["sun"].energy = 2.5 * day; D.materials["sun"].node_tree.nodes["sun"].inputs[1].default_value = 9.0 * day; S["moon"].energy = .55 if name == "ship" else .16 + .09 * (1 - day)
    fl = 1 + .10 * math.sin(t * 11) + .07 * math.sin(t * 23.7 + 1)
    out = smooth(15.0, 15.7, t) if name == "dark" else 0.0            # the wind takes the last fire
    for l, p in LIGHTS: l.energy = p * fl * (1 - out)
    D.materials["fire"].node_tree.nodes["glow"].inputs[1].default_value = 1.2 * fl * (1 - out)
    root, head, jaw = S["wolf"]; vis = name == "wolf"
    x, z, tilt, ja = wolf_pose(t); root.location = (x, WOLF_Y, z); root.scale = (WOLF_S,) * 3; head.rotation_euler[1] = tilt; jaw.rotation_euler[1] = -ja
    for o in S["wolfparts"]: o.hide_render = not vis
    D.materials["eye"].node_tree.nodes["glow"].inputs[1].default_value = 1.5 * smooth(8.2, 8.9, t)
    S["sunball"].hide_render = bool(day <= 0)

def build():
    bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable("cycles"); sc = bpy.context.scene; M = make_materials()
    terrain(M); pines(M); ship(M); props(M)
    house(M, 9.3, 17.5, math.radians(-24), 17, 7.0, 1.8, 5.6, 1); house(M, -11.8, 22, math.radians(31), 12, 5.4, 1.5, 4.4, 2, .8); house(M, 17.5, 37, math.radians(-35), 11, 5.2, 1.5, 4.2, 3, .7); house(M, -20, 36, math.radians(28), 11, 5.0, 1.5, 4.2, 4, .7)
    figure(M, .35, 1.6)
    W = wolf(M); parts = [o for o in D.objects if o.parent in W and o.type == "MESH"]
    sun = D.lights.new("sun", "SUN"); sun.angle = math.radians(2.2); sun.color = (1.0, .66, .40); o = D.objects.new("sun", sun); o.rotation_euler = Vector(SUN).to_track_quat("Z", "Y").to_euler(); sc.collection.objects.link(o)
    moon = D.lights.new("moon", "SUN"); moon.angle = .3; moon.color = (.45, .62, 1.0); o = D.objects.new("moon", moon); o.rotation_euler = Vector((.5, -.35, .8)).to_track_quat("Z", "Y").to_euler(); sc.collection.objects.link(o)
    a, b = np.meshgrid(np.linspace(0, np.pi, 33), np.linspace(0, 2 * np.pi, 64, endpoint=False), indexing="ij"); R = 47.0; c = SUN * 1480 / SUN[1]
    ball = mesh("sunball", np.stack([c[0] + R * np.sin(a) * np.cos(b), c[1] + R * np.sin(a) * np.sin(b), c[2] + R * np.cos(a)], -1).reshape(-1, 3), gridfaces(33, 64, True), M["sun"]); ball.visible_diffuse = ball.visible_glossy = ball.visible_shadow = False
    w = D.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); q = NT(w.node_tree); s = q.n("ShaderNodeGroup"); s.node_tree = D.node_groups["Sky"]; q.t.links.new(q.n("ShaderNodeTexCoord").outputs["Generated"], s.inputs[0])
    n = q.noise(2.2, 6, q.n("ShaderNodeMapping", {0: q.n("ShaderNodeTexCoord").outputs["Generated"], 3: (1, 1, 3.2)}).outputs[0]); col = q.mix(q.m("MULTIPLY", q.ramp(n, .42, .75), .42), s.outputs[0], (0.045, .06, .09, 1))
    q.t.links.new(q.n("ShaderNodeBackground", {0: s.outputs[0], 1: 1.0}).outputs[0], q.n("ShaderNodeOutputWorld").inputs[0])
    cam = D.objects.new("cam", D.cameras.new("cam")); cam.data.sensor_fit = "VERTICAL"; cam.data.clip_end = 6000; cam.data.dof.use_dof = True; sc.collection.objects.link(cam); sc.camera = cam
    return {"cam": cam, "sun": sun, "moon": moon, "sunball": ball, "wolf": W, "wolfparts": parts}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--size", default="720x1280"); ap.add_argument("--spp", type=int, default=24); ap.add_argument("--frames"); ap.add_argument("--range"); a = ap.parse_args()
    S = build(); sc = bpy.context.scene; r = sc.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y = (int(v) for v in a.size.split("x")); r.resolution_percentage = 100; r.use_persistent_data = True
    c = sc.cycles; c.samples = a.spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_prefilter = "ACCURATE"; c.use_light_tree = False; c.max_bounces = 2; c.diffuse_bounces = 1; c.glossy_bounces = 1; c.transmission_bounces = 2; c.sample_clamp_indirect = 4; c.caustics_reflective = c.caustics_refractive = False
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .25; r.image_settings.file_format = "PNG"; r.image_settings.compression = 15
    os.makedirs(a.out, exist_ok=True); N = int(DUR * FPS)
    fr = [int(v) for v in a.frames.split(",")] if a.frames else list(range(N))[slice(*[int(v) if v else None for v in a.range.split(":")])] if a.range else [f for f in range(N) if f % 2 == 0 or f == N - 1 or BITE - .7 < f / FPS < BITE + 1.15 or any(f in (math.ceil(s[1] * FPS), math.ceil(s[1] * FPS) - 1) for s in SHOTS)]
    cams = []
    for f in range(N): direct(f / FPS, S); cams.append(S["shot"])
    json.dump(cams, open(os.path.join(a.out, "camera.json"), "w"))
    for f in fr:
        p = os.path.join(a.out, f"{f:04d}.png")
        if os.path.exists(p): continue
        direct(f / FPS, S); S.get("pose", lambda t: None)(f / FPS); r.filepath = p; bpy.ops.render.render(write_still=True)

if __name__ == "__main__": main()
