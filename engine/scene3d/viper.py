"""Jormungandr as a real snake (25 Dec 2026): the scan of a pit viper, grown to 36 metres a unit, with a mouth that opens. Replaces the dragon of leviathan.py.
Base: "Japanese Pit Viper, Gloydius blomhoffii" by ffish.asia / floraZia.com (CC BY 4.0). Changed: darker and greener, lit eyes, opened mouth with fangs and tongue, new pose.
The scan lies along x with the snout at -8.53. s is the distance behind the snout; everything is posed from the head backwards, so the head is always the same solid piece."""
import math, numpy as np
import leviathan as L
from leviathan import A, D, Bag, Vector, bpy, mesh, smooth, bsdf, HERE
from fimbulvetr import gridfaces
SC, X0, YC = 36.0, -8.53, -.035; HINGE = A((.97, .13)); EYE = (.35, .275)                    # hinge of the jaw and eye: (s, z) in the scan
LIP = A([(.06, .165), (.18, .118), (.35, .097), (.53, .100), (.68, .105), (.86, .112)]); CORNER = .86
KEYS = A([  # t,  snout x, y, z,   pitch, yaw, jaw
    (3.0, 17, 170, -26, 74, 40, 3), (3.7, 17, 170, -5, 74, 40, 3), (4.6, 17, 169, 15, 72, 40, 3), (5.8, 16, 166, 44, 66, 38, 4), (7.2, 14, 162, 72, 48, 30, 4), (8.4, 12, 154, 82, 16, 12, 3), (9.2, 11, 145, 80, 2, 3, 4), (10.0, 9.0, 118, 64, -8, -2, 34), (11.3, 6.3, 74, 38, -10, 1, 40), (12.4, 4.6, 45, 23.5, -8, 2, 38), (13.2, 3.6, 34, 18.5, -7, 1, 36)])


def key(t):
    """Smooth course through KEYS (Catmull-Rom on uneven times)."""
    k = KEYS; T = k[:, 0]; t = float(np.clip(t, T[0], T[-1] - 1e-4)); i = int(np.searchsorted(T, t, "right") - 1); m = np.gradient(k[:, 1:], T, axis=0); h = T[i + 1] - T[i]; u = (t - T[i]) / h; a, b = k[i, 1:], k[i + 1, 1:]; return (2 * u ** 3 - 3 * u ** 2 + 1) * a + (u ** 3 - 2 * u ** 2 + u) * h * m[i] + (3 * u ** 2 - 2 * u ** 3) * b + (u ** 3 - u ** 2) * h * m[i + 1]


def frames(t):
    """Centre line and axes from the snout backwards: s, C, forward, up, side (scan units, snout at the origin)."""
    _, _, _, pitch, yaw, _ = key(t); s = np.linspace(0, 7.2, 400); w = smooth(1.05, 2.9, s); ph = np.radians(pitch + (96 - pitch) * w - 14 * smooth(2.9, 5, s)); ps = np.radians(yaw * (1 - smooth(1.1, 3.2, s)) + 9 * smooth(1.2, 2.4, s) * np.sin(s * 1.7 - t * 1.1))
    F = np.stack([np.cos(ph) * np.sin(ps), -np.cos(ph) * np.cos(ps), np.sin(ph)], -1); U = np.stack([-np.sin(ph) * np.sin(ps), np.sin(ph) * np.cos(ps), np.cos(ph)], -1); d = s[1] - s[0]; C = -np.concatenate([np.zeros((1, 3)), np.cumsum((F[1:] + F[:-1]) / 2 * d, 0)]); return s, C, F, U, np.cross(F, U)


def place(Q, t):
    """Points given as (s, side, up) go to their place round the bent centre line."""
    s, C, F, U, B = frames(t); f = lambda V: np.stack([np.interp(Q[:, 0], s, V[:, i]) for i in range(3)], -1); return f(C) + f(B) * Q[:, 1:2] + f(U) * Q[:, 2:3] - np.minimum(Q[:, :1], 0) * F[0]


def lip(s): return np.interp(s, LIP[:, 0], LIP[:, 1])
def jaw(Q, w, deg):
    a = math.radians(deg) * w; ds, dz = HINGE[0] - Q[:, 0], Q[:, 2] - (HINGE[1] - MID); R = Q.copy(); R[:, 0] = HINGE[0] - (ds * np.cos(a) + dz * np.sin(a)); R[:, 2] = HINGE[1] - MID + dz * np.cos(a) - ds * np.sin(a); return R
HAZE = 290.0                                                                    # it shows through the mist better than the sea does
MID = .15                                                                       # height of the centre line in the head


