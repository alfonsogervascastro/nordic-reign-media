"""Tyr and the giant Fenrir (23 Dec 2026): the moment of John Bauer's picture (1911) with a realistic wolf that towers over a realistic god.
Figures: wolfreal.py (SDPM Esare, CC BY) and tyrreal.py (lantra, CC BY); credit both in every post, see assets/CREDITS.md.
python3 fenrir.py <out dir> [--size 720x1280] [--spp 14] [--frames 0,40 | --range a:b:step]     HAIR=.6 thins the hair. Finish with tyr_film.py."""
import math, os, numpy as np
import fimbulvetr as fv, tyr as T, wolfreal as W, tyrreal as Y
from fimbulvetr import bpy, D, Vector, Bag, smooth, mesh, fbm

SHOTS = [("wide", 0.0, 3.0), ("pledge", 3.0, 6.5), ("bonds", 6.5, 8.75), ("strain", 8.75, 10.6), ("jaws", 10.6, 13.85), ("after", 13.85, 17.6)]
BITE, PULL = T.BITE, 7.3
S0, TURN, HAND = 4.35, math.radians(-40), (.945, 0, 1.86)                       # wolf scale (withers at 4.1 m); the pair turns towards the camera round the hand
PEAK, HEAD = 45.5, 34.0                                                       # neck and head of the resting pose
AZ, EL = math.radians(-10.5), math.radians(23)
fv.SUN = np.array([math.sin(AZ) * math.cos(EL), math.cos(AZ) * math.cos(EL), math.sin(EL)])
HAIR = float(os.environ.get("HAIR", 1))
SIDE = math.radians(48)                                                       # Tyr stands to one side of the muzzle, so that his arm is seen
REST = np.array((-.50, .12, HAND[2]))                                         # the hand, in Tyr's own space
_gz = T.gz
T.gz = lambda x, y: _gz(x, y) * (1 - .92 * np.exp(-(((x + 1.5) / 7) ** 4 + ((y - 1.2) / 5.5) ** 4)))                                          # trodden flat where they stand


def wolf(M):
    rig = []; root = W.build(HAIR, jaw=16, peak=PEAK, head=HEAD, glow=.25, rig=rig); m = np.array(root["mouth"]); root.scale = (S0,) * 3; root.location = (HAND[0] - m[0] * S0, 0, -.03); print("mouth", m * S0)
    rb = Bag(); runs = W.ribbon(np.random.default_rng(4)); hold = np.array((.36, 0, .055))
    for p in runs: rb.tube(p, .0026, 6); t = np.linspace(0, 1, 14)[:, None]; rb.tube(p[-1] * (1 - t) + hold * t - np.array((0, 0, .02)) * np.sin(np.pi * t), .0026, 6)          # each leg is tied to the rock
    r = rb.make("ribbon", M["ribbon"]); r.parent = root; V = np.empty(len(r.data.vertices) * 3); r.data.vertices.foreach_get("co", V); V = V.reshape(-1, 3)
    a, b = np.meshgrid(np.linspace(0, np.pi, 60), np.linspace(0, 2 * np.pi, 90, endpoint=False), indexing="ij"); n = np.stack([np.sin(a) * np.cos(b), np.sin(a) * np.sin(b), np.cos(a)], -1); k = .75 + .55 * fbm(n[..., 0] * 1.7 + n[..., 2] * 2 + 4, n[..., 1] * 1.7 + 2, 5)
    g = mesh("gjoll", (n * k[..., None] * (.085, .075, .060) + (hold[0], 0, .008)).reshape(-1, 3), fv.gridfaces(60, 90, True), M["stone"]); g.parent = root; return root, rig, (r, V)


def tyr(M):
    S = Y.build(REST, hair=min(1, HAIR * 1.4)); return S["root"], S


