# Pieces of the dark forest that the map puts in place (layout.py): two trees, tree_oak and tree_dead, and for its battle screen two clumps of glowing mushrooms, the same as in the forest itself (forest.py).
# blender -b --factory-startup --python forest_kit.py      -> assets\models\forest_kit.glb (origins on the ground)
exec(open(r'C:\BlenderAndAI\tools\build_scripts\forest.py', encoding='utf8').read().split('\nr = random.Random(12)')[0])
root.name = 'forest_kit'
for k, n in enumerate(('glow_shroom_teal', 'glow_shroom_violet')):
    r = random.Random(5+k); g = []
    for i in range(5):
        a, d = i*2.4, 0 if i == 0 else r.uniform(.13, .36); h = .42 if i == 0 else r.uniform(.12, .28)
        for q in shroom(h, h*r.uniform(.42, .58), k, r.uniform(.05, .28), a): q.data.transform(T3((cos(a)*d, sin(a)*d, 0))); g.append(q)
    q = join(n+'_mesh', g); e = empty(n); e.parent = root; q.parent = e
# ---- the trees, in metres: an oak with a short stout trunk and a wide crown that is turning brown, and a dead tree, bare and broken off at the top
TW_OAK = natural('Leaves_Oak', 'twig_oak.png', .4, .55); MOSS = natural('Moss', 'grass_ground.jpg', None, 1); UP_ = Vector((0, 0, 1))
coarse_limb, way = limb, bend
def limb(*a):                                              # these keep every bend: the village's trees have fewer
    global KIT; KIT = False; o = coarse_limb(*a); KIT = True; return o
def bend(a, b, sag=.12, wob=.05, n=6): return curve(way(a, b, sag, wob, n), n+4)
def tree(name, obs): q = join(name+'_mesh', obs); e = empty(name); e.parent = root; q.parent = e
def oak():
    random.seed(17); T = curve([Vector(p) for p in ((0, 0, -.1), (.06, .03, .5), (-.06, .04, 1.05), (.05, -.02, 1.6))], 12); g = [limb(T, lambda t: .30*(1-.30*t), BARK_A, 14, 3, 1.1, .55)]
    B = [((0, 0, 3.35), 1.05), ((1.15, -.15, 2.75), .80), ((-1.10, .25, 2.85), .82), ((.15, -1.05, 2.80), .76), ((-.15, 1.10, 2.80), .80), ((.62, .62, 3.75), .66), ((-.55, -.50, 3.85), .66)]
    for i, (c, r) in enumerate(B):                         # crooked limbs out to each mass of leaves, and thinner ones through it
        P = bend(T[12 if i in (0, 5, 6) else 9+i % 3], Vector(c)-UP_*r*.1, -.10, .24, 9); g.append(limb(P, lambda t: .135*(1-.66*t), BARK_A, 7, 2, .9))
        for k in range(4): d = rvec(); d.z = abs(d.z)*.6; g.append(limb(bend(P[random.randint(4, 9)], Vector(c)+d.normalized()*r*.88, .05, .2, 5), lambda t: .040*(1-.8*t), BARK_A, 4, 1, .7))
    for a in (.6, 2.4, 4.4, 5.5): h = Vector((cos(a), sin(a), 0)); g.append(limb([h*.12+UP_*.42, h*.42+UP_*.10, h*.80-UP_*.03], lambda t: .10*(1-.6*t), BARK_A, 8, 1, .8))      # roots
    tree('tree_oak', g+[cards(crown(B, .54, 17), TW_OAK)])
def dead():
    random.seed(23); T = curve([Vector(p) for p in ((0, 0, -.1), (.10, .02, .7), (-.08, .05, 1.5), (.14, -.05, 2.3), (.05, .02, 3.05))], 18); g = [limb(T, lambda t: .23*(1-.52*t), BARK_D, 14, 3, 1.1, .50)]
    for a, h, o in ((0, .34, .06), (1.3, .20, .07), (2.5, .42, .06), (3.7, .16, .07), (5.0, .28, .06)): b = T[-1]+Vector((cos(a), sin(a), 0))*o; g.append(limb([b-UP_*.12, b+UP_*h*.6, b+UP_*h+Vector((cos(a), sin(a), 0))*.03], lambda t: .055*(1-t)+.003, BARK_D, 6, 1, .8))      # splinters where the top broke off
    for i, a, L, e in ((6, .3, 1.35, .55), (8, 2.7, 1.65, .70), (11, 4.4, 1.25, .45), (13, 1.4, 1.30, .85), (15, 3.4, 1.05, .75), (16, 5.6, .95, .9), (4, 5.0, .42, .3)):      # bare branches, each with a few twigs
        h = Vector((cos(a), sin(a), 0)); P = bend(T[i], T[i]+h*L+UP_*L*e, -.16, .22, 6); r0 = .055+.022*L; g.append(limb(P, lambda t: r0*(1-.86*t), BARK_D, 7, 1, .8))
        for k in range(3 if L > .5 else 0): p = P[4+2*k-(k == 2)]; d = (h.cross(UP_)*random.choice((1, -1))*random.uniform(.5, 1)+h*.5+UP_*random.uniform(.2, .9)).normalized(); Q = bend(p, p+d*random.uniform(.35, .70), -.1, .18, 4); g.append(limb(Q, lambda t: .022*(1-.8*t), BARK_D, 4, 1, .6)); g.append(limb(bend(Q[3], Q[3]+(d+rvec()*.8).normalized()*.28, 0, .2, 4), lambda t: .011*(1-.7*t), BARK_D, 3, 1, .6))
    for a in (.2, 1.7, 3.1, 4.2, 5.4): h = Vector((cos(a), sin(a), 0)); g.append(limb([h*.10+UP_*.34, h*.36+UP_*.09, h*.74-UP_*.03], lambda t: .075*(1-.65*t), BARK_D, 7, 1, .8))
    tree('tree_dead', g)
BARK_D = natural('Bark_Dead', 'bark_dead.jpg', None, .95); oak(); dead()
keep = {root, *root.children_recursive}
for q in [q for q in S.objects if q not in keep]: bpy.data.objects.remove(q)
for q in S.objects: q.select_set(True)
f_ = OUT+r'\assets\models\forest_kit.glb'; bpy.ops.export_scene.gltf(filepath=f_, use_selection=True, export_format='GLB', export_animations=False); print('GLB', os.path.getsize(f_)//1024, 'KB', {q.name: len(q.data.polygons) for q in root.children_recursive if q.data}); 
if 'NC_OUT' in os.environ:
    for q in root.children: q.location.x = {'tree_oak': -1.9, 'tree_dead': 2.2}.get(q.name, 30)
    c = bpy.data.cameras.new('c'); c.lens = 50; co = bpy.data.objects.new('c', c); co.location = (0, -10.5, 2.0); co.rotation_euler = (Vector((0, 0, 2.2))-co.location).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(co); S.camera = co
    l = bpy.data.lights.new('s', 'SUN'); l.energy = 3; lo = bpy.data.objects.new('s', l); lo.rotation_euler = (.8, .2, .5); S.collection.objects.link(lo); S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (.35, .42, .5, 1)
    S.render.engine = 'CYCLES'; S.cycles.samples = 32; S.render.resolution_x, S.render.resolution_y = 1100, 800; S.render.filepath = os.environ['NC_OUT']+'\\forest_kit.png'; bpy.ops.render.render(write_still=True)
print('ALLDONE'); sys.stdout.flush(); os._exit(0)
