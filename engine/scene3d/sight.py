"""Jormungandr comes up and looks Thor in the eye (29 Dec 2026). The boats and sea of leviathan.py under a photographed sky, with a sculpted head.
Head: "Dragon" by jimzorb (CC BY 4.0), horns taken off, see bust_prep.py. Sky: "Fouriesburg Mountain Cloudy" by Poly Haven (CC0).
python3 sight.py <out dir> [--size 540x960] [--spp 9] --range 22:311:2"""
import math, os, numpy as np
import leviathan as L
_keep = L.EYE.copy(), L.build, L.pose
import thor as TH                                                                # only for the hammer; it moves the camera and the snake of leviathan.py, so both are put back
L.EYE, L.build, L.pose = _keep
from leviathan import A, D, NT, Vector, smooth, bsdf, bpy, mesh, group, HERE

SC = 33.0; HAZE = 470.0; SKY = HERE + "/assets/sky_fouriesburg.jpg"; TURN = math.radians(-126); LIGHT = 1.0; L.SC = SC
AT = {}; HORN = .95; EYE = A((.327, -.13, 2.13))


def photo(q, d, blur=False):
    """The sky picture seen in direction d, linear, with the green and the warmth taken out a little."""
    i = D.images.load(SKY, check_existing=True) if not blur else small(); r = q.n("ShaderNodeVectorRotate", {"Vector": d, "Angle": TURN}, rotation_type="Z_AXIS").outputs[0]
    t = q.n("ShaderNodeTexEnvironment", {0: r}); t.image = i; t.interpolation = "Cubic"; g = q.n("ShaderNodeGamma", {0: t.outputs[0], 1: 1.35}).outputs[0]; return q.n("ShaderNodeVectorMath", {0: g, 1: (.50 * LIGHT, .56 * LIGHT, .60 * LIGHT)}, operation="MULTIPLY").outputs[0]


def small():
    if "blur" in D.images: return D.images["blur"]
    import cv2; a = cv2.resize(cv2.imread(SKY), (128, 64), interpolation=cv2.INTER_AREA); a[33:] = a[27:28]; a[28:33] = a[27:28]; a = cv2.GaussianBlur(np.hstack([a] * 3), (0, 0), 3.5)[:, 128:256]; p = "/tmp/sky_blur.png"; cv2.imwrite(p, a); i = D.images.load(p); i.name = "blur"; return i


def sky():
    g, q = group("Sky", [("Dir", "NodeSocketVector")], [("Color", "NodeSocketColor")]); d = q.n("NodeGroupInput").outputs[0]; s = q.n("ShaderNodeSeparateXYZ", {0: d}).outputs; up = q.n("ShaderNodeCombineXYZ", {0: s[0], 1: s[1], 2: q.m("MAXIMUM", s[2], .10)}).outputs[0]
    q.t.links.new(photo(q, up, True), q.n("NodeGroupOutput").inputs[0]); return g


def world():
    w = bpy.context.scene.world; w.node_tree.nodes.clear(); q = NT(w.node_tree); d = q.n("ShaderNodeTexCoord").outputs["Generated"]; z = q.n("ShaderNodeSeparateXYZ", {0: d}).outputs[2]; k = q.n("ShaderNodeGroup"); k.node_tree = D.node_groups["Sky"]; w.node_tree.links.new(d, k.inputs[0])
    c = q.mix(q.ramp(z, .11, .30), k.outputs[0], photo(q, d)); w.node_tree.links.new(q.n("ShaderNodeBackground", {0: c, 1: 1.0}).outputs[0], q.n("ShaderNodeOutputWorld").inputs[0]); w.cycles.sampling_method = "AUTOMATIC"


