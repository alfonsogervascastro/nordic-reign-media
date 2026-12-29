"""Jormungandr rises behind a longship, seen from the next boat (23 Dec 2026). One shot, 13 s, no cuts.
Head and neck: "elder dragon" by eon (CC BY 4.0). Viking at the bow: tyrreal.py (lantra, CC BY 4.0). See assets/CREDITS.md.
python3 leviathan.py <out dir> [--size 720x1280] [--spp 20] [--frames 0,40 | --range a:b:step]     then leviathan_film.py"""
import math, os, sys, json, argparse, numpy as np
import fimbulvetr as fv, tyrreal as Y
from fimbulvetr import bpy, D, Vector, Bag, NT, smooth, mesh, gridfaces, group, bsdf, fbm
from bpy_extras import object_utils
A = np.array; FPS, DUR = 24, 13.0; HERE = os.path.dirname(os.path.abspath(__file__))
EYE = A((0, 0, 3.05)); FOG = 135.0; SC = 5.0; BASE = A((13.0, 186.0)); SHIP = (9.0, 66.0, math.radians(12)); GLOW = fv.np.array((.10, .93, .34))
RISE, LOOM = 3.6, 9.0; EYES, BALLS = [], []

def sky():
    g, q = group("Sky", [("Dir", "NodeSocketVector")], [("Color", "NodeSocketColor")]); d = q.n("NodeGroupInput").outputs[0]; z = q.n("ShaderNodeSeparateXYZ", {0: d}).outputs[2]
    c = q.m("MAXIMUM", q.n("ShaderNodeVectorMath", {0: d, 1: tuple(GLOW / np.linalg.norm(GLOW))}, operation="DOT_PRODUCT").outputs["Value"], 0.0)
    col = q.mix(q.ramp(z, -.05, .75), (.085, .115, .132, 1), (.012, .020, .029, 1)); col = q.mix(q.m("MULTIPLY", q.m("POWER", c, 7.0), .75), col, (.215, .250, .245, 1)); q.t.links.new(col, q.n("NodeGroupOutput").inputs[0]); return g

def air(s):
    """Everything fades into the sky colour with the distance to the boat, in the reflections too."""
    g, q = group("Air", [("Shader", "NodeSocketShader"), ("Length", "NodeSocketFloat"), ("Max", "NodeSocketFloat")], [("Shader", "NodeSocketShader")]); i = q.n("NodeGroupInput")
    v = q.n("ShaderNodeVectorMath", {0: q.pos(), 1: tuple(EYE)}, operation="SUBTRACT").outputs[0]; dist = q.n("ShaderNodeVectorMath", {0: v}, operation="LENGTH").outputs["Value"]; n = q.n("ShaderNodeVectorMath", {0: v}, operation="NORMALIZE").outputs[0]
    k = q.n("ShaderNodeGroup"); k.node_tree = s; q.t.links.new(n, k.inputs[0]); low = q.ramp(q.n("ShaderNodeSeparateXYZ", {0: q.pos()}).outputs[2], 55.0, 0.0)
    f = q.m("SUBTRACT", 1.0, q.m("EXPONENT", q.m("MULTIPLY", q.m("DIVIDE", dist, q.m("MULTIPLY", i.outputs[1], -1.0)), q.m("ADD", .72, q.m("MULTIPLY", low, .40))))); f = q.m("MINIMUM", f, i.outputs[2])
    q.t.links.new(q.mixsh(f, i.outputs[0], q.n("ShaderNodeEmission", {0: k.outputs[0], 1: 1.0}).outputs[0]), q.n("NodeGroupOutput").inputs[0])

def mat(name, build, fog=FOG): return fv.material(name, build, fog, .995)

