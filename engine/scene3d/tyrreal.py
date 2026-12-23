"""Tyr on an artist's figure (23 Dec 2026): real proportions, real hair on the furs, a red cloak, and a right arm that reaches for a point.

Base mesh and textures: "Viking" by lantra, CC BY 4.0 — https://sketchfab.com/3d-models/5e7738e9124447e7a1af5dbe66f57842
CREDIT IT in the text of every post that shows it. Changes: no shield nor axe, darker furs with hair, cloak, new pose.
Two metres tall, standing on z = 0, faces -x; his right arm is on the +y side.
Preview:  PYTHONPATH=/tmp/bpylib:/tmp/pylib python3 tyrreal.py <out.png> [spp]"""
import math, os, sys, numpy as np
import wolf3d as W
from wolf3d import bpy, D, A, unit, smooth, Vector

HERE = os.path.dirname(os.path.abspath(__file__)) + "/assets/"
Z = np.load(HERE + "tyr_lantra.npz"); _p, F0, UV, LAB = Z["P"].astype(float), Z["F"], Z["uv"], Z["lab"]
turn = lambda p: np.stack([p[..., 1], -(p[..., 0] + .08), p[..., 2] + 1], -1)                    # the model faces -y
P0 = turn(_p)
FUR, HAIRS, AXE = (6, 16, 10, 63), (15, 26), (17, 61, 25, 36)                                    # labels of the pieces
RIGHT, LEFT = (0, 1, 2, 3, 4, 5), (73, 72 + 6, 76, 77, 75, 74)                                   # arm and its wraps
SHOULDER, ELBOW, TIP = (turn(A(*q)) for q in ((-.325, .05, .49), (-.445, .025, .225), (-.527, -.142, -.112)))
MIRROR = A(1, -1, 1)


def aim(a, b):
    """Smallest rotation that takes direction a to direction b."""
    a, b = unit(a), unit(b); v = np.cross(a, b); c = a @ b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)


def spin(ax, a): ax = unit(ax); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K


def reach(P, target, bend=A(0, .5, -1), roll=0.0, sleeve=None):
    """Two-bone reach of the right arm (mirror the points for the left one). `sleeve`: share for cloth and fur that only follow the shoulder."""
    l1, l2 = np.linalg.norm(ELBOW - SHOULDER), np.linalg.norm(TIP - ELBOW); d = target - SHOULDER; r = min(np.linalg.norm(d), (l1 + l2) * .995); d = unit(d); ca = (l1 * l1 + r * r - l2 * l2) / (2 * l1 * r); h = unit(bend - d * (bend @ d)); e = SHOULDER + d * l1 * ca + h * l1 * math.sqrt(max(0, 1 - ca * ca)); t = SHOULDER + d * r
    R1 = aim(ELBOW - SHOULDER, e - SHOULDER); R2 = aim(R1 @ (TIP - ELBOW), t - e) @ R1; R2 = spin(t - e, roll) @ R2
    up = (P - SHOULDER) @ R1.T + SHOULDER
    if sleeve is not None: return P * (1 - sleeve[:, None]) + up * sleeve[:, None]
    lo = (P - ELBOW) @ R2.T + e; k = unit(TIP - ELBOW) + unit(ELBOW - SHOULDER); s = (P - ELBOW) @ unit(k); w = smooth(-.055, .055, s)[:, None]; return up * (1 - w) + lo * w


def look(P, up):
    """Head and hair lean back by `up` degrees."""
    c = A(.03, 0, 1.70); a = math.radians(up) * smooth(1.66, 1.80, P[:, 2]); x, z = P[:, 0] - c[0], P[:, 2] - c[2]; return np.stack([c[0] + x * np.cos(a) + z * np.sin(a), P[:, 1], c[2] - x * np.sin(a) + z * np.cos(a)], -1)


def pose(P, lab, target, lift, roll=0.0):
    Q = P.copy(); r, l = np.isin(lab, RIGHT), np.isin(lab, LEFT); Q[r] = reach(P[r], target, roll=roll); Q[l] = reach(P[l] * MIRROR, A(-.12, .36, .86), bend=A(.6, .3, 0)) * MIRROR
    f = np.isin(lab, (6, 8)); s = smooth(.13, .30, P[:, 1]) * smooth(1.2, 1.35, P[:, 2]) * f; q = s > 0; Q[q] = reach(P[q], target, sleeve=.75 * s[q]); h = ~r & ~l & ~q; Q[h] = look(P[h], lift); return Q


