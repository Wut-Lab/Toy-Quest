# Pieces for the forest village beyond the mountain: a small cottage under a mossy roof, two trees (birch and poplar), and a plain brown rail fence.
# blender -b --factory-startup --python forest_village.py -- kit          -> assets\models\forest_village_kit.glb (house_forest, tree_birch, tree_poplar, fence_rail, fence_rail_post) and the pictures forest_village_*.png
# Built at toy size with the helpers of world.py (fronts face -Y), then enlarged like everything there; the trees' textures come from plant_textures.py (birch, poplar).
import sys, os
if 'kit' not in sys.argv: sys.argv.append('kit')
exec(open(r'C:\BlenderAndAI\tools\build_scripts\world.py', encoding='utf8').read().split('\nONLY_KIT = {}')[0])
MOSS = wood('MossShingle', (.15, .27, .08), .40, .6, .1); MOSS2 = wood('MossShingleLight', (.25, .36, .11), .38, .6, .1); PLANK = wood('ForestPlank', (.50, .31, .16), .45, .55, .1); PLANK2 = wood('ForestPlankDark', (.42, .25, .125), .45, .55, .1)
RAIL = wood('FenceRail', (.37, .245, .135), .40, .6, .05); RAIL2 = wood('FencePost', (.27, .175, .095), .40, .6, .05)
STONE = [mat(f'FieldStone{k}', c, 0, .9) for k, c in enumerate(((.33, .31, .27), (.42, .39, .33), (.25, .24, .215)))]
BARK_B = natural('Bark_Birch', 'bark_birch.jpg', None, .7); TW_BIRCH = natural('Leaves_Birch', 'twig_birch.png', .4, .5); BARK_P = natural('Bark_Poplar', 'bark_poplar.jpg', None, .85); TW_POPLAR = natural('Leaves_Poplar', 'twig_poplar.png', .4, .40)

def stones(c, s, n, seed):                                 # a wall of rounded field stones: c = centre, s = size, n = stones along x, y and up
    q = random.Random(seed); g = [box(c, (s[0]-.02, s[1]-.02, s[2]-.004), STONE[2], .004)]
    for k in range(n[2]):
        z = c[2]-s[2]/2+(k+.5)*s[2]/n[2]; sh = .5*(k % 2)
        for i, ax in ((0, 1), (1, 0)):
            w = s[i]/n[i]
            for e in (1, -1):
                for j in range(n[i]+(k % 2)):
                    p = [0, 0, z]; p[i] = max(-s[i]/2+.3*w, min(s[i]/2-.3*w, (j+.5-sh)*w-s[i]/2))+c[i]; p[ax] = c[ax]+e*(s[ax]/2-.012); d = [0, 0, s[2]/n[2]*q.uniform(.86, .97)]; d[i] = w*q.uniform(.84, .96); d[ax] = .034+q.uniform(0, .014); g.append(box(p, d, q.choice(STONE), .010))
    return g
def ivy(P, r, n, size, face):                              # real leaves climbing along P and lying against a wall that looks towards "face"
    L = []; f = Vector(face); side = Vector((0, 0, 1)).cross(f)
    for _ in range(n):
        t = random.random()**1.25*(len(P)-1); i = min(int(t), len(P)-2); p = Vector(P[i]).lerp(Vector(P[i+1]), t-i); w = r*(1-.6*t/(len(P)-1)); p = p+side*random.uniform(-w, w)+f*random.uniform(.004, .022)+Vector((0, 0, random.uniform(-w, w)*.5))
        L.append((p, (Vector((0, 0, 1))+side*random.uniform(-1, 1)+f*random.uniform(0, .35)).normalized(), (f+rvec()*.25).normalized(), size*random.uniform(.75, 1.15), f))
    return cards(L, TW_BERRY)

