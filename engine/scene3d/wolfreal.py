"""Fenrir on an artist's anatomically correct wolf (23 Dec 2026), after Alfonso found the modelled one (wolf3d.py) ugly and odd.

Base mesh and coat texture: "Italian White Wolf" by SDPM Esare (sketchfab.com/sdpm), CC BY 4.0 — https://sketchfab.com/3d-models/1de9441cb0744c0d8459ce957b8d0a57
CREDIT IT in the text of every post that shows it. Changes: darker coat, real hair, new eyes, lowered neck, opening jaw.
Natural size: withers at .95 m, faces +x, z up. The hair is groomed on the standing wolf and then follows deform().
Preview:  PYTHONPATH=/tmp/bpylib:/tmp/pylib python3 wolfreal.py <out.png> [head|side|front|profile] [spp] [hair] [jaw deg]"""
import math, os, sys, numpy as np, cv2
from scipy.spatial import cKDTree
import wolf3d as W
from wolf3d import bpy, D, A, unit, smooth, Vector

HERE = os.path.dirname(os.path.abspath(__file__)) + "/assets/"
Z = np.load(HERE + "wolf_sdpm.npz"); P0, F0, UV, LAB = Z["P"].astype(float), Z["F"], Z["uv"], Z["lab"]
TEX = cv2.imread(HERE + "wolf_sdpm_color.jpg")[::-1, :, ::-1] / 255.0
SKIN, LOWGUM, UPGUM, TONGUE, EYES = 0, 20, 25, 19, (21, 22)
EC, ER = A(1.121, .0560, .931), .0163
HINGE = A(1.055, 0, .862)
NOSE = A(1.262, 0, .868)

lum = lambda uv: TEX[(uv[..., 1] % 1 * 1024).astype(int).clip(0, 1023), (uv[..., 0] % 1 * 1024).astype(int).clip(0, 1023)]
_x = np.linspace(.4, 1.5, 1101)


FANG = 1.0          # length of the canines
CORNER = .80       # the third incisor, right in front of the fang: any longer and it reads as an extra fang
LIPS = 0.0          # 1 = fur grows over the back half of the lips, so that the closed mouth stops smiling


def refine(times=1):
    """Loop subdivision of the skin at rest, so that hair and skin stay together when the head is reshaped."""
    global P0, F0, UV, LAB
    for _ in range(times):
        sk = LAB[F0[:, 0]] == SKIN; f, uv = F0[sk], UV[sk]; n = len(P0); E = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); op = np.concatenate([f[:, 2], f[:, 0], f[:, 1]]); e, inv, cnt = np.unique(E, axis=0, return_inverse=True, return_counts=True); inv = inv.reshape(-1)
        so = np.zeros((len(e), 3)); np.add.at(so, inv, P0[op]); mid = (P0[e[:, 0]] + P0[e[:, 1]]) / 2; ep = np.where((cnt == 2)[:, None], .75 * mid + .125 * so, mid)
        S, k = np.zeros((n, 3)), np.zeros(n); [(np.add.at(S, e[:, i], P0[e[:, 1 - i]]), np.add.at(k, e[:, i], 1)) for i in (0, 1)]; b = cnt != 2; Sb, kb = np.zeros((n, 3)), np.zeros(n); [(np.add.at(Sb, e[b, i], P0[e[b, 1 - i]]), np.add.at(kb, e[b, i], 1)) for i in (0, 1)]
        be = np.where(k == 3, 3 / 16, 3 / (8 * np.maximum(k, 1)))[:, None]; V = P0.copy(); q = (k > 0) & (kb == 0); V[q] = ((1 - k[:, None] * be) * P0 + be * S)[q]; q = kb == 2; V[q] = (.75 * P0 + .125 * Sb)[q]
        m = len(f); a, c, d = (n + inv[i * m:(i + 1) * m] for i in range(3)); nf = np.concatenate([np.stack(t, 1) for t in ((f[:, 0], a, d), (f[:, 1], c, a), (f[:, 2], d, c), (a, c, d))])
        u0, u1, u2 = uv[:, 0], uv[:, 1], uv[:, 2]; h = lambda i, j: (i + j) / 2; nu = np.concatenate([np.stack(t, 1) for t in ((u0, h(u0, u1), h(u2, u0)), (u1, h(u1, u2), h(u0, u1)), (u2, h(u2, u0), h(u1, u2)), (h(u0, u1), h(u1, u2), h(u2, u0)))])
        P0 = np.concatenate([V, ep]); LAB = np.concatenate([LAB, np.full(len(ep), SKIN, LAB.dtype)]); F0 = np.concatenate([F0[~sk], nf.astype(F0.dtype)]); UV = np.concatenate([UV[~sk], nu.astype(UV.dtype)])