def cloth(rng_seed=5, nz=90, nt=150):
    """The cloak: hangs from under the fur of the shoulders, open in front."""
    h, u = np.meshgrid(np.linspace(0, 1, nz), np.linspace(-1, 1, nt), indexing="ij"); a = math.radians(-4) + u * math.radians(98); k = np.interp(h, [0, .12, .35, 1], [0, .28, .55, 1]); lat = .175 + .20 * k; dep = .095 + .25 * k ** 1.2
    f = .060 * k ** 1.3 * (np.sin(a * 8.0 + 1.1 * np.sin(h * 3)) + .45 * np.sin(a * 17 + 2 + h * 2)); x = .03 + (dep + f) * np.cos(a); y = (lat + f) * np.sin(a); z = 1.53 - 1.43 * h + .02 * np.sin(a * 8 + 1) * h; return np.stack([x, y, z], -1).reshape(-1, 3), h.ravel()


def build(target, lift=18.0, hair=1.0, roll=0.0, seed=8):
    rng = np.random.default_rng(seed); M = W.materials(); root = D.objects.new("tyr", None); bpy.context.scene.collection.objects.link(root); out = []; V = pose(P0, LAB, target, lift, roll); keep = ~np.isin(LAB[F0[:, 0]], AXE); f, uv = F0[keep], UV[keep]; u, i = np.unique(f, return_inverse=True); i = i.reshape(-1, 3)
    img = lambda n, cs: (lambda m: (setattr(m.colorspace_settings, "name", cs), m)[1])(D.images.load(HERE + f"tyr_lantra_{n}.jpg"))
    m = D.materials.new("tyr"); m.use_nodes = True; t = m.node_tree; b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); tex = lambda n, cs: (lambda q: (setattr(q, "image", img(n, cs)), q)[1])(t.nodes.new("ShaderNodeTexImage")); c, r, nm = tex("color", "sRGB"), tex("rough", "Non-Color"), tex("normal", "Non-Color"); at = t.nodes.new("ShaderNodeAttribute"); at.attribute_name = "coat"
    mx = t.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; t.links.new(c.outputs[0], mx.inputs[6]); t.links.new(at.outputs[0], mx.inputs[7]); t.links.new(mx.outputs[2], b.inputs["Base Color"]); s = t.nodes.new("ShaderNodeSeparateColor"); t.links.new(r.outputs[0], s.inputs[0]); t.links.new(s.outputs[1], b.inputs["Roughness"]); t.links.new(s.outputs[2], b.inputs["Metallic"])
    nn = t.nodes.new("ShaderNodeNormalMap"); t.links.new(nm.outputs[0], nn.inputs["Color"]); t.links.new(nn.outputs[0], b.inputs["Normal"]); l = LAB[u]; tint = np.ones((len(u), 3)); tint[np.isin(l, FUR)] = (.07, .055, .045); tint[np.isin(l, HAIRS)] = (.8, .55, .4); tint[np.isin(l, (0, 73, 22))] = (.80, .70, .66)
    body = W.mesh("tyrbody", V[u], i, m, tint); body.data.uv_layers.new(name="uv").data.foreach_set("uv", uv.reshape(-1).astype(np.float32)); out.append(body)
    # hair on the furs, the head and the beard: groomed in the original pose
    fn = np.cross(P0[F0[:, 1]] - P0[F0[:, 0]], P0[F0[:, 2]] - P0[F0[:, 0]]); vn = np.zeros_like(P0); [np.add.at(vn, F0[:, j], fn) for j in range(3)]; vn = unit(vn); ar = np.linalg.norm(fn, axis=1); fl = LAB[F0[:, 0]]; state = []
    for name, labs, n, L, rad, lft, col, per in (("furs", FUR, 150000, .055, .00055, .45, A(.050, .036, .026), 40), ("locks", HAIRS, 70000, .085, .00035, .10, A(.050, .028, .016), 60)):
        g = np.nonzero(np.isin(fl, labs) & (vn[F0[:, 0]][:, 2] > -.75))[0]; q = rng.choice(g, int(n * hair), p=ar[g] / ar[g].sum()); r2 = rng.random((len(q), 2)); s_ = np.sqrt(r2[:, :1]); bc = np.concatenate([1 - s_, s_ * (1 - r2[:, 1:]), s_ * r2[:, 1:]], 1); p = np.einsum("ij,ijk->ik", bc, P0[F0[q]]); nn_ = unit(np.einsum("ij,ijk->ik", bc, vn[F0[q]])); lb = fl[q]
        fw = np.tile(A(0, 0, -1), (len(p), 1)) + .35 * nn_ * A(1, 1, 0); top = np.isin(lb, (15,)) * smooth(1.86, 1.97, p[:, 2]); fw = fw * (1 - top[:, None]) + A(.9, 0, -.15) * top[:, None]; ln = np.where(lb == 26, .05, L) * rng.uniform(.7, 1.2, len(p)); S = W.groom(p, nn_, unit(fw), ln, lft, rng, clump=.7, per=per); cc = col * rng.uniform(.5, 1.7, (len(p), 1)); ob = W.strands(name, S, cc, rad, M["hair"]); out.append(ob); state.append((ob, S, np.repeat(lb, S.shape[1])))
    red = W.material("mantle_", lambda n: n("ShaderNodeBsdfPrincipled", {"Base Color": (.15, .014, .010, 1), "Roughness": .85, "Sheen Weight": .4}).outputs[0]); cv, ch = cloth(); nz, nt = 90, 150; a = np.arange(nz - 1)[:, None] * nt; j = np.arange(nt - 1); cf = np.stack([a + j, a + j + 1, a + nt + j + 1, a + nt + j], -1).reshape(-1, 4)
    ck = W.mesh("cloak", cv, cf, red); sd = ck.modifiers.new("t", "SOLIDIFY"); sd.thickness = .008; tx = D.textures.new("weave", "CLOUDS"); tx.noise_scale = .10; dm = ck.modifiers.new("d", "DISPLACE"); dm.texture = tx; dm.strength = .02; out.append(ck)
    for o in out: o.parent = root
    root_state = {"root": root, "body": body, "ids": u, "hair": state, "cloak": (ck, cv, ch)}; move(root_state, target, lift, roll); return root_state