def build():
    T.wolf, T.tyr = wolf, tyr; S = T.build(); sc = bpy.context.scene; stage = D.objects.new("stage", None); sc.collection.objects.link(stage); stage.location = (HAND[0], 0, 0); stage.rotation_euler[2] = TURN; R = S["arm"][0]; R.rotation_euler[2] = SIDE; c, s = math.cos(SIDE), math.sin(SIDE); R.location = (HAND[0] - REST[0] * c + REST[1] * s, -REST[0] * s - REST[1] * c, -.02)
    for o in (S["wolf"][0], R): o.parent = stage; o.location[0] -= HAND[0]
    st = D.objects["stone"]; st.location = (2.15, 3.4, float(T.gz(np.array(2.15), np.array(3.4))) - .02); st.rotation_euler[2] = -.2
    def area(name, col, e, pos, tgt, size): l = D.lights.new(name, "AREA"); l.color = col; l.energy = e; l.shape = "DISK"; l.size = size; o = D.objects.new(name, l); o.location = pos; o.rotation_euler = (Vector(pos) - Vector(tgt)).to_track_quat("Z", "Y").to_euler(); sc.collection.objects.link(o); o.visible_camera = False; return l, e
    S["lamps"] = [area("key", (1.0, .80, .60), 620, (6.5, -3.5, 4.5), (.2, .6, 2.0), 1.6), area("sky", (.60, .74, 1.0), 330, (-4.0, -6.5, 5.0), (-.6, 1.0, 2.2), 4.0), area("rim", (1.0, .70, .42), 1300, (-6.5, 7.0, 5.5), (-1.0, 1.8, 2.8), 1.5)]
    S["pose"] = lambda t: pose(t, S); return S


def state(t):
    """What the wolf does: (strain, bite, jaw, neck, head, lean, breath)."""
    pull = smooth(PULL, PULL + .7, t) * (1 - smooth(BITE + .5, BITE + 1.6, t)); heave = pull * (.55 + .45 * math.sin((t - PULL) * 3.1 - 1.2)); bite = smooth(BITE - .13, BITE + .03, t); tr = lambda a, w, ph=0: a * math.sin(t * w + ph); near = smooth(10.7, 13.0, t); up = smooth(BITE + .5, BITE + 1.9, t)
    jaw = 6 + 9 * smooth(-.3, .9, t) + .8 * math.sin(t * 2.6) + 1.2 * near; jaw = jaw * (1 - bite) - 1.0 * bite
    peak = PEAK - 3.5 * (1 - smooth(-.4, 1.3, t)) + .5 * math.sin(t * 1.25) - 1.3 * heave - 7 * up; hd = HEAD - 5 * (1 - smooth(-.4, 1.3, t)) + 1.0 * math.sin(t * .9 + .5) + 2.0 * heave + 2.5 * bite * (1 - up) - 9 * up
    lean = (-.030 * heave + pull * tr(.0016, 29), pull * (.006 * math.sin(t * 2.2) + tr(.0010, 37, 1)), -.012 * heave + pull * tr(.0008, 33, 2)); return pull, bite, jaw, peak, hd, lean, .025 + .025 * math.sin(t * (2.2 + .0 * pull))


def pose(t, S):
    root, rig, (rb, V) = S["wolf"]; pull, bite, jaw, peak, hd, lean, br = state(t); m = W.move(root, rig, jaw, peak, hd, lean, br); rb.data.vertices.foreach_set("co", W.alive(V, lean).reshape(-1).astype(np.float32)); rb.data.update()
    m0 = np.array(root["mouth"]); d = (m - m0) * S0; d = np.array((d[0] * math.cos(SIDE) + d[1] * math.sin(SIDE), d[1] * math.cos(SIDE) - d[0] * math.sin(SIDE), d[2])); tgt = REST + d * smooth(.6, 1.5, t)                         # the hand rides on the tongue
    tgt = tgt + (1 - smooth(-.2, 1.45, t)) * np.array((.14, .02, -.50)); gone = float(t >= SHOTS[-1][1]); tgt = tgt * (1 - gone) + np.array((.04, .33, .88)) * gone;                      # after the cut the arm hangs on his far side
    tgt = tgt - bite * (1 - gone) * np.array((.03, 0, 0))
    Y.move(S["arm"][1], tgt, 19 - 6 * bite + 1.2 * math.sin(t * .8), t=t)