def hide(q):
    """Wet hide: the folds of the sculpture hold dark water, the ridges are worn pale, small scales between them."""
    p = q.n("ShaderNodeTexCoord").outputs["Object"]; pt = q.n("ShaderNodeNewGeometry").outputs["Pointiness"]; rid = q.ramp(pt, .485, .535); s = q.n("ShaderNodeSeparateXYZ", {0: p}).outputs
    c = q.mix(q.noise(1.6, 8, p, .7), (.020, .031, .034, 1), (.070, .088, .084, 1)); c = q.mix(q.ramp(q.noise(5.5, 6, p, .7), .52, .70), c, (.036, .050, .030, 1)); belly = q.m("MULTIPLY", q.ramp(s[1], .45, -.25), q.ramp(s[2], 1.9, 1.3)); c = q.mix(q.m("MULTIPLY", belly, .55), c, (.17, .185, .165, 1)); c = q.mix(rid, q.n("ShaderNodeVectorMath", {0: c, 3: .30}, operation="SCALE").outputs[0], c); c = q.mix(q.m("MULTIPLY", q.ramp(pt, .53, .60), .45), c, (.20, .215, .20, 1))
    v = q.n("ShaderNodeTexVoronoi", {"Vector": p, "Scale": 34.0}, feature="DISTANCE_TO_EDGE").outputs[0]; h = q.m("ADD", q.m("MULTIPLY", q.ramp(v, 0, .12), .5), q.m("MULTIPLY", q.noise(26, 7, p, .7), .9)); run = q.ramp(q.noise(4.0, 5, q.n("ShaderNodeMapping", {0: p, 3: (3, 3, .35)}).outputs[0]), .42, .60)
    return bsdf(q, c, q.m("SUBTRACT", .58, q.m("MULTIPLY", run, .30)), h, .55, .30)


def iris(q):
    """Amber round an upright slit, seen along the local x axis; it mirrors the sky and gives almost no light of its own."""
    o = q.n("ShaderNodeTexCoord").outputs["Object"]; p = q.n("ShaderNodeSeparateXYZ", {0: o}).outputs; r = q.m("SQRT", q.m("ADD", q.m("POWER", p[1], 2.0), q.m("POWER", p[2], 2.0))); e = q.m("ADD", q.m("ABSOLUTE", p[1]), q.m("MULTIPLY", q.m("POWER", p[2], 2.0), 2.6))
    c = q.mix(q.noise(45, 5, q.n("ShaderNodeMapping", {0: o, 3: (1, 1, .3)}).outputs[0]), (.22, .050, .005, 1), (.80, .36, .045, 1)); c = q.mix(q.ramp(r, .055, .085), c, (.030, .012, .006, 1)); c = q.mix(q.ramp(e, .026, .034), (.001, .001, .001, 1), c); return q.n("ShaderNodeBsdfPrincipled", {"Base Color": c, "Roughness": .05, "Emission Color": c, "Emission Strength": .22}).outputs[0]


def veil(name, alpha, gain):
    """Water in the air: as bright as the haze behind it, see-through where alpha says so."""
    m = D.materials.new(name); m.use_nodes = True; m.node_tree.nodes.clear(); q = NT(m.node_tree); d = q.n("ShaderNodeVectorMath", {0: q.n("ShaderNodeVectorMath", {0: q.pos(), 1: tuple(L.EYE)}, operation="SUBTRACT").outputs[0]}, operation="NORMALIZE").outputs[0]; k = q.n("ShaderNodeGroup"); k.node_tree = D.node_groups["Sky"]; q.t.links.new(d, k.inputs[0])
    q.t.links.new(q.mixsh(alpha(q), q.n("ShaderNodeBsdfTransparent").outputs[0], q.n("ShaderNodeEmission", {0: k.outputs[0], 1: gain}).outputs[0]), q.n("ShaderNodeOutputMaterial").inputs[0]); return m


def uv(q): return q.n("ShaderNodeSeparateXYZ", {0: q.n("ShaderNodeTexCoord").outputs["UV"]}).outputs
def sheet(name, quads, m):
    n = len(quads); o = mesh(name, quads.reshape(-1, 3), np.arange(4 * n).reshape(-1, 4).tolist(), m); u = np.tile(A([(0, 0), (1, 0), (1, 1), (0, 1)], float), (n, 1)); o.data.uv_layers.new(name="uv").data.foreach_set("uv", u.reshape(-1).astype(np.float32)); o.visible_shadow = False; return o