def materials():
    air(sky()); M = {}
    def wood(q, a, b, st):
        p = q.n("ShaderNodeTexCoord").outputs["Object"]; g = q.noise(1.6, 6, q.n("ShaderNodeMapping", {0: p, 3: st}).outputs[0], .65); return bsdf(q, q.mix(q.ramp(g, .3, .72), a, b), .42, g, .7, .03)
    M["hull"] = mat("hull", lambda q: wood(q, (.012, .008, .006, 1), (.060, .036, .022, 1), (.8, 9, 9))); M["carved"] = mat("carved", lambda q: wood(q, (.02, .012, .008, 1), (.085, .050, .028, 1), (4, 4, 4)))
    for k, c in (("red", (.13, .016, .012, 1)), ("ochre", (.17, .095, .025, 1)), ("black", (.015, .015, .017, 1))): M[k] = mat(k, lambda q, c=c: bsdf(q, c, .5, q.noise(9, 4), .4, .02))
    M["iron"] = mat("iron", lambda q: bsdf(q, (.22, .22, .22, 1), .35, Metallic=1.0)); M["snow"] = M["icicle"] = M["hull"]
    def sail(q):
        x = q.n("ShaderNodeSeparateXYZ", {0: q.n("ShaderNodeTexCoord").outputs["Object"]}).outputs[1]; s = q.ramp(q.m("SINE", q.m("MULTIPLY", x, 4.2)), -.12, .12); return bsdf(q, q.mix(s, (.17, .15, .12, 1), (.115, .017, .013, 1)), .85, q.noise(5, 5), .4, .05)
    M["sail"] = mat("sail", sail)
    def beast(q):
        p = q.n("ShaderNodeTexCoord").outputs["Object"]; v = q.n("ShaderNodeTexVoronoi", {"Vector": p, "Scale": 3.4}, feature="DISTANCE_TO_EDGE").outputs[0]; h = q.m("ADD", q.ramp(v, 0, .16), q.m("MULTIPLY", q.noise(1.4, 7, p), .9)); c = q.mix(q.noise(.55, 5, p), (.010, .016, .017, 1), (.055, .062, .050, 1)); return bsdf(q, c, .30, h, .8, .22)
    M["beast"] = mat("beast", beast)
    def water(q):
        p = q.pos(); d = q.n("ShaderNodeVectorMath", {0: p, 1: tuple(EYE)}, operation="DISTANCE").outputs["Value"]; w = q.n("ShaderNodeValue"); w.name = "w"; v = q.n("ShaderNodeCombineXYZ", {0: 0.0, 1: 0.0, 2: w.outputs[0]}).outputs[0]; pv = q.n("ShaderNodeVectorMath", {0: p, 1: v}).outputs[0]
        h = q.m("ADD", q.noise(.9, 5, pv), q.m("MULTIPLY", q.noise(4.5, 4, pv), .22)); bp = q.n("ShaderNodeBump", {"Height": h, "Strength": .55, "Distance": .22}).outputs[0]
        foam = q.n("ShaderNodeAttribute"); foam.attribute_name = "foam"; crest = q.ramp(q.m("ADD", q.n("ShaderNodeSeparateXYZ", {0: p}).outputs[2], q.m("MULTIPLY", q.noise(1.3, 6, pv), .9)), 1.32, 1.75)
        b = D.node_groups["Boil"]; g = q.n("ShaderNodeGroup"); g.node_tree = b; q.t.links.new(p, g.inputs[0]); ring = q.m("MULTIPLY", g.outputs[0], q.ramp(q.noise(.55, 7, pv, .7), .36, .60)); f = q.m("MAXIMUM", q.m("MULTIPLY", crest, .55), ring)
        sea = q.n("ShaderNodeBsdfPrincipled", {"Base Color": (.006, .016, .019, 1), "Roughness": .11, "IOR": 1.33, "Normal": bp}).outputs[0]; wh = q.n("ShaderNodeBsdfDiffuse", {0: (.62, .68, .70, 1)}).outputs[0]; return q.mixsh(f, sea, wh)
    g, q = group("Boil", [("P", "NodeSocketVector")], [("F", "NodeSocketFloat")]); c = q.n("ShaderNodeCombineXYZ"); c.name = "c"; r = q.n("ShaderNodeValue"); r.name = "r"; a = q.n("ShaderNodeValue"); a.name = "a"
    fl = q.n("ShaderNodeVectorMath", {0: q.n("NodeGroupInput").outputs[0], 1: (1, 1, 0)}, operation="MULTIPLY").outputs[0]; dd = q.n("ShaderNodeVectorMath", {0: fl, 1: c.outputs[0]}, operation="DISTANCE").outputs["Value"]; q.t.links.new(q.m("MULTIPLY", q.ramp(dd, 1.0, .45) if False else q.ramp(q.m("DIVIDE", dd, r.outputs[0]), 1.0, .45), a.outputs[0]), q.n("NodeGroupOutput").inputs[0])
    M["water"] = mat("water", water); M["spray"] = mat("spray", lambda q: q.n("ShaderNodeBsdfDiffuse", {0: (.75, .80, .82, 1)}).outputs[0]); M["eye"] = mat("eye", lambda q: q.n("ShaderNodeEmission", {0: (1.0, .40, .06, 1), 1: 5.5}).outputs[0], 400); M["flame"] = mat("flame", lambda q: q.n("ShaderNodeEmission", {0: (1.0, .36, .08, 1), 1: 30.0}).outputs[0], 260); return M

