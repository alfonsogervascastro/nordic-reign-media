"""Jormungandr comes up and looks Thor in the eye (29 Dec 2026). The boats and sea of leviathan.py under a photographed sky, with a sculpted head.
Head: "Dragon" by jimzorb (CC BY 4.0), horns taken off, see bust_prep.py. Sky: "Fouriesburg Mountain Cloudy" by Poly Haven (CC0).
python3 sight.py <out dir> [--size 540x960] [--spp 9] --frames 168"""
import math, os, numpy as np
import leviathan as L
_keep = L.EYE.copy(), L.build, L.pose
import thor as TH                                                                # only for the hammer; it moves the camera and the snake of leviathan.py, so both are put back
L.EYE, L.build, L.pose = _keep
from leviathan import A, D, NT, Vector, smooth, bsdf, bpy, mesh, group, HERE

SC = 33.0; HAZE = 470.0; SKY = HERE + "/assets/sky_fouriesburg.jpg"; TURN = math.radians(-126); LIGHT = 1.0; L.SC = SC
AT = dict(x=17.0, y=150.0, z=0.0, yaw=13.0, nod=2.0); HORN = .95; EYE = A((.327, -.13, 2.13))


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


def falls(o, P, n=1500, seed=4):
    """Water that still runs off it: narrow curtains that start on the hide and tear into threads."""
    g = np.random.default_rng(seed); bpy.context.view_layer.update(); W = (np.c_[P, np.ones(len(P))] @ np.array(o.matrix_world).T)[:, :3]; N = np.empty(len(P) * 3, np.float32); o.data.vertices.foreach_get("normal", N); N = N.reshape(-1, 3) @ np.array(o.matrix_world.to_3x3().normalized()).T
    w = (np.hypot(P[:, 1] + .13, P[:, 2] - 2.13) > .42) * np.clip(-N[:, 2] - .30, 0, 1) * (W[:, 2] > 4) * (1 - .8 * smooth(38, 62, W[:, 2])); k = g.choice(len(P), n, p=w / w.sum()); p = W[k] + N[k] * .5 - A((0, .6, 0)); wd = .10 + .85 * g.random(n) ** 2.5; ln = np.minimum(p[:, 2] + 1, 5 + 26 * g.random(n) ** 1.6); dr = (g.random(n) - .5) * .05 * ln; x = A((1, 0, 0)); z = A((0, 0, 1)); a = p - x * wd[:, None] / 2; b = p + x * wd[:, None] / 2; lo = -z * ln[:, None] + x * dr[:, None]
    def alpha(q): u = uv(q); s = q.noise(1.0, 5, q.n("ShaderNodeMapping", {0: q.pos(), 3: (2.6, .4, .16)}).outputs[0], .7); return q.m("MULTIPLY", q.m("MULTIPLY", q.ramp(s, .42, .70), q.ramp(q.m("ABSOLUTE", q.m("SUBTRACT", u[0], .5)), .5, .15)), q.m("MULTIPLY", q.m("MULTIPLY", q.ramp(u[1], 0, .5), q.ramp(u[1], 1.0, .93)), .46))
    return sheet("falls", np.stack([a + lo * 1, b + lo * 1.0 + x * wd[:, None] * .5, b, a], 1), veil("falls", alpha, 1.45))


def mist(at, n=46, seed=2):
    """Spray that hangs where the neck breaks the surface."""
    g = np.random.default_rng(seed); an = g.random(n) * 2 * np.pi; r = 24 + 30 * g.random(n); c = np.stack([at[0] + r * np.cos(an), at[1] - 6 + r * np.sin(an) * .9, 2 + 9 * g.random(n) ** 1.5], -1); w = 13 + 20 * g.random(n); h = w * (.45 + .35 * g.random(n)); x = A((1, 0, 0)); z = A((0, 0, 1)); q_ = lambda i, j: c + x * w[:, None] * i + z * h[:, None] * j
    def alpha(q): u = uv(q); rr = q.m("SQRT", q.m("ADD", q.m("POWER", q.m("SUBTRACT", u[0], .5), 2.0), q.m("POWER", q.m("SUBTRACT", u[1], .5), 2.0))); return q.m("MULTIPLY", q.m("MULTIPLY", q.ramp(rr, .5, .05), q.ramp(q.noise(.16, 7, None, .68) if False else q.noise(.16, 7, q.pos(), .68), .40, .76)), .42)
    return sheet("mist", np.stack([q_(-1, -1), q_(1, -1), q_(1, 1), q_(-1, 1)], 1), veil("mist", alpha, 1.28))


