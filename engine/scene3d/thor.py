"""Jormungandr as Thor sees it for the first time, on the fishing trip with Hymir (Hymiskvida, Gylfaginning 48). 24 Dec 2026.
The sea, the sky and the serpent of leviathan.py from a small boat, through Thor's eyes: his hands on the line, Mjollnir on the thwart, Hymir at the bow.
Hands: "FP Arms" by DJMaesen (CC BY 4.0), see thor_prep.py. Serpent: "elder dragon" by eon. Hymir: "Viking" by lantra. All CC BY 4.0, see assets/CREDITS*.md.
python3 thor.py <out dir> [--size 540x960] [--spp 9] [--frames 0,40 | --range a:b:step]     then leviathan_film.py <out dir> <out.mp4> --thor"""
import math, numpy as np
import leviathan as L
from leviathan import A, D, Bag, NT, Vector, Y, bpy, mesh, smooth, bsdf, DUR, RISE, LOOM, HERE
from mathutils import Matrix, Quaternion

L.EYE = A((0, 0, 2.0)); K = .56; HEAD = math.radians(97); SEAT = A((-2.5, .10, 1.62)); TUGS = ((2.2, .75), (3.6, 1.0), (4.6, .8))          # K: size of the boat; HEAD: where the bow points; SEAT: Thor's eyes in the boat, metres
unit = lambda v: v / np.linalg.norm(v)
RIM = A((-.05, -1.32, .84))                                                     # where the line crosses the gunwale


def leather(name, dark):
    """The glove and sleeve texture, darker and browner, inside the fog of the scene."""
    def build(q):
        def tex(n, cs): i = D.images.load(HERE + f"/assets/thor_arms_{n}.jpg", check_existing=True); i.colorspace_settings.name = cs; t = q.n("ShaderNodeTexImage"); t.image = i; return t
        s = q.n("ShaderNodeSeparateXYZ", {0: q.n("ShaderNodeRGBToBW", {0: tex("color", "sRGB").outputs[0]}).outputs[0]}).outputs[0]; col = q.mix(q.ramp(s, .015, .16), (.016, .010, .007, 1), (.150, .085, .048, 1))
        n = q.n("ShaderNodeNormalMap", {"Color": tex("normal", "Non-Color").outputs[0], "Strength": 1.2}).outputs[0]; return q.n("ShaderNodeBsdfPrincipled", {"Base Color": col, "Roughness": .48, "Normal": n}).outputs[0]
    return L.mat(name, build)


def hammer(M):
    """Short handle and a head with the outline of the Viking Age pendants."""
    b = Bag(); out = A([(-.17, .02), (-.17, .085), (-.06, .125), (0, .15), (.06, .125), (.17, .085), (.17, .02), (.10, 0), (-.10, 0)]); n = len(out)
    rows = [np.c_[out[:, 0] * k, np.full(n, y), .075 + (out[:, 1] - .075) * k] for y, k in ((-.062, .86), (-.048, 1), (.048, 1), (.062, .86))]; b.add(np.concatenate(rows), [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(3) for j in range(n)] + [list(range(n))[::-1], list(range(3 * n, 4 * n))])
    head = b.make("mjollnir", M["steel"], smooth_=False); b = Bag(); b.tube([(0, 0, .02), (0, 0, -.30)], .021, 12); h = b.make("haft", M["carved"]); b = Bag()
    for z in np.arange(-.10, -.29, -.016): b.tube([(.0235 * math.cos(a), .0235 * math.sin(a), z + .008 * a / 6.28) for a in np.linspace(0, 6.4, 14)], .006, 6)
    w = b.make("wrap", M["cord"]); b = Bag(); b.tube([(.03 * math.cos(a), 0, -.325 + .03 * math.sin(a)) for a in np.linspace(0, 6.3, 18)], .007, 6, side=(0, 1, 0)); r = b.make("ring", M["steel"]); root = D.objects.new("hammer", None); bpy.context.scene.collection.objects.link(root)
    for o in (head, h, w, r): o.parent = root
    return root


