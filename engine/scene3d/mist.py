"""The first test of 23 Dec (leviathan.py: longship, torch, mist) with a real snake in the place of the dragon. 25 Dec 2026.
Shut mouth, eyes that only catch the light, a thick neck in an S, scales with water on them, and as much haze as the rest of the scene.
python3 mist.py <out dir> [--size 540x960] [--spp 9] --range 0:345:2          Snake: viper.py. Credits: assets/CREDITS_leviathan.md"""
import numpy as np
import leviathan as L, viper as VP
from leviathan import A, D, smooth, bsdf, bpy, HERE

VP.SC = 62.0; VP.HAZE = 270.0; KEYS = A([  # t,  snout x, y, z,   pitch, yaw, jaw
    (2.6, 40, 140, -42, 34, 34, 1.5), (3.5, 40, 140, -14, 34, 34, 1.5), (4.6, 39, 139, 20, 26, 33, 1.5), (6.0, 38, 137, 56, 10, 32, 1.5), (7.4, 37, 135, 76, -4, 31, 1.5), (8.6, 36, 134, 79, -7, 30, 1.5),
    (9.6, 33, 126, 77, -12, 26, 1.5), (10.6, 28, 110, 70, -19, 22, 1.5), (11.8, 21, 88, 58, -26, 18, 1.5), (13.4, 14, 64, 45, -31, 15, 1.5)])


def key(t):
    r = _key(t); r[4] += 1.6 * np.sin(t * .8); r[3] += 1.0 * np.sin(t * 1.15 + 1); r[2] += .7 * np.sin(t * 1.1); return r


def frames(t):
    """The neck leaves the head backwards, rises into a bow and comes forward again before it goes down into the sea."""
    _, _, _, pit, yaw, _ = key(t); s = np.linspace(0, 7.2, 500); ph = np.radians(np.interp(s, [0, .95, 1.5, 2.1, 2.8, 3.6, 7.2], [pit, pit + 4, 48, 92, 112, 98, 84])); ps = np.radians(yaw * (1 - .75 * smooth(1.0, 2.6, s)) - 26 * smooth(1.4, 2.6, s) * (1 - smooth(2.8, 4.0, s)))
    k = np.ones(41) / 41; ph, ps = (np.convolve(np.pad(v, 20, "edge"), k, "valid") for v in (ph, ps)); F = np.stack([np.cos(ph) * np.sin(ps), -np.cos(ph) * np.cos(ps), np.sin(ph)], -1); U = np.stack([-np.sin(ph) * np.sin(ps), np.sin(ph) * np.cos(ps), np.cos(ph)], -1); C = -np.concatenate([np.zeros((1, 3)), np.cumsum((F[1:] + F[:-1]) / 2 * (s[1] - s[0]), 0)]); return s, C, F, U, np.cross(F, U)


def skin(k):
    """The scan gives the pattern; keeled scales, algae and running water give it the size."""
    def build(q):
        i = D.images.load(HERE + f"/assets/viper_ffish_{k}.jpg", check_existing=True); x = q.n("ShaderNodeTexImage"); x.image = i; bw = q.n("ShaderNodeRGBToBW", {0: x.outputs[0]}).outputs[0]; at = q.n("ShaderNodeAttribute"); at.attribute_name = "rest"; p = at.outputs[1]
        big = q.n("ShaderNodeMapping", {0: p, 3: (.62, 1, 1)}).outputs[0]; v = q.n("ShaderNodeTexVoronoi", {"Vector": big, "Scale": 24.0}, feature="DISTANCE_TO_EDGE").outputs[0]; scale = q.ramp(v, 0, .13); weed = q.ramp(q.noise(2.6, 8, p, .7), .46, .66); run = q.ramp(q.noise(5, 5, q.n("ShaderNodeMapping", {0: p, 3: (.10, 1.6, 1.6)}).outputs[0]), .45, .62)
        col = q.mix(q.ramp(bw, .02, .45), (.005, .008, .008, 1), (.115, .125, .095, 1)); col = q.mix(q.m("MULTIPLY", weed, .7), col, (.012, .022, .012, 1)); col = q.mix(scale, (.002, .003, .003, 1), col); h = q.m("ADD", q.m("ADD", q.m("MULTIPLY", scale, .95), q.m("MULTIPLY", bw, .8)), q.m("ADD", q.m("MULTIPLY", q.noise(3.2, 8, p, .65), .9), q.m("MULTIPLY", q.noise(40, 4, p), .12)))
        return bsdf(q, col, q.m("SUBTRACT", .58, q.m("MULTIPLY", run, .26)), h, .85, 1.5)
    return L.mat(f"skin{k}", build, VP.HAZE)


def serpent(M):
    o, P = _serpent(M); Q = VP.STATE["Q"]; s = Q[:, 0]; Q[:, 1:] *= (1 + .42 * smooth(1.35, 3.6, s))[:, None]                # a python's neck, not a stalk
    o.data.attributes.new("rest", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", Q.reshape(-1).astype(np.float32))
    for n in ("flesh", "gumline"):                                               # inside the barely open mouth there is only darkness
        for x in D.materials[n].node_tree.nodes:
            if x.type == "BSDF_PRINCIPLED": x.inputs["Base Color"].default_value = (.012, .006, .006, 1); x.inputs["Roughness"].default_value = .95
    wet = D.materials["viper_eye"]                                               # the eye is a wet stone with a faint fire in it, not a lamp
    for n in wet.node_tree.nodes:
        if n.type == "MATH" and n.operation == "MULTIPLY" and abs(n.inputs[1].default_value - 1.5) < 1e-6: n.inputs[1].default_value = .24
        if n.type == "MIX" or n.type == "MIX_RGB":
            for i in n.inputs:
                if i.type == "RGBA" and not i.is_linked: i.default_value = (1.0, .50, .10, 1) if i.default_value[1] > .2 else (.55, .14, .02, 1)
    return o, P


def rim():
    """The pale sky behind it, stronger on wet edges than the world alone gives."""
    l = D.lights.new("rim", "SUN"); l.color = (.80, .92, 1.0); l.energy = .95; l.angle = .35; o = D.objects.new("rim", l); o.rotation_euler = L.Vector((.75, .55, .55)).to_track_quat("Z", "Y").to_euler(); bpy.context.scene.collection.objects.link(o); return o


VP.KEYS = KEYS; _key = VP.key; _serpent = VP.serpent; VP.key, VP.frames, VP.skin, VP.serpent = key, frames, skin, serpent; VP.install(); L.SC = VP.SC; _pose = L.pose


def pose(t, S):
    _, C, *_ = frames(t); Z = key(t)[:3] + C * VP.SC; base = Z[np.nonzero(Z[:, 2] < 0)[0][0]]; L.BASE = A((base[0] + 11 * smooth(L.LOOM - 1, L.DUR - .5, t), 186.0))     # foam and spray where the neck meets the sea
    if "rim" not in S: S["rim"] = rim()
    VP.CLOCK[0] = t; _pose(t, S); VP.after(t)
    for e in L.BALLS: e.scale = e.scale * .68
    at = S["pc"].attributes["radius"].data; r = np.empty(len(at), np.float32); at.foreach_get("value", r); at.foreach_set("value", np.where(S["drops"]["d"] < .42, r * .8, r * .3).astype(np.float32))


if __name__ == "__main__": L.pose = pose; L.main()
