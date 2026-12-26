# Block Golem: eleven wooden letter and number blocks stacked into a sturdy little giant. Every block is a piece of its own, so it can fall apart
# and put itself back together. Clips: Idle, Walk, Attack, Hit, Defeat, Collapse (falls apart forward, onto its target) and Rebuild.
# blender -b --factory-startup --python golem.py            -> assets\models\block_golem.glb; set NC_OUT to a folder for pictures
import sys, os, random
SP = r'C:\BlenderAndAI\tools\build_scripts'
exec(open(SP+r'\weapons.py').read().split('# ------------------------------------------------ SWORD')[0])
T3 = Matrix.Translation; R3 = Matrix.Rotation; FPS = 24; S.render.fps = FPS
WOOD = mat('BlockWood', (.66, .40, .185), 0, .5); DARK = mat('BlockEyeDark', (.012, .012, .016), 0, .25, 0, .5); CREAM = mat('BlockEyeCream', (.90, .84, .68), 0, .4)
INK = {n: mat('Block'+n, c, 0, .32, 0, .4) for n, c in (('Red', (.60, .030, .028)), ('Blue', (.030, .130, .50)), ('Green', (.030, .270, .070)), ('Yellow', (.86, .47, .030)))}
FONT = bpy.data.fonts.load(r'C:\Windows\Fonts\georgiab.ttf')
def text(s, h, m, depth):                            # raised letters, facing up (+Z), centred
    c = bpy.data.curves.new('txt', 'FONT'); c.body = s; c.size = h; c.extrude = depth/2; c.resolution_u = 2; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.font = FONT
    t = bpy.data.objects.new('txt', c); S.collection.objects.link(t); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t); me.materials.clear(); me.materials.append(m)
    xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]; me.transform(T3((-(min(xs)+max(xs))/2, -(min(ys)+max(ys))/2, 0)))
    o = bpy.data.objects.new('txt', me); S.collection.objects.link(o); return o