def arms(M):
    z = np.load(HERE + "/assets/thor_arms.npz"); out = {}
    for s in "LR":
        P = z[s + "P"].astype(float); o = mesh("arm" + s, P, z[s + "F"].tolist(), M["leather"]); o.data.uv_layers.new(name="uv").data.foreach_set("uv", z[s + "uv"].reshape(-1)); e = z[s + "elbow"]; b = Bag(); ax = unit(e - A((0, -.10, 0)))
        for d, r in ((.115, .0075), (.133, .0055)):                               # two silver rings on the forearm, fitted to the sleeve
            c = A((0, -.10, 0)) + ax * d; q = P[np.abs((P - c) @ ax) < .012]; q = q[np.linalg.norm(q - c, axis=1) < .14]; c = q.mean(0); u = unit(np.cross(ax, (0, 0, 1.0))); v = np.cross(ax, u); an = np.arctan2((q - c) @ v, (q - c) @ u); rr = np.linalg.norm(q - c, axis=1); t = np.linspace(-np.pi, np.pi, 41); rad = np.array([rr[np.abs((an - k + np.pi) % (2 * np.pi) - np.pi) < .45].max() for k in t]) + .003; b.tube(c + rad[:, None] * (np.cos(t)[:, None] * u + np.sin(t)[:, None] * v), r, 8, side=tuple(ax))
        g = b.make("ring" + s, M["silver"]); g.parent = o; out[s] = (o, e)
    return out


_build, _pose = L.build, L.pose
def build():
    S = _build(); M = S["M"]; sc = bpy.context.scene
    for o in list(S["ship"].children_recursive): D.objects.remove(o)
    M["leather"] = leather("leather", 1); M["steel"] = L.mat("steel", lambda q: bsdf(q, (.30, .31, .32, 1), .34, q.noise(30, 5), .25, .004, Metallic=1.0)); M["silver"] = L.mat("silver", lambda q: bsdf(q, (.62, .60, .56, 1), .24, Metallic=1.0)); M["cord"] = L.mat("cord", lambda q: bsdf(q, (.05, .028, .016, 1), .8))
    def rope(q):
        u = q.n("ShaderNodeAttribute"); u.attribute_name = "twist"; h = q.m("SINE", u.outputs[2]); return bsdf(q, q.mix(q.ramp(h, -1, .6), (.045, .032, .020, 1), (.26, .20, .13, 1)), .8, h, .8, .004)
    M["rope"] = L.mat("rope", rope)
    r = S["mine"]; r.scale = (K,) * 3
    for o in list(r.children):
        if o.name.startswith(("shield", "iron", "planks")): D.objects.remove(o)
    beam = lambda x: 2.45 * max(0, 1 - abs(x / 11) ** 2.7) ** .8; b = Bag()
    for i, y in enumerate(np.linspace(-1.35, 1.35, 9)): b.box((0, y, .02 + .10 * abs(y) ** 1.5), (15.5 - 2.4 * abs(y) ** 1.6, .31, .07))        # floor boards along the keel
    for x in (-7.0, -1.2, 3.2, 6.6): b.box((x, 0, .74), (.62, 2 * beam(x) * .93, .10))                                       # thwarts
    for x in np.arange(-8.4, 8.5, 1.4):                                          # ribs
        t = np.linspace(-1, 1, 17); w = beam(x) * .955; b.tube([(x, w * math.sin(q * 1.5708), 1.15 + 2.55 * abs(x / 11) ** 3.2 - (1.25 + 1.0 * abs(x / 11) ** 3.2) * max(0.0, math.cos(q * 1.5708)) ** .8) for q in t], .07, 6)
    for s in (-1, 1): b.tube([(-3.4, s * .95, .86), (4.6, s * 1.55, .92)], .055, 8); b.box((5.3, s * 1.62, .93), (1.7, .30, .05), rot=s * .075)       # oars shipped inboard
    o = b.make("thwarts", M["hull"], smooth_=False); o.parent = r
    h = hammer(M); h.parent = r; h.scale = (1.25 / K,) * 3; h.location = (-1.25, .52, .80 + .062 * 1.25 / K); h.rotation_euler = (math.radians(90), 0, math.radians(24)); S["hammer"] = h
    S["arms"] = arms(M); n, k = 400, 10; S["line"] = mesh("line", np.zeros((n * k, 3)), L.gridfaces(n, k, True), M["rope"]); S["line"].data.attributes.new("twist", "FLOAT", "POINT"); S["nk"] = (n, k)
    P = S["beast"][1]; S["mouth"] = int(np.argmin(P[:, 1]))                         # the tip of the snout
    near = S["sea"].copy(); c = np.empty(len(near.vertices) * 3, np.float32); S["sea"].vertices.foreach_get("co", c); c = c.reshape(-1, 3); S["near"] = near
    for o in sc.objects:
        if o.name.startswith("sea"):
            lo, hi = c.min(0)[:2] + A(o.location)[:2], c.max(0)[:2] + A(o.location)[:2]
            if (lo < -4).all() and (hi > 9).all() and np.abs((lo + hi) / 2).max() < 46: o.data = near; S["tile"] = A(o.location)
    next(n for n in D.materials["mantle_"].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.050, .060, .066, 1)       # Hymir in grey: red would read as Thor
    m = S["man"]["root"]; m.scale = (1.12 / K,) * 3
    l = D.lights.new("fill", "AREA"); l.color = (.80, .92, 1.0); l.energy = 7; l.size = 1.6; o = D.objects.new("fill", l); sc.collection.objects.link(o); S["fill"] = o; return S


