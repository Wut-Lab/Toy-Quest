# An old couple, made and kept for something later (not in the games yet): she in purple with silver hair and violets in it, he in a forest green coat and a felt hat with a sprig of fir.
# Seated on a bench they lean on each other: that is baked into their Idle and Chomp clips, he on her right.
# blender -b --factory-startup --python old_couple.py -- lady|gentleman        -> assets\models\old_<who>.glb; "-- pair" with NC_OUT set to a folder takes pictures of both on a bench
import sys, os
BS = r'C:\BlenderAndAI\tools\build_scripts'+'\\'; WHO = next(k for k in ('lady', 'gentleman', 'pair') if k in sys.argv); read = lambda f: open(BS+f, encoding='utf8').read()
APART = .292                                               # metres from the middle of the bench to each of them
v_, s_ = read('viola.py'), read('scarf_ladies.py'); base = v_.split('# ---- her hair')[0]
def swap(src, *reps):
    for a, b in reps: assert a in src, a; src = src.replace(a, b)
    return src
if WHO != 'pair':
    if WHO == 'lady':
        exec(swap(base, ("(.008, .165, .185)", "(.155, .030, .330)"), ("(.36, .075, .016)", "(.60, .56, .66)"), ("(.17, .035, .010)", "(.36, .32, .42)"), ("(.10, .27, .07)", "(.16, .07, .30)")))
        exec(s_.split('# ---- black hair')[1].split('\n', 1)[1].split('# ---- the hat')[0].replace('(.1375-.35*abs(c.x) if abs(c.x) > .013 else .1445)', '.1375-.35*abs(c.x)').replace('BUN = Vector((0, .0300, .1230)); new.append(egg(BUN, (.0135, .0100, .0120), HAIR))', 'BUN = Vector((.0060, .0270, .1400)); new.append(egg(BUN, (.0165, .0130, .0135), HAIR))')
             .replace('(.0122-.0034*k)*cos(b), .0028+.0034*k, (.0110-.0032*k)*sin(b)', '(.0158-.0040*k)*cos(b), (.0135-.0040*k)*sin(b), .0030+.0042*k'))
        PETAL, PETAL2, HEART, LEAF = mat('VioletPetal', (.30, .07, .72), 0, .6), mat('VioletPetalPale', (.56, .34, .86), 0, .6), mat('VioletHeart', (.95, .62, .06), 0, .5), mat('VioletLeaf', (.05, .17, .03), 0, .6)
        def violet(c, out, k=1.0, turn_=0):                # five petals: two up, two to the sides, a wide one down
            M = T3(c) @ Vector(out).to_track_quat('Z', 'Y').to_matrix().to_4x4() @ R3(turn_, 4, 'Z') @ Matrix.Scale(k, 4)
            o = [xform(egg((.0034*cos(radians(a)), .0034*sin(radians(a)), .0006), (l, w, .0009), m, R3(radians(a), 4, 'Z'), 5, 10), M) for a, l, w, m in ((65, .0031, .0023, PETAL), (115, .0031, .0023, PETAL), (-5, .0029, .0020, PETAL2), (185, .0029, .0020, PETAL2), (270, .0034, .0029, PETAL))]
            return o+[xform(egg((0, 0, .0012), (.0011, .0011, .0009), HEART, None, 5, 8), M)]
        for c, out, k, t in (((.0268, -.0225, .1420), (.72, -.62, .30), 1.25, .2), ((.0325, -.0130, .1375), (.95, -.25, .18), 1.10, -.3), ((.0240, -.0165, .1480), (.55, -.45, .70), 1.0, .5), ((.0338, -.0045, .1420), (.95, .05, .30), .95, .1)): new += violet(c, out, k, t)
        for c, r in (((.0345, -.0175, .1330), .5), ((.0195, -.0265, .1455), -.9), ((.0330, .0030, .1365), .1)): new.append(egg(c, (.0042, .0010, .0026), LEAF, R3(1.0, 4, 'Z') @ R3(r, 4, 'Y'), 6, 10))
        onto('Head', new)
        exec(v_.split('# ---- a pleated skirt')[1].split('\n', 1)[1].split('# ---- the baton')[0])
        NEEDLE = mat('FirNeedle', (.02, .11, .035), 0, .6)     # on her collar: a sprig of fir, for him
        yb = min((P['Spine'].matrix_world @ v.co).y for v in P['Spine'].data.vertices); stem = smooth([(.0125, yb+.0050, .0700), (.0135, yb+.0022, .0760), (.0160, yb+.0030, .0825)], 5); sprig = [tube(stem, .0006, NEEDLE, 6)]
        for i, p in enumerate(stem):
            for e in (1, -1): sprig.append(tube([p, p+Vector((e*.0042, -.0012, .0026))], [.0007, .0003], NEEDLE, 5))
        onto('Spine', sprig)
        POSE = {'Spine': (3, -5, 5), 'Head': (5, -15, -7), 'UpperArm_R': (-38, 0, 9), 'ForeArm_R': (-24, 0, 6), 'UpperArm_L': (-34, 0, -14), 'ForeArm_L': (-44, 0, -42)}
    else:
        src = base.split('# ---- off with the soldier')[0].replace("bpy.data.objects.remove(P.pop('Beard'))", 'pass'); helpers = base[base.index('def tube('):base.index('new = []')]
        exec(swap(src, ("nutcracker_mini_red.glb", "nutcracker_mini_green.glb"), ("(.008, .165, .185)", "(.014, .085, .030)"), ("paint('NC2_BandBrown', (.88, .82, .68), .5); paint('NC2_Gum', (.62, .05, .07), .35)", "paint('NC2_BandBrown', (.16, .075, .030), .55)"))); exec(helpers)
        h = P['Head']; W = h.matrix_world; names = [m.name for m in h.data.materials]; bm = bmesh.new(); bm.from_mesh(h.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if names[f.material_index] in ('NC2_HatBlack', 'NC2_VisorGloss', 'NC2_Plume', 'NC2_GoldGloss') or (names[f.material_index] == 'NC2_BlackLacquer' and (W @ f.calc_center_median()).z > .134)], context='FACES'); bm.to_mesh(h.data); bm.free()
        FELT, BAND, NEEDLE, CONE = mat('ForestFelt', (.030, .105, .040), 0, .9), mat('ForestBand', (.155, .030, .330), 0, .6), mat('FirNeedle', (.02, .13, .04), 0, .6), mat('FirCone', (.16, .07, .025), 0, .7)
        H_ = T3((-.0025, -.0020, .1400)) @ R3(radians(-5), 4, 'X') @ R3(radians(-13), 4, 'Y')          # a soft old hat: the brim turned up behind, a crease along the crown; its band is her purple
        def brim(r, z, n=64): return [Vector((r*cos(2*pi*k/n), r*1.04*sin(2*pi*k/n), z+.0120*max(0, (r-.034)/.016)*max(0, sin(2*pi*k/n))**1.5-.0030*max(0, (r-.034)/.016)*max(0, -sin(2*pi*k/n)))) for k in range(n)]
        hat = [obj('brim', rings([brim(r, z) for r, z in ((.0250, 0), (.0450, 0), (.0462, .0010), (.0450, .0022), (.0300, .0030))], False), FELT, 60)]
        cr = lathe('crown', [(.0352, .0005), (.0350, .0100), (.0325, .0210), (.0290, .0285), (.0220, .0325), (.0110, .0335), (.0001, .0336)], FELT, 56)
        for v in cr.data.vertices:
            if v.co.z > .020: v.co.z -= .0085*math.exp(-(v.co.x/.0085)**2)*min(1, (v.co.z-.020)/.008); v.co.x *= 1-.10*(v.co.z-.020)/.014
        hat += [cr, lathe('band', [(.0350, .0026), (.0364, .0028), (.0360, .0100), (.0346, .0102)], BAND, 56)]
        for a0, lean in ((-.20, .10), (.05, -.12)):        # the sprig she picked for him, on the side away from her
            d = Vector((-cos(a0), -sin(a0), 0)); foot = d*.0358+Vector((0, 0, .0045)); stem = smooth([foot, foot+d*.0022+Vector((0, lean*.05, .0120)), foot+d*.0012+Vector((0, lean*.16, .0270))], 7); hat.append(tube(stem, .0008, CONE, 6))
            for i, p in enumerate(stem[1:]):
                for q in range(4): b = q*pi/2+i*.7; hat.append(tube([p, p+Vector((cos(b)*.0048, sin(b)*.0048, .0036))*(1.15-.5*i/len(stem))], [.0008, .0003], NEEDLE, 5))
        hat.append(egg((-.0372, 0, .0062), (.0032, .0036, .0044), CONE)); onto('Head', [xform(o, H_) for o in hat])
        POSE = {'Spine': (3, 4, -5), 'Head': (4, 9, 9), 'UpperArm_L': (-33, 0, -9), 'ForeArm_L': (-22, 0, -7), 'UpperArm_R': (-30, 0, 10), 'ForeArm_R': (-30, 0, 24)}
    # ---- clips: they breathe, nestle a little closer and back; speaking is the same seat with the jaw at work
    c_ = read('friend.py').split('# ---- clips')[1].split('# (x > 0 leans')[0]; J = P['Jaw'].name; old = {t.name: t for t in arm.animation_data.nla_tracks}
    for t in old.values(): t.mute = t.name != 'Chomp'
    arm.data.pose_position = 'POSE'; jaw = []
    for f in range(1, 14): S.frame_set(f); m = arm.pose.bones['Jaw'].matrix_basis.to_quaternion(); jaw.append(math.degrees(m.angle)*(1 if m.axis.x > 0 else -1)*(-1 if (arm.data.bones['Jaw'].matrix_local.to_quaternion() @ Vector((1, 0, 0))).x < 0 else 1))
    print('JAW', [round(j, 1) for j in jaw])
    exec('#'+c_)
    for t in list(ad.nla_tracks):
        if t.name.startswith(('Idle', 'Chomp')): ad.nla_tracks.remove(t)
    def so(**k): p = dict(POSE); p.update({b: tuple(a+c for a, c in zip(POSE.get(b, (0, 0, 0)), d)) for b, d in k.items()}); return p
    e = -1 if WHO == 'lady' else 1
    clip('Idle_loop', [(0, so()), (1.1, so(Spine=(-1, 0, 0), Head=(1, 0, 0))), (2.2, so(Spine=(0, e*.8, 0), Head=(1, e*2.5, 0))), (3.2, so(Spine=(-1, e*.8, 0), Head=(0, e*2, e*3))), (4.4, so(Head=(1, 0, 0))), (5.0, so())])
    clip('Chomp', [(f/24, {**so(Head=(-abs(j)*.10, -e*2*sin(pi*f/12), 0)), 'Jaw': (j, 0, 0)}) for f, j in enumerate(jaw)])
    for b in B: b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, 0)
    N_ = 'Old'+WHO.capitalize(); arm.name = N_+'_Rig'
    for k, o in P.items(): o.name = o.data.name = N_+'_'+k
    for t in ad.nla_tracks: t.mute = False
    for o in S.objects: o.select_set(o == arm or o.parent == arm)
    f_ = OUT+r'\assets\models\old_'+WHO+'.glb'; bpy.ops.export_scene.gltf(filepath=f_, use_selection=True, export_format='GLB', export_animations=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_optimize_animation_size=True, export_image_format='AUTO')
    print('SWEET', WHO, 'tris', sum(len(p.vertices)-2 for o in P.values() for p in o.data.polygons), 'KB', os.path.getsize(f_)//1024, 'tracks', [t.name for t in ad.nla_tracks]); sys.exit()
# ---- pictures of the two on their bench, as the games put them
import bpy, math
from mathutils import Vector, Matrix
from math import sin, cos, pi
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; M_ = r'C:\BlenderAndAI\assets\models'+'\\'; bpy.ops.import_scene.gltf(filepath=M_+'bench.glb')
for n, s, size in (('lady', 1, .91), ('gentleman', -1, 1.0)):
    was = set(S.objects); bpy.ops.import_scene.gltf(filepath=M_+'old_'+n+'.glb'); a = next(o for o in S.objects if o not in was and o.type == 'ARMATURE'); a.location = (s*APART, -.07, .17); a.scale = (7.6*size,)*3; a.animation_data.action = None
    for t in a.animation_data.nla_tracks: t.mute = not t.name.startswith(os.environ.get('NC_CLIP', 'Idle'))
    for b in ('Leg_L', 'Leg_R'):
        for t in a.animation_data.nla_tracks: pass
        c = a.pose.bones[b].constraints.new('LIMIT_ROTATION'); c.owner_space = 'LOCAL'; c.use_limit_x = c.use_limit_y = c.use_limit_z = True; c.min_x = c.max_x = -1.5
for o in [o for o in S.objects if o.name.startswith('Icosphere')]: bpy.data.objects.remove(o)
S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (.20, .24, .30, 1)
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
l = bpy.data.lights.new('A', 'AREA'); l.size = 3; l.energy = 260; lo = bpy.data.objects.new('L', l); S.collection.objects.link(lo); c = bpy.data.cameras.new('c'); c.lens = 60; co = bpy.data.objects.new('c', c); S.collection.objects.link(co); S.camera = co; aim(lo, (-1.5, -3.5, 3.5), (0, 0, .8))
S.render.engine = 'BLENDER_EEVEE'; S.render.resolution_x = 760; S.render.resolution_y = 620; S.view_settings.view_transform = 'Standard'
for n, a, h, f, d in (('0front', 0, 1.1, 1, 3.6), ('1left', .8, 1.3, 50, 3.6), ('2right', -.8, 1.3, 78, 3.6), ('3back', pi-.5, 1.5, 1, 3.6), ('4top', 0, 3.4, 1, 1.6), ('5near', .12, 1.25, 1, 2.1)):
    S.frame_set(f); aim(co, (d*sin(a), -d*cos(a), h), (0, 0, .95 if n != '5near' else 1.15)); S.render.filepath = os.environ['NC_OUT']+f'\\old_{n}.png'; bpy.ops.render.render(write_still=True)
print('ALLDONE')
