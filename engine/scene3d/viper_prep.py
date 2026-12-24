"""Makes viper.npz and its textures (assets/viper_ffish*) from the scan of the pit viper, 6c0a89fd....glb in the current folder."""
import bpy,numpy as np,addon_utils
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable("io_scene_gltf2"); addon_utils.enable("cycles"); bpy.ops.import_scene.gltf(filepath="6c0a89fd.glb"); bpy.context.view_layer.update(); P=[];U=[];F=[];K=[];n=0
for o in bpy.data.objects:
    if o.type!="MESH" or len(o.data.vertices)<1000: continue
    m=o.data; c=np.empty(len(m.vertices)*3); m.vertices.foreach_get("co",c); M=np.array(o.matrix_world); V=c.reshape(-1,3)@M[:3,:3].T+M[:3,3]; m.calc_loop_triangles(); t=np.empty(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get("vertices",t); l=np.empty(len(t),int); m.loop_triangles.foreach_get("loops",l); uv=np.empty(len(m.loops)*2); m.uv_layers[0].data.foreach_get("uv",uv); uv=uv.reshape(-1,2)[l].reshape(-1,3,2); t=t.reshape(-1,3); k=(V[t][:,:,0].min(1)<-1.5); P.append(V); F.append(t[k]+n); U.append(uv[k]); K.append(np.full(k.sum(),int(o.data.materials[0].name[-1]))); n+=len(V)
P=np.concatenate(P);F=np.concatenate(F);U=np.concatenate(U);K=np.concatenate(K); q,i=np.unique((P*1e4).round().astype(int),axis=0,return_inverse=True); F=i.reshape(-1)[F]; P=q/1e4; u,j=np.unique(F,return_inverse=True); P=P[u];F=j.reshape(-1,3); print("V",P.shape,F.shape,P.min(0),P.max(0),np.bincount(K))
np.savez_compressed("viper.npz",P=P.astype(np.float32),F=F.astype(np.int32),uv=U.astype(np.float32),k=K.astype(np.uint8))
for m in bpy.data.materials:
    if m.node_tree:
        for nd in m.node_tree.nodes:
            if nd.type=="TEX_IMAGE": print("T",m.name,nd.image.name,nd.image.size[:]); 
            if nd.type=="TEX_IMAGE" and "tex" in m.name: nd.image.filepath_raw=f"/home/user/w/obj/viper_{m.name[-1]}.png"; nd.image.file_format="PNG"; nd.image.save()
