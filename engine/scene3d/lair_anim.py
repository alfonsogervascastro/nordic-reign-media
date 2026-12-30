"""Fenrir gets up behind the trees and bends down to Tyr: the film of lair.py (30 Dec 2026).
python3 lair_anim.py <out dir> [--size 720x1280] [--spp 7] --range 0:313:2 | --frames a,b      frames that exist are skipped; finish with lair_film.py"""
import argparse, math, os, time, numpy as np
import lair as Z
from lair import A, D, bpy, smooth, WR, Y
FPS = 24
KEYS = A([  # t,  sunk, back, neck dip, head, jaw,  haze, eye haze, glow, camera pitch
    (0.0, -19.5, 16, 14, 24, 0,  42, 900, 5.0, 11.5), (2.4, -18.8, 15, 14, 25, 0,  46, 900, 5.0, 11.5), (4.4, -11, 10, 10, 25, 0, 90, 700, 2.6, 13.5), (6.4, -1.4, 4, 4, 23, 0, 220, 450, .8, 17.5),
    (7.6, 0, 2, 8, 24, 0, 300, 330, .30, 18.5), (9.6, -.2, .5, 24, 34, 2, 330, 330, .15, 18.5), (11.2, -.3, 0, 30, 38, 5, 330, 330, .12, 18.5), (13.2, -.5, -3.5, 31, 39, 6, 330, 330, .12, 18.3)])


def key(t):
    k = KEYS; T = k[:, 0]; u_ = float(np.clip(t, T[0], T[-1] - 1e-4)); i = int(np.searchsorted(T, u_, "right") - 1); d = np.diff(k[:, 1:], axis=0) / np.diff(T)[:, None]; m = np.zeros_like(k[:, 1:]); m[1:-1] = np.where(d[:-1] * d[1:] > 0, 2 * d[:-1] * d[1:] / (d[:-1] + d[1:] + 1e-12), 0)   # monotone: no overshoot
    h = T[i + 1] - T[i]; u = (u_ - T[i]) / h; return (2 * u ** 3 - 3 * u ** 2 + 1) * k[i, 1:] + (u ** 3 - 2 * u ** 2 + u) * h * m[i] + (3 * u ** 2 - 2 * u ** 3) * k[i + 1, 1:] + (u ** 3 - u ** 2) * h * m[i + 1]


def pose(t, S):
    sunk, back, peak, head, jaw, haze, ehaze, glow, pitch = key(t); P = S["P"]; w = float(smooth(5, 8, t)); a = math.radians(P["yaw"])
    if "rest" not in S:
        S["rest"] = [(o, Z.feral(p).astype(np.float32), wt) for o, p, wt in S["rig"]]; g = S["grass"].data.position_data; v = np.empty(len(g) * 3, np.float32); g.foreach_get("vector", v); S["blades"] = v.reshape(-1, 5, 3); S["trees"] = [(o, tuple(o.rotation_euler)) for o in D.objects if o.name.startswith("tree")]
    # weight goes from leg to leg while he gets up; then only the breath
    lean = (.012 * math.sin(t * .9) * w, .050 * math.sin((t - 3) * 1.9) * float(smooth(3, 4, t) * smooth(8, 6.5, t)) + .010 * math.sin(t * .7 + 1) * w, 0); breath = .05 * math.sin(t * 1.7); head += .7 * w * math.sin(t * 1.1 + .5)
    for o, p, wt in S["rest"]:
        v = WR.alive(S["bent"](p, wt, jaw, peak, head), lean, breath).reshape(-1).astype(np.float32)
        if o.type == "MESH": o.data.vertices.foreach_set("co", v); o.data.update()
        else: o.data.position_data.foreach_set("vector", v); o.data.update_tag()
    # `home` was worked out with the mouth of the still: keep the paws, not the mouth
    S["wolf"].location = (S["home"][0] - back * math.cos(a) * .5, S["home"][1] + back, S["home"][2] + sunk)
    for n in S["mats"]:
        for q in D.materials[n].node_tree.nodes:
            if q.type == "GROUP" and q.node_tree.name == "Air": q.inputs[1].default_value = ehaze if "eye" in n else haze
            if "eye" in n and q.name == "glow": q.inputs[1].default_value = glow
    D.materials["mist"].node_tree.nodes["drift"].outputs[0].default_value = t * .55
    b = S["blades"]; k = (np.linspace(0, 1, 5) ** 2)[None, :]; x, y = b[:, :1, 0], b[:, :1, 1]; f = .030 * np.sin(1.7 * t - x * .45 - y * .25) + .016 * np.sin(3.1 * t - x * 1.1 + y * .7); v = b.copy(); v[..., 0] += k * f; v[..., 2] -= k * np.abs(f) * .25; S["grass"].data.position_data.foreach_set("vector", v.reshape(-1)); S["grass"].data.update_tag()
    for i, (o, e) in enumerate(S["trees"]): o.rotation_euler = (e[0] + .006 * math.sin(t * .9 + i), e[1] + .008 * math.sin(t * .75 + i * 1.7), e[2])
    Y.move(S["man"], A((-.42, .16, 1.18)), 8, 0.0, t); S["cam"].rotation_euler = (math.radians(90 + pitch + .10 * math.sin(t * .6)), 0, math.radians(.10 * math.sin(t * .47 + 1)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--size", default="720x1280"); ap.add_argument("--spp", type=int, default=7); ap.add_argument("--range"); ap.add_argument("--frames"); ap.add_argument("--set", default="hair=.55,thick=3.5"); ap.add_argument("--keep", action="store_true"); a = ap.parse_args(); Z.P.update({k: float(v) for k, v in (p.split("=") for p in a.set.split(",") if p)})
    t0 = time.time(); S = Z.build(); print("build", round(time.time() - t0), flush=True); sc = bpy.context.scene; r = sc.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y = (int(v) for v in a.size.split("x")); c = sc.cycles; c.samples = a.spp; c.use_denoising = True; c.max_bounces = 3; c.transparent_max_bounces = 40; c.use_adaptive_sampling = True; c.adaptive_threshold = .04; r.use_persistent_data = a.keep
    if os.environ.get("RIBBON", "1") == "1": sc.cycles_curves.shape = "RIBBONS"; sc.cycles_curves.subdivisions = 1
    if os.environ.get("SUB", "0") == "0": [setattr(m, "show_render", False) for o in D.objects for m in o.modifiers if o.name.startswith("wolfskin")]
    if os.environ.get("NOH"): [setattr(o, "hide_render", True) for o in D.objects if o.name in os.environ["NOH"].split(",")]
    if os.environ.get("DBG"): print([(o.name, o.type, len(o.data.vertices) if o.type == "MESH" else len(o.data.points)) for o in D.objects if o.type in ("MESH", "CURVES") and not o.name.startswith("tree")], [(m.name, len(m.polygons)) for m in D.meshes if m.name[:3] in ("fir", "spr", "pin")])
    sc.view_settings.view_transform = "AgX"; sc.view_settings.exposure = Z.P["exp"]; r.image_settings.compression = 15; os.makedirs(a.out, exist_ok=True)
    for f in [int(v) for v in a.frames.split(",")] if a.frames else range(*[int(v) for v in a.range.split(":")]):
        p = os.path.join(a.out, f"{f:04d}.png")
        if os.path.exists(p): continue
        t1 = time.time(); pose(f / FPS, S); t2 = time.time(); r.filepath = p; bpy.ops.render.render(write_still=True); print(f"frame {f} pose {t2 - t1:.1f} render {time.time() - t2:.1f}", flush=True)