def offeye(p): return np.linalg.norm(np.stack([p[:, 0], np.abs(p[:, 1]), p[:, 2]], -1) - EC, axis=1)


def neck(peak, head):
    """Centre line of the neck: it dips by `peak` degrees and the head keeps `head` degrees."""
    th = np.radians(peak * smooth(.52, .80, _x) * (1 - smooth(.80, 1.08, _x)) + head * smooth(.80, 1.08, _x)); c = np.stack([np.cumsum(np.cos(th)), -np.cumsum(np.sin(th))], 1) * (_x[1] - _x[0]); return th, c - c[0] + A(.4, .80)


def lowerjaw():
    """1 = moves with the lower jaw. Every point of the skin goes with the lip it is closest to, walking over the surface."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    f = F0[LAB[F0[:, 0]] == SKIN]; a, b = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]).T; n = len(P0); G = coo_matrix((np.linalg.norm(P0[a] - P0[b], axis=1), (a, b)), shape=(n, n)).tocsr(); x, y, z = P0[:, 0], np.abs(P0[:, 1]), P0[:, 2]; sk = LAB == SKIN
    low = np.nonzero(sk & (y < .015) & (x > 1.10) & (x < 1.238) & (z < .803))[0]; up = np.nonzero(sk & (((x > 1.243) & (z > .80)) | ((x > 1.10) & (z > .872))))[0]
    dl, du = (dijkstra(G, directed=False, indices=q, min_only=True, limit=.6) for q in (low, up)); k = np.nan_to_num((du - dl) / (du + dl + 1e-9), nan=0.0); return smooth(-.18, .30, k) * smooth(1.00, 1.10, x) * smooth(.90, .86, z) * sk


def deform(P, w, jaw=0.0, peak=40.0, head=16.0):
    """P: points of the standing wolf; w: their share of the jaw's turn."""
    a = -math.radians(jaw) * np.asarray(w); q = P - HINGE; x, z = q[..., 0], q[..., 2]; q = np.stack([x * np.cos(a) - z * np.sin(a), q[..., 1], x * np.sin(a) + z * np.cos(a)], -1) + HINGE
    th, c = neck(peak, head); x = np.clip(q[..., 0], _x[0], _x[-1]); t = np.interp(x, _x, th); cx, cz = np.interp(x, _x, c[:, 0]), np.interp(x, _x, c[:, 1]); h = q[..., 2] - .80; o = np.where(q[..., 0] < _x[0], q[..., 0] - _x[0], 0); k = smooth(.30, .55, q[..., 2])
    return np.stack([q[..., 0] * (1 - k) + (cx + o + h * np.sin(t)) * k, q[..., 1], q[..., 2] * (1 - k) + (cz + h * np.cos(t)) * k], -1)


def fierce(P):
    """Small changes of expression on the skin: brows down and in, corners of the mouth down, upper lip lifted off the fangs."""
    P = P.copy(); y = np.abs(P[:, 1]); s = np.sign(P[:, 1]); g = lambda c, r: np.exp(-(((P[:, 0] - c[0]) / r[0]) ** 2 + ((y - c[1]) / r[1]) ** 2 + ((P[:, 2] - c[2]) / r[2]) ** 2))
    b = g((1.133, .040, .957), (.030, .022, .014)); P[:, 2] -= .0065 * b; P[:, 0] += .004 * b
    c = g((1.108, .058, .842), (.022, .03, .016)); P[:, 2] -= .017 * c
    return P


