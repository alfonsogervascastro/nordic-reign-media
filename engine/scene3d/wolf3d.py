"""A realistic giant wolf for the 3D saga (Fenrir), 23 Dec 2026. Alfonso: the painting gives the scene, not the drawing; animals have to look real and huge.

The body is modelled as muscles (blended signed distance shapes) with a real wolf's proportions, and wears real hair: clumped strands,
with length, lie and colour that change over the body. Natural size: withers at .80 m; the wolf faces +x, z up, y = its left. Scale the root to taste.
Limb lengths were checked against the CC0 grey wolf in github.com/danielgruginski/Beasts.
Preview:  PYTHONPATH=/tmp/bpylib:/tmp/pylib python3 wolf3d.py <out.png> [head|side|front] [spp]"""
import math, sys, numpy as np
from scipy.spatial import cKDTree
from scipy.interpolate import PchipInterpolator
from skimage.measure import marching_cubes
import bpy
from mathutils import Vector

D = bpy.data
A = lambda *v: np.array(v, float)
unit = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
BLACK, DARK, GREY, PALE, TAN = A(.010, .010, .012), A(.022, .021, .024), A(.085, .080, .079), A(.36, .335, .30), A(.12, .082, .055)

HS = 1.24                                                                              # Fenrir's head is a quarter larger than a real wolf's
HEAD_AT, PITCH, JAW = A(.475, 0, .490), math.radians(-7), math.radians(23)            # rest pose: head low, mouth open
JH = A(-.005, 0, -.036)                                                                # jaw hinge, head frame