def cottage_forest():
    W, D, Z0, H, A = .50, .44, .11, .46, radians(50); ridge = Z0+H+W*math.tan(A); root = empty('house_forest'); random.seed(12); q = random.Random(4); coarse(False)
    g = stones((0, 0, Z0/2), (2*W+.09, 2*D+.09, Z0), (9, 8, 2), 3)
    g.append(box((0, 0, Z0+H/2), (2*W-.02, 2*D-.02, H), PLANK2, .004)); n = 11      # upright boards all round
    for k in range(n):
        u = (k-(n-1)/2)*2*W/n; top = ridge-abs(u)*math.tan(A)-W/n*math.tan(A)-.006; g += [box((u, e*(D-.004), (Z0+top)/2), (2*W/n-.004, .028, top-Z0), PLANK if (k+(e > 0)) % 3 else PLANK2, .006, 'Z') for e in (1, -1)]
    for k in range(9): g += [box((e*(W-.004), (k-4)*2*D/9, Z0+H/2), (.028, 2*D/9-.004, H), PLANK if (k+(e > 0)) % 3 else PLANK2, .006, 'Z') for e in (1, -1)]
    g.append(prism([(-W+.005, Z0+H), (W-.005, Z0+H), (0, ridge-.005)], -D+.006, D-.006, PLANK2, 0))
    for x in (1, -1):                                      # round timbers at the corners and under the roof, like trimmed trunks
        g += [rod((x*W, y*D, Z0+(H+.02)/2), .036, H+.02, UMBER, seg=18) for y in (1, -1)]+[rod((x*W, 0, Z0+H-.005), .030, 2*D+.20, UMBER, 'Y', .005, 16)]
    for e in (1, -1): g.append(rod((0, e*(D+.006), Z0+H-.005), .026, 2*W, UMBER, 'X', .005, 16))
    L = (W+.17)/cos(A); y1 = D+.13; rows, cols = 9, 9      # a steep roof that comes down low, its shingles going green with moss towards the bottom
    for s in (1, -1):
        d = Vector((s*cos(A), 0, -sin(A))); nn = Vector((s*sin(A), 0, cos(A))); M = T3((0, 0, ridge+.016)) @ Matrix((nn.cross(-d), nn, -d)).transposed().to_4x4(); add = lambda o: g.append(xform(o, M)); coarse(False)
        add(box((0, .012, -L/2), (2*y1, .024, L), UMBER, .005, 'X')); [add(box((e*(y1+.002), .006, -L/2), (.030, .066, L+.01), UMBER2, .008, 'Z')) for e in (1, -1)]; coarse(True)
        for r in range(rows):
            z = -L+.010+r*(L-.08)/(rows-1); cnt = cols-r % 2; w = (2*y1-.03)/cols
            for c in range(cnt):
                hw = w/2-.003; tp = min(.150, -z-.045); lo = q.uniform(-.010, .006); m = q.choice((MOSS, MOSS, MOSS2, WALNUT) if r < 3 else (MOSS, MOSS2, WALNUT, WALNUT, UMBER2) if r < 6 else (WALNUT, WALNUT, UMBER2, UMBER2, MOSS))
                add(xform(prism([(-hw, lo), (-hw*.5, lo-.010), (hw*.5, lo-.010), (hw, lo), (hw, tp), (-hw, tp)], 0, .018, m, .004, 'Z'), T3(((c-(cnt-1)/2)*w, .030, z)) @ R3(.085+q.uniform(-.012, .012), 4, 'X')))
    coarse(False); g.append(rod((0, 0, ridge+.046), .032, 2*y1+.03, UMBER, 'Y', .006, 18))
    for e in (1, -1):                                      # the roof's end boards cross at the top, as on old forest houses
        for s in (1, -1): g.append(xform(box((0, 0, .045), (.040, .024, .15), UMBER2, .006, 'Z'), T3((s*.030, e*(y1+.004+.012*s), ridge+.052)) @ R3(s*(pi/2-A), 4, 'Y')))
    g += stones((.5*W+.01, .17, ridge-.13), (.17, .17, .48), (2, 2, 7), 8)+[box((.5*W+.01, .17, ridge+.115), (.205, .205, .030), STONE[0], .008), rod((.5*W+.01, .17, ridge+.128), .050, .012, HOLE, seg=16)]      # field stone chimney
    DF = -D-.018; g += door('ForestDoor', root, .25, .49, Z0, DF, MOSS); g += [box((0, DF-.100, .035), (.34, .17, .070), STONE[1], .014), box((0, DF-.215, .016), (.38, .11, .032), STONE[0], .012)]
    for s in (1, -1): g += put(window(.15, .17, MOSS, WALNUT if s > 0 else None), T3((s*.315, DF, .375)) @ Matrix.Diagonal((.80, 1, 1, 1)))
    g += put(porthole(.066), T3((0, DF, .850)))
    for s in (1, -1): g += put(window(.19, .19, MOSS), T3((s*(W+.014), -.02, .36)) @ RZ(s*pi/2))
    g += put(window(.19, .19, MOSS), T3((-.12, -DF, .36)) @ RZ(pi))
    hood = T3((0, DF-.004, .735)) @ R3(.50, 4, 'X')       # a little roof over the door on two crooked arms
    g += [xform(box((0, -.085, 0), (.42, .17, .020), UMBER, .005, 'X'), hood)]+[xform(box(((c-2)*.083, -.088, .016), (.079, .19, .014), (MOSS, WALNUT, MOSS2, WALNUT, MOSS)[c], .004, 'Y'), hood) for c in range(5)]+[tube([(s*.178, DF, .585), (s*.178, DF-.05, .605), (s*.178, DF-.115, .675)], lambda t: .011, UMBER2, 8) for s in (1, -1)]
    for r in range(4):                                     # firewood under the eaves
        for k in range(6-r): c = (W+.075, .165+(k+r*.5)*.050, .028+r*.044); g += [rod(c, .0245, .115+q.uniform(-.01, .01), UMBER2, 'X', .003, 9), rod((c[0]+.060, *c[1:]), .0195, .008, PINE, 'X', .001, 9)]
    part('ForestBody', g, root)
    part('ForestIvy', [ivy([(-W-.02, DF-.012, .02), (-W-.005, DF-.012, .25), (-W+.02, DF-.012, .46), (-W+.09, DF-.012, .58)], .070, 34, .085, (0, -1, 0)), ivy([(-W-.022, -D+.02, .02), (-W-.022, -D+.08, .26), (-W-.022, -D+.16, .44)], .085, 30, .085, (-1, 0, 0))], root); return root