def knob(q, name, v=0.0): n = q.n("ShaderNodeValue"); n.name = name; n.outputs[0].default_value = v; return n.outputs[0]
def turnkey(mat, name, v): D.materials[mat].node_tree.nodes[name].outputs[0].default_value = float(v)


def falls(o, P, n=2600, seed=4):
    """Water that runs off it: narrow curtains that start on the hide and tear into threads. Sources are fixed on the hide; fall_pose moves them."""
    g = np.random.default_rng(seed); N = np.empty(len(P) * 3, np.float32); o.data.vertices.foreach_get("normal", N); N = N.reshape(-1, 3)
    w = (np.hypot(P[:, 1] + .13, P[:, 2] - 2.13) > .42) * np.clip(-N[:, 2] - .28, 0, 1) * (1 - .72 * smooth(1.2, 2.0, P[:, 2])) * (P[:, 2] > .1); k = g.choice(len(P), n, p=w / w.sum()); S = dict(k=k, N=N[k], wd=.10 + .85 * g.random(n) ** 2.5, ln=5 + 26 * g.random(n) ** 1.6, dr=(g.random(n) - .5) * .05, off=g.random(n), rank=g.random(n))
    def alpha(q):
        u = uv(q); f = q.n("ShaderNodeAttribute"); f.attribute_name = "flow"; m = q.n("ShaderNodeSeparateXYZ", {0: f.outputs[1]}).outputs; s = q.noise(1.0, 5, q.n("ShaderNodeCombineXYZ", {0: m[0], 1: 0.0, 2: q.m("ADD", m[1], knob(q, "run"))}).outputs[0], .7)
        return q.m("MULTIPLY", q.m("MULTIPLY", q.ramp(s, .40, .68), q.ramp(q.m("ABSOLUTE", q.m("SUBTRACT", u[0], .5)), .5, .15)), q.m("MULTIPLY", q.m("MULTIPLY", q.ramp(u[1], 0, .5), q.ramp(u[1], 1.0, .93)), knob(q, "much", .46)))
    S["ob"] = sheet("falls", np.zeros((n, 4, 3)), veil("falls", alpha, 1.45)); S["ob"].data.attributes.new("flow", "FLOAT_VECTOR", "POINT"); return S


def fall_pose(S, o, V, t):
    """As much water as it has just lifted: a flood on the way up, then thread after thread runs dry, and a few drips are left."""
    R = np.array(o.matrix_world); p = V[S["k"]] @ R[:3, :3].T + R[:3, 3]; N = S["N"] @ np.array(o.matrix_world.to_3x3().normalized()).T; p = p + N * .5 - A((0, .6, 0)); much = float(smooth(3.3, 4.4, t) * (1 - .97 * smooth(6.1, 8.8, t))); thin = np.clip((much * 1.15 - S["rank"]) / .15, 0, 1); on = (p[:, 2] > 3) & (thin > 0); wd = np.where(on, S["wd"] * thin, 0)[:, None]; ln = np.where(on, np.minimum(p[:, 2] + 1, S["ln"] * (.8 + .6 * much)), 0)[:, None]
    x = A((1, 0, 0)); lo = -A((0, 0, 1)) * ln + x * S["dr"][:, None] * ln; Q = np.stack([p - x * wd / 2 + lo, p + x * wd + lo, p + x * wd / 2, p - x * wd / 2], 1); Q[~on] = (0, -500, -50); me = S["ob"].data; me.vertices.foreach_set("co", Q.reshape(-1).astype(np.float32))
    u = S["off"][:, None] * 90; z = 0 * wd; f = np.stack([np.stack([u, S["off"][:, None] * 40 - ln * .16, z], -1)[:, 0], np.stack([u + wd * 2.6, S["off"][:, None] * 40 - ln * .16, z], -1)[:, 0], np.stack([u + wd * 2.6, S["off"][:, None] * 40 + z, z], -1)[:, 0], np.stack([u, S["off"][:, None] * 40 + z, z], -1)[:, 0]], 1); me.attributes["flow"].data.foreach_set("vector", f.reshape(-1).astype(np.float32)); me.update(); turnkey("falls", "run", t * 17 * .16); turnkey("falls", "much", .30 + .24 * much)


