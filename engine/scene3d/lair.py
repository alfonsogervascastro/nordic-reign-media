"""Fenrir lifts his head out of the mist above the forest and looks down at Tyr, the only one who dared bring him food (Gylfaginning 34). 29 Dec 2026.
Wolf: "Italian White Wolf" by SDPM Esare. Tyr: "Viking" by lantra. Trees: "Fir tree", "Spruce", "Pine Tree" by evolveduk (all CC BY 4.0). Sky: Poly Haven (CC0).
python3 lair.py <out.png> [--size 1080x1920] [--spp 14] [--set k=v,...]"""
import argparse, math, numpy as np
import sight as G
from sight import L, A, D, NT, Vector, smooth, bsdf, bpy, mesh, HERE
import wolfreal as WR, wolf3d as W, tyrreal as Y
P = dict(scale=36., hx=3.2, hy=46., yaw=-118., peak=30., head=38., haze=230., pitch=18.5, fov=61., sun=2.6, soft=.7, hair=1.0, glow=.12, tx=-.9, ty=9.5, light=1.0, tree=15., lx=-.45, ly=.75, mist=.45, dark=.018, wolfhaze=330., eyehaze=0., anger=1.5, pin=.45, wide=.48, tooth=1.95, slant=.48, eye=1.0, slim=0., feral=1.25, long=.68, box=.9, trim=.30, jaw=5., frown=.06, brow=.003, flat=.034, snarl=.020, fang=1.205, fw=.028, clump=1.35, fur=2.7, thick=2.8, leaf=.55, exp=.55)
EYE = A((0, 0, 1.65)); L.EYE = EYE


def ground(x, y): return .30 * np.sin(x * .16 + 1) * np.cos(y * .13) + .12 * np.sin(x * .55 + y * .4) + .05 * np.sin(x * 1.7 - y * 1.3) + .012 * np.maximum(np.abs(x) - 4, 0) ** 1.35 - .15


