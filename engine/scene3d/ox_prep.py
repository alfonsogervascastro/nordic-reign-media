"""Makes assets/ox_head.npz: "Bull Head Sculpt" by FushiNoRyuu (CC BY 4.0), without the nose ring and cut at the neck. python3 ox_prep.py <7e90085a....glb>"""
import sys, os, numpy as np, bpy, addon_utils
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable("io_scene_gltf2"); bpy.ops.import_scene.gltf(filepath=sys.argv[1]); bpy.context.view_layer.update(); P, F, n = [], [], 0
for o in bpy.data.objects:
    if o.type != "MESH" or o.name.startswith("Icosphere"): continue
    m = o.data; m.calc_loop_triangles(); M = np.array(o.matrix_world); V = np.array([v.co[:] for v in m.vertices]) @ M[:3, :3].T + M[:3, 3]; P.append(V); F.append(np.array([t.vertices[:] for t in m.loop_triangles]) + n); n += len(V)
P, F = np.concatenate(P), np.concatenate(F); q, i = np.unique((P * 1e4).round().astype(int), axis=0, return_inverse=True); P, F = q / 1e4, i.reshape(-1)[F]
_, lab = connected_components(coo_matrix((np.ones(len(F) * 2), (np.r_[F[:, 0], F[:, 1]], np.r_[F[:, 1], F[:, 2]])), (len(P), len(P))))
for l in range(lab.max() + 1): v = P[lab == l]; print(l, len(v), v.min(0).round(2), v.max(0).round(2))
import bmesh
ok = lab != np.argmax([((lab == l).sum() == 528) for l in range(lab.max() + 1)]); f = F[ok[F].all(1)]; bm = bmesh.new(); vs = [bm.verts.new(p) for p in P]; bm.verts.ensure_lookup_table()
for t in f:
    try: bm.faces.new([vs[i] for i in t])
    except ValueError: pass
g = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, .95, 0), plane_no=(0, 1, -.35), clear_outer=True); cut = [e for e in g["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]; cap = bmesh.ops.triangle_fill(bm, edges=cut, use_beauty=True); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS"); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.verts.index_update(); P = np.array([v.co[:] for v in bm.verts]); F = np.array([[v.index for v in t.verts] for t in bm.faces]); lab = np.zeros(len(P), int); print("cut", len(cut), P.shape, F.shape)
np.savez_compressed(os.path.dirname(os.path.abspath(__file__)) + "/assets/ox_head.npz", P=P.astype(np.float32), F=F.astype(np.int32), lab=lab.astype(np.int16))