def mist(at=(0, 0), n=46, seed=2):
    """Spray that hangs where the neck breaks the surface."""
    g = np.random.default_rng(seed); an = g.random(n) * 2 * np.pi; r = 24 + 30 * g.random(n); c = np.stack([at[0] + r * np.cos(an), at[1] - 6 + r * np.sin(an) * .9, 2 + 9 * g.random(n) ** 1.5], -1); w = 13 + 20 * g.random(n); h = w * (.45 + .35 * g.random(n)); x = A((1, 0, 0)); z = A((0, 0, 1)); q_ = lambda i, j: c + x * w[:, None] * i + z * h[:, None] * j
    def alpha(q): u = uv(q); rr = q.m("SQRT", q.m("ADD", q.m("POWER", q.m("SUBTRACT", u[0], .5), 2.0), q.m("POWER", q.m("SUBTRACT", u[1], .5), 2.0))); return q.m("MULTIPLY", q.m("MULTIPLY", q.ramp(rr, .5, .05), q.ramp(q.noise(.16, 7, q.n("ShaderNodeVectorMath", {0: q.n("ShaderNodeTexCoord").outputs["Object"], 1: q.n("ShaderNodeCombineXYZ", {0: knob(q, "drift"), 1: 0.0, 2: knob(q, "rise")}).outputs[0]}).outputs[0], .68), .40, .76)), knob(q, "much", .42))
    return sheet("mist", np.stack([q_(-1, -1), q_(1, -1), q_(1, 1), q_(-1, 1)], 1), veil("mist", alpha, 1.28))


KEYS = A([  # t,  x, y, z,  yaw,   head: turn, nod (+ is down)
    (.4, 58, 178, -92, 52, 0, 0), (1.6, 44, 166, -85, 46, 0, 0), (2.8, 27, 151, -83, 34, 0, 0), (3.6, 18, 143, -76, 25, 0, -6), (4.9, 14, 140, -50, 20, 0, -9), (6.1, 15, 145, -17, 17, 3, -9), (7.2, 17, 150, 0, 14, 3, -3), (8.8, 17, 147, 2, 12, -3, 1), (10.4, 14, 132, -2, 9, -5, 4), (11.8, 10, 116, -6, 6, -6, 6), (13.4, 7, 104, -9, 4, -6, 7)])
NOW = [None]


def key(t):
    """Smooth course through KEYS, with the slow breath of something that size."""
    k = KEYS; T = k[:, 0]; u_ = float(np.clip(t, T[0], T[-1] - 1e-4)); i = int(np.searchsorted(T, u_, "right") - 1); m = np.gradient(k[:, 1:], T, axis=0); h = T[i + 1] - T[i]; u = (u_ - T[i]) / h; a, b = k[i, 1:], k[i + 1, 1:]; r = (2 * u ** 3 - 3 * u ** 2 + 1) * a + (u ** 3 - 2 * u ** 2 + u) * h * m[i] + (3 * u ** 2 - 2 * u ** 3) * b + (u ** 3 - u ** 2) * h * m[i + 1]
    w = float(smooth(5, 7, t)); r[2] += .8 * w * math.sin(t * 1.1); r[4] += 1.3 * w * math.sin(t * .8 + 1); r[5] += 1.0 * w * math.sin(t * 1.15); return r