def cube(s, m, b):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=s); bmesh.ops.bevel(bm, geom=list(bm.edges), offset=b, segments=2, affect='EDGES', profile=.5); return obj('cube', bm, m, 40)
def frame(s, m):                                     # the painted border of a face: a flat square ring, a little raised
    sq = lambda r, z: [(x*r, y*r, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; d = s*.018
    return obj('frame', rings([sq(s*.450, -d), sq(s*.442, d), sq(s*.362, d), sq(s*.354, -d)], False), m, 30)
# the six ways a face can look: front (-Y), back, right, left, top, bottom
WAYS = [R3(pi/2, 4, 'X'), R3(pi, 4, 'Z') @ R3(pi/2, 4, 'X'), R3(pi/2, 4, 'Z') @ R3(pi/2, 4, 'X'), R3(-pi/2, 4, 'Z') @ R3(pi/2, 4, 'X'), Matrix.Identity(4), R3(pi, 4, 'X')]
def block(name, s, ink, signs):
    k = [cube(s, WOOD, s*.06)]
    for w, c in zip(WAYS, signs):
        M = w @ T3((0, 0, s/2)); k.append(xform(frame(s, INK[ink]), M))
        if c == ':)':                                # its face: two round eyes and a row of teeth
            for q in (1, -1):
                k += [xform(lathe('eye', [(s*.115, -s*.01), (s*.115, s*.030), (s*.095, s*.045), (1e-4, s*.050)], CREAM, 20), M @ T3((q*s*.155, s*.090, 0))), xform(lathe('pupil', [(s*.062, s*.03), (s*.058, s*.062), (1e-4, s*.068)], DARK, 16), M @ T3((q*s*.140, s*.080, 0)))]
                k.append(xform(cube(1, INK[ink], .1), M @ T3((q*s*.155, s*.235, s*.03)) @ R3(q*.24, 4, 'Z') @ Matrix.Diagonal((s*.25, s*.060, s*.07, 1))))
            k.append(xform(text('WW', s*.21, INK[ink], s*.045), M @ T3((0, -s*.185, s*.012)) @ Matrix.Diagonal((1.05, 1, 1, 1))))
        else: k.append(xform(text(c, s*.62, INK[ink], s*.045), M @ T3((0, 0, s*.012))))
    o = join(name, k); return o
# name: (size, where, a slight turn because nobody stacks blocks perfectly, colour, signs)
L, B, A, H = .150, .170, .125, .200; Z1 = L+B/2; Z2 = L+B*1.5; ZH = L+B*2+H/2; XA = B+.004+A/2
PARTS = {'LegL': (L, (.085, 0, L/2), 3, 'Blue', 'Z5QR8K'), 'LegR': (L, (-.085, 0, L/2), -4, 'Green', '9XT4MD'),
  'LowL': (B, (B/2+.001, 0, Z1), -2, 'Yellow', '2EH6PN'), 'LowR': (B, (-B/2-.001, 0, Z1), 2, 'Red', '1LV3WS'), 'TopL': (B, (B/2+.001, 0, Z2), 3, 'Green', 'BF7UJ0'), 'TopR': (B, (-B/2-.001, 0, Z2), -2, 'Blue', 'AG4Y8R'),
  'ArmL': (A, (XA+.004, 0, Z2+.012), -5, 'Red', '3KCM5T'), 'HandL': (A, (XA+.010, -.012, Z2+.012-A-.002), 7, 'Blue', 'C6DN2E'), 'ArmR': (A, (-XA-.004, 0, Z2+.012), 5, 'Yellow', '7HOQ9P'), 'HandR': (A, (-XA-.010, -.012, Z2+.012-A-.002), -8, 'Green', 'G0SVZ4'),
  'Head': (H, (.004, -.006, ZH), 4, 'Red', [':)', 'J', '8', 'F', 'X', '6'])}
root = bpy.data.objects.new('BlockGolem', None); S.collection.objects.link(root); BL, REST = {}, {}
for n, (s, p, a, ink, signs) in PARTS.items(): o = block('Golem'+n, s, ink, signs); o.parent = root; o.rotation_mode = 'QUATERNION'; BL[n] = o; REST[n] = T3(p) @ R3(radians(a), 4, 'Z')
print('GOLEM tris', sum(len(q.vertices)-2 for o in BL.values() for q in o.data.polygons), 'height', round(L+B*2+H, 3))
# ---- how it moves. A pose gives every block a place; turns are in degrees about x (minus = leans or swings forward), y, z
def turn(p, x=0, y=0, z=0): return T3(p) @ R3(radians(z), 4, 'Z') @ R3(radians(y), 4, 'Y') @ R3(radians(x), 4, 'X') @ T3(-Vector(p))
def lerp(keys, t):                                   # [(time, value)...], eased
    for (a, u), (b, v) in zip(keys, keys[1:]):
        if t <= b: k = max(0, (t-a)/(b-a)); k = k*k*(3-2*k); return u+(v-u)*k
    return keys[-1][1]
def stand(up=0, lean=0, roll=0, armL=0, armR=0, out=0, head=(0, 0, 0), legL=0, legR=0, liftL=0, liftR=0, chest=0):
    body = T3((0, 0, up)) @ turn((0, 0, L), lean, roll); P = {}
    for n in REST:
        M = body
        if n[:3] == 'Leg': M = T3((0, 0, liftL if n[-1] == 'L' else liftR)) @ turn((0, 0, L), legL if n[-1] == 'L' else legR)
        elif n[:3] in ('Arm', 'Han'): q = 1 if n[-1] == 'L' else -1; M = body @ T3((0, 0, chest)) @ turn((q*XA, 0, Z2+.04), armL if q > 0 else armR, -q*out)
        elif n[:3] == 'Top': M = body @ T3((0, 0, chest*.5))
        elif n == 'Head': M = body @ T3((0, 0, chest)) @ turn((0, 0, L+2*B), *head)
        P[n] = M @ REST[n]
    return P
def idle(t): w = 2*pi*t/2; return stand(chest=.004+.004*sin(w), armL=3*sin(w), armR=-3*sin(w), out=2+1.5*sin(w), head=(2*sin(w), 0, 5*sin(w/1)*1.0))
def walk(t): w = 2*pi*t; s = sin(w); return stand(up=.010*abs(cos(w)), roll=4*cos(w), legL=26*s, legR=-26*s, liftL=.028*max(0, -cos(w)), liftR=.028*max(0, cos(w)), armL=-24*s, armR=24*s, out=5, head=(0, 0, -5*s))
def attack(t): a = lerp([(0, 0), (.18, -165), (.24, -172), (.34, -48), (.46, -40), (.78, 0)], t); return stand(armL=a, armR=a, lean=lerp([(0, 0), (.2, 9), (.33, -20), (.46, -17), (.78, 0)], t), up=lerp([(0, 0), (.2, .02), (.33, 0), (.8, 0)], t), out=3)
rnd = random.Random(12); JIT = {n: Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0, 1)))*.030 for n in REST}
def hit(t):
    P = stand(lean=lerp([(0, 0), (.08, 13), (.22, -5), (.34, 2), (.46, 0)], t), armL=lerp([(0, 0), (.1, -35), (.3, 5), (.46, 0)], t), armR=lerp([(0, 0), (.1, -35), (.3, 5), (.46, 0)], t)); k = lerp([(0, 0), (.07, 1), (.17, -.5), (.28, .25), (.42, 0)], t)
    return {n: (T3(JIT[n]*k) @ M @ R3(JIT[n].x*6*k, 4, 'Y') if n[:3] != 'Leg' else M) for n, M in P.items()}