def coat(c, p):
    """The model's pale coat, made darker and colder; the face mask and the belly stay lighter."""
    l = c.mean(1, keepdims=True); g = l + (c - l) * .65; g = np.clip(g, 0, 1) ** 3.0; back = smooth(.68, .98, p[:, 2]) * (1 - .85 * smooth(1.00, 1.19, p[:, 0])); return g * (.42 - .31 * back)[:, None] * A(.97, .98, 1.02)


def flow(p, n):
    """Lie and length of the hair on the standing wolf."""
    x, y, z = p[:, 0], np.abs(p[:, 1]), p[:, 2]; s = np.sign(p[:, 1] + 1e-9); one = np.ones_like(x); mix = lambda a, w, b: a * (1 - w[:, None]) + b * w[:, None]
    f = np.tile(A(-1, 0, -.30), (len(x), 1)); f[:, 2] -= .5 * smooth(.3, -.4, n[:, 2]); f = mix(f, smooth(.70, .90, x) * smooth(.55, .65, z), np.stack([-one, 0 * x, -.55 * one], -1))
    leg = smooth(.50, .36, z) * (x > -.24); f = mix(f, leg, np.tile(A(-.18, 0, -1), (len(x), 1))); tail = smooth(-.20, -.27, x) * (z < .85); f = mix(f, tail, np.tile(unit(A(-.50, 0, -1)), (len(x), 1)))
    face = smooth(1.00, 1.09, x); f = mix(f, face, unit(p - NOSE - A(.02, 0, 0)))
    ear = smooth(1.012, 1.035, z) * smooth(.045, .065, y) * smooth(.95, .98, x); f = mix(f, ear, np.stack([-.25 * one, s * .25, one], -1))
    L = .034 + .026 * smooth(.45, .75, x) + .014 * smooth(.3, .9, n[:, 2]) * smooth(.6, .8, z) + .016 * smooth(-.2, -.8, n[:, 2]); L = L * (1 - leg) + leg * (.013 + .016 * smooth(.25, .48, z)); L = L * (1 - tail) + .072 * tail
    L = L * (1 - face) + face * (.0075 + .026 * smooth(1.13, 1.03, x)); eye = np.linalg.norm(np.stack([x, y, z], -1) - EC, axis=1); L = L * (.35 + .65 * smooth(.022, .045, eye)); L = L * (1 - ear) + .010 * ear; paw = smooth(.09, .04, z); return f, L * (1 - .45 * paw), ear


def ribbon(rng):
    """Gleipnir wound round the legs, over the hair: list of (n, 3)."""
    out = []; q = P0[LAB == SKIN]
    for front, z0, z1, turns in ((1, .37, .12, 5), (0, .24, .09, 3)):
        for s in (-1, 1):
            leg = q[(q[:, 1] * s > .03) & ((q[:, 0] > .55) & (q[:, 0] < .95) if front else (q[:, 0] < .12) & (q[:, 0] > -.22))]; pts = []; ph = rng.uniform(0, 6.28)
            for t in np.linspace(0, 1, turns * 32):
                a = 2 * np.pi * turns * t * s + ph; z = z0 + (z1 - z0) * t; v = leg[np.abs(leg[:, 2] - z) < .022]; c = (v.min(0) + v.max(0)) / 2; d = A(math.cos(a), math.sin(a)); r = ((v[:, :2] - c[:2]) @ d).max(); pts.append((c[0] + d[0] * (r + .007), c[1] + d[1] * (r + .007), z + .025 * math.sin(a * .5 + s)))
            p = np.array(pts); [p.__setitem__(slice(1, -1), (p[:-2] + 2 * p[1:-1] + p[2:]) / 4) for _ in range(3)]; out.append(p)
    return out


