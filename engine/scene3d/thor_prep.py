"""Makes assets/thor_arms.npz and its textures: "FP Arms" by DJMaesen (CC BY 4.0) closed round a rope.
python3 thor_prep.py <8416c380....glb>      Each hand is stored with the rope axis on +x (thumb side), the grip at the origin and the fingers' side of the forearm on +y."""
import sys, os, numpy as np, bpy, addon_utils
from mathutils import Matrix, Vector
A = np.array; unit = lambda v: v / np.linalg.norm(v); HERE = os.path.dirname(os.path.abspath(__file__)) + "/assets/"
bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable("io_scene_gltf2"); bpy.ops.import_scene.gltf(filepath=sys.argv[1]); bpy.context.view_layer.update()
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE"); ob = bpy.data.objects["Object_55"]; pb = {b.name.rsplit("_", 1)[0]: b for b in arm.pose.bones}; W = arm.matrix_world
head = lambda n: A(W @ pb[n].head)
def turn(n, axis, deg):
    """Turns a bone, with everything that hangs from it, round a world axis through its own head."""
    b = pb[n]; h = W @ b.head; R = Matrix.Translation(h) @ Matrix.Rotation(np.radians(deg), 4, Vector(axis)) @ Matrix.Translation(-h); b.matrix = W.inverted() @ R @ W @ b.matrix; bpy.context.view_layer.update()
out = {}
for s, k in (("L", 1), ("R", -1)):
    f = unit(head(s + "_middle1") - head(s + "_wrist")); c = head(s + "_point1") - head(s + "_pink1"); c = unit(c - f * (c @ f)); n = unit(np.cross(c, f)) * k                 # n: out of the palm
    turn(s + "_wrist", n * k, 36)                                                       # the wrist gives way towards the little finger
    f = unit(head(s + "_middle1") - head(s + "_wrist")); c = head(s + "_point1") - head(s + "_pink1"); c = unit(c - f * (c @ f))
    for fi, bends in (("point", (34, 30, 20)), ("middle", (32, 30, 18)), ("ring", (30, 28, 14)), ("pink", (30, 28, 14))):
        for j, d in enumerate(bends): turn(f"{s}_{fi}{j + 1}", -c * k, d * 1.4)
    turn(s + "_thumb1", c * k, 14); turn(s + "_thumb2", c * k, 34); turn(s + "_thumb3", c * k, 34)
    g = np.mean([head(f"{s}_{q}") for q in ("point1", "pink1", "point3", "pink3")], 0); out[s] = (c, f, g)
dg = bpy.context.evaluated_depsgraph_get(); me = ob.evaluated_get(dg).to_mesh(); M = ob.matrix_world; V = A([M @ v.co for v in me.vertices]); me.calc_loop_triangles(); F = A([t.vertices[:] for t in me.loop_triangles]); uv = A([d.uv[:] for d in me.uv_layers[0].data]); UV = A([[uv[l] for l in t.loops] for t in me.loop_triangles]); data = {}
for s, k in (("L", 1), ("R", -1)):
    c, f, g = out[s]; B = np.stack([c, f, np.cross(c, f)]); fs = F[(V[F[:, 0], 0] * k) > 0]; u, i = np.unique(fs, return_inverse=True); data[s + "P"] = ((V[u] - g) @ B.T).astype(np.float32); data[s + "F"] = i.reshape(-1, 3).astype(np.int32); data[s + "uv"] = UV[(V[F[:, 0], 0] * k) > 0].astype(np.float32); data[s + "elbow"] = B @ (head(s + "_elbow") - g); print(s, "elbow", data[s + "elbow"].round(3), "verts", len(u))
np.savez_compressed(HERE + "thor_arms.npz", **data)
for l in ob.data.materials[0].node_tree.links:
    if l.from_node.type == "TEX_IMAGE": print(l.from_node.image.name, l.to_node.type, l.to_socket.name)
for im, n in zip([bpy.data.images[f"Image_{i}"] for i in range(3)], ("color", "rough", "normal")): im.filepath_raw = HERE + f"thor_arms_{n}.jpg"; im.file_format = "JPEG"; im.save()