# the heap: where each block ends up (x, y, on top of what, turned by, which quarter turns it made on the way)
HEAP = {'LegL': (.13, -.06, 0, 20, (0, 0)), 'LegR': (-.12, -.04, 0, -30, (0, 0)), 'LowL': (.06, -.27, 0, 40, (1, 0)), 'LowR': (-.17, -.24, 0, -15, (1, 0)), 'TopL': (.27, -.30, 0, 65, (1, 1)), 'TopR': (-.03, -.52, 0, 12, (2, 0)),
  'ArmL': (.36, -.10, 0, 30, (0, 1)), 'HandL': (.24, -.53, 0, -20, (1, 0)), 'ArmR': (-.36, -.12, 0, -50, (0, -1)), 'HandR': (-.33, -.44, 0, 25, (1, 0)), 'Head': (-.055, -.245, B, -18, (0, 0))}
def lying(n, back=0):
    x, y, on, a, (qx, qy) = HEAP[n]; s = PARTS[n][0]; return T3((x, y+back, on+s/2)) @ R3(radians(a), 4, 'Z') @ R3(-qx*pi/2, 4, 'X') @ R3(qy*pi/2, 4, 'Y')
def mix(A, B, k, hop=0, spin=0): q = A.to_quaternion().slerp(B.to_quaternion(), k); p = A.translation.lerp(B.translation, k); p.z += hop*4*k*(1-k); return T3(p) @ q.to_matrix().to_4x4()
ORDER = ['Head', 'HandL', 'HandR', 'ArmL', 'ArmR', 'TopR', 'TopL', 'LowL', 'LowR', 'LegL', 'LegR']
def fall(t, start, t0, back, gap):                   # from that pose down into the heap, the upper blocks first, with a small bounce
    P = {}
    for i, n in enumerate(ORDER):
        a = t0+i*gap; d = .26; k = min(1, max(0, (t-a)/d)); E = lying(n, back); M = mix(start[n], E, k); hi = start[n].translation.z-E.translation.z; p = M.translation.copy(); p.z = E.translation.z+hi*(1-k*k)
        b = (t-a-d)/.16; p.z += .035*4*b*(1-b) if 0 < b < 1 else 0; p.z = max(p.z, PARTS[n][0]*.5); M.translation = p; P[n] = M
    return P
def tilt(t): return stand(lean=0, armL=lerp([(0, 0), (.2, -80), (.34, -150)], t), armR=lerp([(0, 0), (.2, -80), (.34, -150)], t))
def whole(P, x): M = turn((0, -.07, 0), x); return {n: M @ Q for n, Q in P.items()}
def collapse(t): x = lerp([(0, 0), (.17, 9), (.36, -34)], min(t, .36)); P = whole(tilt(min(t, .36)), x); return P if t < .34 else fall(t, P, .34, 0, .012)
def defeat(t): P = stand(lean=lerp([(0, 0), (.2, 10)], min(t, .2)), armL=lerp([(0, 0), (.2, -60)], min(t, .2)), armR=lerp([(0, 0), (.2, -60)], min(t, .2))); return P if t < .18 else fall(t, P, .18, .27, .018)
def rebuild(t):
    P = {}
    for i, n in enumerate(reversed(ORDER)): k = min(1, max(0, (t-.04-i*.065)/.26)); k = k*k*(3-2*k); P[n] = mix(lying(n), stand()[n], k, .10)
    return P