def skin(k):
    def build(q):
        i = D.images.load(HERE + f"/assets/viper_ffish_{k}.jpg", check_existing=True); x = q.n("ShaderNodeTexImage"); x.image = i; c = x.outputs[0]; bw = q.n("ShaderNodeRGBToBW", {0: c}).outputs[0]; dark = q.ramp(bw, .015, .50)
        col = q.mix(dark, (.0045, .0085, .0085, 1), (.120, .140, .095, 1)); p = q.n("ShaderNodeTexCoord").outputs["Object"]; h = q.m("ADD", q.m("MULTIPLY", bw, 1.6), q.m("MULTIPLY", q.noise(22, 5, p), .25)); return bsdf(q, col, .30, h, .55, .010)
    return L.mat(f"skin{k}", build, HAZE)


def serpent(M):
    z = np.load(HERE + "/assets/viper_ffish.npz"); P, F, uv, kk = z["P"].astype(float), z["F"], z["uv"], z["k"]; s = P[:, 0] - X0; keep = (s[F] < 6.6).all(1); F, uv, kk = F[keep], uv[keep], kk[keep]
    bins = np.arange(0, 7.0, .1); lo = A([P[np.abs(s - b) < .06][:, 2].min() for b in bins]); hi = A([P[np.abs(s - b) < .06][:, 2].max() for b in bins]); mid = (lo + hi) / 2; w = smooth(.9, 1.6, bins); mid = MID * (1 - w) + mid * w
    yl = A([P[np.abs(s - b) < .06][:, 1].min() for b in bins]); yh = A([P[np.abs(s - b) < .06][:, 1].max() for b in bins]); yc = YC * (1 - w) + (yl + yh) / 2 * w
    front = np.maximum(0, 1 - np.abs(P[:, 1] - YC) / .13) * (1 - smooth(.10, .26, s)) * .035; zl = lip(s) + front; below = P[:, 2] < zl; cut = (s < CORNER); mixed = below[F].any(1) & ~below[F].all(1) & cut[F].all(1); F, uv, kk = F[~mixed], uv[~mixed], kk[~mixed]; fat = (1 + .38 * smooth(1.25, 3.0, s))[:, None]
    Q = np.stack([s, P[:, 1] - np.interp(s, bins, yc), P[:, 2] - np.interp(s, bins, mid)], -1); Q[:, 1:] *= fat; jw = np.where(below, 1.0, 0) * (1 - smooth(CORNER - .10, CORNER + .42, s)); jw = np.where(cut & below, np.maximum(jw, 1 - smooth(CORNER - .02, CORNER + .42, s)), jw)
    me = D.meshes.new("beast"); me.vertices.add(len(P)); me.loops.add(F.size); me.polygons.add(len(F)); me.loops.foreach_set("vertex_index", F.reshape(-1)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 3)); me.vertices.foreach_set("co", Q.reshape(-1).astype(np.float32)); me.uv_layers.new(name="uv").data.foreach_set("uv", uv.reshape(-1).astype(np.float32)); me.materials.append(skin(0)); me.materials.append(skin(1)); me.polygons.foreach_set("material_index", kk.astype(np.int32)); me.update(calc_edges=True); me.shade_smooth()
    o = D.objects.new("beast", me); bpy.context.scene.collection.objects.link(o); o.scale = (SC,) * 3; parts = []
    def part(name, V, faces, m, w=0.0, tag=None): e = mesh(name, V, faces, m); e.parent = o; parts.append((e, np.asarray(V, float), np.broadcast_to(np.asarray(w, float), len(V)).copy(), tag)); return e
    flesh = L.mat("flesh", lambda q: bsdf(q, (.170, .022, .020, 1), .55, q.noise(14, 5, q.n("ShaderNodeTexCoord").outputs["Object"]), .5, .02), HAZE); gumline = L.mat("gumline", lambda q: bsdf(q, (.040, .012, .012, 1), .45), HAZE); gullet = L.mat("gullet", lambda q: bsdf(q, (.010, .003, .003, 1), .5), HAZE); bone = L.mat("bone", lambda q: bsdf(q, (.62, .58, .46, 1), .28), HAZE); tongue = L.mat("tongue", lambda q: bsdf(q, (.030, .006, .010, 1), .3), HAZE)
    # the lining of the mouth: palate and floor follow the lips
    n, m = 44, 17; st = np.linspace(.055, CORNER, n); hw = A([np.abs(P[(np.abs(s - a) < .02) & (np.abs(P[:, 2] - lip(a)) < .03)][:, 1] - YC).max() if ((np.abs(s - a) < .02) & (np.abs(P[:, 2] - lip(a)) < .03)).any() else np.nan for a in st]); ok = ~np.isnan(hw); hw = np.interp(st, st[ok], hw[ok]); hw = np.convolve(np.pad(hw, 2, "edge"), np.ones(5) / 5, "valid"); v = np.linspace(-1, 1, m); G = lambda c: np.stack([np.repeat(st, m), (hw[:, None] * v).ravel() * .985, (lip(st)[:, None] + .035 * np.maximum(0, 1 - np.abs(hw[:, None] * v) / .13) * (1 - smooth(.10, .26, st))[:, None] + c * (1 - np.abs(v) ** 2.2) * np.minimum(1, (st[:, None] - .03) / .25)).ravel() - MID], -1)
    up, dn = G(.075), G(-.055); part("palate", up, gridfaces(n, m), flesh); part("floor", dn, gridfaces(n, m), flesh, 1.0)
    sel = np.arange(26, n); t = np.linspace(0, 1, 9)
    for sd in (0, m - 1):                                                          # the skin that stretches at the corner
        a, b = up.reshape(n, m, 3)[sel, sd], dn.reshape(n, m, 3)[sel, sd]; V = np.concatenate([np.stack([a[i] + (b[i] - a[i]) * u - A((0, np.sign(a[i][1]) * .035 * math.sin(u * math.pi) * (1 - i / len(sel)) ** .5, 0)) + A((.16 * math.sin(u * math.pi) * (1 - i / len(sel)), 0, 0)) for u in t]) for i in range(len(sel))]); part("cheek", V, gridfaces(len(sel), 9), flesh, np.tile(t, len(sel)))
    for g, w in ((up, 0.0), (dn, 1.0)):                                           # a rolled lip along both cuts
        g = g.reshape(n, m, 3); path = np.concatenate([g[::-1, 0], g[0, 1:-1], g[:, -1]]); b = Bag(); b.tube(path, np.r_[np.linspace(.006, .013, n), np.full(m - 2, .013), np.linspace(.013, .006, n)], 8, side=(.02, .03, 1)); V = np.concatenate(b.v); part("lip", V, b.f, gumline, w)
    th = np.concatenate([up.reshape(n, m, 3)[-3], dn.reshape(n, m, 3)[-3][::-1]]); part("throat", th, [list(range(2 * m))], gullet, np.r_[np.zeros(m), np.ones(m)])
    for sd in (-1, 1):
        b = Bag(); u = np.linspace(0, 1, 16); b.tube(np.stack([.235 + .13 * u ** 2.0, sd * (.105 - .01 * u), 0 * u + lip(.235) - MID + .03 - .235 * u + .0 * u], -1), .022 * (1 - u) ** .7 + .0012, 12); part("fang", np.concatenate(b.v), b.f, bone, 0, "fang"); b = Bag(); b.tube(np.stack([.235 + 0 * u, sd * .105 + 0 * u, lip(.235) - MID + .055 - .09 * u], -1), .036 * np.sqrt(np.maximum(.02, 1 - u ** 2)), 12); part("gum", np.concatenate(b.v), b.f, flesh, 0, "fang")
        b = Bag()
        for a in np.linspace(.12, .62, 11): y = np.interp(a, st, hw) * .80; h = .050 * (1 - .4 * (a - .12)); u = np.linspace(0, 1, 6); b.tube(np.stack([a + .02 * u, sd * (y - .008 * u), lip(a) - MID - .02 + h * u], -1), .0075 * (1 - u) + .0008, 6)
        part("teeth", np.concatenate(b.v), b.f, bone, 1.0, "teeth")
    b = Bag(); u = np.linspace(0, 1, 30); base = np.stack([.75 - .72 * u, 0 * u, lip(.5) - MID + .012 + .05 * np.sin(u * 3.1)], -1); b.tube(base, .020 - .008 * u, 8, 1.6)
    for sd in (-1, 1): b.tube(np.stack([.03 - .20 * u, sd * .075 * u ** 1.3, base[-1, 2] - .05 * u ** 2 + 0 * u], -1), .011 * (1 - u) + .002, 6)
    part("tongue", np.concatenate(b.v), b.f, tongue, 1.0, "tongue")
    # eyes: amber with an upright slit
    def eye(q):
        p = q.n("ShaderNodeSeparateXYZ", {0: q.n("ShaderNodeTexCoord").outputs["Object"]}); e = q.m("ADD", q.m("POWER", q.m("DIVIDE", p.outputs[0], .27), 2.0), q.m("POWER", q.m("DIVIDE", p.outputs[2], .92), 2.0)); k = q.ramp(e, .75, 1.15); r = q.ramp(q.m("ADD", q.m("POWER", p.outputs[0], 2.0), q.m("POWER", p.outputs[2], 2.0)), .10, .95); c = q.mix(r, (1.0, .33, .02, 1), (.90, .07, .004, 1)); return q.n("ShaderNodeEmission", {0: c, 1: q.m("MULTIPLY", k, 1.5)}).outputs[0]
    em = L.mat("viper_eye", eye, 400); T_, Q_ = np.meshgrid(np.linspace(0, np.pi, 17), np.linspace(0, 2 * np.pi, 24, endpoint=False), indexing="ij"); ball = np.stack([np.sin(T_) * np.cos(Q_), np.sin(T_) * np.sin(Q_), np.cos(T_)], -1).reshape(-1, 3)
    for sd in (-1, 1):
        k = np.nonzero((np.hypot(s - EYE[0], P[:, 2] - EYE[1]) < .02) & ((P[:, 1] - YC) * sd > 0))[0]; y = float(np.median(Q[k, 1])); e = mesh("eye", ball, gridfaces(17, 24, True), em); e.parent = o; L.BALLS.append(e); L.EYES.append(k); EYES.append(A((EYE[0], y - sd * .020, EYE[1] - MID))); print("eye", EYES[-1], len(k))
    o["n"] = len(P); STATE.update(Q=Q, jw=jw, parts=parts, ob=o); return o, P
