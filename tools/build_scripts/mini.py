import bpy, sys, re, math, bmesh
from mathutils import Matrix, Vector
S=sys.argv[-2]; C=sys.argv[-1]          # scratch folder, Green/Red/Blue
K=0.62                                    # overall size
arm=bpy.data.objects['NC2_Rig']; sc=bpy.context.scene
arm.data.pose_position='REST'; bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
inv=arm.matrix_world.inverted()
# ---------- chibi proportions (armature space, before the overall size) ----------
def pl(z,pts):                            # piecewise-linear height map
    for (a,b),(c,d) in zip(pts,pts[1:]):
        if z<=c or (c,d)==pts[-1]: return b+(z-a)*(d-b)/(c-a)
BODY=[(.0,-.027),(.15,.078),(.25,.148)]
LEG=[(.0,-.0155),(.025,.0),(.15,.078),(.3,.171)]
HEAD=[(.18,.086),(.255,.152),(.30,.2215),(.37,.302),(.47,.452)]
def warp(g,p):
    x,y,z=p
    if g in('Head','Jaw','Beard'):
        sx=1.55
        if g=='Beard': sx=1.3
        return Vector((x*sx, y*1.5, pl(z,HEAD)))*K
    if g.startswith('Leg'): return Vector((x*1.05,y*1.05,pl(z,LEG)))*K
    if 'Arm' in g: return Vector((x*1.02,y,pl(z,BODY)))*K
    return Vector((x*1.04,y*1.04,pl(z,BODY)))*K
def group(o):
    while o.parent and o.parent!=arm: o=o.parent
    return o.parent_bone if o.parent==arm else None
CAP={'NC_CardBody':5000,'NC_CardCrest':1200,'NC2_SideHair':12000,'NC2_Beard':7000,'NC2_Eye_L':2200,'NC2_Eye_R':2200,'NC2_Plume':1500}
FEATCOL={'Green':lambda c:('yellow',(.9,.64,.02)) if c[0]>.5 and c[2]<.3 else (('white',(.9,.89,.85)) if c[0]>.5 else ('black',(.03,.03,.03))),
 'Red':lambda c:('bright',(.48,.015,.012)) if c[0]>=.3 else (('mid',(.3,.012,.01)) if c[0]>=.2 else ('dark',(.16,.01,.01))),
 'Blue':lambda c:('bright',(.06,.2,.68)) if c[2]>=.7 else (('mid',(.04,.14,.5)) if c[2]>=.5 else ('dark',(.015,.04,.15)))}[C]
def flat(name,col,rough=.55):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; m.diffuse_color=(*col,1); return m
def jay():
    m=flat('Mini_JayBody',(1,1,1)); nt=m.node_tree
    if not any(n.type=='VERTEX_COLOR' for n in nt.nodes):
        n=nt.nodes.new('ShaderNodeVertexColor'); n.layer_name='JayCol'
        nt.links.new(n.outputs['Color'],next(b for b in nt.nodes if b.type=='BSDF_PRINCIPLED').inputs['Base Color'])
    return m
parts={}                                  # bone -> objects
tmpc=bpy.data.collections.new('Mini_'+C); sc.collection.children.link(tmpc)
def add(g,me,name):
    o=bpy.data.objects.new(name,me); tmpc.objects.link(o); parts.setdefault(g,[]).append(o); return o
