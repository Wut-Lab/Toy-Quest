# Tin, who mends clocks in Minute City: a red denizen with a blue hat, blue sleeves and blue trousers, a magnifying glass on a strap round the hat and a pocket watch.
# blender -b --factory-startup --python tin.py            -> assets\models\tin.glb; set NC_OUT to a folder for pictures
import sys, os, random
SP = r'C:\BlenderAndAI\tools\build_scripts'
exec(open(SP+r'\weapons.py').read().split('# ------------------------------------------------ SWORD')[0])
from mathutils.bvhtree import BVHTree
T3 = Matrix.Translation; R3 = Matrix.Rotation; rnd = random.Random(9)
bpy.ops.import_scene.gltf(filepath=OUT+r'\assets\models\slim\nutcracker_mini_red.glb')
arm = next(o for o in S.objects if o.type == 'ARMATURE'); arm.data.pose_position = 'REST'; bpy.context.view_layer.update()
for o in [o for o in bpy.data.objects if o.name.startswith('Icosphere')]: bpy.data.objects.remove(o)
P = {o.name.split('_', 1)[1]: o for o in S.objects if o.type == 'MESH'}
for m in list(bpy.data.materials): m.name = m.name.split('.')[0]
def onto(part, objs):                                                    # they become part of that piece of the figure
    o = P[part]
    with bpy.context.temp_override(active_object=o, object=o, selected_objects=[o]+objs, selected_editable_objects=[o]+objs): bpy.ops.object.join()
def tree(parts):
    vs, fs = [], []
    for k in parts: o = P[k]; b = len(vs); vs += [o.matrix_world @ v.co for v in o.data.vertices]; fs += [[b+i for i in f.vertices] for f in o.data.polygons]
    return BVHTree.FromPolygons(vs, fs)
def cord(pts, r, m, seg=6):
    pts = [Vector(p) for p in pts]; o = []
    for i, p in enumerate(pts): t = (pts[min(len(pts)-1, i+1)]-pts[max(0, i-1)]).normalized(); u = t.cross(Vector((0, 0, 1))); u = u.normalized() if u.length > 1e-3 else Vector((1, 0, 0)); v = u.cross(t); o.append([p+u*r*cos(2*pi*k/seg)+v*r*sin(2*pi*k/seg) for k in range(seg)])
    return obj('cord', rings(o), m, 60)
# ---- red and blue
def shiny(name, col, like):                                              # the same finish in another colour
    m = next(q for q in bpy.data.materials if q.name == like).copy(); m.name = name; next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (*col, 1); return m
COAT, LEGS, HAT, FEATHER = shiny('TinBlue', (.022, .085, .40), 'NC2_JacketRed'), shiny('TinBlueLacquer', (.020, .075, .36), 'NC2_RedLacquer'), shiny('TinHat', (.018, .065, .33), 'NC2_HatBlack'), shiny('TinPlume', (.55, .02, .025), 'NC2_Plume')
for part_, old, new in (('ForeArm_L', 'NC2_JacketRed', COAT), ('ForeArm_R', 'NC2_JacketRed', COAT), ('Hips', 'NC2_JacketRed', COAT), ('Leg_L', 'NC2_RedLacquer', LEGS), ('Leg_R', 'NC2_RedLacquer', LEGS), ('Head', 'NC2_HatBlack', HAT), ('Head', 'NC2_Plume', FEATHER)):
    for s in P[part_].material_slots:
        if s.material.name == old: s.material = new
# ---- the magnifying glass: a brass ring with a lens, on a leather strap round the hat, a little to one side
STRAP, BRASS_, LENS = mat('TinStrap', (.10, .040, .015), 0, .6), mat('TinBrass', (.80, .50, .16), 1, .25), mat('TinLens', (.55, .78, .86), 0, .05)
def reach(tr, a, z, y0=-.0005):
    d = Vector((sin(a), -cos(a), 0)); hit = tr.ray_cast(Vector((0, y0, z))+d*.2, -d); return .2-hit[3] if hit[0] else 0