def boat(M, where, sail):
    before = set(D.objects); fv.SHIP = where; fv.ship(M); new = [o for o in D.objects if o not in before]; root = next(o for o in new if o.type == "EMPTY")
    for o in new:
        if any(o.name.startswith(k) for k in ("deck", "railsnow", "shipice") + (("sail", "mast") if not sail else ("sail",))): D.objects.remove(o)
    def pt(s): return 11 * s, 0, 0
    b = Bag(); [b.box((x, 0, .35 + .5 * abs(x / 11) ** 3), (.62, 4.2 * (1 - abs(x / 11) ** 2.7) ** .8, .07)) for x in np.arange(-8.6, 8.7, .66)]; o = b.make("planks", M["hull"], smooth_=False); o.parent = root
    if sail:
        u, v = np.meshgrid(np.linspace(-1, 1, 60), np.linspace(0, 1, 40), indexing="ij"); bul = (1 - u ** 2) * np.sin(np.pi * np.clip(v * .9 + .05, 0, 1)); o = mesh("cloth", np.stack([-.3 - 1.7 * bul, u * 4.7, 9.0 - 6.2 * v + .12 * u ** 2], -1).reshape(-1, 3), gridfaces(60, 40), M["sail"]); o.parent = root
        b = Bag(); b.tube([(-.25, -4.9, 9.1), (-.25, 4.9, 9.1)], .11, 8); o = b.make("yard", M["hull"]); o.parent = root
    return root

def coil(M, n=260, k=30):
    a = np.linspace(-.25, np.pi + .25, n); return a, mesh("coil", np.zeros((n * k, 3)), gridfaces(n, k, True), M["beast"]), k
def coil_pose(C, R, r, slide, at, rot, lift):
    a, ob, k = C; th = np.linspace(0, 2 * np.pi, k, endpoint=False); s = a * R / r; ridge = np.maximum(0, 1 - np.abs(((s + slide) % 1.0) - .5) * 2.4) ** 1.2; rad = r * (1 + .05 * np.sin((s + slide) * 2 * np.pi))[:, None] + r * .26 * ridge[:, None] * np.exp(-((th - 0 + np.pi) % (2 * np.pi) - np.pi) ** 2 / .022)[None]
    c = np.stack([R * np.cos(a), 0 * a, R * .8 * np.sin(a)], -1); o = np.stack([np.cos(a), 0 * a, np.sin(a)], -1); P = c[:, None] + rad[..., None] * (np.cos(th)[None, :, None] * o[:, None] + np.sin(th)[None, :, None] * A((0, 1, 0)))
    ob.data.vertices.foreach_set("co", P.reshape(-1).astype(np.float32)); ob.data.update(); ob.location = (*at, lift); ob.rotation_euler[2] = rot