def put(data, V): data.foreach_set("co" if hasattr(data[0], "co") else "vector", V.reshape(-1).astype(np.float32))


def move(S, target, lift=18.0, roll=0.0, t=0.0):
    """Pose for one frame: right fingertips at `target` (in the figure's own space), cloak in the wind."""
    b = S["body"].data; u = S["ids"]; b.vertices.foreach_set("co", pose(P0, LAB, target, lift, roll)[u].reshape(-1).astype(np.float32)); b.update()
    for ob, H, lb in S["hair"]: ob.data.position_data.foreach_set("vector", pose(H.reshape(-1, 3), lb, target, lift, roll).reshape(-1).astype(np.float32)); ob.data.update_tag()
    ck, cv, ch = S["cloak"]; q = cv.copy(); w = ch ** 1.6; q[:, 0] += w * (.05 + .030 * np.sin(t * 2.1 - ch * 3.0 + q[:, 1] * 5)); q[:, 1] += w * .022 * np.sin(t * 2.7 - ch * 4.0 + q[:, 0] * 6); ck.data.vertices.foreach_set("co", q.reshape(-1).astype(np.float32)); ck.data.update()


if __name__ == "__main__":
    import addon_utils
    bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable("cycles"); sc = bpy.context.scene; build(A(-.50, .10, 1.86), lift=20, hair=.6)
    w = D.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.32, .38, .48, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .7
    for rot, col, e in (((.45, -.75, .75), (1, .90, .78), 3.0), ((-.2, .9, .5), (.6, .75, 1), 3.0)): l = D.lights.new("l", "SUN"); l.color = col; l.energy = e; l.angle = .2; o = D.objects.new("l", l); o.rotation_euler = Vector(rot).to_track_quat("Z", "Y").to_euler(); sc.collection.objects.link(o)
    cam = D.objects.new("cam", D.cameras.new("cam")); cam.data.type = "ORTHO"; cam.data.ortho_scale = 2.3; sc.collection.objects.link(cam); sc.camera = cam; sc.render.engine = "CYCLES"; sc.cycles.samples = int(sys.argv[2]) if len(sys.argv) > 2 else 10; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 520, 800; sc.view_settings.view_transform = "AgX"
    for i, a in enumerate((-50, -90, -180, 60)): d = A(-math.cos(math.radians(a + 180)), math.sin(math.radians(a)), .12); d = A(math.cos(math.radians(a)), math.sin(math.radians(a)), .12); cam.location = A(-.1, 0, 1.05) + d * 6; cam.rotation_euler = Vector(d).to_track_quat("Z", "Y").to_euler(); sc.render.filepath = sys.argv[1].replace(".png", f"{i}.png"); bpy.ops.render.render(write_still=True)