def limb(P, a, b, ra, rb, up=(1, 0, 0)):
    """Distance to a tapering elliptical limb; ra, rb = (half width sideways, half width along `up`)."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.linalg.norm(d); d = d / L; u = np.asarray(up, float); u = u - (u @ d) * d; u /= np.linalg.norm(u); s = np.cross(d, u)
    q = P - a; k = q @ d; t = np.clip(k / L, 0, 1); w = ra[0] + (rb[0] - ra[0]) * t; h = ra[1] + (rb[1] - ra[1]) * t; m = np.minimum(w, h); o = k - t * L
    return (np.sqrt(((q @ s) / w) ** 2 + ((q @ u) / h) ** 2 + (o / m) ** 2) - 1) * m


def egg(P, c, r, rot=0.0):
    q = P - np.asarray(c, float); r = np.asarray(r, float)
    if rot: x, z = q[..., 0].copy(), q[..., 2].copy(); q = q.copy(); q[..., 0] = x * math.cos(rot) + z * math.sin(rot); q[..., 2] = -x * math.sin(rot) + z * math.cos(rot)
    k = np.linalg.norm(q / r, axis=-1); return k * (k - 1) / (np.linalg.norm(q / r ** 2, axis=-1) + 1e-9)


def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
smax = lambda a, b, k: -smin(-a, -b, k)


def roty(P, a): x, z = P[..., 0], P[..., 2]; return np.stack([x * math.cos(a) - z * math.sin(a), P[..., 1], x * math.sin(a) + z * math.cos(a)], -1)      # + lifts the nose
def short(P, k): P = P.copy(); P[..., 0] = np.where(P[..., 0] > .07, .07 + (P[..., 0] - .07) * k, P[..., 0]); return P                # muzzle length
to_world = lambda P: roty(short(P, .84), PITCH) * HS + HEAD_AT
to_head = lambda P: short(roty((P - HEAD_AT) / HS, -PITCH), 1 / .84)
to_jaw = lambda P: roty(P - JH, JAW) + JH                                            # head frame -> frame in which the jaw is closed
from_jaw = lambda P: roty(P - JH, -JAW) + JH

EYE, EYE_R = A(.066, .0345, .0215), .0128
EYE_DIR = unit(A(.78, .60, .10))


def head_sdf(P):
    """Head in its own frame, symmetric. The mouth is cut out and the open jaw is blended in at the cheeks."""
    p = P.copy(); p[..., 1] = np.abs(p[..., 1])
    d = egg(p, (-.012, 0, .012), (.082, .058, .053))                                                       # braincase
    d = smin(d, egg(p, (.030, .018, .034), (.045, .028, .022), -.25), .022)                                # brow
    d = smin(d, egg(p, (.010, .043, -.006), (.052, .026, .030), .1), .025)                                 # cheekbone and chewing muscle
    d = smin(d, egg(p, (-.045, .028, -.028), (.050, .036, .040)), .03)
    m = limb(p, (.050, 0, -.003), (.172, 0, -.0125), (.042, .041), (.0262, .0262), (0, 0, 1)); d = smin(d, m, .024)     # muzzle
    d = smin(d, limb(p, (.080, .0180, -.026), (.172, .0125, -.027), (.0175, .0165), (.0140, .0145), (0, 0, 1)), .010)       # upper lip
    d = smin(d, limb(p, (.075, 0, .026), (.176, 0, .0070), (.016, .009), (.0135, .008), (0, 0, 1)), .012)          # bridge of the nose
    wr = smooth(.066, .085, p[..., 0]) * smooth(.150, .115, p[..., 0]) * smooth(-.024, -.004, p[..., 2]); d = d - .0013 * wr * np.sin((p[..., 0] * .8 + p[..., 2] * .75 - p[..., 1] * .3) * 560)                 # the snarl wrinkles the muzzle
    d = smin(d, egg(p, (.194, 0, -.0045), (.0145, .0172, .0135)), .006)                                          # nose
    d = smax(d, -egg(p, (.2065, .0080, -.0035), (.0070, .0040, .0042)), .003); d = smax(d, -egg(p, (.201, .0155, -.0070), (.007, .0040, .0018)), .002)
    d = smax(d, -limb(p, (.214, 0, -.009), (.203, 0, -.024), (.0011, .004), (.0011, .004)), .002)
    d = smin(d, egg(p, (.058, .0300, .0385), (.026, .017, .0085), -.50), .010)                                   # ridge over the eye
    e = np.linalg.norm(p - EYE, axis=-1); lid = np.abs(e - EYE_R - .0018) - .0018                               # eyelids: a shell round the eyeball with an almond slit
    f = EYE_DIR; s = unit(np.cross(A(0, 0, 1), f)); up = np.cross(f, s); q = p - EYE; sx = q @ s; uz = q @ up; tilt = .42; a = sx * math.cos(tilt) + uz * math.sin(tilt); b = -sx * math.sin(tilt) + uz * math.cos(tilt)
    slit = np.maximum((np.sqrt((a / .0125) ** 2 + ((b + .0008) / np.where(b > -.0008, .0040, .0062)) ** 2) - 1) * .0056, -(q @ f))
    d = smin(d, lid + (q @ f < -.004) * .02, .006); d = smax(d, -(e - EYE_R - .0004), .001); d = smax(d, -slit, .0018)
    d = smax(d, -egg(p, (.088, .024, .008), (.020, .006, .005), -.5), .012)                                 # hollow in front of the eye
    # ears: a leaf, hollowed from the front
    base, tip = A(-.034, .041, .048), A(-.040, .064, .146); ax = unit(tip - base); fr = unit(A(.86, .50, 0) - (A(.86, .50, 0) @ ax) * ax); sd = np.cross(ax, fr); q = p - base; h = (q @ ax) / np.linalg.norm(tip - base); w = .0300 * np.clip(1 - np.clip(h, 0, 1) ** 1.9, 0, 1) ** .72 * (.80 + .45 * np.clip(h, 0, .5)) + .0008
    xx = q @ sd; yy = q @ fr + 11.0 * xx ** 2 * (1 - .5 * np.clip(h, 0, 1)); ear = np.maximum(np.sqrt((np.maximum(np.abs(xx) - w, 0)) ** 2 + np.maximum(np.abs(yy) - .0014, 0) ** 2) - .0022, np.maximum(-h - .22, h - 1.0) * .10); d = smin(d, ear, .014)
    # the mouth: remove what lies between the lips, then add the jaw
    j = to_jaw(p); jaw = limb(j, (-.005, .012, -.040), (.110, .008, -.0455), (.028, .019), (.0195, .0150), (0, 0, 1)); jaw = smin(jaw, limb(j, (.100, .004, -.0470), (.166, 0, -.0430), (.0195, .0150), (.0145, .0115), (0, 0, 1)), .01)
    jaw = smax(jaw, -limb(j, (.030, 0, -.0285), (.178, 0, -.0285), (.0125, .0070), (.0075, .0052), (0, 0, 1)), .003)
    cav = limb(p, (.030, 0, -.041), (.176, 0, -.0410), (.022, .018), (.0150, .0150), (0, 0, 1)); d = smax(d, -cav, .004)
    k = .004 + .026 * (1 - smooth(.020, .062, p[..., 0])); return smin(d, jaw, k)


# trunk and neck: x, height of the axis, half width, half height
TRUNK = A((-.70, .655, .035, .045), (-.64, .648, .072, .095), (-.55, .652, .097, .118), (-.42, .652, .097, .115), (-.28, .634, .110, .142), (-.13, .612, .126, .178), (0, .610, .126, .194), (.11, .612, .118, .182), (.21, .598, .112, .162), (.32, .560, .100, .140), (.43, .508, .086, .112), (.50, .480, .066, .078))
LOFT = PchipInterpolator(TRUNK[:, 0], TRUNK[:, 1:])

# body parts: (distance, lie of the hair, hair length, colour) — hair values are blended between neighbours with the same weights
def body_parts(P):
    out = []; add = lambda d, flow, L, col: out.append((d, unit(A(*flow)), L, col)); s = np.sign(P[..., 1]); p = P.copy(); p[..., 1] = np.abs(p[..., 1])
    c, w, h = np.moveaxis(LOFT(np.clip(P[..., 0], -.70, .50)), -1, 0); over = np.maximum(np.maximum(P[..., 0] - .50, -.70 - P[..., 0]), 0)
    d = (np.sqrt((P[..., 1] / w) ** 2 + ((P[..., 2] - c) / h) ** 2) - 1) * np.minimum(w, h); out.append((np.hypot(np.maximum(d, 0), over) + np.minimum(d, 0) * (over == 0), unit(A(-1, 0, -.25)), .052, GREY))
    add(limb(p, (-.05, .055, .725), (.09, .095, .575), (.040, .085), (.052, .062)), (-.8, 0, -.75), .050, GREY)                # shoulder blade
    def stance(q, dxr, dxl, top): q = q.copy(); q[..., 0] -= np.where(s > 0, dxl, dxr) * np.clip(1 - q[..., 2] / top, 0, 1); return q
    f = stance(p, .085, -.055, .60)
    for a, b, ra, rb, L, fl in (((.09, .098, .58), (-.005, .102, .43), (.052, .066), (.036, .048), .034, (-.6, 0, -1)), ((-.005, .102, .43), (.015, .098, .27), (.036, .046), (.027, .031), .022, (-.25, 0, -1)), ((.015, .098, .27), (.022, .096, .155), (.026, .029), (.0225, .0245), .015, (-.15, 0, -1)), ((.022, .096, .155), (.042, .096, .050), (.0235, .0245), (.026, .024), .013, (0, 0, -1))): add(limb(f, a, b, A(*ra) * 1.14, A(*rb) * 1.14), fl, L, TAN * .55 + GREY * .5)
    def paw(q, x, k):
        add(egg(q, (x, .096, .029), (.046 * k, .036 * k, .027 * k)), (.6, 0, -1), .011, TAN * .5 + GREY * .6)
        for dy, dx in ((-.028, .024), (-.0105, .043), (.0105, .043), (.028, .024)): add(egg(q, (x + dx * k, .096 + dy * k, .021), (.0225 * k, .0122 * k, .0200 * k)), (1, 0, -.6), .009, TAN * .5 + GREY * .6)
    paw(f, .064, 1.25); h = stance(p, -.075, .070, .62)
    for a, b, ra, rb, L, fl in (((-.555, .062, .650), (-.445, .092, .465), (.056, .118), (.046, .066), .044, (-.75, 0, -.9)), ((-.445, .092, .465), (-.610, .092, .250), (.040, .062), (.0225, .030), .028, (-.55, 0, -1)), ((-.618, .092, .250), (-.588, .092, .060), (.0195, .026), (.0225, .023), .014, (.05, 0, -1))): add(limb(h, a, b, A(*ra) * 1.12, A(*rb) * 1.12), fl, L, TAN * .45 + GREY * .6)
    add(egg(h, (-.632, .092, .256), (.017, .015, .022)), (-.3, 0, -1), .014, TAN * .45 + GREY * .6); paw(h, -.560, 1.14)
    for a, b, ra, rb in (((-.67, 0, .690), (-.765, 0, .575), .030, .026), ((-.765, 0, .575), (-.825, 0, .420), .026, .023), ((-.825, 0, .420), (-.850, 0, .285), .023, .012)): add(limb(P, a, b, (ra, ra), (rb, rb)), tuple(unit(A(*b) - A(*a)) * 1.0), .085, GREY)
    return out


PAWS = set(range(5, 10)) | set(range(14, 19))                                               # toes keep their shape
q_soft = lambda i: i not in PAWS


def body_sdf(P):
    d = None
    for i, (q, *_x) in enumerate(body_parts(P)): d = q if d is None else smin(d, q, .035 if q_soft(i) else .009)
    return d


def polygonise(f, lo, hi, h, sign=False):
    ax = [np.arange(a, b + h, h) for a, b in zip(lo, hi)]; V = np.empty([len(a) for a in ax], np.float32); Y, Z = np.meshgrid(ax[1], ax[2], indexing="ij")
    for i in range(0, len(ax[0]), 16): xs = ax[0][i:i + 16]; P = np.stack(np.broadcast_arrays(xs[:, None, None], Y[None], Z[None]), -1).astype(float); V[i:i + 16] = f(P)
    v, F, _, _ = marching_cubes(V, 0.0, spacing=(h,) * 3); return v + np.array(lo), F[:, ::-1]


def grad(f, P, e=.0012): g = np.stack([f(P + np.eye(3)[i] * e) - f(P - np.eye(3)[i] * e) for i in range(3)], -1); return unit(g)


# ------------------------------------------------------------------------------------------------ hair
def sample(v, F, n, rng, density=None):
    T = v[F]; ar = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); w = ar * (density(T.mean(1)) if density else 1.0); i = rng.choice(len(F), n, p=w / w.sum()); r = rng.random((n, 2)); s = np.sqrt(r[:, :1]); return T[i, 0] * (1 - s) + T[i, 1] * s * (1 - r[:, 1:]) + T[i, 2] * s * r[:, 1:]


def noise3(P, f, seed): r = np.random.default_rng(seed); k = r.normal(0, f, (12, 3)); ph = r.uniform(0, 6.28, 12); return np.sin(P @ k.T + ph).mean(1) * 2.2


def groom(P, N, flow, L, lift, rng, K=6, clump=.75, per=45, droop=.35, curl=.0):
    """Strands (n, K, 3): they leave the skin at `lift`, bend along the lie, sag, and gather in locks towards the tips."""
    n = len(P); T = flow - (flow * N).sum(1, keepdims=True) * N; T = unit(T); j = np.stack([noise3(P, 26, 1 + i) for i in range(3)], -1) * .28 * smooth(.006, .03, L)[:, None] + rng.normal(0, .11, (n, 3)); T = unit(T + j - ((T + j) * N).sum(1, keepdims=True) * N)
    L = L * rng.uniform(.62, 1.15, n) * (1 + .22 * noise3(P, 45, 9)); L = np.maximum(L, .003); t = np.linspace(0, 1, K); S = np.empty((n, K, 3)); S[:, 0] = P - N * np.minimum(.0015, L * .06)[:, None]; lift = np.broadcast_to(lift, n)
    for k in range(1, K):
        u = t[k]; d = unit(T + N * ((lift + .30 * smooth(.022, .008, L)) * (1.25 - 1.1 * u))[:, None] + A(0, 0, -1) * (droop * u * np.clip(L / .06, 0, 1.2))[:, None]); S[:, k] = S[:, k - 1] + d * (L / (K - 1))[:, None]
    m = max(8, n // per); c = rng.choice(n, m, replace=False); _, i = cKDTree(P[c]).query(P + rng.normal(0, .0015, (n, 3))); C = S[c[i]]; w = (clump * rng.uniform(.55, 1.0, n))[:, None, None] * (t ** 1.6)[None, :, None]; near = np.clip(1.6 - np.linalg.norm(P - P[c[i]], axis=1) / .02, 0, 1)[:, None, None]
    return S + (C - S) * w * near


def strands(name, S, col, r, mat):
    n, K = S.shape[:2]; c = D.hair_curves.new(name); c.add_curves([K] * n); c.position_data.foreach_set("vector", S.reshape(-1).astype(np.float32)); t = np.linspace(0, 1, K); rad = np.outer(np.broadcast_to(r, n), (1 - t ** 2.2) * .92 + .08)
    a = c.attributes.get("radius") or c.attributes.new("radius", "FLOAT", "POINT"); a.data.foreach_set("value", rad.reshape(-1).astype(np.float32))
    a = c.attributes.new("coat", "FLOAT_COLOR", "CURVE"); a.data.foreach_set("color", np.concatenate([col, np.ones((n, 1))], 1).reshape(-1).astype(np.float32)); c.materials.append(mat)
    o = D.objects.new(name, c); bpy.context.scene.collection.objects.link(o); return o


def mesh(name, v, F, mat, col=None):
    m = D.meshes.new(name); m.from_pydata(v.tolist(), [], F.tolist()); m.polygons.foreach_set("use_smooth", [True] * len(m.polygons)); m.materials.append(mat)
    if col is not None: a = m.color_attributes.new("coat", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.concatenate([col, np.ones((len(v), 1))], 1).reshape(-1).astype(np.float32))
    m.update(); o = D.objects.new(name, m); bpy.context.scene.collection.objects.link(o); return o


def head_hair(p, n):
    """Lie, length and colour of the hair on the head (head frame)."""
    x, y, z = p[:, 0], np.abs(p[:, 1]), p[:, 2]; s = np.sign(p[:, 1] + 1e-9); back = smooth(.10, -.03, x); side = smooth(.012, .045, y)
    fl = np.stack([-np.ones_like(x), s * (.16 + .55 * side * back), .30 * smooth(.02, .05, z) * (x > .02) - .55 * side * back], -1)
    L = .0085 + .008 * smooth(.13, .04, x) - .002 * smooth(.15, .18, x) + .052 * smooth(.015, -.06, x) * smooth(.045, .0, z) * smooth(.018, .045, y) + .030 * smooth(.0, -.07, x) + .018 * smooth(-.025, -.055, z) * smooth(.09, .02, x)
    ear = smooth(.058, .074, z) * smooth(.02, .035, y); fl = fl * (1 - ear[:, None]) + np.stack([-.1 * np.ones_like(x), s * .2, np.ones_like(x)], -1) * ear[:, None]; inner = ear * smooth(.1, .5, n[:, 0]); L = L * (1 - ear) + ear * (.0085 + .016 * inner)
    d = np.linalg.norm(np.stack([x, y, z], -1) - EYE, axis=1); L = L * (.35 + .65 * smooth(.014, .030, d))
    c = np.tile(GREY, (len(x), 1)); mix = lambda c, w, k: c * (1 - w[:, None]) + k * w[:, None]
    c = mix(c, smooth(.0, .030, z) * .85, DARK); c = mix(c, smooth(-.006, -.022, z) * smooth(.018, .0, np.abs(x - .13) - .05) * .75, PALE); c = mix(c, smooth(.022, .05, y) * smooth(.030, -.015, z) * smooth(.07, .01, x) * .65, PALE); c = mix(c, smooth(.035, .010, y) * smooth(.06, .10, x) * smooth(-.012, .004, z), DARK * .8)
    c = mix(c, np.exp(-((d - .017) / .007) ** 2) * .95, BLACK); c = mix(c, np.exp(-(((x - .052) / .012) ** 2 + ((y - .024) / .010) ** 2 + ((z - .047) / .010) ** 2)) * .85, PALE); c = mix(c, smooth(.150, .185, x) * smooth(-.028, -.012, z) * .7, DARK); c = mix(c, ear * .85, DARK * .8); c = mix(c, inner * .6, PALE * .45); c = c * (.55 + .45 * smooth(.0, .06, x))[:, None]
    return fl, L, c


def body_hair(P, N):
    B = body_parts(P); d = np.stack([b[0] for b in B], 1); w = np.exp(-(d - d.min(1, keepdims=True)) / .014); w /= w.sum(1, keepdims=True); fl = w @ np.stack([b[1] for b in B]); L = w @ np.array([b[2] for b in B]); c = w @ np.stack([b[3] for b in B])
    x, y, z = P[:, 0], np.abs(P[:, 1]), P[:, 2]; mix = lambda c, k, q: c * (1 - k[:, None]) + q * k[:, None]; trunk = smooth(.42, .50, z) * smooth(-.70, -.62, x)
    fl[:, 2] += .55 * smooth(.12, .30, x) * smooth(.40, .46, z); fl[:, 2] -= .45 * trunk * smooth(.3, -.2, N[:, 2]); top = smooth(.30, .85, N[:, 2]) * trunk; ruff = smooth(-.08, .10, x) * smooth(.36, .44, z)
    L = L + .030 * smooth(-.02, .18, x) * smooth(.36, .44, z) + .030 * top * smooth(-.25, .0, x) + .022 * ruff * smooth(.2, -.6, N[:, 2]); L += .02 * smooth(-.2, -.8, N[:, 2]) * trunk
    c = mix(c, smooth(.10, .75, N[:, 2]) * trunk * .92, BLACK * 1.4); c = mix(c, smooth(-.05, -.75, N[:, 2]) * trunk * .7, PALE * .8); c = mix(c, ruff * smooth(.35, -.2, N[:, 2]) * .45, PALE * .75)
    v = .5 + .5 * noise3(P, 18, 21); c = c * (.26 + .34 * v[:, None]); tail = smooth(-.68, -.74, x) * smooth(.44, .30, z); c = mix(c, tail * .8, BLACK * 1.5); return fl, L, c


# ------------------------------------------------------------------------------------------------ materials
def material(name, f):
    m = D.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new("ShaderNodeOutputMaterial")
    def n(kind, inp={}, **at):
        k = t.nodes.new(kind); [setattr(k, a, v) for a, v in at.items()]
        for a, v in inp.items():
            if isinstance(v, bpy.types.NodeSocket): t.links.new(v, k.inputs[a])
            else: k.inputs[a].default_value = v
        return k
    r = f(n); t.links.new(r, o.inputs[0]); return m


def materials():
    M = {}; at = lambda n: n("ShaderNodeAttribute", attribute_name="coat").outputs["Color"]
    def skin(n):
        g = n("ShaderNodeTexCoord").outputs["Object"]; b = n("ShaderNodeBump", {"Strength": .15, "Distance": .0003, "Height": n("ShaderNodeTexVoronoi", {"Vector": g, "Scale": 900.0}).outputs[0]})
        return n("ShaderNodeBsdfPrincipled", {"Base Color": at(n), "Roughness": .60, "Normal": b.outputs[0]}).outputs[0]
    def hair(n):
        i = n("ShaderNodeHairInfo"); r = n("ShaderNodeValToRGB", {0: i.outputs["Intercept"]}); e = r.color_ramp.elements; e[0].position, e[0].color = .0, (.35, .34, .34, 1); e[1].position, e[1].color = 1.0, (.55, .55, .55, 1)
        for p, k in ((.45, 1.0), (.75, 1.35), (.9, .8)): q = e.new(p); q.color = (k, k, k, 1)
        v = n("ShaderNodeMath", {0: i.outputs["Random"], 1: .55}, operation="MULTIPLY"); v = n("ShaderNodeMath", {0: v.outputs[0], 1: .72}, operation="ADD")
        c = n("ShaderNodeVectorMath", {0: at(n), 1: r.outputs[0]}, operation="MULTIPLY"); c = n("ShaderNodeVectorMath", {0: c.outputs[0], "Scale": v.outputs[0]}, operation="SCALE")
        return n("ShaderNodeBsdfHairPrincipled", {"Color": c.outputs[0], "Roughness": .34, "Radial Roughness": .42, "Random Roughness": .2}, model="CHIANG", parametrization="COLOR").outputs[0]
    M["skin"], M["hair"] = material("wolfskin", skin), material("wolfhair", hair)
    def wet(col, rough, scale, h):
        def f(n): g = n("ShaderNodeTexCoord").outputs["Object"]; b = n("ShaderNodeBump", {"Strength": .6, "Distance": h, "Height": n("ShaderNodeTexNoise", {"Vector": g, "Scale": scale, "Detail": 5.0}).outputs[0]}); return n("ShaderNodeBsdfPrincipled", {"Base Color": (*col, 1), "Roughness": rough, "Normal": b.outputs[0], "Subsurface Weight": .15, "Subsurface Scale": .004, "Coat Weight": .6, "Coat Roughness": .12}).outputs[0]
        return f
    M["tongue"] = material("wolftongue", wet((.42, .10, .095), .34, 700.0, .0007)); M["gum"] = material("wolfgum", wet((.13, .035, .035), .28, 300.0, .0005)); M["claw"] = material("claw", wet((.03, .025, .022), .35, 200.0, .0002))
    def tooth(n): z = n("ShaderNodeAttribute", attribute_name="coat").outputs["Color"]; return n("ShaderNodeBsdfPrincipled", {"Base Color": z, "Roughness": .22, "Subsurface Weight": .2, "Subsurface Scale": .003, "Coat Weight": .4}).outputs[0]
    M["tooth"] = material("wolftooth", tooth)
    def iris(n): e = n("ShaderNodeEmission", {0: at(n), 1: .0}); e.name = "glow"; return n("ShaderNodeAddShader", {0: n("ShaderNodeBsdfPrincipled", {"Base Color": at(n), "Roughness": .05, "Coat Weight": 1.0, "Coat Roughness": .02}).outputs[0], 1: e.outputs[0]}).outputs[0]
    M["eye"] = material("wolfeye", iris); return M


# ------------------------------------------------------------------------------------------------ assembly
def tooth_mesh(items):
    """items: (base, direction, length, radius along the jaw, radius across, bend)"""
    V, F, C = [], [], []; K, S = 9, 12; a = np.linspace(0, 2 * np.pi, S, endpoint=False)
    for b, d, L, ra, rb, bend in items:
        b, d = A(*b), unit(A(*d)); o = len(V) * K * S; t = np.linspace(-.25, 1, K)[:, None]; ax = b + d * t * L + A(-1, 0, 0) * bend * np.clip(t, 0, 1) ** 2 * L; r = np.clip(1 - np.clip(t, 0, 1) ** 1.7, .02, 1) ** .75
        q = np.stack([np.cos(a) * ra, np.sin(a) * rb, 0 * a], -1); V.append((ax[:, None] + r[:, None] * q[None]).reshape(-1, 3)); k = np.arange(K - 1)[:, None] * S; i = np.arange(S); F.append((np.stack([k + i, k + (i + 1) % S, k + S + (i + 1) % S, k + S + i], -1).reshape(-1, 4) + o))
        u = np.repeat(np.clip(t, 0, 1), S, 1).reshape(-1, 1); C.append(A(.40, .28, .15) * (1 - u) ** 1.5 + A(.74, .68, .56) * (1 - (1 - u) ** 1.5))
    return np.concatenate(V), np.concatenate(F), np.concatenate(C)


def ribbon(rng):
    """Gleipnir, wound round the four legs and laid on the hair: list of closed-up loops (n, 3)."""
    out = []
    for (x0, z0), (x1, z1), sx, dx, top, turns in (((.0, .37), (.022, .13), -1, .085, .60, 6), ((.0, .37), (.022, .13), 1, -.055, .60, 6), ((-.615, .23), (-.590, .09), -1, -.075, .62, 4), ((-.615, .23), (-.590, .09), 1, .070, .62, 4)):
        t = np.linspace(0, 1, turns * 30); c = np.stack([x0 + (x1 - x0) * t, np.full(len(t), sx * (.099 if turns == 6 else .092)), z0 + (z1 - z0) * t], -1); c[:, 0] += dx * (1 - c[:, 2] / top); a = 2 * np.pi * turns * t * sx + rng.uniform(0, 6); d = np.stack([np.cos(a), np.sin(a), .55 * np.sin(a * .5 + 1)], -1); d = unit(d); r = np.full(len(t), .012)
        for _ in range(26): r = r + np.clip(.0045 - body_sdf(c + d * r[:, None]), -.004, .01) * .8
        out.append(c + d * r[:, None])
    return out


def build(hair=1.0, seed=3):
    """Returns the root empty. `hair` scales the number of strands."""
    rng = np.random.default_rng(seed); M = materials(); root = D.objects.new("wolf", None); bpy.context.scene.collection.objects.link(root); out = []
    # head
    hv, hF = polygonise(head_sdf, (-.105, -.110, -.150), (.216, .110, .165), .0016); hn = grad(head_sdf, hv, .001); _, _, hc = head_hair(hv, hn); y = np.abs(hv[:, 1]); x, z = hv[:, 0], hv[:, 2]
    jv = to_jaw(np.stack([x, y, z], -1)); nose = smooth(1.35, 1.10, np.linalg.norm((np.stack([x, y, z], -1) - (.196, 0, -.0045)) / (.0150, .0182, .0140), axis=1)); ed = np.linalg.norm(np.stack([x, y, z], -1) - EYE, axis=1); lid = smooth(.0185, .0165, ed)
    cav = limb(np.stack([x, y, z], -1), (.030, 0, -.041), (.176, 0, -.0410), (.022, .018), (.0150, .0150), (0, 0, 1)); trough = limb(jv, (.030, 0, -.0285), (.178, 0, -.0285), (.0125, .0070), (.0075, .0052), (0, 0, 1)); mouth = np.maximum(smooth(.0035, .001, cav), smooth(.003, .001, trough)); lip = np.maximum(smooth(.009, .003, cav), smooth(.007, .003, trough)) * (1 - mouth)
    col = hc * .45; mix = lambda c, w, k: c * (1 - w[:, None]) + k * w[:, None]; col = mix(col, np.maximum(lip, np.maximum(nose, lid)), A(.010, .009, .010)); deep = smooth(.12, .02, x); col = mix(col, mouth, A(.20, .055, .050)); col = mix(col, mouth * deep, A(.05, .010, .010))
    out.append(mesh("wolfhead", to_world(hv), hF, M["skin"], col)); bare = np.maximum.reduce([smooth(.0055, .003, cav), smooth(.0045, .0025, trough), nose, smooth(.0180, .0160, ed)]); tree = cKDTree(hv)
    def place(n, dens): p = sample(hv, hF, int(n * hair), rng, dens); q = bare[tree.query(p)[1]]; p = p[rng.random(len(p)) > q * 1.6]; return p, grad(head_sdf, p, .001)
    dens = lambda p: 1 + 2.5 * smooth(-.01, .06, p[:, 0])
    for name, n, k, r, per, lift in (("headunder", 260000, .70, .00018, 14, .55), ("headguard", 130000, 1.08, .00025, 34, .42)):
        p, nn = place(n, dens); fl, L, c = head_hair(p, nn); S = groom(p, nn, fl, L * k, lift, rng, clump=.65, per=per); out.append(strands(name, to_world(S), c * rng.uniform(.75, 1.25, (len(p), 1)), r * (.8 + .5 * smooth(.01, .04, L)), M["hair"]))
    w = []                                                                                  # whiskers
    for s in (-1, 1):
        for i in range(13): b = A(.120 + .012 * (i % 5) + rng.uniform(-.003, .003), s * (.0245 - .0012 * (i % 5)), -.016 - .005 * (i // 5)); d = unit(A(rng.uniform(-.25, .25), s, rng.uniform(-.45, .1))); t = np.linspace(0, 1, 6)[:, None]; l = rng.uniform(.035, .065); w.append(b + d * t * l + A(-.6, 0, -.35) * t ** 2 * l * .6)
    w = np.stack(w); out.append(strands("whiskers", to_world(w), np.tile(BLACK * 2, (len(w), 1)), .00022, M["hair"]))
    # teeth, tongue, eyes
    up, lo = [], []
    for s in (-1, 1):
        up += [((.166, s * .0145, -.036), (.10, s * .10, -1), .0275, .0056, .0043, .32)] + [((.1795 - .0022 * i ** 1.4, s * (.0022 + .0040 * i), -.0375), (.12, 0, -1), .0075 + .0016 * (i == 2), .0021, .0021, .1) for i in range(3)]
        up += [((x - .003, s * (yy + .001), -.0375), (0, s * .08, -1), l, ra, .0027, .12) for x, yy, l, ra in ((.150, .0150, .0060, .0036), (.136, .0160, .0075, .0048), (.120, .0175, .0090, .0056), (.101, .0195, .0140, .0080), (.092, .0200, .0090, .0052), (.078, .0195, .0070, .0065))]
        lo += [((.1615, s * .0092, -.0365), (.16, s * .16, 1), .0225, .0047, .0037, .30)] + [((.1725 - .0016 * i, s * (.0018 + .0032 * i), -.0365), (.2, 0, 1), .0062, .0018, .0018, .1) for i in range(3)]
        lo += [((x, s * yy, -.0375), (0, s * .05, 1), l, ra, .0026, .12) for x, yy, l, ra in ((.144, .0112, .0055, .0034), (.131, .0122, .0070, .0046), (.116, .0135, .0085, .0054), (.097, .0150, .0125, .0080), (.080, .0155, .0060, .0055))]
    v, F, c = tooth_mesh(up); out.append(mesh("teethup", to_world(v), F, M["tooth"], c)); v, F, c = tooth_mesh(lo); out.append(mesh("teethlow", to_world(from_jaw(v)), F, M["tooth"], c))
    def tongue(P):
        p = P.copy(); g = .0028 * np.exp(-(p[..., 1] / .0026) ** 2); p[..., 2] += g; return smin(limb(p, (.020, 0, -.034), (.095, 0, -.0265), (.0125, .0065), (.0128, .0050), (0, 0, 1)), limb(p, (.095, 0, -.0265), (.150, 0, -.0290), (.0128, .0050), (.0098, .0032), (0, 0, 1)), .022)
    v, F = polygonise(tongue, (0, -.022, -.048), (.165, .022, -.012), .0012); out.append(mesh("wolftongue", to_world(from_jaw(v)), F, M["tongue"]))
    a, b = np.meshgrid(np.linspace(0, np.pi, 60), np.linspace(0, 2 * np.pi, 72, endpoint=False), indexing="ij"); n0 = np.stack([np.cos(a), np.sin(a) * np.cos(b), np.sin(a) * np.sin(b)], -1).reshape(-1, 3); k = np.arange(59)[:, None] * 72; i = np.arange(72); F = np.stack([k + i, k + (i + 1) % 72, k + 72 + (i + 1) % 72, k + 72 + i], -1).reshape(-1, 4)
    ang = a.reshape(-1); fib = .5 + .5 * np.sin(b.reshape(-1) * 23 + 3 * np.sin(b.reshape(-1) * 5)); c = A(.62, .30, .045) * (.55 + .6 * fib[:, None]); c = mix(c, smooth(.33, .24, ang), A(.95, .62, .16)); c = mix(c, smooth(.50, .60, ang), A(.03, .018, .010)); c = mix(c, smooth(.21, .17, ang), A(.001, .001, .001)); c = mix(c, smooth(.66, .74, ang), A(.012, .008, .007))
    for s in (-1, 1):
        look = unit(A(.90, s * .43, .02)); sx = unit(np.cross(A(0, 0, 1), look)); R = np.stack([look, sx, np.cross(look, sx)], 1); e = n0 * (EYE_R * (1 + .055 * smooth(.62, .0, ang)))[:, None]; out.append(mesh(f"wolfeye{s}", to_world(e @ R.T + EYE * (1, s, 1)), F, M["eye"], c))
    # body: the part of the neck that runs into the head stays under the ruff
    bv, bF = polygonise(body_sdf, (-.90, -.20, -.012), (.52, .20, .86), .0055); bn = grad(body_sdf, bv, .003); _, _, bc = body_hair(bv, bn); out.append(mesh("wolfbody", bv, bF, M["skin"], bc * .35))
    inside = lambda p: head_sdf(to_head(p)) < .004
    for name, n, k, r, per, lift in (("bodyunder", 330000, .60, .00030, 20, .60), ("bodyguard", 260000, 1.15, .00044, 90, .40)):
        p = sample(bv, bF, int(n * hair), rng, lambda q: 1 + 1.2 * smooth(.35, .15, q[:, 2]) + .8 * smooth(.05, .3, q[:, 0])); p = p[~inside(p) & (p[:, 2] > .012)]; nn = grad(body_sdf, p, .003); fl, L, c = body_hair(p, nn); S = groom(p, nn, fl, L * k, lift, rng, clump=.88, per=per); out.append(strands(name, S, c * rng.uniform(.7, 1.3, (len(p), 1)), r, M["hair"]))
    cl = []                                                                                 # claws
    for sx in (-1, 1):
        for x0, k, dx in ((.064, 1.25, (.085, -.055)[sx > 0]), (-.560, 1.14, (-.075, .070)[sx > 0])):
            for dy, d in ((-.028, .024), (-.0105, .043), (.0105, .043), (.028, .024)): cl.append(((x0 + dx * .96 + (d + .019) * k, sx * (.096 + dy * k), .023), (1, 0, -.45), .020, .0036, .0036, -.0))
    v, F, c = tooth_mesh(cl); out.append(mesh("claws", v, F, M["claw"]))
    for o in out: o.parent = root
    return root


if __name__ == "__main__":
    import addon_utils
    bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable("cycles"); sc = bpy.context.scene; out = sys.argv[1]; view = sys.argv[2] if len(sys.argv) > 2 else "side"; spp = int(sys.argv[3]) if len(sys.argv) > 3 else 24
    build(float(sys.argv[4]) if len(sys.argv) > 4 else 1.0); w = D.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.32, .38, .48, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .55
    for rot, col, e, ang in (((-.35, -.75, .75), (1, .90, .78), 3.2, .25), ((-.2, .9, .5), (.6, .75, 1), 4.0, .15)): l = D.lights.new("l", "SUN"); l.color = col; l.energy = e; l.angle = ang; o = D.objects.new("l", l); o.rotation_euler = Vector(rot).to_track_quat("Z", "Y").to_euler(); sc.collection.objects.link(o)
    g = mesh("floor", A((-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)), np.array([[0, 1, 2, 3]]), material("floor", lambda n: n("ShaderNodeBsdfPrincipled", {"Base Color": (.5, .52, .56, 1), "Roughness": .9}).outputs[0]))
    pos, tgt, fov = {"side": ((.1, -3.4, .62), (-.07, 0, .42), 28), "head": ((.93, -.75, .56), (.51, 0, .475), 31), "front": ((1.9, -1.25, .42), (.05, 0, .42), 30), "profile": ((.47, -1.1, .47), (.47, 0, .455), 24)}[view]
    cam = D.objects.new("cam", D.cameras.new("cam")); cam.location = pos; cam.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat("-Z", "Y").to_euler(); cam.data.angle = math.radians(fov); cam.data.clip_start = .01; sc.collection.objects.link(cam); sc.camera = cam
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = spp; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 8; sc.render.resolution_x, sc.render.resolution_y = 1000, 700; sc.view_settings.view_transform = "AgX"; sc.render.filepath = out; bpy.ops.render.render(write_still=True)
