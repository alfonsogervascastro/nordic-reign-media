"""Geometry buffers of the Tyr/Fenrir scene: normal, position, hair direction, part id; no light and no hair, about 1.5 s a frame at 1080x1920.
Needs engine/scene3d (branch claude/project-thread-zkwxpo until it is merged) beside this folder.  python3 buffers.py <folder>"""
import sys, os, time, math
os.environ["HAIR"]="0.002"
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','scene3d'))
import numpy as np, fenrir as F, fimbulvetr as fv, wolfreal as W, tyrreal as Y, bpy
from mathutils import Vector
D=bpy.data
t0=time.time()
def setup():
    S=F.build(); sc=bpy.context.scene
    keep={}
    for o in list(sc.objects):
        if o.type in("LIGHT",): o.hide_render=True; continue
        if o.type=="CAMERA" or o.type=="EMPTY": continue
        r=o
        while r.parent and r.name not in("wolf","tyr"): r=r.parent
        ok=r.name in("wolf","tyr") and o.type=="MESH"
        o.hide_render=not ok
        if ok: keep[o.name]=o
    return S,sc,keep
def matfor(name,attr=None):
    m=D.materials.new("b_"+name); m.use_nodes=True; n=m.node_tree; n.nodes.clear()
    e=n.nodes.new("ShaderNodeEmission"); o=n.nodes.new("ShaderNodeOutputMaterial"); n.links.new(e.outputs[0],o.inputs[0])
    a=n.nodes.new("ShaderNodeAttribute"); a.attribute_name="buf"; n.links.new(a.outputs["Vector"],e.inputs[0]); return m
def run(jobs):
    S,sc,keep=setup(); print("parts",{k:len(o.data.vertices) for k,o in keep.items()}, "build",time.time()-t0,flush=True)
    ids={}
    for i,(k,o) in enumerate(keep.items()): o.pass_index=i+1; ids[k]=i+1; o.data.materials.clear(); o.data.materials.append(matfor(k))
    r=sc.render; r.engine="CYCLES"; c=sc.cycles; c.samples=1; c.use_denoising=False; c.use_adaptive_sampling=False; c.max_bounces=0; r.use_persistent_data=True; c.pixel_filter_type="BOX"; c.filter_width=.01
    vl=sc.view_layers[0]; vl.use_pass_normal=vl.use_pass_position=vl.use_pass_object_index=True
    r.film_transparent=True; r.image_settings.media_type="MULTI_LAYER_IMAGE"; r.image_settings.file_format="OPEN_EXR_MULTILAYER"; r.image_settings.color_depth="32"
    skin=[(o,P,w) for o,P,w in S["wolf"][1] if o.name=="wolfskin"][0]
    P=skin[1]; sel=P0idx(P)
    cam=S["cam"]; cam.data.dof.use_dof=False
    for out,t,w,h,pos,tgt,fov in jobs:
        t1=time.time(); S["pose"](t); r.resolution_x,r.resolution_y=w,h
        pull,bite,jaw,peak,hd,lean,br=F.state(t)
        A=np.array; f=sel[1]; q=W.deform(P+f*.004,skin[2],jaw,peak,hd)-W.deform(P,skin[2],jaw,peak,hd)
        bpy.context.view_layer.update()
        q=q@np.array(skin[0].matrix_world)[:3,:3].T; q/=(np.linalg.norm(q,axis=1,keepdims=True)+1e-9)*(1+sel[2][:,None])
        at=skin[0].data.attributes.get("buf") or skin[0].data.attributes.new("buf","FLOAT_VECTOR","POINT"); at.data.foreach_set("vector",q.reshape(-1).astype(np.float32))
        cam.location=pos; cam.rotation_euler=(Vector(pos)-Vector(tgt)).to_track_quat("Z","Y").to_euler(); cam.data.angle_y=math.radians(fov)
        bpy.context.view_layer.update()
        r.filepath=out+".exr"; bpy.ops.render.render(write_still=True); np.savez(out+"_cam.npz",M=np.array(cam.matrix_world),fov=fov,ids=np.array(list(ids.items()),dtype=object).astype(str)); print(out,"frame s",time.time()-t1,flush=True)
def P0idx(P):
    fl=W.LAB[W.F0[:,0]]; f=W.F0[fl==W.SKIN]; vn=np.zeros_like(W.P0); Q=W.P0; fn=np.cross(Q[f[:,1]]-Q[f[:,0]],Q[f[:,2]]-Q[f[:,0]])
    for j in range(3): np.add.at(vn,f[:,j],fn)
    vn=W.unit(vn); u=np.unique(f); fw,L,ear=W.flow(P,vn[u]); n=vn[u]; fw=fw-n*(fw*n).sum(1,keepdims=True); 
    vc=np.zeros((len(Q),3)); cnt=np.zeros(len(Q)); np.add.at(vc,W.F0.ravel(),W.lum(W.UV).reshape(-1,3)); np.add.at(cnt,W.F0.ravel(),1); vc/=np.maximum(cnt,1)[:,None]
    wet=np.clip(1.6-vc.max(1)/.16,0,1)*(Q[:,0]>1.08); return u,W.unit(fw),wet[u]
if __name__=="__main__":
    st=F.state; F.state=lambda t:(lambda q:(q[0],q[1],q[2]+7,q[3]-3.5,q[4]-3)+tuple(q[5:]))(st(t))      # jaw a little more open, head a little higher
    out=os.path.abspath(sys.argv[1]); os.makedirs(out,exist_ok=True)
    run([(out+"/A",5.0,1080,1920,(1.95,-5.9,.35),(.36,.3,2.42),56),                                            # ink and embers
         (out+"/P",5.0,1080,1920,(2.685,-8.85,-.071),(.27,0,2.72),48)])                                        # stone