CLIPS = [('Idle_loop', idle, 2), ('Walk_loop', walk, 1), ('Attack', attack, .80), ('Hit', hit, .5), ('Defeat', defeat, .95), ('Collapse', collapse, 1.0), ('Rebuild', rebuild, 1.05)]
def put(P):
    for n, M in P.items(): BL[n].location = M.translation; BL[n].rotation_quaternion = M.to_quaternion()
low = min((M @ Vector(c)).z for f in (collapse, defeat) for M, n in ((M, n) for n, M in f(1).items()) for c in BL[n].bound_box); print('lowest point of the heap', round(low, 4))
for name, f, long in CLIPS:
    n_ = round(long*FPS)
    for o in BL.values(): o.animation_data_create(); o.animation_data.action = bpy.data.actions.new(name+'_'+o.name)
    last = {}
    for i in range(n_+1):
        for n, M in f(i/FPS).items():
            o = BL[n]; q = M.to_quaternion()
            if n in last and last[n].dot(q) < 0: q.negate()
            last[n] = q; o.location = M.translation; o.rotation_quaternion = q; o.keyframe_insert('location', frame=1+i); o.keyframe_insert('rotation_quaternion', frame=1+i)
    for o in BL.values():
        ad = o.animation_data; act, slot = ad.action, ad.action_slot; tr = ad.nla_tracks.new(); tr.name = name; s = tr.strips.new(name, 1, act)
        if s.action_slot is None: s.action_slot = slot
        ad.action = None; tr.mute = True
put(stand())
for o in BL.values():
    for t in o.animation_data.nla_tracks: t.mute = False
for o in S.objects: o.select_set(True)
F = OUT+r'\assets\models\block_golem.glb'
bpy.ops.export_scene.gltf(filepath=F, use_selection=True, export_format='GLB', export_animations=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_optimize_animation_size=True)
print('GOLEM KB', os.path.getsize(F)//1024)
if 'NC_OUT' not in os.environ: sys.exit()
for o in BL.values(): o.animation_data_clear()
S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (.42, .48, .55, 1)
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
l = bpy.data.lights.new('A', 'AREA'); l.size = 1.4; l.energy = 45; lo = bpy.data.objects.new('L', l); S.collection.objects.link(lo); c = bpy.data.cameras.new('c'); c.lens = 62; co = bpy.data.objects.new('c', c); S.collection.objects.link(co); S.camera = co
fl = bpy.data.meshes.new('fl'); fl.from_pydata([(-4, -4, 0), (4, -4, 0), (4, 4, 0), (-4, 4, 0)], [], [(0, 1, 2, 3)]); fl.materials.append(mat('Floor', (.30, .34, .38), 0, .9)); S.collection.objects.link(bpy.data.objects.new('fl', fl))
S.render.engine = 'BLENDER_EEVEE'; S.render.resolution_x = 520; S.render.resolution_y = 520
def shot(n, a, P, cy=-.05): put(P); d = 2.1; aim(co, (d*sin(a), cy-d*cos(a), .75), (0, cy, .33)); aim(lo, (1.8*sin(a-.7), -1.8*cos(a-.7), 2.0), (0, 0, .3)); S.render.filepath = os.environ['NC_OUT']+f'\\g_{n}.png'; bpy.ops.render.render(write_still=True)
shot('0front', .05, stand()); shot('1three', .65, idle(.5)); shot('2back', 2.6, stand()); shot('3walk', .8, walk(.25)); shot('4slam_a', .8, attack(.22)); shot('5slam_b', .8, attack(.34)); shot('6hit', .8, hit(.08))
shot('7fall_a', 1.0, collapse(.33), -.2); shot('8fall_b', 1.0, collapse(.50), -.2); shot('9heap', .7, collapse(1), -.2); shot('A_build', .7, rebuild(.45), -.2); shot('B_defeat', .7, defeat(1))
print('ALLDONE')