STATE, EYES = {}, []; CLOCK = [0.0]


def shift(t):
    """leviathan.py keeps the object at BASE; here the vertices carry the whole motion, so its place is taken off."""
    return A((L.BASE[0] - 11 * smooth(L.LOOM - 1, L.DUR - .5, t), L.BASE[1] - state(t)[1], 0.0))
def there(Q, t): return place(Q, t) + (key(t)[:3] - shift(t)) / SC


def bend(P, *_):
    t = CLOCK[0]; op = float(key(t)[5]); V = there(jaw(STATE["Q"], STATE["jw"], op), t); e0 = float(np.clip((op - 6) / 24, 0, 1))
    for e, Q, w, tag in STATE["parts"]:
        R = Q.copy()
        if tag == "fang": c = A((.235, 0, lip(.235) - MID + .04)); a = math.radians(-78) * (1 - e0); d = R - c; R[:, 0] = c[0] + d[:, 0] * math.cos(a) + d[:, 2] * math.sin(a); R[:, 2] = c[2] - d[:, 0] * math.sin(a) + d[:, 2] * math.cos(a); R = R if e0 > .02 else R * 0 + c
        if tag == "teeth" and e0 < .02: R[:, 2] = -.06
        if tag == "tongue": g = float(smooth(.35, 1, e0)); R[:, 0] = .8 + (R[:, 0] - .8) * (.25 + .75 * g); R[:, 2] += .02 * np.sin(R[:, 0] * 9 + t * 16) * g * (1 - np.clip(R[:, 0], 0, 1))
        R = there(jaw(R, w, op), t); e.data.vertices.foreach_set("co", R.reshape(-1).astype(np.float32)); e.data.update()
    return V