def bend(P, *_):
    """The neck sways and the head turns on it; everything in the units of the sculpture."""
    t = NOW[0]; _, _, _, _, turn, nod = key(t); c = A((0, .70, 2.05)); s = P[:, 2] + 1.4 * np.maximum(0, .35 - P[:, 1]); w = smooth(.5, 2.3, s); a = np.radians(nod) * w; b = np.radians(turn) * w; q = P - c
    q = np.stack([q[:, 0], q[:, 1] * np.cos(a) - q[:, 2] * np.sin(a), q[:, 1] * np.sin(a) + q[:, 2] * np.cos(a)], 1); q = np.stack([q[:, 0] * np.cos(b) - q[:, 1] * np.sin(b), q[:, 0] * np.sin(b) + q[:, 1] * np.cos(b), q[:, 2]], 1) + c
    h = np.clip(P[:, 2] + .4, 0, 3); q[:, 0] += .030 * h * math.sin(t * .75 + .4) * float(smooth(4.5, 7, t)) + .02 * np.sin(h * 2.2 - t * 1.3) * float(smooth(4.5, 7, t)); return q


BALL, SEAT = [], []; L.EASE = .7; L.hand = lambda t, k=1.0: A((.16 * math.sin(t * .8), .12 * math.sin(t * .65 + 2), .18 * math.sin(t * .55 + .7)))   # a steady camera: only the slow swing of the sea
AT.update({k: float(v) for k, v in (p.split("=") for p in os.environ.get("AT", "").split(",") if p)})
def serpent(M):
    z = np.load(HERE + "/assets/bust_jimzorb.npz"); P = z["P"].astype(float); P[:, 2] = np.where(P[:, 2] > 2.78, 2.78 + (P[:, 2] - 2.78) * .66, P[:, 2]); c = smooth(.30, .20, np.abs(P[:, 0])) * smooth(2.50, 2.60, P[:, 2]) * (P[:, 1] < HORN); P[:, 2] -= c * np.maximum(P[:, 2] - 2.56, 0) * .86; F = z["PF"]; me = D.meshes.new("beast"); me.vertices.add(len(P)); me.loops.add(F.size); me.polygons.add(len(F)); me.loops.foreach_set("vertex_index", F.reshape(-1)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 3)); me.vertices.foreach_set("co", P.reshape(-1).astype(np.float32)); me.update(calc_edges=True); me.shade_smooth(); me.materials.append(L.mat("hide", hide, HAZE)); o = D.objects.new("beast", me); bpy.context.scene.collection.objects.link(o); o.scale = (SC,) * 3
    m = L.mat("iris", iris, HAZE)
    for k in ("eyeR", "eyeL"): v = z[k].astype(float); c = (v.min(0) + v.max(0)) / 2; e = mesh(k, v - c, z[k + "F"].tolist(), m); e.location = c; e.parent = o; BALL.append(e); SEAT.append(c)
    return o, P


def state(t): k = key(t); return k[2], L.BASE[1] - k[1], 0, 0, 0
L.sky, L.serpent, L.state, L.bend, L.coil_pose = sky, serpent, state, bend, lambda *a: None
_build, _pose = L.build, L.pose


def build():
    S = _build(); S["eyes"] = SEAT; world(); [setattr(c[1], "hide_render", True) for c in S["coils"]]; k = D.objects["key"]; k.data.energy = .55; k.data.angle = .7; M = S["M"]; bpy.context.scene.cycles.transparent_max_bounces = 40
    M["steel"] = L.mat("steel", lambda q: bsdf(q, (.30, .31, .32, 1), .34, q.noise(30, 5), .25, .004, Metallic=1.0)); M["cord"] = L.mat("cord", lambda q: bsdf(q, (.05, .028, .016, 1), .8)); h = TH.hammer(M); h.parent = S["man"]["root"]; h.scale = (1.35,) * 3; h.rotation_euler = (math.pi, 0, 0); h.location = (.04, .345, .60); return S