def bake(o,g,name=None,mirror=False):
    ev=o.evaluated_get(dg)
    me=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=dg)
    if not me or not me.polygons: return
    if me.has_custom_normals:
        a=me.attributes.get('custom_normal')
        if a: me.attributes.remove(a)
    M=inv@o.matrix_world
    if len(me.materials)==0: me.materials.append(None)
    for i,m in enumerate(me.materials):
        if m and m.name in('NC_FeatherMat','NC_JayFeatherMat'):
            n,c=FEATCOL(o.color); me.materials[i]=flat('Mini_Feather_'+C+n,c)
        elif m and m.name=='NC_JayBodyMat': me.materials[i]=jay()
        elif m and m.name=='NC_CardBodyMat': me.materials[i]=flat('Mini_Bird_'+C,(.95,.68,.02) if C=='Green' else (.5,.02,.015))
    n=sum(len(p.vertices)-2 for p in me.polygons)
    cap=CAP.get(o.name) or max(min(n,140 if o.name.startswith('NC_Card') else 280 if 'Chest' in o.name else 500),int(n*.22))
    me.transform(M)
    if M.determinant()<0: me.flip_normals()
    if cap<n:
        t=bpy.data.objects.new('t',me); sc.collection.objects.link(t)
        w=t.modifiers.new('w','WELD'); w.merge_threshold=1e-6
        d=t.modifiers.new('d','DECIMATE'); d.ratio=cap/n
        d2=bpy.context.evaluated_depsgraph_get(); m2=bpy.data.meshes.new_from_object(t.evaluated_get(d2),preserve_all_data_layers=True,depsgraph=d2)
        bpy.data.objects.remove(t); me=m2
    for v in me.vertices:
        p=warp(g,v.co)
        if mirror: p.x=-p.x
        v.co=p
    if mirror: me.flip_normals()
    me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(38))
    for a in [a.name for a in me.attributes if a.name.startswith('.') is False and a.name not in('position','material_index','sharp_face','sharp_edge','JayCol')]:
        try: me.attributes.remove(me.attributes[a])
        except Exception: pass
    return add(('ForeArm_R' if g=='ForeArm_L' else 'UpperArm_R') if mirror else g,me,name or o.name)
old=[o for o in arm.children_recursive]
for o in old:
    if o.type not in('MESH','CURVE') or not o.visible_get(): continue
    g=group(o)
    if g is None or g in('UpperArm_R','ForeArm_R') or o.name.startswith(('NC2_ShirtDesign','NC2_PivotPin','NC_','NC2_Emblem')): continue   # right arm = mirrored left one, so nothing in the hand
    if o.name.startswith('NC2_ChestB'):
        so=bake(o,g,'Stripe_'+o.name); continue
    bake(o,g)
    if g in('UpperArm_L','ForeArm_L'): bake(o,g,o.name[:-2]+'_mR',True)
# ---------- a plain five-pointed gold star where the sunburst emblem was ----------
import numpy as np
eo=bpy.data.objects['NC2_EmblemStar']; em=eo.evaluated_get(dg).to_mesh(); EM=inv@eo.matrix_world
P=np.array([warp('Head',EM@v.co)[:] for v in em.vertices]); c=(P.min(0)+P.max(0))/2
w,V=np.linalg.eigh(np.cov((P-P.mean(0)).T)); n=Vector(V[:,0]); n=n if n.y<0 else -n
c=Vector(P.mean(0)); R=0.0125
up=(Vector((0,0,1))-n*n.z).normalized(); side=up.cross(n).normalized()
bm=bmesh.new()
def ring(depth): return [bm.verts.new(c+n*depth+(up*math.cos(k*math.pi/5)+side*math.sin(k*math.pi/5))*(R if k%2==0 else R*.46)) for k in range(10)]
back,front=ring(-.0022),ring(.0008); top=bm.verts.new(c+n*.0034)
for k in range(10):
    j=(k+1)%10; bm.faces.new((back[k],back[j],front[j],front[k])); bm.faces.new((front[k],front[j],top))
bm.faces.new(back); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
sm=bpy.data.meshes.new('SimpleStar'); bm.to_mesh(sm); bm.free(); sm.materials.append(bpy.data.materials['NC2_GoldGloss']); add('Head',sm,'SimpleStar')
print('STAR',c[:],n[:])
if C=='Green':                            # hand the stripes to the other two colours
    st=[o for o in parts['Spine'] if o.name.startswith('Stripe_')]
    bpy.data.libraries.write(S+r'\stripes.blend',set(st),fake_user=True)
else:
    with bpy.data.libraries.load(S+r'\stripes.blend') as (a,b): b.objects=[n for n in a.objects if n.startswith('Stripe_')]
    for o in b.objects:
        for i,m in enumerate(o.data.materials):    # use this file's own gold
            base=re.sub(r'\.\d+$','',m.name)
            if base in bpy.data.materials: o.data.materials[i]=bpy.data.materials[base]
        tmpc.objects.link(o); parts['Spine'].append(o)