def tug(t): return sum(a * float(smooth(0, .10, t - s) * (1 - smooth(.18, .85, t - s))) for s, a in TUGS)


def pose(t, S):
    _pose(t, S); cam = S["cam"]; tg = tug(t); pull = float(smooth(3.4, 5.0, t)); rock = 1 + 1.6 * float(smooth(RISE + .5, RISE + 2.5, t))
    # the boat rides the swell; the sea is flattened under it
    c = np.empty(len(S["sea"].vertices) * 3, np.float32); S["sea"].vertices.foreach_get("co", c); c = c.reshape(-1, 3); w = c + S["tile"]; R0 = Matrix.Rotation(HEAD, 3, "Z"); ax = A(R0 @ Vector((1, 0, 0))); sd = A(R0 @ Vector((0, 1, 0))); mid = -SEAT[0] * ax - SEAT[1] * sd; q = w - mid; u, v = q @ ax, q @ sd; rr = np.hypot(u / 1.6, v); lift = .55 * float(np.mean(w[rr < 3.5, 2])); lift = float(np.clip(lift, -.7, .7))
    near = w.copy(); damp = smooth(2.0, 12.0, rr); near[:, 2] = near[:, 2] * damp + (lift - .10 + .35 * (near[:, 2] - lift)) * (1 - damp); hull = np.abs(v) < 1.30 * np.maximum(0, 1 - np.abs(u / 6.1) ** 2.7) ** .8 + .05; near[:, 2] = np.where(hull & (np.abs(u) < 6.0), lift - .75, near[:, 2]); S["near"].vertices.foreach_set("co", (near - S["tile"]).reshape(-1).astype(np.float32)); S["near"].update()
    roll = 1.7 * math.sin(t * 1.05 + .5) * rock - 3.2 * pull - 2.6 * tg; pitch = 1.6 * math.sin(t * 1.35 + 1.3) * rock + .8 * tg; b = S["mine"]; b.rotation_euler = (math.radians(-roll), math.radians(pitch), HEAD); R = b.rotation_euler.to_matrix(); b.location = (*mid[:2], lift + .04); eye = A(R @ Vector(SEAT)) + A(b.location); B = lambda p: A(R @ Vector(p)) + A(b.location)
    # Hymir: stands at the bow, shrinks back with an arm before his face when it comes up
    m = S["man"]; f = float(smooth(5.0, 6.6, t)); r = m["root"]; r.location = (6.0 - .9 * f, -.10, .12); r.rotation_euler = (0, math.radians(7 * f + 1.2 * math.sin(t * 1.35)), math.radians(180 + 10 * f)); Y.move(m, A((.04, .33, .88)) * (1 - f) + A((-.34, .16, 1.72)) * f, 10 + 14 * f, t=t)
    # line and hands
    ob, _ = S["beast"]; me = ob.data.vertices[S["mouth"]].co; mouth = A(ob.location) + L.SC * A(me); rim = B(RIM); s0 = rim + (mouth - rim) * 0; back = B((SEAT[0] + .52 + .10 * tg + .07 * pull, SEAT[1] - .07 - .05 * pull, SEAT[2] - .60 + .02 * math.sin(t * 1.9))); d = unit(rim - back); gR, gL = back, back + d * (.27 + .02 * tg); up = A((0, 0, 1.0)); side = A(R @ Vector((0, 1, 0)))
    for s, g, e in (("R", gR, -.55 * side - .85 * up), ("L", gL, .95 * side - .55 * up)):
        o, _ = S["arms"][s]; e = unit(e - d * (e @ d)); o.matrix_world = Matrix(np.r_[np.c_[np.stack([d, -e, np.cross(d, -e)], 1), g], [[0, 0, 0, 1]]].tolist())
    n, k = S["nk"]; tail = [B((SEAT[0] + .15, SEAT[1] - .45, .20)), B((SEAT[0] + .12, SEAT[1] - .36, .62)), gR - d * .16 - up * .05, gR - d * .05]; a = np.concatenate([np.interp(np.linspace(0, 3, 60)[:, None] * [1, 1, 1], range(4), range(4)) * 0 + np.stack([np.interp(np.linspace(0, 3, 60), range(4), A(tail)[:, i]) for i in range(3)], -1)]); far = np.linspace(0, 1, 240) ** 3; dist = np.linalg.norm(mouth - rim); sag = (1 - float(smooth(3.2, 5.5, t))) * 1.0 + .012 * dist * (1 + .3 * math.sin(t * 11)) * float(smooth(4, 6, t)); out = rim + (mouth - rim) * far[:, None]; out[:, 2] -= sag * 4 * far * (1 - far); out += .02 * tg * np.sin(far[:, None] * 160 + t * 60) * side * (1 - far[:, None])
    mids = gR + (rim - gR) * np.linspace(0, 1, 100)[:, None]; path = np.concatenate([a, mids, out]); ln = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]; rad = np.maximum(.0125, .0008 * np.linalg.norm(path - eye, axis=1)); T = np.gradient(path, axis=0) + 1e-9; T /= np.linalg.norm(T, axis=1)[:, None]; X = np.cross(T, (.3, .2, .93)); X /= np.linalg.norm(X, axis=1)[:, None]; Z = np.cross(T, X); th = np.linspace(0, 2 * np.pi, k, endpoint=False); V = path[:, None] + rad[:, None, None] * (np.cos(th)[None, :, None] * X[:, None] + np.sin(th)[None, :, None] * Z[:, None])
    ld = S["line"].data; ld.vertices.foreach_set("co", V.reshape(-1).astype(np.float32)); ld.attributes["twist"].data.foreach_set("value", (ln[:, None] * 190 + th[None] * 3).reshape(-1).astype(np.float32)); ld.update()
    # his eyes: down on the line first, then along it, then up
    late = t - .20; look = np.interp(late, [.7, 1.9, 2.4, 3.5, 4.5, 5.7, 7.2, LOOM, 11.2, DUR], [-22, -20.5, -14, -7.5, 2.5, 13.5, 21.5, 25.5, 27.5, 27.0]); pan = np.interp(late, [0, 2.2, 3.4, 6, DUR], [-1.5, 0, 4.5, 4.4, 3.8]); sh = .8 + 1.5 * smooth(4, 5.5, t) * (1 - .4 * smooth(8, 9.5, t)); q = L.hand(t, sh); jolt = 2.4 * tg
    cam.location = eye + A((.02 * q[0], .06 * tg, .015 * q[2] - .03 * tg)); az, el = math.radians(pan + q[0] * .75), math.radians(look + q[1] * .75 - jolt); v = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))); cam.rotation_euler = ((-v).to_track_quat("Z", "Y") @ Quaternion((0, 0, 1), math.radians(-roll * .5 + q[2] * .7))).to_euler(); cam.data.angle_y = math.radians(60)
    S["fill"].location = eye + A((-1.2, -.3, 1.3)); S["fill"].rotation_euler = Vector(S["fill"].location - Vector(gL)).to_track_quat("Z", "Y").to_euler(); S["torch"].energy = 0


if __name__ == "__main__": L.build, L.pose = build, pose; L.main()