def air_on(m, fog):
    out = next(n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL")
    if not out.inputs[0].links or any(n.type == "GROUP" and n.node_tree and n.node_tree.name == "Air" for n in m.node_tree.nodes): return
    s = out.inputs[0].links[0].from_socket; g = m.node_tree.nodes.new("ShaderNodeGroup"); g.node_tree = D.node_groups["Air"]; m.node_tree.links.new(s, g.inputs[0]); g.inputs[1].default_value = fog; g.inputs[2].default_value = .99; m.node_tree.links.new(g.outputs[0], out.inputs[0])


def earth(q):
    p = q.pos(); n = q.noise(.8, 8, p, .7); c = q.mix(q.ramp(n, .35, .65), (.016, .017, .010, 1), (.060, .052, .028, 1)); return bsdf(q, c, .9, q.noise(9, 7, p, .7), .8, .06)


def grass(n=150000):
    g = np.random.default_rng(5); r = 1.8 + 42 * g.random(n) ** 1.7; a = (g.random(n) - .5) * 1.25; tuft = g.normal(0, .10, (n, 2)); x = np.round(r * np.sin(a) * 2.2) / 2.2 + tuft[:, 0] * 1.6 + .1; y = np.round(r * np.cos(a) * 2.2) / 2.2 + tuft[:, 1] * 1.6
    b = np.stack([x, y, ground(x, y) - .02], -1); h = (.10 + .30 * g.random(n) ** 2)[:, None]; lean = g.normal(0, .45, (n, 2)) + (.25, 0); t = np.linspace(0, 1, 5)[None, :, None]; S = b[:, None] + np.concatenate([lean[:, None] * h[:, None] * t ** 2, h[:, None] * t * (1 - .25 * t)], -1)
    c = np.where(g.random(n)[:, None] < .45, A((.165, .125, .058)), A((.050, .062, .026))) * g.uniform(.5, 1.3, (n, 1)); return W.strands("grass", S, c, .0022, D.materials["hair"] if "hair" in D.materials else W.materials()["hair"])


def forest():
    with D.libraries.load(HERE + "/assets/trees_evolveduk.blend") as (a, b): b.meshes = a.meshes
    T = {m.name.split(".")[0]: m for m in b.meshes}; g = np.random.default_rng(11); H = P["tree"]
    for m in {m for t in T.values() for m in t.materials}:       # darker needles, no shine
        b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None); i = b.inputs["Base Color"]; q = NT(m.node_tree)
        if i.links: c = q.n("ShaderNodeVectorMath", {0: i.links[0].from_socket, 1: (P["leaf"] * .9, P["leaf"], P["leaf"] * .85)}, operation="MULTIPLY").outputs[0]; m.node_tree.links.new(c, i)
        for k, v in (("Specular IOR Level", .15), ("Roughness", .9)): [m.node_tree.links.remove(l) for l in b.inputs[k].links]; b.inputs[k].default_value = v
        al = b.inputs["Alpha"].links; al = al[0].from_socket if al else None; [m.node_tree.links.remove(l) for l in b.inputs["Alpha"].links]; b.inputs["Alpha"].default_value = 1.0   # the haze goes on the needles only, not on the clear part of the card
        out = next(n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL"); m.node_tree.links.new(b.outputs[0], out.inputs[0]); air_on(m, P["haze"])
        if al: f = out.inputs[0].links[0].from_socket; m.node_tree.links.new(q.mixsh(q.m("GREATER_THAN", al, .4), q.n("ShaderNodeBsdfTransparent").outputs[0], f), out.inputs[0])
    spots = [(-7.5, 21, 1.0, "fir"), (8.8, 23, 1.08, "spruce"), (-11.5, 29, 1.05, "spruce"), (12.5, 31, .95, "fir"), (6.2, 33, .62, "fir"), (-6.0, 34, .66, "spruce"), (-2.6, 38, .62, "fir"), (1.4, 40, .50, "spruce"), (4.0, 37, .55, "fir"), (9.5, 40, .80, "fir"), (-9.5, 41, .85, "fir")]
    for _ in range(170):
        y = g.uniform(36, 190); x = g.uniform(-.62, .62) * y
        if abs(x - P["hx"]) < 9 and 44 < y < 88: continue
        spots.append((x, y, g.uniform(.7, 1.25), ("fir", "spruce", "fir", "pine")[g.integers(4)]))
    for x, y, s, k in spots: o = D.objects.new("tree", T[k]); o.location = (x, y, float(ground(x, y)) - .2); o.scale = (H * s * 1.05, H * s * 1.05, H * s); o.rotation_euler = (g.normal(0, .02), g.normal(0, .02), g.random() * 6.28); bpy.context.scene.collection.objects.link(o)


def fogbank(n=60, seed=3):
    """Mist lying between the trees and round the legs of the wolf."""
    g = np.random.default_rng(seed); y = g.uniform(17, 75, n); c = np.stack([g.uniform(-.5, .5, n) * y * 1.1, y, 1 + 7 * g.random(n) ** 1.6 * y / 40], -1); w = y * g.uniform(.22, .5, n); h = w * g.uniform(.28, .5, n); x, z = A((1, 0, 0)), A((0, 0, 1)); q_ = lambda i, j: c + x * w[:, None] * i + z * h[:, None] * j
    def alpha(q): u = G.uv(q); r = q.m("SQRT", q.m("ADD", q.m("POWER", q.m("SUBTRACT", u[0], .5), 2.), q.m("POWER", q.m("SUBTRACT", u[1], .5), 2.))); return q.m("MULTIPLY", q.m("MULTIPLY", q.ramp(r, .5, .05), q.ramp(q.noise(.14, 7, q.n("ShaderNodeVectorMath", {0: q.n("ShaderNodeTexCoord").outputs["Object"], 1: q.n("ShaderNodeCombineXYZ", {0: G.knob(q, "drift"), 1: 0.0, 2: 0.0}).outputs[0]}).outputs[0], .62), .35, .75)), P["mist"])
    return G.sheet("mist", np.stack([q_(-1, -1), q_(1, -1), q_(1, 1), q_(-1, 1)], 1), G.veil("mist", alpha, 1.05))


def feral(p):
    """A leaner, older skull on the standing wolf: long narrow muzzle, low flat forehead, tall ears laid back, slanted eyes. Skin, hair, eyes and teeth all go through it."""
    k = P["feral"]; p = np.array(p, float); x, y, z = p[..., 0].copy(), p[..., 1].copy(), p[..., 2].copy(); hd = smooth(.93, 1.05, x); a = np.abs(y); s = np.sign(y)
    lid = np.exp(-(((x - 1.125) / .05) ** 2 + ((a - .056) / .035) ** 2 + ((z - .931) / .035) ** 2)); z = z + k * lid * P["slant"] * (a - .052)
    z = z - k * P["flat"] * smooth(.915, 1.035, p[..., 2]) * hd; ear = np.maximum(p[..., 2] - 1.015, 0) * hd; z = z + k * .30 * ear; x = x - k * P["pin"] * ear; z = z - k * .5 * max(P["pin"] - .45, 0) * ear; a = a + k * .12 * ear
    m = np.maximum(p[..., 0] - 1.135, 0); x = x + k * P["long"] * m; nar = 1 - k * ((.13 + P["slim"]) * hd + .08 * smooth(1.13, 1.20, p[..., 0])); z = z + k * .10 * m * (p[..., 2] > .8)
    y = s * a * nar * (1 + P["wide"] * smooth(1.10, 1.17, p[..., 0]) * (p[..., 2] > .7))
    # square the cross-section: flat brow, flat cheeks, a straight bridge, with edges where they meet
    cz = .905 - .05 * smooth(1.08, 1.20, p[..., 0]); w = P["box"] * smooth(.97, 1.07, p[..., 0]) * smooth(1.055, 1.02, p[..., 2]); u, v = y / (.078 - .038 * smooth(1.10, 1.19, p[..., 0])), (z - cz) / (.070 - .034 * smooth(1.10, 1.19, p[..., 0])); n = np.sqrt(u * u + v * v) + 1e-6; f = ((np.abs(u) / n) ** 5 + (np.abs(v) / n) ** 5) ** (-1 / 5.); f = 1 + w * (f * .90 - 1)
    return np.stack([x, y * f, cz + (z - cz) * f], -1)


def build():
    S = {}; S["P"] = P
    bpy.ops.wm.read_factory_settings(use_empty=True); L.fv.addon_utils.enable("cycles"); sc = bpy.context.scene; G.LIGHT = P["light"]; L.materials(); w = D.worlds.new("w"); sc.world = w; w.use_nodes = True; G.world()
    # the wolf: placed by his head
    flow, strands = WR.flow, W.strands; WR.LIPS = 1.0
    def longer(p, n): f, l, e = flow(p, n); return f, l * (1 + (P["fur"] - 1) * smooth(1.02, .86, p[:, 0])) * (1 - P["trim"] * smooth(.94, 1.04, p[:, 0])), e
    def coarse(name, S, c, r, m):
        if name in ("under", "guard"): k = np.random.default_rng(1).lognormal(0, .45 * P["clump"], (len(S), 1)); n_ = np.sin(S[:, 0] @ A([[31, 12], [-17, 44], [23, -29]]) + 1).prod(1)[:, None]; c = c * k * (1 + .55 * P["clump"] * n_); c = np.where(np.random.default_rng(2).random((len(S), 1)) < .05, c * 3 + .006, c); r = r * P["thick"]
        return strands(name, S, c, r, m)
    WR.flow, W.strands = longer, coarse; bent = WR.deform; S["bent"] = bent; WR.deform = lambda p, *k: bent(feral(p), *k); fierce = WR.fierce; 
    def angry(p):
        q = p + P["anger"] * (fierce(p) - p); y = np.abs(p[:, 1]); br = np.exp(-(((p[:, 0] - 1.135) / .022) ** 2 + ((y - .045) / .022) ** 2 + ((p[:, 2] - .953) / .012) ** 2)); q[:, 2] -= P["brow"] * br; q[:, 0] += .4 * P["brow"] * br; k = np.exp(-(((p[:, 0] - 1.10) / .045) ** 2 + ((p[:, 2] - .850) / .022) ** 2)) * smooth(.02, .045, y); q[:, 2] -= P["frown"] * k
        lip = np.interp(p[:, 0], [1.10, 1.15, 1.20], [.838, .822, .806]); sn = P["snarl"] * (LOW < .5)[SK] * np.exp(-((p[:, 0] - P["fang"]) / P["fw"]) ** 2) * smooth(.040, .006, p[:, 2] - lip) * smooth(.006, .022, y); q[:, 2] += sn; q[:, 1] += np.sign(p[:, 1]) * sn * .3; return q
    WR.fierce = angry; WR.refine(2); WR.ER *= P["eye"]; WR.FANG = P["tooth"]; LOW, SK = WR.lowerjaw(), WR.LAB == WR.SKIN; rig = []; coat = WR.coat; WR.coat = lambda *k: coat(*k) ** 1.15 * P["dark"] * A((1.03, .98, .95)); r = WR.build(P["hair"], jaw=P["jaw"], peak=P["peak"], head=P["head"], glow=P["glow"], rig=rig); a = math.radians(P["yaw"]); m = A(r["mouth"]) * P["scale"]; print("mouth", m)
    r.scale = (P["scale"],) * 3; r.rotation_euler = (0, 0, a); r.location = (P["hx"] - m[0] * math.cos(a) + m[1] * math.sin(a), P["hy"] - m[0] * math.sin(a) - m[1] * math.cos(a), -.6); print("wolf root", tuple(r.location))
    for o_ in r.children_recursive:
        for sl in getattr(o_, "material_slots", []): air_on(sl.material, P["eyehaze"] if "eye" in sl.material.name and P["eyehaze"] else P["wolfhaze"]); S.setdefault("mats", set()).add(sl.material.name)
    b = next(n for n in D.materials["wolfskin"].node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value = .85; b.inputs["Specular IOR Level"].default_value = .12       # bare skin between the hairs must not shine
    S["man"] = Y.build(A((-.42, .16, 1.18)), lift=8, hair=.5); ty = S["man"]["root"]; ty.rotation_euler = (0, 0, math.radians(-96)); ty.location = (P["tx"], P["ty"], float(ground(P["tx"], P["ty"])) - .03)
    x, y = np.meshgrid(np.linspace(-1, 1, 260), np.linspace(0, 1, 300)); y = 1 + 240 * y ** 2.2; x = x * (3 + y * .85); mesh("ground", np.stack([x, y, ground(x, y)], -1).reshape(-1, 3), L.fv.gridfaces(300, 260), L.mat("earth", earth, P["haze"])); S["grass"] = grass(); forest(); fogbank(); S.update(rig=rig, wolf=r, home=A(r.location))
    for o in D.objects:
        for sl in getattr(o, "material_slots", []):
            if sl.material and sl.material.use_nodes and sl.material.name != "mist": air_on(sl.material, P["haze"])
    s = D.lights.new("key", "SUN"); s.color = (.86, .93, 1.0); s.energy = P["sun"]; s.angle = P["soft"]; o = D.objects.new("key", s); o.rotation_euler = Vector((P["lx"], P["ly"], .55)).to_track_quat("Z", "Y").to_euler(); sc.collection.objects.link(o)
    c = D.objects.new("cam", D.cameras.new("cam")); c.data.sensor_fit = "VERTICAL"; c.data.angle_y = math.radians(P["fov"]); c.data.clip_end = 2000; c.data.clip_start = .05; c.location = EYE; c.rotation_euler = (math.radians(90 + P["pitch"]), 0, 0); sc.collection.objects.link(c); sc.camera = c; S["cam"] = c; return S


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--size", default="1080x1920"); ap.add_argument("--spp", type=int, default=14); ap.add_argument("--set", default=""); ap.add_argument("--crop"); ap.add_argument("--threads", type=int, default=0); a = ap.parse_args(); P.update({k: float(v) for k, v in (p.split("=") for p in a.set.split(",") if p)})
    build(); sc = bpy.context.scene; r = sc.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y = (int(v) for v in a.size.split("x")); c = sc.cycles; c.samples = a.spp; c.use_denoising = True; c.max_bounces = 4; c.transparent_max_bounces = 40; c.use_adaptive_sampling = True; c.adaptive_threshold = .03
    if a.crop: r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = (float(v) for v in a.crop.split(","))
    if a.threads: r.threads_mode = "FIXED"; r.threads = a.threads
    sc.view_settings.view_transform = "AgX"; sc.view_settings.exposure = P["exp"]; r.filepath = a.out; import time; t = time.time(); bpy.ops.render.render(write_still=True); print("render", round(time.time() - t))