def direct(t, S):
    name, a, b = next((s for s in SHOTS if t < s[2]), SHOTS[-1]); k = (t - a) / (b - a); e = k * .7 + .3 * k * k * (3 - 2 * k); lerp = lambda p, q: np.array(p, float) * (1 - e) + np.array(q, float) * e; wind = (3.2, -.8, -1.3)
    pos, tgt, fov, fst = {"wide": (lerp((1.95, -9.4, .80), (1.80, -8.0, .85)), lerp((.22, .4, 2.65), (.28, .4, 2.40)), 45, 5.6), "pledge": (lerp((2.75, -4.4, 1.55), (2.35, -3.7, 1.60)), lerp((.95, 0, 1.95), (.88, 0, 1.98)), 35, 4.0),
                          "bonds": (lerp((.9, -4.4, .55), (.2, -4.1, .60)), lerp((-.55, 1.0, .85), (-.85, 1.0, .95)), 38, 4.0), "strain": (lerp((1.95, -4.3, 1.75), (1.80, -3.9, 1.80)), lerp((.30, .3, 2.75), (.34, .3, 2.72)), 30, 4.0),
                          "jaws": (lerp((2.35, -4.5, 1.55), (1.95, -3.0, 1.62)), lerp((.72, 0, 2.20), (.86, 0, 1.98)), 33, 4.0), "after": (lerp((1.85, -7.2, .85), (2.05, -9.8, 1.00)), lerp((.40, .4, 2.30), (.30, .4, 2.75)), 45, 5.6)}[name]
    hit = t - BITE; pull, bite, *_ = state(t)
    if 0 <= hit < .9: j = (1 - hit / .9) ** 2; tgt = tgt + np.array([math.sin(t * 61), 0, math.cos(t * 53)]) * j * .035
    foc = float(np.linalg.norm(np.array({"bonds": (-.3, .7, .8), "strain": (.35, .1, 2.6)}.get(name, (HAND[0], 0, 2.0))) - pos)); cam = S["cam"]; cam.location = pos; cam.rotation_euler = Vector(tgt - pos).to_track_quat("-Z", "Y").to_euler(); cam.data.angle_y = math.radians(fov); cam.data.dof.focus_distance = foc; cam.data.dof.aperture_fstop = fst
    f = tgt - pos; f /= np.linalg.norm(f); S["shot"] = {"pos": pos.tolist(), "fwd": f.tolist(), "fov": fov, "focus": foc, "fstop": fst, "wind": wind}
    dim = 1 - .55 * smooth(BITE, BITE + .6, t); D.node_groups["Sky"].nodes["day"].outputs[0].default_value = .45 + .55 * dim if t > BITE else 1.0; S["sun"].energy = 3.4 * dim; S["moon"].energy = .42; S["fill"].energy = 40; D.materials["sun"].node_tree.nodes["sun"].inputs[1].default_value = 9.0 * dim
    for l, e0 in S["lamps"]: l.energy = e0 * (.35 + .65 * dim)
    for o, w, p, i in S["birds"]: o.location = (p[0] + .75 * t, p[1], p[2] + .25 * math.sin(t * .9 + i)); fl = .15 + .55 * math.sin(t * 9 + i * 1.7) * (.35 + .65 * (math.sin(t * .8 + i * 2) > -.2)); w[0].rotation_euler[1] = fl; w[1].rotation_euler[1] = -fl
    glow = lambda m, v: setattr(D.materials[m].node_tree.nodes["glow"].inputs[1], "default_value", v); glow("ribbon", .25 + (1.5 + .5 * math.sin(t * 13)) * pull); glow("rune", 2.4 * smooth(BITE + .5, BITE + 1.4, t)); glow("wolfeye", .20 + .9 * smooth(8.6, 9.6, t))


if __name__ == "__main__":
    fv.SHOTS, fv.DUR, fv.BITE, fv.build, fv.direct = SHOTS, SHOTS[-1][2], BITE, build, direct; fv.main()
