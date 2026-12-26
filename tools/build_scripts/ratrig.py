# rig + clips for the rat soldier. Every bone points straight up, so for all of them:
# x = pitch (+ forward), y = turn, z = roll (+ lifts his left side); location = (side, up, back)
from mathutils import Euler, Quaternion
def rig_rat(root, tail_pts, feather_pts):
    ob = {o.name: o for o in root.children_recursive}; hd = {n: o.matrix_world.translation.copy() for n, o in ob.items()}
    F = R3(-pi/2, 4, 'Z'); tail = [F @ p for p in tail_pts]; fea = [F @ p for p in feather_pts]
    at = lambda P, t: P[round(t*(len(P)-1))]
    B = [('Root', None, (0, 0, 0)), ('Hips', 'Root', (0, 0, .25)), ('Body', 'Hips', (0, 0, .27)), ('Head', 'Body', hd['RatHead']), ('Jaw', 'Head', hd['RatJaw']),
         ('Ear_L', 'Head', hd['RatEar_L']), ('Ear_R', 'Head', hd['RatEar_R']), ('Feather', 'Head', at(fea, 0)), ('FeatherTip', 'Feather', at(fea, .45)),
         ('Arm_L', 'Body', hd['RatArm_L']), ('Arm_R', 'Body', hd['RatArm_R']), ('Spear', 'Arm_R', hd['RatSpear']), ('Key', 'Body', hd['RatKey']),
         ('Leg_L', 'Hips', hd['RatLeg_L']), ('Leg_R', 'Hips', hd['RatLeg_R']), ('Tail1', 'Hips', at(tail, 0)), ('Tail2', 'Tail1', at(tail, .25)), ('Tail3', 'Tail2', at(tail, .5)), ('Tail4', 'Tail3', at(tail, .75))]
    arm = bpy.data.armatures.new('RatSoldier_Rig'); arm.display_type = 'STICK'; rig = bpy.data.objects.new('RatRig', arm); S.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
    for n, p, h in B:
        e = arm.edit_bones.new(n); e.head = h; e.tail = Vector(h)+Vector((0, 0, .06)); e.roll = 0
        if p: e.parent = arm.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    chain = {'RatTail': (tail, ['Tail1', 'Tail2', 'Tail3', 'Tail4']), 'RatFeather': (fea, ['Feather', 'FeatherTip'])}
    for n, o in ob.items():
        o.data.transform(T3(o.matrix_world.translation)); o.parent = rig; o.location = (0, 0, 0); o.matrix_parent_inverse = Matrix()
        if n in chain:                               # bends smoothly along its length
            P, bs = chain[n]; vg = [o.vertex_groups.new(name=b) for b in bs]; k = len(bs)
            for v in o.data.vertices:
                t = min(range(len(P)), key=lambda i: (P[i]-v.co).length_squared)/(len(P)-1); u = max(0, min(k-1, t*k-.5)); i = min(k-2, int(u)); f = u-i
                vg[i].add([v.index], 1-f, 'REPLACE'); vg[i+1].add([v.index], f, 'REPLACE')
        else: o.vertex_groups.new(name=n[3:]).add(range(len(o.data.vertices)), 1, 'REPLACE')
        o.modifiers.new('Rig', 'ARMATURE').object = rig
    bpy.data.objects.remove(root); rig.name = 'RatSoldier'
    pb = rig.pose.bones
    for b in pb: b.rotation_mode = 'QUATERNION' if b.name == 'Spear' else 'XYZ'
    # ---- helpers
    V4 = lambda names: {n: np.c_[np.array([v.co[:] for v in ob['Rat'+n].data.vertices])[::3], np.ones((len(ob['Rat'+n].data.vertices)+2)//3)] for n in names}
    boots, solid = V4(['Leg_L', 'Leg_R']), V4(['Leg_L', 'Leg_R', 'Body', 'Head', 'Ear_L', 'Ear_R', 'Arm_L', 'Arm_R', 'Key'])
    def lowest(P): return min((P[n] @ np.array(pb[n].matrix @ pb[n].bone.matrix_local.inverted()).T)[:, 2].min() for n in P)
    def setp(pose):
        for b in pb:
            if b.name == 'Spear': continue
            p = tuple(pose.get(b.name, ()))+(0,)*6; b.rotation_euler = [radians(a) for a in p[:3]]; b.location = p[3:6]
        bpy.context.view_layer.update()
        s = pb['Spear']; prev = s.rotation_quaternion.copy(); s.location = (0, 0, 0)
        if pose.get('Spear') is None: q = Quaternion()
        else:                                        # aimed in room space, whatever the arm is doing
            pi_, tu, ro, *slide = pose['Spear']; want = (R3(radians(tu), 3, 'Z') @ R3(radians(pi_), 3, 'X') @ R3(-radians(ro), 3, 'Y')) @ s.bone.matrix_local.to_3x3()
            q = ((s.parent.matrix.to_3x3() @ s.parent.bone.matrix_local.to_3x3().inverted() @ s.bone.matrix_local.to_3x3()).inverted() @ want).to_quaternion()
            if slide: s.location = q @ Vector((0, slide[0], 0))      # slides along its own length, through his fist
        s.rotation_quaternion = q if q.dot(prev) >= 0 else -q; bpy.context.view_layer.update()
    acts = {}
    def clip(name, end, poses, ground='boots'):
        a = bpy.data.actions.new(name); a.use_fake_user = True; rig.animation_data_create().action = a; acts[name] = a; pb['Spear'].rotation_quaternion = Quaternion()
        for f, pose in poses.items():
            setp(pose)
            for b in pb:
                b.keyframe_insert('rotation_quaternion' if b.name == 'Spear' else 'rotation_euler', frame=f)
                if b.name in ('Root', 'Hips', 'Body', 'Spear'): b.keyframe_insert('location', frame=f)
        G = pb['Root'] if ground == 'all' else pb['Hips']; fix = {}
        for f in range(end+1):                       # keep him standing (or lying) exactly on the floor
            S.frame_set(f); fix[f] = Vector((0, -lowest(solid if ground == 'all' else boots), 0)); fix[f] = G.location+fix[f]
        for f, l in fix.items():
            if name == 'Hit' and f in range(3, 9): l = l+Vector((0, .05*sin(pi*(f-2)/7), 0))      # a little hop
            G.location = l; G.keyframe_insert('location', frame=f)
        a.frame_range = (0, end) if False else a.frame_range
    w = lambda t, a, ph=0, n=1: a*sin(2*pi*n*t+ph)
    sway = lambda t, a, n=1, ph=0: {f'Tail{i+1}': (a*.25*sin(2*pi*n*t+ph-.7*i+1), a*sin(2*pi*n*t+ph-.7*i), 0) for i in range(4)}
    # ---- Idle: 3 s, spear planted, sniffs and looks about
    P = {}
    for f in range(0, 73, 3):
        t = f/72; look = 14*sin(2*pi*t)*abs(sin(2*pi*t))**.3; tw = max(0, 1-abs(f-30)/4)+max(0, 1-abs(f-39)/4)
        P[f] = {'Head': (2+w(t, 2, 0, 2), look, w(t, 2, .8)), 'Jaw': (2+2*sin(2*pi*3*t)**2, 0, 0), 'Ear_L': (w(t, 2), 0, -13*tw), 'Ear_R': (w(t, 2, 1), 0, w(t, 2, 2)), 'Arm_L': (w(t, 3), 0, 2+w(t, 2, 1)),
                'Feather': (w(t, 3, .5, 2), w(t, 3), w(t, 3, 1)), 'FeatherTip': (w(t, 5, -.3, 2), w(t, 4, -.6), 0), 'Key': (0, 0, 360*t), **sway(t, 9)}
    clip('Idle', 72, P)
    # ---- Walk: 1 s, stiff-legged toy waddle; spear carried at the slope
    P = {}
    for f in range(0, 25, 2):
        t = f/24; s, c = sin(2*pi*t), cos(2*pi*t)
        P[f] = {'Hips': (0, -5*s, 7*c), 'Body': (4, 11*s, -4.5*c), 'Leg_L': (-24*s, 0, 0), 'Leg_R': (24*s, 0, 0), 'Arm_L': (30*s, 0, 5), 'Arm_R': (-24+7*s, 0, 0), 'Spear': (12+3*s, 0, 0),
                'Head': (-1+2.5*cos(4*pi*t), -6*s, -3*c), 'Ear_L': (5*cos(4*pi*t-.6), 0, 0), 'Ear_R': (5*cos(4*pi*t-.6), 0, 0), 'Feather': (5*cos(4*pi*t-.9), 0, -4*c), 'FeatherTip': (8*cos(4*pi*t-1.6), 0, 0),
                'Key': (0, 0, 360*t), **sway(t, 13, 1, .5)}
    clip('Walk', 24, P)
    # ---- Attack: level the spear, lunge, recover
    aim = {'Head': (4, 12, 0), 'Ear_L': (-22, 0, 0), 'Ear_R': (-22, 0, 0)}
    P = {0: {}, 6: {'Body': (-3, -14, 0), 'Arm_R': (12, 0, 0), 'Spear': (62, 0, 0), 'Head': (0, 10, 0), 'Arm_L': (-20, 0, 8), 'Ear_L': (-10, 0, 0), 'Ear_R': (-10, 0, 0)},
         11: {'Hips': (0, 0, 0, 0, 0, .035), 'Body': (-5, -24, 0), 'Arm_R': (38, 0, 0), 'Spear': (88, 0, 0, -.05), 'Arm_L': (-45, 0, 10), 'Leg_L': (-10, 0, 0), 'Leg_R': (6, 0, 0), 'Head': (5, 22, 0), 'Ear_L': (-22, 0, 0), 'Ear_R': (-22, 0, 0), 'Tail1': (8, -14, 0), 'Feather': (6, 0, 0)},
         14: {'Hips': (0, 0, 0, 0, 0, -.15), 'Body': (15, 24, 0), 'Arm_R': (2, 0, 0), 'Spear': (86, 0, 0, .12), 'Arm_L': (45, 0, 18), 'Leg_L': (-30, 0, 0), 'Leg_R': (28, 0, 0), 'Head': (-12, -20, 0), 'Jaw': (20, 0, 0), 'Ear_L': (-26, 0, 0), 'Ear_R': (-26, 0, 0), 'Tail1': (-12, 14, 0), 'Tail2': (-8, 10, 0), 'Feather': (-14, 0, 0), 'FeatherTip': (-16, 0, 0)},
         18: {'Hips': (0, 0, 0, 0, 0, -.15), 'Body': (13, 21, 0), 'Arm_R': (4, 0, 0), 'Spear': (87, 0, 0, .09), 'Arm_L': (40, 0, 16), 'Leg_L': (-29, 0, 0), 'Leg_R': (27, 0, 0), 'Head': (-10, -18, 0), 'Jaw': (12, 0, 0), 'Ear_L': (-20, 0, 0), 'Ear_R': (-20, 0, 0), 'Tail1': (-6, 8, 0), 'Feather': (8, 0, 0), 'FeatherTip': (10, 0, 0)},
         24: {'Hips': (0, 0, 0, 0, 0, -.04), 'Body': (3, 4, 0), 'Arm_R': (-8, 0, 0), 'Spear': (38, 0, 0), 'Arm_L': (10, 0, 6), 'Leg_L': (-10, 0, 0), 'Leg_R': (9, 0, 0), 'Head': (0, -4, 0)}, 30: {}}
    clip('Attack', 30, P)
    # ---- Hit: knocked back on his heels
    P = {0: {}, 3: {'Hips': (-6, 0, 0, 0, 0, .05), 'Body': (-16, 6, 0), 'Head': (-18, 0, 6), 'Jaw': (24, 0, 0), 'Arm_L': (-60, 0, 22), 'Arm_R': (-22, 0, -8), 'Spear': (-10, 0, 0), 'Leg_L': (-16, 0, 0), 'Leg_R': (-6, 0, 0), 'Ear_L': (16, 0, 0), 'Ear_R': (16, 0, 0), 'Feather': (20, 0, 0), 'FeatherTip': (18, 0, 0), 'Tail1': (-14, 0, 0)},
         8: {'Hips': (-2, 0, 0, 0, 0, .07), 'Body': (8, -4, 0), 'Head': (12, 0, -5), 'Jaw': (6, 0, 0), 'Arm_L': (16, 0, 12), 'Arm_R': (-10, 0, 0), 'Spear': (8, 0, 0), 'Leg_L': (4, 0, 0), 'Leg_R': (-4, 0, 0), 'Ear_L': (-14, 0, 0), 'Ear_R': (-14, 0, 0), 'Feather': (-14, 0, 0), 'FeatherTip': (-14, 0, 0), 'Tail1': (8, 0, 0)},
         12: {'Hips': (0, 0, 0, 0, 0, .03), 'Body': (-3, 1, 0), 'Head': (-4, 0, 2), 'Arm_L': (-6, 0, 4), 'Arm_R': (-4, 0, 0), 'Spear': (0, 0, 0), 'Feather': (5, 0, 0)}, 16: {}}
    clip('Hit', 16, P)
    # ---- Talk: jaw chatter with a nod
    P = {0: {}}
    for f in range(2, 34, 2):
        t = f/34; e = min(1, t*6, (1-t)*6); P[f] = {'Jaw': (e*(4+18*abs(sin(pi*f/5.2))), 0, 0), 'Head': (e*w(t, 5, 0, 3), e*w(t, 5), e*w(t, 4, .5)), 'Arm_L': (-e*(38+w(t, 12, 0, 2)), 0, e*14), 'Ear_L': (e*w(t, 6, 0, 3), 0, 0), 'Ear_R': (e*w(t, 6, .6, 3), 0, 0), 'Feather': (e*w(t, 6, -.8, 3), 0, 0), 'FeatherTip': (e*w(t, 8, -1.4, 3), 0, 0)}
    P[34] = {}; clip('Talk', 34, P)
    # ---- Defeat: teeters, topples onto his side and lies there (hold the last frame)
    lie = lambda r, k: {'Root': (0, 0, -r), 'Head': (6*k, 0, 9*k), 'Jaw': (16*k, 0, 0), 'Arm_L': (-50*k, 0, -16*k), 'Arm_R': (-38*k, 0, 0), 'Leg_L': (-9*k, 0, 0), 'Leg_R': (14*k, 0, 0), 'Ear_L': (0, 0, 28*k), 'Ear_R': (10*k, 0, -16*k), 'Feather': (0, 0, 14*k), 'FeatherTip': (0, 0, 18*k), 'Tail1': (0, 8*k, 0), 'Tail2': (6*k, 10*k, 0)}
    P = {0: {}, 5: {'Root': (0, 0, 9), 'Head': (-8, 0, -8), 'Jaw': (20, 0, 0), 'Arm_L': (-70, 0, 30), 'Feather': (0, 0, -10)}, 11: {'Root': (0, 0, -8), 'Head': (0, 0, 8), 'Jaw': (10, 0, 0), 'Arm_L': (30, 0, 30), 'Feather': (0, 0, 10)},
         15: {'Root': (0, 0, 0), 'Head': (-4, 0, -4), 'Arm_L': (-60, 0, 20), 'Jaw': (14, 0, 0)}, 24: lie(90, .8), 27: lie(82, 1.1), 30: lie(90, .9), 32: lie(87.5, 1), 34: lie(90, 1), 42: lie(90, 1)}
    clip('Defeat', 42, P, 'all')
    setp({}); rig.animation_data.action = None; S.frame_set(0); setp({})
    return rig, acts