def birch():                                               # slim white trunks that lean a little apart, airy light leaves, and twigs that hang
    root = empty('tree_birch'); random.seed(27); g, L = [], []; down = Vector((0, 0, -1))
    for (x, y), lean, H, r in (((0, 0), (.10, .05), 5.3, .105), ((.20, .10), (.62, .30), 4.3, .078)):
        T = curve([Vector(p) for p in ((x, y, 0), (x+lean[0]*.25, y+lean[1]*.2, H*.30), (x+lean[0]*.75, y+lean[1]*.8, H*.66), (x+lean[0], y+lean[1], H))], 16); g.append(limb(T, lambda t: r*(1-.88*t)+.006, BARK_B, 14, 1, 1.0, .35)); az = random.random()*6
        for k in range(15 if H > 5 else 11):               # branches climb first, then bend over and hang
            f = k/(14 if H > 5 else 10); s = .34+.62*f; i = min(15, int(s*16)); p = T[i].lerp(T[i+1], s*16-i); az += 2.4; h = Vector((cos(az), sin(az), 0)); R = (1.30*(1-f)**.7+.28)*random.uniform(.85, 1.1)*(1 if H > 5 else .85)
            pt = lambda t: p+h*R*t+Vector((0, 0, R*(1.15*t-1.00*t*t))); g.append(limb([pt(j/4) for j in range(5)], lambda t: (.010+.014*R)*(1-.8*t), BARK_B if R > 1 else BARK_A, 6, 1, .7)); m = max(2, round(R/.17))
            for j in range(m+1):
                t = .30+.70*j/m; o = (h*.7+Vector((0, 0, .5))).normalized()
                for e in (1, -1, 0): sd = h.cross(Vector((0, 0, 1)))*e; z = (h*random.uniform(.2, .6)+sd*random.uniform(.5, .9)+down*random.uniform(.25, .95)*(.5+t*.6)).normalized(); L.append((pt(t)-z*.03+rvec()*.05, z, (h*.6+rvec()*.5+Vector((0, 0, .5))).normalized(), random.uniform(.40, .54), (o+sd*.4).normalized()))
        for k in range(6): a = k*2.4; h = Vector((cos(a), sin(a), 0)); L.append((T[-1]-Vector((0, 0, .10+.05*k)), (Vector((0, 0, 1))+h*.7).normalized(), (h+Vector((0, 0, .3))).normalized(), .42, (h+Vector((0, 0, .6))).normalized()))
    g.append(cards(L, TW_BIRCH, .16, .09, .68)); part('BirchMesh', put(g, qt), root); return root

