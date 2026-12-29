"""Save the three evolveduk conifers as one .blend (origin at the foot, 1 unit tall)."""
import bpy, numpy as np, addon_utils, sys
bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable("io_scene_gltf2"); keep=[]
for name,f in (("fir","3f39aa54"),("spruce","a50a5df3"),("pine","d45218a3")):
    old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f"/home/user/w/obj/{f}.glb"); bpy.context.view_layer.update()
    ob=[o for o in bpy.data.objects if o not in old and o.type=="MESH" and not o.name.startswith("Icosphere")]
    Z=np.array([o.matrix_world@v.co for o in ob for v in o.data.vertices]); h=np.ptp(Z[:,2]); foot=Z[Z[:,2]<Z[:,2].min()+.03*h].mean(0); foot[2]=Z[:,2].min()
    for o in ob:
        M=np.array(o.matrix_world); V=np.array([v.co for v in o.data.vertices])@M[:3,:3].T+M[:3,3]; o.data.vertices.foreach_set("co",((V-foot)/h).astype(np.float32).ravel()); o.parent=None; o.matrix_world=np.eye(4).tolist()
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in ob]; bpy.context.view_layer.objects.active=ob[0]
    if len(ob)>1: bpy.ops.object.join()
    ob[0].name=ob[0].data.name=name; keep.append(ob[0].data)
for i in bpy.data.images:
    if max(i.size)>1024: i.scale(i.size[0]*1024//max(i.size),i.size[1]*1024//max(i.size))
    if i.size[0]: i.pack()
bpy.data.libraries.write(sys.argv[1],set(keep),compress=True)