def after(t):
    """Eyes turn with the head."""
    from mathutils import Matrix
    _, C, F, U, B = frames(t); R = np.stack([-F[0], B[0], U[0]], 1)
    for e, q in zip(L.BALLS, EYES): c = there(q[None], t)[0]; sd = 1 if q[1] > 0 else -1; yaw = Matrix.Rotation(math.radians(48) * sd, 3, "Z"); M = Matrix(R.tolist()) @ yaw @ Matrix.Diagonal((.047, .040, .045)); e.matrix_local = Matrix.Translation(Vector(c)) @ M.to_4x4()


def state(t):
    """Only what the spray and the boil of leviathan.py need: how far the neck stands from its usual place."""
    _, C, *_ = frames(t); Z = key(t)[:3] + C * SC; k = np.nonzero(Z[:, 2] < 0)[0]; return 0.0, L.BASE[1] - 16 - Z[k[0] if len(k) else -1, 1], 0, 0, 0
def spot(q, w, t):
    """World place of a point of the head, given as (s, side, up); w = 1 for the lower jaw."""
    return key(t)[:3] + SC * place(jaw(A([q], float), A([w], float), float(key(t)[5])), t)[0]


def coil_pose(C, R, r, slide, at, rot, lift):
    """A smooth loop of the body, without the crest of the dragon."""
    a, ob, k = C; th = np.linspace(0, 2 * np.pi, k, endpoint=False); rad = r * (.72 + .28 * np.sin(np.clip(a, 0, np.pi)) ** .5) * (1 + .03 * np.sin((a * R / r + slide) * 2)); c = np.stack([R * np.cos(a), 0 * a, R * .62 * np.sin(a) + 1.6 * np.cos(a + slide * .2)], -1); o = np.stack([np.cos(a), 0 * a, np.sin(a)], -1); P = c[:, None] + rad[:, None, None] * (np.cos(th)[None, :, None] * o[:, None] + np.sin(th)[None, :, None] * A((0, 1, 0))); ob.data.vertices.foreach_set("co", P.reshape(-1).astype(np.float32)); ob.data.update(); ob.location = (*at, lift - 7); ob.rotation_euler[2] = rot


def install(): L.SC = SC; L.serpent = serpent; L.bend = bend; L.state = state; L.coil_pose = coil_pose
