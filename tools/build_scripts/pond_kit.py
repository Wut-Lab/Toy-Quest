# The pond north of Pine Block Village: its water, a small dock, a rowing boat, a toy sailing boat, stepping stones, reeds and water lilies, the sign in the hidden harbour and its treasure chest.
# The plants look real, made things look like toys. Everything is built in metres, fronts face -Y. The shore's shape: pond_shape.py.
# blender -b --factory-startup --python pond_kit.py          -> assets\models\pond_kit.glb and the picture pond_kit.png. Then town_kit.py, which puts the pieces into home_kit.glb
import sys, os, textwrap
BS = r'C:\BlenderAndAI\tools\build_scripts'+'\\'
if 'kit' not in sys.argv: sys.argv.append('kit')
exec(open(BS+'station.py', encoding='utf8').read().split('\n# ------------------------------------------------ the train.')[0])
exec(open(BS+'pond_shape.py', encoding='utf8').read())
_p = open(BS+'mountain_pass.py', encoding='utf8').read(); exec(_p[_p.index('LOG, LOGD, ENDS = '):_p.index('def snowy(')]); exec(_p[_p.index('def chest('):_p.index('def stage():')].replace('Ledge', 'Cove'))
REED, REED2, TAIL, PAD, PAD2, PETAL, HEART = mat('ReedLeaf', (.10, .22, .045), 0, .62), mat('ReedPale', (.26, .33, .09), 0, .66), mat('ReedTail', (.13, .055, .022), 0, .9), mat('LilyPad', (.045, .20, .05), 0, .42), mat('LilyPadOld', (.13, .25, .06), 0, .45), mat('LilyPetal', (.92, .74, .78), 0, .5), mat('LilyHeart', (.90, .58, .07), 0, .6)
WET, MOSS, SAIL = mat('PondStone', (.115, .118, .112), 0, .5), mat('PondMoss', (.09, .16, .035), 0, .9), mat('SailCloth', (.88, .82, .68), 0, .8)
def ripples(n=512):                                        # one tile of small waves from all sides, as a normal map; it repeats without a seam
    r = np.random.default_rng(3); y, x = np.mgrid[0:n, 0:n]/n*2*pi; h = np.zeros((n, n))
    for _ in range(46): a, b = r.integers(-9, 10, 2); k = max(1, hypot(a, b)); h += np.sin(a*x+b*y+r.uniform(0, 2*pi))/k**1.15
    gx, gy = (np.roll(h, -1, 1)-np.roll(h, 1, 1)), (np.roll(h, -1, 0)-np.roll(h, 1, 0)); s = 2.6; v = np.dstack([-gx*s, -gy*s, np.ones_like(h)]); v /= np.linalg.norm(v, axis=2, keepdims=True)
    i = bpy.data.images.new('pond_n', n, n); i.colorspace_settings.name = 'Non-Color'; i.pixels.foreach_set(np.dstack([v*.5+.5, np.ones_like(h)]).astype('f4').ravel()); i.filepath_raw = TEX+'pond_n.png'; i.file_format = 'PNG'; i.save(); i.pack(); return i