def poplar():                                              # the tallest of the forest: one straight trunk, and branches that all reach upwards in a narrow crown
    root = empty('tree_poplar'); random.seed(41); g, L = [], []; up = Vector((0, 0, 1)); H = 7.0
    T = curve([Vector(p) for p in ((0, 0, 0), (.05, -.02, H*.3), (-.04, .03, H*.65), (.03, 0, H))], 20); g.append(limb(T, lambda t: .165*(1-t)**.8+.008, BARK_P, 16, 2, 1.0, .50)); az = 0; n = 27
    for k in range(n):
        f = k/(n-1); s = .20+.70*f; i = min(19, int(s*20)); p = T[i].lerp(T[i+1], s*20-i); az += 2.4; h = Vector((cos(az), sin(az), 0)); R = (.52+1.05*sin(pi*min(1, .18+.80*f))**.8)*random.uniform(.84, 1.12)*(1-.35*f)
        pt = lambda t: p+h*R*(.80*t-.18*t*t)+up*R*(.50*t+.62*t*t); g.append(limb([pt(j/4) for j in range(5)], lambda t: (.010+.020*R)*(1-.8*t), BARK_P, 6, 1, .8)); m = max(2, round(R/.27)); sd = h.cross(up)
        for j in range(m+1):
            t = .32+.68*j/m; o = (h*.85+up*.35).normalized()
            for e in (1, -1, 0): z = (h*random.uniform(.25, .7)+sd*e*random.uniform(.5, .95)+up*random.uniform(.15, .95)).normalized(); L.append((pt(t)-z*.04+rvec()*.06, z, (h*.8+rvec()*.5+up*.3).normalized(), random.uniform(.46, .62), (o+sd*e*.45).normalized()))
    for k in range(9): a = k*2.4; h = Vector((cos(a), sin(a), 0)); L.append((T[-1]-up*(.26+.07*k), (up+h*(.18+.06*k)).normalized(), (h+up*.2).normalized(), .40, (h+up*.5).normalized()))
    L = [c for c in L if c[0].z < H-1.6 or (c[1].z > .55 and c[0].xy.length < .55)]      # near the top only twigs that stand up close to the trunk: a flat one would hang in the sky by itself
    g.append(cards(L, TW_POPLAR, .14, .10, .66)); part('PoplarMesh', put(g, qt), root); return root

def rail_post(x): return [xform(rod((0, 0, .115), .0235, .25, RAIL2, 'Z', .004, 12), T3((x, 0, 0)) @ R3(.03, 4, 'Y')), xform(rod((0, 0, .2405), .0185, .004, OAK, 'Z', .001, 12), T3((x, 0, 0)) @ R3(.03, 4, 'Y'))]
def fence_rail():                                          # 2 m section from x=0 to x=2 like the painted fence: a post and two split rails
    root = empty('fence_rail'); g = rail_post(0)
    for z, dz, y in ((.095, .008, -.014), (.185, -.007, -.015)): g.append(xform(prism([(-.018, -.010), (.017, -.013), (.014, .012), (-.012, .015)], 0, .56, RAIL, .004, 'Y'), T3((-.03, y, z)) @ R3(-dz/.5, 4, 'Y') @ RZ(-pi/2)))
    part('RailMesh', g, root); return root