BALL = []; AT.update({k: float(v) for k, v in (p.split("=") for p in os.environ.get("AT", "").split(",") if p)})
def serpent(M):
    z = np.load(HERE + "/assets/bust_jimzorb.npz"); P = z["P"].astype(float); P[:, 2] = np.where(P[:, 2] > 2.78, 2.78 + (P[:, 2] - 2.78) * .66, P[:, 2]); c = smooth(.30, .20, np.abs(P[:, 0])) * smooth(2.50, 2.60, P[:, 2]) * (P[:, 1] < HORN); P[:, 2] -= c * np.maximum(P[:, 2] - 2.56, 0) * .86; F = z["PF"]; me = D.meshes.new("beast"); me.vertices.add(len(P)); me.loops.add(F.size); me.polygons.add(len(F)); me.loops.foreach_set("vertex_index", F.reshape(-1)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 3)); me.vertices.foreach_set("co", P.reshape(-1).astype(np.float32)); me.update(calc_edges=True); me.shade_smooth(); me.materials.append(L.mat("hide", hide, HAZE)); o = D.objects.new("beast", me); bpy.context.scene.collection.objects.link(o); o.scale = (SC,) * 3
    m = L.mat("iris", iris, HAZE)
    for k in ("eyeR", "eyeL"): v = z[k].astype(float); c = (v.min(0) + v.max(0)) / 2; e = mesh(k, v - c, z[k + "F"].tolist(), m); e.location = c; e.parent = o; BALL.append(e)
    return o, P


def state(t): return AT["z"], L.BASE[1] - AT["y"], 0, 0, 0
L.sky, L.serpent, L.state, L.bend, L.coil_pose = sky, serpent, state, lambda P, *a: P, lambda *a: None
_build, _pose = L.build, L.pose


def build():
    S = _build(); world(); [setattr(c[1], "hide_render", True) for c in S["coils"]]; k = D.objects["key"]; k.data.energy = .55; k.data.angle = .7; M = S["M"]; bpy.context.scene.cycles.transparent_max_bounces = 40
    M["steel"] = L.mat("steel", lambda q: bsdf(q, (.30, .31, .32, 1), .34, q.noise(30, 5), .25, .004, Metallic=1.0)); M["cord"] = L.mat("cord", lambda q: bsdf(q, (.05, .028, .016, 1), .8)); h = TH.hammer(M); h.parent = S["man"]["root"]; h.scale = (1.35,) * 3; h.rotation_euler = (math.pi, 0, 0); h.location = (.04, .345, .60); return S


def pose(t, S):
    _pose(t, S); o = S["beast"][0]; o.location = (AT["x"], AT["y"], AT["z"]); o.rotation_euler = (math.radians(AT["nod"]), 0, math.radians(AT["yaw"])); at = S["pc"].attributes["radius"].data; r = np.zeros(len(at), np.float32); at.foreach_set("value", r)
    bpy.context.view_layer.update(); tgt = Vector((0, 4, 3)); R = o.matrix_world.to_3x3().normalized().inverted()
    for e in BALL: v = (R @ (tgt - o.matrix_world @ e.location)).normalized(); sd = 1 if e.location[0] > 0 else -1; v = (v + Vector((sd * .75, 0, .1))).normalized(); e.rotation_euler = v.to_track_quat("X", "Z").to_euler()
    if "falls" not in S: S["falls"] = falls(o, S["beast"][1]); S["mist"] = mist((AT["x"], AT["y"]))
    b = D.node_groups["Boil"].nodes; b["c"].inputs[0].default_value = AT["x"]; b["c"].inputs[1].default_value = AT["y"]; b["r"].outputs[0].default_value = 78; b["a"].outputs[0].default_value = 1
    c = S["cam"]; e = c.rotation_euler; e[0] -= math.radians(2.5); c.rotation_euler = e; c.data.angle_y = math.radians(61); print("cam", tuple(c.location), [math.degrees(v) for v in c.rotation_euler])


if __name__ == "__main__": L.build, L.pose = build, pose; L.main()
