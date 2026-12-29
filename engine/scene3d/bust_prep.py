"""Prepares "Dragon" by jimzorb (CC BY 4.0, Objaverse 56fe4455) for sight.py: horns off, welded, fewer faces.   python3 bust_prep.py <glb> <out.npz>"""
import bpy, sys, numpy as np, addon_utils
bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable("io_scene_gltf2"); bpy.ops.import_scene.gltf(filepath=sys.argv[1]); bpy.context.view_layer.update(); out = {}
for tag, m, ratio in (("P", "material_0", .32), ("eyeR", "material_4", 1), ("eyeL", "material_3", 1)):
    obs = [o for o in bpy.context.scene.objects if o.type == "MESH" and o.data.materials and o.data.materials[0].name == m]; bpy.ops.object.select_all(action="DESELECT")
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    if len(obs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; bpy.ops.object.transform_apply(); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.remove_doubles(threshold=1e-6); bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.object.mode_set(mode="OBJECT")
    if ratio < 1: d = o.modifiers.new("d", "DECIMATE"); d.ratio = ratio; bpy.ops.object.modifier_apply(modifier="d")
    v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); f = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get("vertex_index", f); v = (np.c_[v.reshape(-1, 3), np.ones(len(v) // 3)] @ np.array(o.matrix_world).T)[:, :3]; print(tag, len(v), len(f) // 3, v.min(0), v.max(0)); out[tag] = v.astype(np.float32); out[tag + "F"] = f.reshape(-1, 3)
np.savez_compressed(sys.argv[2], **out)
