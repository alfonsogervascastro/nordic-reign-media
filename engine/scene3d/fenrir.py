"""Tyr and the giant Fenrir, second version (23 Dec 2026): same moment as John Bauer's picture, but with a real-looking wolf (wolf3d.py) that towers over the god.
python3 fenrir.py <out dir> [--size 720x1280] [--spp 24] [--frames 0]"""
import math, numpy as np
import fimbulvetr as fv, tyr as T, wolf3d as W
from fimbulvetr import bpy, D, Vector, Bag, smooth

S0, TURN, HAND = 4.7, math.radians(-40), (.93, 0, 1.95)                       # wolf scale (withers at 3.8 m); the pair turns towards the camera round the hand
AZ, EL = math.radians(-10.5), math.radians(20)
fv.SUN = np.array([math.sin(AZ) * math.cos(EL), math.cos(AZ) * math.cos(EL), math.sin(EL)])
HAIR = 1.0
_gz = T.gz
T.gz = lambda x, y: _gz(x, y) * (1 - .92 * np.exp(-(((x + 1.5) / 7) ** 4 + ((y - 1.2) / 5.5) ** 4)))                                          # trodden flat where they stand

def wolf(M):
    root = W.build(HAIR); m = W.to_world(W.A((.128, 0, -.047)))[0]; root.scale = (S0,) * 3; root.location = (HAND[0] - m[0] * S0, 0, HAND[2] - m[2] * S0 - .07); rb = Bag()
    for p in W.ribbon(np.random.default_rng(4)): rb.tube(p, .0022, 6)
    r = rb.make("ribbon", M["ribbon"]); r.parent = root; return root, None, None

def build():
    T.wolf = wolf; S = T.build(); sc = bpy.context.scene; stage = D.objects.new("stage", None); sc.collection.objects.link(stage); stage.location = (HAND[0], 0, 0); stage.rotation_euler[2] = TURN
    R, arm = S["arm"]; arm.rotation_euler[1] = .97; R.location[0] -= .02
    for o in (S["wolf"][0], R, arm): o.parent = stage; o.location[0] -= HAND[0]
    st = D.objects["stone"]; st.location = (2.6, 3.2, float(T.gz(np.array(2.6), np.array(3.2))) - .02)
    def area(name, col, e, pos, tgt, size): l = D.lights.new(name, "AREA"); l.color = col; l.energy = e; l.shape = "DISK"; l.size = size; o = D.objects.new(name, l); o.location = pos; o.rotation_euler = (Vector(pos) - Vector(tgt)).to_track_quat("Z", "Y").to_euler(); sc.collection.objects.link(o); o.visible_camera = False
    area("key", (1.0, .80, .60), 620, (6.5, -3.5, 4.5), (.2, .6, 2.0), 1.6); area("sky", (.60, .74, 1.0), 330, (-4.0, -6.5, 5.0), (-.6, 1.0, 2.2), 4.0); area("rim", (1.0, .70, .42), 1300, (-6.5, 7.0, 5.5), (-1.0, 1.8, 2.8), 1.5)
    return S

def direct(t, S):
    pos, tgt, fov, foc, fst, wind = np.array((1.85, -8.6, .80)), np.array((.22, .4, 2.55)), 45, 8.2, 5.6, (3.2, -.8, -1.3); cam = S["cam"]; cam.location = pos; cam.rotation_euler = Vector(tgt - pos).to_track_quat("-Z", "Y").to_euler(); cam.data.angle_y = math.radians(fov); cam.data.dof.focus_distance = foc; cam.data.dof.aperture_fstop = fst
    if t > .02: pos, tgt, fov, foc = np.array((2.35, -4.9, 1.70)), np.array((.62, 0, 2.30)), 33, 4.7; cam.location = pos; cam.rotation_euler = Vector(tgt - pos).to_track_quat("-Z", "Y").to_euler(); cam.data.angle_y = math.radians(fov); cam.data.dof.focus_distance = foc          # close view
    f = tgt - pos; f /= np.linalg.norm(f); S["shot"] = {"pos": pos.tolist(), "fwd": f.tolist(), "fov": fov, "focus": foc, "fstop": fst, "wind": wind}; S["sun"].energy = 3.4; S["moon"].energy = .42; S["fill"].energy = 40; D.materials["sun"].node_tree.nodes["sun"].inputs[1].default_value = 9.0
    for m, v in (("ribbon", .55), ("rune", 0.0)): D.materials[m].node_tree.nodes["glow"].inputs[1].default_value = v
    D.materials["wolfeye"].node_tree.nodes["glow"].inputs[1].default_value = .8

if __name__ == "__main__":
    import os; HAIR = float(os.environ.get("HAIR", 1)); fv.SHOTS, fv.DUR, fv.BITE, fv.build, fv.direct = [("still", 0.0, .1)], .1, 99.0, build, direct; fv.main()