def serpent(M):
    z = np.load(HERE + "/assets/dragon_eon.npz"); P = z["P"].astype(float); P[:, 2] -= 4.92; me = D.meshes.new("beast"); F = z["F"]; me.vertices.add(len(P)); me.loops.add(F.size); me.polygons.add(len(F)); me.loops.foreach_set("vertex_index", F.reshape(-1)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 3)); me.vertices.foreach_set("co", P.reshape(-1).astype(np.float32)); me.update(calc_edges=True); me.shade_smooth()
    me.materials.append(M["beast"]); o = D.objects.new("beast", me); bpy.context.scene.collection.objects.link(o); o.scale = (SC,) * 3
    for s in (-1, 1): k = np.nonzero((np.hypot(P[:, 1] + 14.8, P[:, 2] - 14.25) < .22) & (P[:, 0] * s > 0))[0]; k = k[np.argsort(-np.abs(P[k, 0]))[:12]]; print("eye", P[k].mean(0)); EYES.append(k)
    b = Bag(); th = np.linspace(0, np.pi, 13); ph = np.linspace(0, 2 * np.pi, 18, endpoint=False); T_, Q_ = np.meshgrid(th, ph, indexing="ij")
    for i in (0, 1): e = mesh("beye", (.105 * np.stack([np.sin(T_) * np.cos(Q_), np.sin(T_) * np.sin(Q_), np.cos(T_)], -1)).reshape(-1, 3), gridfaces(13, 18, True), M["eye"]); e.parent = o; BALLS.append(e)
    return o, P
def bend(P, lean, nod, turn):
    """lean: the whole neck curls towards the boat; nod and turn: the head alone. Degrees."""
    z = P[..., 2:3]; q = P.copy(); piv = A((0, -9.0, 9.5)); w = smooth(6.5, 12.0, P[..., 2] - .25 * P[..., 1] - 2.2)
    a = np.radians(nod) * w * 1.0; y, h = q[..., 1] - piv[1], q[..., 2] - piv[2]; q[..., 1] = piv[1] + y * np.cos(a) - h * np.sin(a); q[..., 2] = piv[2] + y * np.sin(a) + h * np.cos(a)
    b = np.radians(turn) * w; x, y = q[..., 0].copy(), q[..., 1] - piv[1]; q[..., 0] = x * np.cos(b) - y * np.sin(b); q[..., 1] = piv[1] + x * np.sin(b) + y * np.cos(b)
    c = np.radians(lean) * np.clip(q[..., 2] / 14, 0, 1.3); y, h = q[..., 1].copy(), q[..., 2].copy(); q[..., 1] = y * np.cos(c) - h * np.sin(c); q[..., 2] = y * np.sin(c) + h * np.cos(c); return q

def state(t):
    up = smooth(RISE, LOOM - .3, t); z = -88 + 86 * up ** .85 + .8 * math.sin(t * 1.1); fwd = 62 * smooth(LOOM - .6, DUR + .5, t); lean = -6 + 6 * smooth(5.5, 9.0, t) + 27 * smooth(LOOM, DUR + .2, t); nod = -8 + 34 * smooth(6.6, 9.4, t) + 14 * smooth(LOOM + .6, DUR, t); turn = 24 - 32 * smooth(7.4, 9.9, t) + 5 * smooth(10, DUR, t)
    return z, fwd, lean, nod, turn