HD, SP_ = tree(('Head',)), tree(('Spine',)); ZH = .1535; hy = .002
print('hat', [(round(z, 3), round(reach(HD, .9, z, hy), 4)) for z in (.135, .14, .145, .15, .155, .16, .165, .17, .18)])
hat = [max(reach(HD, 2*pi*k/48+e, ZH, hy) for e in (-.06, 0, .06)) for k in range(48)]; hat = [sorted(hat[(k+j) % 48] for j in range(-7, 8))[7] for k in range(48)]      # past the badge
pt = lambda a, out, z: Vector((sin(a)*out, hy-cos(a)*out, z)); on_hat = hat[5]
add_ = [cord([pt(2*pi*k/48, hat[k % 48]+.0008, ZH) for k in range(49)], .0016, STRAP)]
def frame(a, out, z): d = Vector((sin(a), -cos(a), 0)); return T3(pt(a, out, z)) @ Matrix((d.cross(Vector((0, 0, 1))), Vector((0, 0, 1)), d)).transposed().to_4x4()      # its z looks outwards
def dish(name, prof, m, M, seg=28): o = lathe(name, prof, m, seg); o.data.transform(M); return o
A0 = .62; M = frame(A0, on_hat+.0030, ZH)
add_ += [dish('ring', [(.0078, -.0015), (.0112, -.0015), (.0118, .0010), (.0112, .0050), (.0086, .0050), (.0080, .0035), (.0078, -.0015)], BRASS_, M), dish('lens', [(1e-5, .0042), (.0045, .0038), (.0084, .0022)], LENS, M), cord([M @ Vector((.0112, 0, .002)), M @ Vector((.0165, 0, .001))], .0016, BRASS_)]
onto('Head', add_)
# ---- the pocket watch on its chain
A1 = .42; Z1 = .0635; M = frame(A1, reach(SP_, A1, Z1)+.0008, Z1)
w_ = [dish('case', [(1e-5, 0), (.0070, 0), (.0078, .0012), (.0074, .0026), (.0062, .0028)], BRASS_, M, 24), dish('face', [(.0063, .0025), (1e-5, .0026)], mat('TinDial', (.92, .89, .80), 0, .6), M, 24), cord([M @ Vector((0, .0074, .0012)), M @ Vector((0, .0098, .0012))], .0012, BRASS_)]
for l, a in ((.0030, 1.0), (.0046, -1.05)): w_.append(cord([M @ Vector((0, 0, .0030)), M @ Vector((sin(a)*l, cos(a)*l, .0030))], .00045, mat('TinHand', (.03, .03, .04), 0, .5), 4))
top = M @ Vector((0, .0098, .0012)); end = pt(.05, reach(SP_, .05, .078)+.0016, .078); w_.append(cord([top.lerp(end, k/8)+Vector((sin(A1*.6), -cos(A1*.6), 0))*.0022*sin(pi*k/8)-Vector((0, 0, .0045))*sin(pi*k/8) for k in range(9)], .0007, BRASS_, 5))
onto('Spine', w_)
# ---- saved with the denizens' own clips
arm.data.pose_position = 'POSE'; ad = arm.animation_data; S.render.fps = 24
for t in list(ad.nla_tracks):
    if t.name == 'Jump': ad.nla_tracks.remove(t)
ad.action = None; arm.name = 'Tin_Rig'
for k, o in P.items(): o.name = o.data.name = 'Tin_'+k
for o in S.objects: o.select_set(o == arm or o.parent == arm)
f_ = OUT+r'\assets\models\tin.glb'; bpy.ops.export_scene.gltf(filepath=f_, use_selection=True, export_format='GLB', export_animations=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_optimize_animation_size=True, export_image_format='AUTO')
print('TIN tris', {k: sum(len(p.vertices)-2 for p in o.data.polygons) for k, o in P.items()}, 'KB', os.path.getsize(f_)//1024, 'tracks', [t.name for t in ad.nla_tracks])
if 'NC_OUT' not in os.environ: sys.exit()
for t in ad.nla_tracks: t.mute = True
S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (.42, .48, .55, 1)
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
l = bpy.data.lights.new('A', 'AREA'); l.size = .4; l.energy = 3.2; lo = bpy.data.objects.new('L', l); S.collection.objects.link(lo); c = bpy.data.cameras.new('c'); c.lens = 85; c.clip_start = .01; co = bpy.data.objects.new('c', c); S.collection.objects.link(co); S.camera = co
S.render.engine = 'BLENDER_EEVEE'; S.render.resolution_x = 560; S.render.resolution_y = 700
for n, a, act, fr in (('0front', 0, None, 1), ('1three', .65, None, 1), ('2back', pi-.4, None, 1), ('3walk', -.7, 'Walk', 7)):
    for q in ad.nla_tracks: q.mute = q.name != act
    S.frame_set(fr); d = .62; aim(co, (d*sin(a), -d*cos(a), .16), (0, 0, .102)); aim(lo, (d*sin(a-.6), -d*cos(a-.6), .5), (0, 0, .1)); S.render.filepath = os.environ['NC_OUT']+f'\\tin_{n}.png'; bpy.ops.render.render(write_still=True)
print('ALLDONE')
