# Marbles, the friendly toy owner: a denizen (the red one's body) with dark brown hair, wide-open eyes, a bobble hat, a scarf and a pouch of glass marbles,
# and the clips a fighter needs (Attack, Hit, Defeat) next to the denizens' own (Idle, Walk, Chomp).
# blender -b --factory-startup --python friend.py            -> assets\models\friend.glb; set NC_OUT to a folder for pictures
import sys, os, random
SP = r'C:\BlenderAndAI\tools\build_scripts'
exec(open(SP+r'\weapons.py').read().split('# ------------------------------------------------ SWORD')[0])
T3 = Matrix.Translation; R3 = Matrix.Rotation
bpy.ops.import_scene.gltf(filepath=OUT+r'\assets\models\slim\nutcracker_mini_red.glb')
arm = next(o for o in S.objects if o.type == 'ARMATURE'); arm.data.pose_position = 'REST'; bpy.context.view_layer.update()
for o in [o for o in bpy.data.objects if o.name.startswith('Icosphere')]: bpy.data.objects.remove(o)
P = {o.name.split('_', 1)[1]: o for o in S.objects if o.type == 'MESH'}; bpy.data.objects.remove(P.pop('Beard'))
for m in list(bpy.data.materials): m.name = m.name.split('.')[0]
def paint(name, col, rough=.45, coat=0):
    b = next(n for n in bpy.data.materials[name].node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    for l in list(b.inputs['Base Color'].links): bpy.data.materials[name].node_tree.links.remove(l)
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Sheen Weight'].default_value = 0; b.inputs['Emission Strength'].default_value = 0
PLUM, HAIR = (.20, .045, .26), (.060, .017, .008)
paint('NC2_JacketRed', PLUM, .5); paint('NC2_RedLacquer', PLUM, .3); paint('NC2_Silk', HAIR, .6); paint('NC2_MustachePaint', HAIR, .6)
# ---- off with the soldier's hat and the heavy eyelids
h = P['Head']; bm = bmesh.new(); bm.from_mesh(h.data); W = h.matrix_world; names = [m.name for m in h.data.materials]
gone = [f for f in bm.faces if names[f.material_index] in ('NC2_HatBlack', 'NC2_VisorGloss', 'NC2_Plume', 'GAME_NC2_Lid', 'NC2_EyeWhite', 'NC2_IrisRing', 'NC2_Iris', 'NC2_Pupil') or names[f.material_index] == 'NC2_GoldGloss' and (W @ f.calc_center_median()).z > .125 or names[f.material_index] == 'NC2_BlackLacquer' and (W @ f.calc_center_median()).z < .1235]
bmesh.ops.delete(bm, geom=gone, context='FACES'); bm.to_mesh(h.data); bm.free()
YEL, CRE = mat('KnitYellow', (.86, .50, .045), 0, .85), mat('KnitCream', (.90, .84, .68), 0, .85); TEAL, TEALD = mat('KnitTeal', (.03, .33, .34), 0, .85), mat('KnitTealDark', (.90, .84, .68), 0, .85)
POUCH = mat('PouchLeather', (.20, .075, .025), 0, .6); GLASS = [mat('Marble'+n, c, 0, .08, .12, 1) for n, c in (('Blue', (.02, .20, .75)), ('Green', (.03, .50, .16)), ('Red', (.75, .03, .06)), ('Amber', (.95, .42, .03)))]
def sph(c, r, m, n=8, seg=12): return xform(lathe('ball', ball(r, 0, n), m, seg), T3(c))
def tube(pts, r, m, seg=8, close=False, flat=1.0):                      # a soft roll along these points
    pts = [Vector(p) for p in pts]; rs = []
    for i, p in enumerate(pts):
        a, b = (pts[i-1], pts[(i+1) % len(pts)]) if close else (pts[max(0, i-1)], pts[min(len(pts)-1, i+1)]); t = (b-a).normalized(); u = t.cross(Vector((0, 0, 1))); u = u.normalized() if u.length > 1e-4 else Vector((1, 0, 0)); v = u.cross(t)
        rs.append([p+u*r*cos(2*pi*k/seg)+v*r*flat*sin(2*pi*k/seg) for k in range(seg)])
    return obj('tube', rings(rs+[rs[0]] if close else rs, not close), m, 60)
def onto(part, objs):                                                    # they become part of that piece of the figure
    o = P[part]
    with bpy.context.temp_override(active_object=o, object=o, selected_objects=[o]+objs, selected_editable_objects=[o]+objs): bpy.ops.object.join()
# ---- the bobble hat: a folded rim, knitted ribs, stripes, a floppy top and a big bobble
def ring_(r, z, k, n, dy=0, dx=0, ribs=18, deep=.035): return ((r*(1-deep*(.5+.5*cos(ribs*2*pi*k/n)))*cos(2*pi*k/n)+dx, r*1.04*(1-deep*(.5+.5*cos(ribs*2*pi*k/n)))*sin(2*pi*k/n)+dy, z))
def knit(prof, m, n=54): return obj('knit', rings([[ring_(r, z, k, n, dy, dx) for k in range(n)] for r, z, dx, dy in prof], False), m, 70)
eyes = []                                                                # new eyes, wide open
EYE = [mat(n, c, 0, .12, 0, .6) for n, c in (('FriendEyeWhite', (.93, .92, .88)), ('FriendIris', (.02, .30, .22)), ('FriendPupil', (.006, .006, .008)))]
for s in (1, -1):
    M = T3((s*.0120, -.0268, .1165)) @ R3(s*.38, 4, 'Z')
    for r, dep, y, m, dz in ((.0076, .0052, 0, 0, 0), (.0047, .0016, -.0046, 1, -.0002), (.0029, .0010, -.0058, 2, -.0002), (.0010, .0006, -.0064, 0, .0018)):
        eyes.append(xform(lathe('eye', ball(1, 0, 8), EYE[m], 18), M @ T3((-.0012*s*(y != 0)+(.0014 if dz > .001 else 0), y, dz)) @ Matrix.Diagonal((r, dep, r*1.05, 1))))
Z = .1290; hat = [knit([(.0335, Z+.001, 0, 0), (.0385, Z, 0, 0), (.0405, Z+.004, 0, 0), (.0405, Z+.013, 0, 0), (.0385, Z+.0165, 0, 0), (.0350, Z+.0165, 0, 0)], YEL)]
body = [(.0372, Z+.012), (.0385, Z+.020), (.0383, Z+.028), (.0365, Z+.036), (.0325, Z+.044), (.0255, Z+.0515), (.0150, Z+.0565), (.0010, Z+.0585)]
lean = lambda z: max(0, z-Z-.02)*.16
for i, (a, b) in enumerate(zip(body, body[1:])): hat.append(knit([(a[0], a[1], lean(a[1]), 0), (b[0], b[1], lean(b[1]), 0)], CRE if i in (1, 4) else YEL))
bob = lathe('bob', ball(.0125, 0, 9), CRE, 16); rnd = random.Random(4)
for v in bob.data.vertices: v.co *= 1+rnd.uniform(-.07, .10)
hat.append(xform(bob, T3((lean(Z+.066)+.001, 0, Z+.066)))); onto('Head', hat+eyes)
# ---- the scarf: a thick striped roll round the neck and one end hanging down the front
loop = [(.0300*cos(a), .0285*sin(a)-.002, .0930+.0015*sin(a)) for a in [2*pi*k/24 for k in range(24)]]
sc = [tube([loop[(3*i+j) % 24] for j in range(4)], .0088, TEALD if i % 2 else TEAL, 8, False, .85) for i in range(8)]
def strip(z0, z1, m, x=-.002):                                           # the hanging end
    y = lambda z: -.0315-.004*min(1, (.094-z)/.012); return obj('end', rings([[Vector((x+s*.0108+(.094-z)*.10, y(z)+q, z)) for s, q in ((-1, .0022), (1, .0022), (1, -.0022), (-1, -.0022))] for z in (z0, z1)]), m, 30)
zs = [.096, .086, .079, .072, .065, .058]; sc += [strip(a, b, TEALD if i % 2 else TEAL) for i, (a, b) in enumerate(zip(zs, zs[1:]))]; onto('Spine', sc)
# ---- a leather pouch at the belt, full to the brim, and one marble ready in the right hand (a piece of its own: it flies in battle)
c = Vector((-.0215, -.0235, .0405)); pouch = [xform(lathe('pouch', [(.0010, -.012), (.0085, -.0110), (.0118, -.004), (.0112, .003), (.0092, .0070), (.0106, .0095), (.0085, .0088)], POUCH, 16), T3(c))]
pouch += [sph(c+Vector((.0052*cos(a), .0052*sin(a), .0098+.0014*(i % 2))), .0043, GLASS[i % 4], 6, 10) for i, a in enumerate([.4, 1.7, 2.9, 4.2, 5.4])]+[sph(c+Vector((0, 0, .0142)), .0043, GLASS[0], 6, 10)]; onto('Hips', pouch)
fa = P['ForeArm_R']; hand = min((fa.matrix_world @ v.co for v in fa.data.vertices), key=lambda p: p.z); vs = [fa.matrix_world @ v.co for v in fa.data.vertices]; low = [p for p in vs if p.z < hand.z+.010]; hc = sum(low, Vector())/len(low); print('hand', [round(q, 4) for q in hc])
toss = sph((0, 0, 0), .0068, GLASS[3], 9, 14); toss.name = toss.data.name = 'TossMarble'; toss.parent = arm; toss.parent_type = 'BONE'; toss.parent_bone = 'ForeArm_R'; bpy.context.view_layer.update(); toss.matrix_world = T3((hc.x, hc.y-.0125, hc.z+.001)); bpy.context.view_layer.update()
# ---- clips
arm.data.pose_position = 'POSE'; ad = arm.animation_data; FPS = 24; S.render.fps = FPS
for t in list(ad.nla_tracks):
    if t.name == 'Jump': ad.nla_tracks.remove(t)
    else: t.mute = True
ad.action = None; B = arm.pose.bones; rest = {b.name: b.matrix_local.to_quaternion() for b in arm.data.bones}
def clip(name, keys):                                                    # keys: [seconds, {bone: (turn about the figure's x, y, z in degrees), 'up': metres}]
    act = bpy.data.actions.new(name); ad.action = act
    for t, pose in keys:
        f = 1+t*FPS
        for b in B:
            x, y, z = pose.get(b.name, (0, 0, 0)); q = (R3(radians(z), 3, 'Z') @ R3(radians(y), 3, 'Y') @ R3(radians(x), 3, 'X')).to_quaternion(); b.rotation_mode = 'QUATERNION'
            b.rotation_quaternion = rest[b.name].inverted() @ q @ rest[b.name]; b.location = rest[b.name].inverted() @ Vector((0, pose.get('back', 0), pose.get('up', 0))) if b.name == 'Hips' else (0, 0, 0)
            b.keyframe_insert('rotation_quaternion', frame=f); b.keyframe_insert('location', frame=f)
    tr = ad.nla_tracks.new(); tr.name = name; s = tr.strips.new(name, 1, act)
    if ad.action_slot and s.action_slot is None: s.action_slot = ad.action_slot
    tr.mute = True; ad.action = None
# (x > 0 leans or swings back to front: checked in the pictures)
clip('Attack', [(0, {}), (.16, {'Spine': (-10, 0, -14), 'UpperArm_R': (-110, 0, 0), 'ForeArm_R': (-35, 0, 0), 'UpperArm_L': (25, 0, 0), 'up': .001}), (.24, {'Spine': (-12, 0, -16), 'UpperArm_R': (-150, 0, 0), 'ForeArm_R': (-30, 0, 0), 'UpperArm_L': (30, 0, 0), 'up': .002}),
  (.34, {'Spine': (14, 0, 12), 'UpperArm_R': (-55, 0, 0), 'UpperArm_L': (-20, 0, 0), 'Head': (-6, 0, 0)}), (.48, {'Spine': (12, 0, 10), 'UpperArm_R': (-35, 0, 0), 'UpperArm_L': (-15, 0, 0)}), (.75, {})])
clip('Hit', [(0, {}), (.08, {'Hips': (-14, 0, 0), 'Head': (-10, 0, 8), 'Jaw': (14, 0, 0), 'UpperArm_L': (-40, 0, 0), 'UpperArm_R': (-40, 0, 0)}), (.20, {'Hips': (6, 0, 0), 'Head': (8, 0, -6), 'UpperArm_L': (10, 0, 0), 'UpperArm_R': (10, 0, 0)}), (.32, {'Hips': (-3, 0, 0)}), (.45, {})])
SIT = {'up': -.0335, 'Leg_L': (-88, 0, 7), 'Leg_R': (-88, 0, -7)}               # down on the seat of the trousers, dizzy but in good spirits
clip('Defeat', [(0, {}), (.18, {'Hips': (-10, 0, 0), 'UpperArm_L': (-60, 0, 0), 'UpperArm_R': (-60, 0, 0), 'up': .004}), (.42, {**SIT, 'Spine': (-4, 0, 0), 'UpperArm_L': (-70, 0, 0), 'UpperArm_R': (-70, 0, 0), 'Head': (12, 0, 0)}), (.52, {**SIT, 'up': -.0305, 'Head': (4, 0, 0), 'UpperArm_L': (-30, 0, 0), 'UpperArm_R': (-30, 0, 0)}), (.66, {**SIT, 'Head': (14, 0, 9), 'Spine': (4, 0, 0)}), (.95, {**SIT, 'Head': (11, 0, -8), 'Spine': (5, 0, 0)}), (1.2, {**SIT, 'Head': (12, 0, 4), 'Spine': (5, 0, 0)})])
for b in B: b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, 0)
arm.name = 'Friend_Rig'
for k, o in P.items(): o.name = o.data.name = 'Friend_'+k
for t in ad.nla_tracks: t.mute = False
for o in S.objects: o.select_set(o == arm or o.parent == arm)
bpy.ops.export_scene.gltf(filepath=OUT+r'\assets\models\friend.glb', use_selection=True, export_format='GLB', export_animations=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_optimize_animation_size=True, export_image_format='AUTO')
print('FRIEND tris', sum(len(p.vertices)-2 for o in S.objects if o.type == 'MESH' for p in o.data.polygons), 'KB', os.path.getsize(OUT+r'\assets\models\friend.glb')//1024, 'tracks', [t.name for t in ad.nla_tracks])
if 'NC_OUT' not in os.environ: sys.exit()
# ---- pictures: front, side, back, and the clips
for t in ad.nla_tracks: t.mute = True
S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (.42, .48, .55, 1)
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
l = bpy.data.lights.new('A', 'AREA'); l.size = .4; l.energy = 3.2; lo = bpy.data.objects.new('L', l); S.collection.objects.link(lo); c = bpy.data.cameras.new('c'); c.lens = 70; c.clip_start = .01; co = bpy.data.objects.new('c', c); S.collection.objects.link(co); S.camera = co
S.render.engine = 'BLENDER_EEVEE'; S.render.resolution_x = 480; S.render.resolution_y = 560
def shot(n, a, act=None, t=0):
    for q in ad.nla_tracks: q.mute = q.name != act
    S.frame_set(int(1+round(t*FPS))); d = .62; aim(co, (d*sin(a), -d*cos(a), .16), (0, 0, .092)); aim(lo, (d*sin(a-.6), -d*cos(a-.6), .5), (0, 0, .1)); S.render.filepath = os.environ['NC_OUT']+f'\\f_{n}.png'; bpy.ops.render.render(write_still=True)
for q in ad.nla_tracks: q.mute = True
if 'close' in sys.argv: c.lens = 190; shot('close', 0); sys.exit()
shot('0front', 0); shot('1three', .6); shot('2side', -1.4); shot('3back', pi); shot('4throw_a', -.9, 'Attack', .24); shot('5throw_b', -.9, 'Attack', .34); shot('6hit', -.9, 'Hit', .08); shot('7sit', -.6, 'Defeat', 1.0)
print('ALLDONE')