def fence_rail_post(): root = empty('fence_rail_post'); part('RailPostMesh', rail_post(0), root); return root

ROOTS = {'house_forest': cottage_forest(), 'tree_birch': birch(), 'tree_poplar': poplar(), 'fence_rail': fence_rail(), 'fence_rail_post': fence_rail_post()}
for n, r in ROOTS.items():
    k_ = K if n.startswith('fence') else K*UP
    for o in r.children_recursive:
        o.location *= k_
        if o.type == 'MESH': o.data.transform(Matrix.Scale(k_, 4))
bpy.context.view_layer.update(); ALL = [o for r in ROOTS.values() for o in [r]+list(r.children_recursive)]
for o in [o for o in S.objects if o not in ALL]: bpy.data.objects.remove(o)
for n, r in ROOTS.items(): P = [o.matrix_world @ v.co for o in r.children_recursive for v in o.data.vertices]; print('SIZE', n, [(round(min(p[i] for p in P), 2), round(max(p[i] for p in P), 2)) for i in range(3)], 'tris', sum(len(p.vertices)-2 for o in r.children_recursive for p in o.data.polygons))
for i in {q.image for o in ALL if o.data for m in o.data.materials for q in m.node_tree.nodes if q.type == 'TEX_IMAGE'}:
    if i.size[0] > 256 and not any(w in i.name for w in ('twig', 'bark_birch', 'bark_poplar')): i.scale(256, 256); i.pack()