def pose(t, S):
    NOW[0] = t; k = key(t); [k.__setitem__(i, AT[n]) for i, n in enumerate(("x", "y", "z", "yaw")) if n in AT]; o = S["beast"][0]; _pose(t, S); at = S["pc"].attributes["radius"].data; at.foreach_set("value", np.zeros(len(at), np.float32))
    o.location = k[:3]; o.rotation_euler = (0, 0, math.radians(k[3])); bpy.context.view_layer.update(); tgt = Vector((-.6, 9, 3)); R = o.matrix_world.to_3x3().normalized().inverted(); c0 = A(S["eyes"]); c1 = bend(c0)
    for e, c in zip(BALL, c1): e.location = c; v = (R @ (tgt - o.matrix_world @ Vector(c))).normalized(); sd = 1 if c[0] > 0 else -1; v = (v + Vector((sd * .75, 0, .1))).normalized(); e.rotation_euler = v.to_track_quat("X", "Z").to_euler()
    if "dry" not in S: ob = next(b for b in D.objects if b.data == S["sea"] and abs(b.location[0]) < 1 and abs(b.location[1] - 20) < 1); S["dry"] = S["sea"].copy(); ob.data = S["dry"]; S["at"] = A(ob.location)
    c = np.empty(len(S["sea"].vertices) * 3, np.float32); S["sea"].vertices.foreach_get("co", c); c = c.reshape(-1, 3); m = A(S["mine"].matrix_world.inverted()); l = (c + S["at"]) @ m[:3, :3].T + m[:3, 3]; k_ = np.clip(1 - np.abs(l[:, 0] / 11.6) ** 4, 0, 1) ** .7; w = 1 - smooth(2.0, 4.6, np.abs(l[:, 1]) + 2.4 * (1 - k_)); c[:, 2] -= w * np.maximum(c[:, 2] + 1.0, 0); S["dry"].vertices.foreach_set("co", c.reshape(-1)); S["dry"].update()   # no sea inside our own hull
    r = S["ship"]; a = r.rotation_euler[2]; w = S["sea"]; h = np.empty(len(w.vertices) * 3, np.float32); w.vertices.foreach_get("co", h); h = h.reshape(-1, 3); H = []
    for d in (-8, 0, 8): p = np.mod(h[:, :2] - A((r.location[0] + d * math.cos(a), r.location[1] + d * math.sin(a) - 20)) + 45, 90) - 45; H.append(h[np.hypot(p[:, 0], p[:, 1]) < 4, 2].mean())
    r.location[2] = .2 + np.mean(H) + .12 * math.sin(t * 1.25 + 1); e = r.rotation_euler; e[1] = -math.atan2(H[2] - H[0], 16) * .9; r.rotation_euler = e   # the other ship rides the swell instead of drowning in it
    P = S["beast"][1]
    if "falls" not in S: S["falls"] = falls(o, P); S["mist"] = mist()
    fall_pose(S["falls"], o, bend(P), t); up = float(smooth(2.6, 4.6, t)); wake = float(smooth(.2, 1.6, t)); S["mist"].location = (k[0], k[1], 0); S["mist"].scale = (.55 + .45 * up,) * 2 + (.35 + .75 * up,); turnkey("mist", "much", (.10 + .40 * up) * (1 - .50 * float(smooth(7, 11, t)))); turnkey("mist", "rise", -t * 2.6); turnkey("mist", "drift", t * 1.1)
    b = D.node_groups["Boil"].nodes; b["c"].inputs[0].default_value = k[0]; b["c"].inputs[1].default_value = k[1]; b["r"].outputs[0].default_value = 34 * wake + 44 * up + .1; b["a"].outputs[0].default_value = wake
    c = S["cam"]; e = c.rotation_euler; e[0] -= math.radians(2.5 + 9.5 * float(smooth(5.6, 9.2, t))); c.rotation_euler = e; c.data.angle_y = math.radians(61)


if __name__ == "__main__": L.build, L.pose = build, pose; L.main()