# ---------- remove the full-size nutcracker ----------
for o in [o for o in bpy.data.objects if o!=arm and o.name not in tmpc.objects and o.type not in('CAMERA','LIGHT') and not o.name.endswith('Sweep')]:
    bpy.data.objects.remove(o)
# ---------- join per bone ----------
joined={}
for g,obs in parts.items():
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]
    if len(obs)>1: bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active; o.name=f'M{C}_{g}'; o.data.name=o.name; joined[g]=o
    me=o.data                             # merge repeated material slots
    seen={}; remap=[]; mats=[]
    for m in me.materials:
        if m not in seen: seen[m]=len(mats); mats.append(m)
        remap.append(seen[m])
    idx=[remap[p.material_index] for p in me.polygons]
    me.materials.clear()
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set('material_index',idx); me.update()
# ---------- rig ----------
for c in list(arm.users_collection): c.objects.unlink(arm)
tmpc.objects.link(arm); arm.name='Mini_'+C+'_Rig'; arm.location=(0,0,0); arm.hide_render=False
bpy.context.view_layer.update()
for o in bpy.context.selected_objects: o.select_set(False)
bpy.context.view_layer.objects.active=arm; arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for b in arm.data.edit_bones: b.use_connect=False
new={}
for b in arm.data.edit_bones:
    g=b.name if b.name!='Root' else None
    new[b.name]=(warp(g,b.head) if g else b.head.copy(), b.length*.6)
new['UpperArm_R']=(Vector((-new['UpperArm_L'][0].x,*new['UpperArm_L'][0].yz)),new['UpperArm_L'][1])
new['ForeArm_R']=(Vector((-new['ForeArm_L'][0].x,*new['ForeArm_L'][0].yz)),new['ForeArm_L'][1])
for b in arm.data.edit_bones:
    r=b.roll; d=(b.tail-b.head).normalized(); h,l=new[b.name]; b.head=h; b.tail=h+d*l; b.roll=r
bpy.ops.object.mode_set(mode='OBJECT')
arm.data.pose_position='REST'; bpy.context.view_layer.update()
for g,o in joined.items():
    o.parent=arm; o.parent_type='BONE'; o.parent_bone=g
    bn=arm.data.bones[g]
    o.matrix_parent_inverse=(bn.matrix_local@Matrix.Translation((0,bn.length,0))).inverted()
arm.data.pose_position='POSE'
# ---------- actions: right arm swings like the left, hip bob fits the shorter legs ----------
for a in bpy.data.actions:
    cb=a.layers[0].strips[0].channelbags[0]
    for f in list(cb.fcurves):
        if f.data_path.endswith('.location'):
            for k in f.keyframe_points:
                k.co.y*=K*.62; k.handle_left.y*=K*.62; k.handle_right.y*=K*.62
    walk=a.name.startswith('Walk')
    for bn in('UpperArm','ForeArm'):
        for f in list(cb.fcurves):
            if f'"{bn}_R"' in f.data_path: cb.fcurves.remove(f)
        for f in [f for f in cb.fcurves if f'"{bn}_L"' in f.data_path]:
            sg=1 if f.data_path.endswith('euler') and f.array_index==0 else (-1 if f.data_path.endswith('euler') else 1)
            n=cb.fcurves.new(f.data_path.replace('_L"','_R"'),index=f.array_index)
            for k in f.keyframe_points:
                t=k.co.x; v=f.evaluate((t-1+12)%24+1) if walk else k.co.y
                n.keyframe_points.insert(t,sg*v)
            n.update()
arm['mini_color']=C
print('MINI',C,{g:sum(len(p.vertices)-2 for p in o.data.polygons) for g,o in joined.items()},'mats',{g:len(o.data.materials) for g,o in joined.items()})
bpy.context.view_layer.update()
zs=[(o.matrix_world@Vector(c)) for o in joined.values() for c in o.bound_box]
print('SIZE',[round(min(v[i] for v in zs),4) for i in range(3)],[round(max(v[i] for v in zs),4) for i in range(3)])
FLAT=re.search(r'FLAT = (\{.*?\})',bpy.data.texts['NC2_export_godot'].as_string(),re.S).group(1)
print('FLAT',FLAT)
for t in list(bpy.data.texts): bpy.data.texts.remove(t)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=S+f'\\mini_{C}.blend')