for o in S.objects: o.select_set(True)
f_ = OUT+r'\assets\models\forest_village_kit.glb'; bpy.ops.export_scene.gltf(filepath=f_, use_selection=True, export_format='GLB', export_animations=False, export_image_format='AUTO'); print('GLB', os.path.getsize(f_)//1024, 'KB')

# ---- pictures: the cottage in a small clearing, with a nutcracker for scale
def copy(n, x, y, a=0, s=1):
    for o in ROOTS[n].children_recursive: c = bpy.data.objects.new(o.name, o.data); c.matrix_world = T3((x, y, 0)) @ RZ(a) @ Matrix.Scale(s, 4) @ T3(o.location); S.collection.objects.link(c)
ROOTS['tree_birch'].location = (5.6, -1.2, 0); copy('tree_birch', -5.3, 1.8, 2.1, 1.08); copy('tree_birch', 3.6, 5.5, 4, 1.15); copy('tree_birch', -2.0, 6.5, 1, 1.2); copy('tree_birch', 9.5, 3.5, 3, 1.1); copy('tree_birch', -9.5, 5, 5, 1)
ROOTS['fence_rail'].location = (-7.5, -5.0, 0); ROOTS['fence_rail_post'].location = (-1.5, -5.0, 0)
# a row of the taiga's four trees, and a stretch of that forest; fir and dead tree come from the kits the games use already
ROOTS['tree_poplar'].location = (62.4, 0, 0); copy('tree_birch', 57.4, 0)
def borrow(f, n):
    old = set(S.objects); bpy.ops.import_scene.gltf(filepath=OUT+rf'\assets\models\{f}.glb'); new = [o for o in S.objects if o not in old]; bpy.context.view_layer.update(); r = next(o for o in new if o.name.split('.')[0] == n); kids = [o for o in r.children_recursive if o.type == 'MESH']; e = empty(n+'_copy'); inv = r.matrix_world.inverted()
    for o in kids: m_ = inv @ o.matrix_world; o.data.transform(m_); o.parent = e; o.matrix_parent_inverse = Matrix(); o.matrix_basis = Matrix()
    for o in new:
        if o not in kids: bpy.data.objects.remove(o)
    return e
ROOTS['tree_fir'] = borrow('village_kit', 'tree_fir'); ROOTS['tree_dead'] = borrow('forest_kit', 'tree_dead'); ROOTS['tree_fir'].location = (52.8, 0, 0); ROOTS['tree_dead'].location = (66.8, 0, 0)
q = random.Random(14); spots = []
for _ in range(4000):
    x, y = q.uniform(-22, 22), q.uniform(-6, 34)
    if abs(x-1.5*sin(y*.25)) < 2.6 or any((x-a)**2+(y-b)**2 < 7.5 for a, b in spots): continue
    spots.append((x, y)); copy(q.choices(('tree_fir', 'tree_birch', 'tree_poplar', 'tree_dead'), (4, 4, 4, 1) if abs(x-1.5*sin(y*.25)) < 6 else (9, 4, 5, 0))[0], x-100, y, q.random()*6.28, q.uniform(.85, 1.15))
for x in (-5.5, -3.5, 1.5, 3.5, 5.5): copy('fence_rail', x, -5.0)
copy('fence_rail_post', 7.5, -5.0)
old = set(S.objects); bpy.ops.import_scene.gltf(filepath=OUT+r'\assets\models\nutcracker_mini_green.glb'); new = [o for o in S.objects if o not in old]; bpy.context.view_layer.update(); ref = empty('Scale')
P = [o.matrix_world @ v.co for o in new if o.type == 'MESH' and not o.name.startswith('Icosphere') for v in o.data.vertices]; h = max(p.z for p in P)-min(p.z for p in P)
for o in new:
    if o.name.startswith('Icosphere'): o.hide_render = True
    if o.parent is None: o.parent = ref
ref.scale = (1.8/h,)*3; ref.location = (.3, -4.6, 0); ref2 = [(59.9, -1.2), (-100.4, -2)]
for x, y in ref2:
    for o in new:
        if o.type == 'MESH' and not o.hide_render: bpy.context.view_layer.update(); c = bpy.data.objects.new(o.name, o.data); c.matrix_world = T3((x-.3, y+4.6, 0)) @ o.matrix_world; S.collection.objects.link(c)
S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True; b_ = S.world.node_tree.nodes['Background'].inputs; b_[0].default_value = (.50, .58, .72, 1); b_[1].default_value = .8
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); return o
l = bpy.data.lights.new('Sun', 'SUN'); l.energy = 3.4; l.angle = .06; l.color = (1, .88, .70); aim(bpy.data.objects.new('Sun', l), (-9, -13, 12), (0, 0, 0)); bpy.ops.mesh.primitive_plane_add(size=400); lawn = natural('Lawn', 'grass_ground.jpg', None, .9); bpy.context.object.data.materials.append(lawn)
for u in bpy.context.object.data.uv_layers.active.data: u.uv *= 166
S.render.engine = 'CYCLES'; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.render.resolution_x, S.render.resolution_y = 1200, 800; S.cycles.samples = 40; S.cycles.use_denoising = True; S.cycles.transparent_max_bounces = 48
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'
SHOTS = (('all', (-5, -19, 4.6), (.3, 0, 2.7), 40), ('cottage', (4.6, -10.5, 3.4), (0, -.5, 2.4), 36), ('birch', (10.5, -11, 2.6), (5.9, -1.0, 3.3), 36), ('fence', (-4.0, -9.6, 1.7), (-3.9, -5, .5), 38), ('trees', (59.9, -21, 3.2), (59.9, 0, 4.1), 40), ('poplar', (57.5, -11, 2.2), (62.3, 0, 4.4), 34), ('taiga', (-100.2, -12, 2.6), (-99.6, 6, 3.4), 30))
if 'trees' in sys.argv: SHOTS = SHOTS[4:]
for n, loc, tgt, lens in SHOTS:
    c_ = bpy.data.cameras.new(n); c_.lens = lens; S.camera = aim(bpy.data.objects.new(n, c_), loc, tgt); S.render.filepath = os.path.join(os.environ.get('NC_OUT', OUT+r'\renders'), 'forest_village_%s.png' % n); bpy.ops.render.render(write_still=True)
print('ALLDONE'); sys.stdout.flush(); os._exit(0)