WATER = mat('PondWater', (.020, .060, .058), 0, .07); t_ = WATER.node_tree; j_ = t_.nodes.new('ShaderNodeTexImage'); j_.image = ripples(); q_ = t_.nodes.new('ShaderNodeNormalMap'); q_.inputs['Strength'].default_value = .5
t_.links.new(j_.outputs[0], q_.inputs['Color']); t_.links.new(q_.outputs[0], next(x for x in t_.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Normal'])
def water():                                               # where it stands in the world; the games move its little waves
    root = empty('pond_water'); n = 72; vs = [Vector((POND_AT[0], -POND_AT[1], .045))]+[Vector((x, -z, .045)) for x, z in (bank(2*pi*k/n) for k in range(n))]
    raw('PondWater', vs, [(0, 1+(k+1) % n, 1+k) for k in range(n)], [(v.x/3.1, v.y/3.1) for v in vs], WATER, [Vector((0, 0, 1))]*len(vs)).parent = root; return root
def dock():                                                # planks on posts; x runs along it, its middle at the origin, the ramp at the -X end
    root = empty('pond_dock'); g = []; r = random.Random(2); L, W, H = DOCK[1]-DOCK[0], DOCK[3], DOCK[4]; n = round(L/.24)
    for k in range(n): g.append(bx(None, (L/n-.022, 2*W+r.uniform(-.05, .05), .06), PINE if k % 3 else OAK, .008, 0, T3((-L/2+L*(k+.5)/n, r.uniform(-.02, .02), H-.03+r.uniform(-.004, .004))) @ RZ(r.uniform(-.01, .01))))
    for y in (-W+.14, W-.14): g.append(bx((0, y, H-.11), (L, .09, .10), LOGD, .01))
    a = math.atan2(H, .8); g += [bx(None, (.20, 2*W-.06, .05), PINE, .008, 0, T3((-L/2-.8*(k+.5)/4, 0, H*(1-(k+.5)/4)-.02)) @ R3(-a, 4, 'Y')) for k in range(4)]
    for x in (-L/2+.5, -.3, L/2-.12):
        for s in (1, -1): h = H+(.62 if x > 1 else .16); g += [cyl((x, s*(W+.02), h/2-.05), .075, h+.1, LOG, 'Z', 14), cyl((x, s*(W+.02), h+.01), .088, .035, RED, 'Z', 14)]
    for k in range(4): g.append(xform(lathe('coil', [(.055, -.016), (.075, 0), (.055, .016), (.035, 0), (.055, -.016)], CREAM, 14), T3((L/2-.12, W+.02, H+.30+.035*k)) @ Matrix.Diagonal((1.5, 1.5, 1, 1))))
    part('DockWood', g, root); return root
def hull(L, B, H, m, rim, keel=.0):                        # a boat's shell: pointed at the +X end, flat at the other; open at the top
    n, k = 14, 8; vs, fs = [], []
    for i in range(n+1):
        t = i/n; w = B/2*(1-max(0, (t-.35)/.65)**2.3)*(.78+.22*min(1, t/.35)); up = H*(1+.28*max(0, (t-.4)/.6)**2)
        for j in range(k+1): a = pi*j/k; vs.append(Vector((-L/2+L*t+(.06*L*abs(cos(a)) if i == n else 0), -w*cos(a)*(1+.0*j), up-(up-keel)*sin(a)**.75)))
    for i in range(n):
        for j in range(k): b = i*(k+1)+j; fs.append((b, b+k+1, b+k+2, b+1))
    fs.append(tuple(range(k+1))); o = raw('hull', vs, fs, [(v.x, v.y) for v in vs], m); g = [o]; q = o.copy(); q.data = o.data.copy(); S.collection.objects.link(q); q.data.flip_normals(); g.append(q)      # seen from inside, too
    for j in (0, k): g.append(pipe([tuple(vs[i*(k+1)+j]) for i in range(n+1)], .035*L/2.3 if L > 1 else .012, rim, 7))
    return g+[pipe([tuple(vs[j]) for j in (0, k)], .035*L/2.3 if L > 1 else .012, rim, 7)]
def rowboat():
    root = empty('rowboat'); g = hull(2.3, 1.0, .42, RED, CREAM); g += [bx((x, 0, .30), (.24, w, .045), PINE, .01) for x, w in ((-.62, .86), (.12, .92))]+[bx((-.25, 0, .13), (1.1, .42, .03), OAK, .008)]
    for s in (1, -1): M = T3((-.25, s*.20, .36)) @ RZ(-s*.06) @ R3(.02, 4, 'Y'); g += [xform(rod((0, 0, 0), .022, 1.15, PINE, 'X', .004, 10), M), bx(None, (.36, .12, .025), GREEN, .01, 0, M @ T3((.62, 0, 0)))]
    part('RowboatWood', g, root); return root
def sailer():                                              # the boat that gets stuck
    root = empty('toy_boat'); g = hull(.62, .27, .15, BLUE, CREAM); g += [bx((-.02, 0, .135), (.42, .20, .02), PINE, .004), rod((.03, 0, .46), .012, .66, PINE, 'Z', .003, 10), rod((-.09, 0, .22), .009, .30, PINE, 'X', .002, 8), sphere((.03, 0, .80), .022, GOLD, 1, 10)]
    for tri in ([(-.23, .235), (.015, .235), (.015, .74)], [(.045, .215), (.27, .205), (.045, .66)]): g.append(prism([(x, z) for x, z in tri], -.006, .006, SAIL, 0))
    g += [prism([(.03, .80), (.03, .87), (-.10, .835)], -.004, .004, RED, 0), prism([(-.185, .30), (.015, .30), (.015, .345), (-.162, .345)], -.009, .009, RED, 0), prism([(-.120, .43), (.015, .43), (.015, .475), (-.098, .475)], -.009, .009, RED, 0)]
    part('ToyBoatWood', g, root); return root
def stone():
    root = empty('step_stone'); r = random.Random(5); g = []
    def slab(rad, z0, z1, m, n=16): e = [rad*(1+.07*sin(3*a+1)+.05*sin(5*a)) for a in (2*pi*k/n for k in range(n))]; vs = [Vector((e[k % n]*q*cos(2*pi*k/n), e[k % n]*q*sin(2*pi*k/n), z)) for q, z in ((1.12, z0), (1.05, z1-.04), (.90, z1)) for k in range(n)]; f = [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k) for i in range(2) for k in range(n)]+[tuple(2*n+k for k in range(n))]; return raw('slab', vs, f, [(v.x, v.y) for v in vs], m)
    g.append(slab(.47, -.02, .24, WET)); q = slab(.30, .225, .247, MOSS); q.data.transform(T3((-.08, .07, 0))); g.append(q); part('StoneMesh', g, root); return root
def reeds():
    root = empty('reeds'); r = random.Random(8); g = []
    for k in range(30):                                    # long leaves that bend over at the tip
        a, d = r.uniform(0, 2*pi), .42*r.random()**.6; h, lean, w, m = r.uniform(.75, 1.35), r.uniform(.10, .42), r.uniform(.016, .026), REED if r.random() < .75 else REED2; n = 5; b = Vector((d*cos(a), d*sin(a), 0)); f = a+r.uniform(-.7, .7); o = Vector((cos(f), sin(f), 0)); s = Vector((-sin(f), cos(f), 0)); vs = []
        for i in range(n+1): t = i/n; c = b+o*lean*t**2.2*h+Vector((0, 0, h*(t-.12*t**4*lean*3))); ww = w*(1-t)**.6 if i < n else .001; vs += [c-s*ww, c+s*ww]
        fs = [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(n)]; g += [raw('leaf', vs, fs, [(0, 0)]*len(vs), m), raw('leaf', vs, [q[::-1] for q in fs], [(0, 0)]*len(vs), m)]
    for k in range(5): a, d, h = r.uniform(0, 2*pi), .30*r.random(), r.uniform(1.05, 1.45); x, y = d*cos(a), d*sin(a); g += [rod((x, y, h/2), .008, h, REED2, 'Z', .001, 6), cyl((x, y, h-.10), .027, .19, TAIL, 'Z', 9), rod((x, y, h+.06), .005, .13, REED2, 'Z', .001, 5)]
    part('ReedMesh', g, root); return root
def lily():
    root = empty('lily'); r = random.Random(3); g = []
    for x, y, s, m in ((0, 0, .27, PAD), (.44, .16, .21, PAD2), (.10, .47, .24, PAD), (-.36, .24, .17, PAD), (.30, -.33, .19, PAD)):
        n = 16; a0 = r.uniform(0, 6); vs = [Vector((x, y, .058))]+[Vector((x+s*cos(a), y+s*sin(a), .062+.006*sin(3*a))) for a in (a0+.22+(2*pi-.44)*k/n for k in range(n+1))]; g.append(raw('pad', vs, [(0, k+1, k+2) for k in range(n)], [(v.x, v.y) for v in vs], m))
    for ring, (n, l, up) in enumerate(((8, .125, .35), (7, .10, .8), (5, .07, 1.2))):
        for k in range(n):
            a = 2*pi*k/n+.3*ring; o = Vector((cos(a), sin(a), 0)); s = Vector((-sin(a), cos(a), 0)); c = Vector((.10, .47, .075)); vs = [c+o*.015, c+o*l*.55*cos(up)+s*.026+Vector((0, 0, l*.55*sin(up))), c+o*l*cos(up)+Vector((0, 0, l*sin(up)+.008)), c+o*l*.55*cos(up)-s*.026+Vector((0, 0, l*.55*sin(up)))]
            g += [raw('petal', vs, [(0, 1, 2, 3)], [(0, 0)]*4, PETAL), raw('petal', vs, [(3, 2, 1, 0)], [(0, 0)]*4, PETAL)]
    g.append(sphere((.10, .47, .10), .022, HEART, 1, 8)); part('LilyMesh', g, root); return root
def harbour_sign():
    root = empty('harbour_sign'); g = [bx((0, .03, .55), (.07, .05, 1.10), LOGD, .01), bx(None, (.86, .05, .40), PINE, .012, 0, T3((0, -.01, .92)) @ R3(.05, 4, 'Y'))]
    g += [xform(text(t, s, m, .008), T3((0, -.042, z)) @ R3(.05, 4, 'Y')) for t, s, m, z in (('Secret Harbour', .105, RED, .99), ('Tell nobody.', .080, GREEN, .84))]; part('HarbourSign', g, root); return root
def garden_chest():                                        # the one in the garden at the end of the village's west road holds only gold. Made before the other one, as they share their names at first
    root = chest(); own = {o.name: o for o in root.children_recursive}
    for k in ('CoveLoot0', 'CoveLoot1'):
        for o in (*own[k].children_recursive, own[k]): bpy.data.objects.remove(o)
    own['CoveLoot2'].name = 'CoveLoot0'; own['CoveLoot2'].location.x = 0
    for o in (root, *root.children_recursive): o.name = o.name.replace('Cove', 'Garden')
    return root
def mend_chest():                                          # behind the repair shop in Lantern Village: a Pepper Spray, the same bottle as on Barley's counter (city_rooms.py)
    import ast
    root = chest(); own = {o.name: o for o in root.children_recursive}; c_ = open(BS+'city_rooms.py', encoding='utf8').read(); space = dict(globals())
    for k in ('CoveLoot0', 'CoveLoot1', 'CoveLoot2'):
        for o in (*own[k].children_recursive, own[k]): bpy.data.objects.remove(o)
    for q in ast.walk(ast.parse(c_)):
        if isinstance(q, ast.FunctionDef) and q.name == 'sprayer' or isinstance(q, ast.Assign) and isinstance(q.targets[0], ast.Tuple) and getattr(q.targets[0].elts[0], 'id', '') == 'APPLE': exec(textwrap.dedent(ast.get_source_segment(c_, q, padded=True)), space)
    q = space['sprayer'](); [o.data.transform(o.matrix_basis) for o in q]
    for o in q: o.matrix_basis = Matrix()
    o = join('MendLoot0', q); o.data.transform(Matrix.Scale(1.7, 4) @ T3((-.04, 0, -.095))); o.parent = root; o.matrix_local = T3((0, 0, .42))
    for o in (root, *root.children_recursive): o.name = o.name.replace('Cove', 'Mend')
    return root
def cove_chest():                                          # only a Spare Spring and gold in this one: the Patch Kit goes, and the gold moves up to its number
    root = chest(); own = {o.name: o for o in root.children_recursive}; q = own['CoveLoot1']
    for o in (*q.children_recursive, q): bpy.data.objects.remove(o)
    own['CoveLoot2'].name = 'CoveLoot1'; return root
GC = garden_chest(); MC = mend_chest(); ROOTS = [water(), dock(), rowboat(), sailer(), stone(), reeds(), lily(), harbour_sign(), cove_chest(), GC, MC]
bpy.context.view_layer.update(); ALL = [o for r in ROOTS for o in (r, *r.children_recursive)]
for o in [o for o in S.objects if o not in ALL]: bpy.data.objects.remove(o)
for i in {n.image for q in ALL if q.data for m in q.data.materials if m for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image}:
    if i.size[0] > 512: i.scale(512, 512); i.pack()
print('tris', {o.name: sum(len(p.vertices)-2 for p in o.data.polygons) for o in ALL if o.data})
for o in S.objects: o.select_set(True)
f_ = OUT+r'\assets\models\pond_kit.glb'; bpy.ops.export_scene.gltf(filepath=f_, use_selection=True, export_format='GLB', export_animations=False, export_image_format='AUTO'); print('GLB', os.path.getsize(f_)//1024, 'KB')
# ---- a picture of the pieces
ROOTS[0].location = (0, -41, -.03)
for r, at in zip(ROOTS[1:], ((-2.6, 1.2), (-2.4, -1.6), (-.4, -1.9), (.7, -1.8), (1.9, .6), (1.7, -1.6), (3.4, 1.0), (4.6, 0), (5.9, 0), (5.2, -1.3))): r.location = (*at, .02)
S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True; b_ = S.world.node_tree.nodes['Background'].inputs; b_[0].default_value = (.74, .62, .62, 1); b_[1].default_value = .8
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); return o
l = bpy.data.lights.new('Sun', 'SUN'); l.energy = 3; l.angle = .06; aim(bpy.data.objects.new('Sun', l), (-9, -9, 9), (0, 0, 0))
S.render.engine = 'CYCLES'; S.view_settings.view_transform = 'AgX'; S.render.resolution_x, S.render.resolution_y = 1500, 800; S.cycles.samples = 24; S.cycles.use_denoising = True
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'; c_ = bpy.data.cameras.new('c'); c_.lens = 34; S.camera = aim(bpy.data.objects.new('c', c_), (.6, -7.4, 3.2), (.6, 0, .4)); S.render.filepath = os.path.join(os.environ.get('NC_OUT', OUT+r'\renders'), 'pond_kit.png'); bpy.ops.render.render(write_still=True)
print('ALLDONE'); sys.stdout.flush(); os._exit(0)