def alive(P, lean=(0, 0, 0), breath=0.0):
    """Life in the body with the paws planted: it leans (metres at the withers) and the chest swells."""
    k = smooth(.10, .75, P[..., 2])[..., None]; b = breath * np.exp(-((P[..., 0] - .45) / .30) ** 2) * smooth(.38, .55, P[..., 2]); return P + k * np.asarray(lean, float) + np.stack([0 * b, P[..., 1] * b, -.3 * (.75 - P[..., 2]) * b], -1)


def move(root, S, jaw, peak, head, lean=(0, 0, 0), breath=0.0):
    """Pose of one frame. S: the list filled by build(rig=...), each piece with its standing points and its share of the jaw."""
    for o, P, w in S:
        V = alive(deform(P, w, jaw, peak, head), lean, breath).reshape(-1).astype(np.float32)
        if o.type == "MESH": o.data.vertices.foreach_set("co", V); o.data.update()
        else: o.data.position_data.foreach_set("vector", V); o.data.update_tag()
    return alive(deform(A((1.19, 0, .800)), np.array([.5]), jaw, peak, head), lean, breath)[0]


def build(hair=1.0, seed=3, jaw=0.0, peak=40.0, head=16.0, glow=0.0, rig=None):
    rig = [] if rig is None else rig; rng = np.random.default_rng(seed); M = W.materials(); root = D.objects.new("wolf", None); bpy.context.scene.collection.objects.link(root); out = []; fl = LAB[F0[:, 0]]; P = P0.copy(); sk = LAB == SKIN; P[sk] = fierce(P[sk]); w = np.zeros(len(P)); w = lowerjaw()
    teeth = []
    for k in np.unique(LAB):
        q = P0[LAB == k]
        if k in (SKIN, UPGUM) or k in EYES: continue
        if k in (LOWGUM, TONGUE): w[LAB == k] = 1; continue
        if q[:, 0].min() > 1.09 and q[:, 2].min() > .77 and q[:, 2].max() < .86:                                         # a tooth: it widens towards its gum
            teeth.append(k); lo, hi = q[:, 2].min(), q[:, 2].max(); a = q[q[:, 2] > hi - .3 * (hi - lo)]; b = q[q[:, 2] < lo + .3 * (hi - lo)]; m = (q.min(0) + q.max(0)) / 2; w[LAB == k] = float(m[2] < np.interp(m[0], [1.10, 1.15, 1.20], [.838, .822, .806]) if m[0] < 1.165 else q[:, 0].max() < 1.238 and np.ptp(b[:, :2], axis=0).sum() > np.ptp(a[:, :2], axis=0).sum())
    for k in teeth:                                                                                                       # longer teeth, grown out of the gum
        m = LAB == k; lo, hi = P[m, 2].min(), P[m, 2].max(); up = w[m][0] < .5; f = {46: FANG, 47: FANG, 48: 1 + .35 * (FANG - 1), 49: 1 + .35 * (FANG - 1), 56: CORNER, 57: CORNER}.get(k, 1.0); P[m, 2] = hi - (hi - P[m, 2]) * f if up else lo + (P[m, 2] - lo) * f
    tg = LAB == TONGUE; P[tg, 0] = 1.10 + (P[tg, 0] - 1.10) * .84; V = deform(P, w, jaw, peak, head)
    def part(name, mask, mat, col): f = F0[mask]; u, i = np.unique(f, return_inverse=True); c = col(u, mask, i.reshape(-1, 3)); o = W.mesh(name, V[u], i.reshape(-1, 3), mat, c); out.append(o); rig.append((o, P[u], w[u])); return o
    vc = np.zeros((len(P), 3)); cnt = np.zeros(len(P)); tc = lum(UV); np.add.at(vc, F0.ravel(), tc.reshape(-1, 3)); np.add.at(cnt, F0.ravel(), 1); vc /= np.maximum(cnt, 1)[:, None]
    wet = np.clip(1.6 - vc.max(1) / .16, 0, 1) * (P[:, 0] > 1.08) * (1 - LIPS * (P[:, 2] < .885) * smooth(1.185, 1.150, P[:, 0])) * (1 - LIPS * (P[:, 2] > .885) * (P[:, 0] < 1.17) * smooth(.026, .036, offeye(P)))                                                         # nose, lips, eyelids: black in the texture
    # the skin is subdivided for a smooth outline; coat colour per corner comes from the texture
    skin = part("wolfskin", fl == SKIN, M["skin"], lambda u, m, i: coat(vc[u], P[u]) * .55 * (1 - wet[u])[:, None] + A(.008, .007, .008) * wet[u][:, None]); s = skin.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = 1
    n = M["skin"].node_tree.nodes; next(q for q in n if q.type == "BSDF_PRINCIPLED").inputs["Roughness"].default_value = .42
    for name, m, mat in (("gums", np.isin(fl, (LOWGUM, UPGUM)), "gum"), ("tongue", fl == TONGUE, "tongue")): part(name, m, M[mat], lambda u, m, i: vc[u])
    part("teeth", np.isin(fl, teeth), M["tooth"], lambda u, m, i: np.tile(A(.66, .60, .48), (len(u), 1))); part("claws", ~np.isin(fl, teeth + [SKIN, LOWGUM, UPGUM, TONGUE, *EYES]), M["claw"], lambda u, m, i: vc[u] * .2)
    # eyes
    a, b = np.meshgrid(np.linspace(0, np.pi, 60), np.linspace(0, 2 * np.pi, 72, endpoint=False), indexing="ij"); n0 = np.stack([np.cos(a), np.sin(a) * np.cos(b), np.sin(a) * np.sin(b)], -1).reshape(-1, 3); k = np.arange(59)[:, None] * 72; i = np.arange(72); F = np.stack([k + i, k + (i + 1) % 72, k + 72 + (i + 1) % 72, k + 72 + i], -1).reshape(-1, 4)
    ang = a.reshape(-1); b = b.reshape(-1); fib = .5 + .5 * np.sin(b * 23 + 3 * np.sin(b * 5)); mix = lambda c, w, k: c * (1 - w[:, None]) + k * w[:, None]; c = A(.66, .36, .06) * (.6 + .5 * fib[:, None]); c = mix(c, smooth(.36, .26, ang), A(.90, .62, .18)); c = mix(c, smooth(.60, .74, ang), A(.02, .012, .008)); c = mix(c, smooth(.23, .19, ang), A(.001, .001, .001))
    for s in (-1, 1): look = unit(A(.93, s * .36, -.04)); sx = unit(np.cross(A(0, 0, 1), look)); R = np.stack([look, sx, np.cross(look, sx)], 1); e = n0 * (ER * (1 + .05 * smooth(.7, .0, ang)))[:, None] @ R.T + EC * (1, s, 1); out.append(W.mesh(f"eye{s}", deform(e, np.zeros(len(e)), jaw, peak, head), F, M["eye"], c)); rig.append((out[-1], e, np.zeros(len(e))))
    # hair: roots on the skin, colour from the coat texture
    f = F0[fl == SKIN]; uv = UV[fl == SKIN]; T = P[f]; fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ar = np.linalg.norm(fn, axis=1); vn = np.zeros_like(P); [np.add.at(vn, f[:, j], fn) for j in range(3)]; vn = unit(vn); x = T.mean(1)[:, 0]; dens = 1 + 5.0 * smooth(1.0, 1.10, x) + 1.0 * smooth(.35, .15, T.mean(1)[:, 2])
    for name, n, k, r, per, lift in (("under", 420000, .62, .00026, 16, .55), ("guard", 330000, 1.0, .00033, 48, .30)):
        n = int(n * hair); i = rng.choice(len(f), n, p=ar * dens / (ar * dens).sum()); r2 = rng.random((n, 2)); s = np.sqrt(r2[:, :1]); bc = np.concatenate([1 - s, s * (1 - r2[:, 1:]), s * r2[:, 1:]], 1); p = np.einsum("ij,ijk->ik", bc, T[i]); nn = unit(np.einsum("ij,ijk->ik", bc, vn[f[i]])); u = np.einsum("ij,ijk->ik", bc, uv[i]); tx = lum(u); wt = np.einsum("ij,ij->i", bc, wet[f[i]]); jw = np.einsum("ij,ij->i", bc, w[f[i]])
        keep = (wt < .25) & ~((tx.max(1) < .15) & (p[:, 0] > (1.17 if LIPS else 1.08)) | (LIPS > 0) & (tx.max(1) < .15) & (offeye(p) < .034)); p, nn, tx, jw = p[keep], nn[keep], tx[keep], jw[keep]; fw, L, ear = flow(p, nn); S = W.groom(p, nn, fw, L * k, lift, rng, clump=.80, per=per); S0 = S; S = deform(S, jw[:, None], jaw, peak, head); c = coat(tx, p) * rng.uniform(.72, 1.3, (len(p), 1)); out.append(W.strands(name, S, c, r * (.62 + .38 * smooth(.008, .03, L)), M["hair"])); rig.append((out[-1], S0, jw[:, None]))
    w_ = []
    for s in (-1, 1):
        for i in range(12): b = A(1.195 + .010 * (i % 4), s * (.034 - .002 * (i % 4)), .842 - .007 * (i // 4)); d = unit(A(rng.uniform(-.3, .2), s, rng.uniform(-.4, .1))); t = np.linspace(0, 1, 6)[:, None]; l = rng.uniform(.05, .085); w_.append(b + d * t * l + A(-.6, 0, -.35) * t ** 2 * l * .6)
    out.append(W.strands("whiskers", deform(np.stack(w_), np.zeros((len(w_), 1)), jaw, peak, head), np.tile(A(.03, .03, .03), (len(w_), 1)), .00030, M["hair"])); rig.append((out[-1], np.stack(w_), np.zeros((len(w_), 1)))); M["eye"].node_tree.nodes["glow"].inputs[1].default_value = glow
    for o in out: o.parent = root
    root["mouth"] = deform(A((1.19, 0, .800)), np.array([.5]), jaw, peak, head)[0].tolist(); return root


if __name__ == "__main__":
    import addon_utils
    arg = lambda i, d: type(d)(sys.argv[i]) if len(sys.argv) > i else d
    bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable("cycles"); sc = bpy.context.scene; view = arg(2, "side"); r = build(arg(4, 1.0), jaw=arg(5, 0.0)); m = A(*r["mouth"]); print("mouth", m)
    w = D.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.32, .38, .48, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .6
    for rot, col, e, ang in (((.45, -.75, .75), (1, .90, .78), 3.2, .25), ((-.2, .9, .5), (.6, .75, 1), 4.0, .15)): l = D.lights.new("l", "SUN"); l.color = col; l.energy = e; l.angle = ang; o = D.objects.new("l", l); o.rotation_euler = Vector(rot).to_track_quat("Z", "Y").to_euler(); sc.collection.objects.link(o)
    W.mesh("floor", A((-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)), np.array([[0, 1, 2, 3]]), W.material("floor", lambda n: n("ShaderNodeBsdfPrincipled", {"Base Color": (.5, .52, .56, 1), "Roughness": .9}).outputs[0]))
    h = m + A(-.09, 0, .07); pos, tgt, fov = {"side": ((.4, -4.2, .7), (.36, 0, .48), 27), "head": (tuple(h + A(.75, -.85, .06)), tuple(h), 27), "front": ((3.0, -1.7, .55), (.55, 0, .50), 25), "profile": (tuple(h + A(0, -1.2, 0)), tuple(h), 25)}[view]
    cam = D.objects.new("cam", D.cameras.new("cam")); cam.location = pos; cam.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat("-Z", "Y").to_euler(); cam.data.angle = math.radians(fov); cam.data.clip_start = .01; sc.collection.objects.link(cam); sc.camera = cam
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = arg(3, 24); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.render.resolution_x, sc.render.resolution_y = 900, 640; sc.view_settings.view_transform = "AgX"; sc.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True)