def build():
    bpy.ops.wm.read_factory_settings(use_empty=True); fv.addon_utils.enable("cycles"); sc = bpy.context.scene; M = materials(); S = {"M": M}
    S["mine"] = boat(M, (-.9, 4.6, math.radians(97)), False); S["ship"] = boat(M, SHIP, True)
    man = Y.build(A((.04, .33, .88)), hair=.35); r = man["root"]; r.parent = S["mine"]; r.location = (5.4, -.55, .42); r.rotation_euler[2] = math.radians(172); S["man"] = man
    for o in r.children_recursive:
        for sl in getattr(o, "material_slots", []):
            m = sl.material; out = next(n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL")
            if out.inputs[0].links and not any(n.type == "GROUP" and n.node_tree.name == "Air" for n in m.node_tree.nodes): s = out.inputs[0].links[0].from_socket; g = m.node_tree.nodes.new("ShaderNodeGroup"); g.node_tree = D.node_groups["Air"]; m.node_tree.links.new(s, g.inputs[0]); g.inputs[1].default_value = FOG; g.inputs[2].default_value = .99; m.node_tree.links.new(g.outputs[0], out.inputs[0])
    S["beast"] = serpent(M); S["coils"] = [coil(M), coil(M)]
    bpy.ops.mesh.primitive_plane_add(); src = bpy.context.object; oc = src.modifiers.new("o", "OCEAN"); oc.spatial_size = 90; oc.viewport_resolution = oc.resolution = 15; oc.wave_scale = 1.9; oc.wind_velocity = 11; oc.choppiness = 1.1; oc.wave_alignment = .35; oc.wave_direction = 1.1; oc.wave_scale_min = .04; oc.random_seed = 4; src.hide_render = True; S["ocean"] = (src, oc); me = D.meshes.new_from_object(src.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.materials.clear(); me.materials.append(M["water"]); me.shade_smooth(); S["sea"] = me; print("sea verts", len(me.vertices))
    for i in range(-4, 5):
        for j in range(-1, 6): o = D.objects.new("sea", me); o.location = (i * 90, j * 90 + 20, 0); sc.collection.objects.link(o)
    rng = np.random.default_rng(3); n = 110000; S["drops"] = {k: rng.random(n) for k in "abcdefg"}; pc = D.hair_curves.new("spray") if False else D.pointclouds.new("spray"); pc.resize(n) if hasattr(pc, "resize") else None; ob = D.objects.new("spray", pc); pc.materials.append(M["spray"]); sc.collection.objects.link(ob); S["pc"] = pc
    b = Bag(); th = np.linspace(0, np.pi, 9); ph = np.linspace(0, 2 * np.pi, 12, endpoint=False); T, Q = np.meshgrid(th, ph, indexing="ij"); b.add(np.stack([.16 * np.sin(T) * np.cos(Q), .16 * np.sin(T) * np.sin(Q), .30 * np.cos(T)], -1).reshape(-1, 3), gridfaces(9, 12, True)); fl = b.make("flame", M["flame"]); fl.parent = S["ship"]; fl.location = (-8.2, 0, 3.6); l = D.lights.new("torch", "POINT"); l.color = (1, .45, .14); l.energy = 900; l.shadow_soft_size = .2; o = D.objects.new("torch", l); o.parent = S["ship"]; o.location = (-7.6, 0, 3.9); sc.collection.objects.link(o); S["torch"] = l
    s = D.lights.new("key", "SUN"); s.color = (.80, .92, 1.0); s.energy = 1.1; s.angle = .5; o = D.objects.new("key", s); o.rotation_euler = Vector((-.55, .30, .62)).to_track_quat("Z", "Y").to_euler(); sc.collection.objects.link(o)
    w = D.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); q = NT(w.node_tree); d = q.n("ShaderNodeTexCoord").outputs["Generated"]; k = q.n("ShaderNodeGroup"); k.node_tree = D.node_groups["Sky"]; w.node_tree.links.new(d, k.inputs[0]); x = q.n("ShaderNodeSeparateXYZ", {0: d}); h = q.m("ADD", q.m("MAXIMUM", x.outputs[2], 0.0), .16); v = q.n("ShaderNodeCombineXYZ", {0: q.m("DIVIDE", x.outputs[0], h), 1: q.m("DIVIDE", x.outputs[1], h), 2: 0.0}).outputs[0]
    cl = q.ramp(q.noise(.75, 8, v, .6), .30, .74); amt = q.m("MULTIPLY", q.ramp(x.outputs[2], .06, .40), .75); f = q.m("ADD", 1.0, q.m("MULTIPLY", amt, q.m("SUBTRACT", q.m("MULTIPLY", cl, 1.7), .85))); col = q.n("ShaderNodeVectorMath", {0: k.outputs[0], 3: f}, operation="SCALE").outputs[0]; w.node_tree.links.new(q.n("ShaderNodeBackground", {0: col, 1: 1.0}).outputs[0], q.n("ShaderNodeOutputWorld").inputs[0])
    cam = D.objects.new("cam", D.cameras.new("cam")); cam.data.sensor_fit = "VERTICAL"; cam.data.clip_end = 3000; cam.data.clip_start = .05; sc.collection.objects.link(cam); sc.camera = cam; S["cam"] = cam; return S

EASE = 0.0          # seconds over which the camera softens each change of pace
def hand(t, k=1.0): return A((.5 * math.sin(t * 1.9) + .35 * math.sin(t * 4.3 + 1) + .16 * math.sin(t * 9.1 + 2), .45 * math.sin(t * 1.55 + 2) + .30 * math.sin(t * 3.7) + .15 * math.sin(t * 8.3 + .5), .6 * math.sin(t * 1.1 + .7) + .25 * math.sin(t * 2.9))) * k

def pose(t, S):
    z, fwd, lean, nod, turn = state(t); ob, P = S["beast"]; V = bend(P, lean, nod, turn); ob.data.vertices.foreach_set("co", V.reshape(-1).astype(np.float32)); ob.data.update(); ob.location = (BASE[0], BASE[1] - fwd, z); ob.location[0] -= 11 * smooth(LOOM - 1, DUR - .5, t); [setattr(e, 'location', V[k].mean(0)) for e, k in zip(BALLS, EYES)]
    dn = smooth(1.6, 4.4, t); coil_pose(S["coils"][0], 21, 5.4, t * .8, (-16, 150), .22, -3.0 - 19 * dn + 1.2 * math.sin(t * 1.3)); u = smooth(4.2, 6.5, t); coil_pose(S["coils"][1], 25, 5.6, -t * .4, (66, 215), -.35, -30 + 22 * u)
    src, oc = S["ocean"]; oc.time = t * .95 + 3; oc.wave_scale = 1.9 + 1.2 * smooth(RISE, RISE + 3, t); e = src.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); c = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get("co", c); e.to_mesh_clear(); S["sea"].vertices.foreach_set("co", c); S["sea"].update()
    rock = 1 + 2.2 * smooth(RISE + .5, RISE + 2.5, t); r = S["ship"]; r.location = (SHIP[0], SHIP[1], -.15 + .35 * rock * math.sin(t * 1.25 + 1)); r.rotation_euler = (math.radians(3.2 * rock * math.sin(t * 1.15)), math.radians(2.0 * rock * math.sin(t * .95 + 1)), SHIP[2])
    b = .16 * math.sin(t * 1.35) * (1 + rock * .4); roll = 1.6 * math.sin(t * 1.05 + .5) * (1 + .35 * rock); r = S["mine"]; r.location = (-.9, 4.6, .02 + b); r.rotation_euler = (math.radians(roll), math.radians(1.5 * math.sin(t * 1.35 + 1.3) * (1 + .3 * rock)), math.radians(97)); Y.move(S["man"], A((.04, .33, .88)), 19, t=t)
    g = D.node_groups["Boil"].nodes; bub = smooth(2.2, 3.8, t); g["c"].inputs[0].default_value = BASE[0]; g["c"].inputs[1].default_value = BASE[1] - fwd - 14; g["r"].outputs[0].default_value = 12 + 52 * smooth(2.2, 7.5, t); g["a"].outputs[0].default_value = bub; D.materials["water"].node_tree.nodes["w"].outputs[0].default_value = t * .55
    # spray: a curtain at the waterline and water that runs off the neck and jaw
    d = S["drops"]; n = len(d["a"]); life = 1.0 + 1.9 * d["a"]; born = np.floor((t - d["b"] * life) / life) * life + d["b"] * life; age = t - born; act = smooth(2.6, 4.2, born) * (1 - .6 * smooth(9.5, 12, born)); on = (d["c"] < act) & (born > 2.4); half = d["d"] < .42; ang = d["e"] * 2 * np.pi
    zb, fb, *_ = zip(*[state(x) for x in np.linspace(0, DUR, 66)]); zb = np.interp(born, np.linspace(0, DUR, 66), zb); fb = np.interp(born, np.linspace(0, DUR, 66), fb)
    w0 = np.stack([BASE[0] - 11 * smooth(LOOM - 1, DUR - .5, born) + 24 * np.cos(ang) * (.55 + .8 * d['g']), BASE[1] - fb - 16 + 27 * np.sin(ang) * (.55 + .8 * d['g']), 0 * ang], -1); v0 = np.stack([5 * np.cos(ang) * d["f"], 5 * np.sin(ang) * d["f"], 9 + 17 * d["f"] ** 2], -1); idx = (d["g"] * len(P)).astype(int); body = V[idx] * SC + A(ob.location); s0 = body.copy(); s0[:, 2] += 0; p = np.where(half[:, None], w0 + v0 * age[:, None], s0) ; p[:, 2] -= np.where(half, 4.9 * age ** 2 * .8, 4.9 * (age % 1.5) ** 2 * 1.5); on &= (p[:, 2] > -1) & (half | (np.interp(t, [4, 5, 9.5, 12], [0, 1, .8, .25]) > d["f"])); p[~on] = (0, -500, -500); rad = np.where(half, .035 + .15 * d["f"] ** 3, .03 + .085 * d["e"] ** 3)
    pc = S["pc"]; pc.attributes["position"].data.foreach_set("vector", p.reshape(-1).astype(np.float32)); (pc.attributes.get("radius") or pc.attributes.new("radius", "FLOAT", "POINT")).data.foreach_set("value", rad.astype(np.float32)); pc.update_tag()
    S["torch"].energy = 900 * (1 + .25 * math.sin(t * 17) * math.sin(t * 11.3))
    late = t - .22 + EASE * np.linspace(-1, 1, 21); look = np.interp(late, [0, 1.5, RISE + .4, 5.6, 7.2, LOOM, 11.2, DUR], [2.2, 2.6, 4.0, 13.5, 21.5, 25.5, 27.5, 27.0]).mean(); pan = np.interp(late, [0, 3, 6, DUR], [2.0, 5.0, 4.4, 3.8]).mean(); sh = 1 + 1.5 * smooth(4, 5.5, t) * (1 - .4 * smooth(8, 9.5, t)); q = hand(t, sh); fov = 58; cam = S["cam"]; pos = EYE + A((.03 * q[0], .02 * q[1], b * .9 + .025 * q[2])); cam.location = pos; az, el = math.radians(pan + q[0] * .75), math.radians(look + q[1] * .75); f = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))); e = (-f).to_track_quat("Z", "Y"); cam.rotation_euler = (e @ __import__("mathutils").Quaternion((0, 0, 1), math.radians(roll * .55 + q[2] * .7))).to_euler(); cam.data.angle_y = math.radians(fov)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--size", default="720x1280"); ap.add_argument("--spp", type=int, default=20); ap.add_argument("--frames"); ap.add_argument("--range"); a = ap.parse_args(); S = build(); sc = bpy.context.scene; r = sc.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y = (int(v) for v in a.size.split("x")); c = sc.cycles; c.samples = a.spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .04; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 2; c.diffuse_bounces = 1; c.glossy_bounces = 1; c.sample_clamp_indirect = 3; c.caustics_reflective = c.caustics_refractive = False; r.use_persistent_data = True
    sc.view_settings.view_transform = "AgX"; sc.view_settings.exposure = .55; r.image_settings.file_format = "PNG"; r.image_settings.compression = 15; os.makedirs(a.out, exist_ok=True); N = int(DUR * FPS) + 40; fr = [int(v) for v in a.frames.split(",")] if a.frames else list(range(N))[slice(*[int(v) if v else None for v in a.range.split(":")])]
    import time
    for f in fr:
        p = os.path.join(a.out, f"{f:04d}.png")
        if os.path.exists(p): continue
        t0 = time.time(); pose(f / FPS, S); t1 = time.time(); r.filepath = p; bpy.ops.render.render(write_still=True); print(f"frame {f} pose {t1 - t0:.1f} render {time.time() - t1:.1f}", flush=True)
if __name__ == "__main__": main()
