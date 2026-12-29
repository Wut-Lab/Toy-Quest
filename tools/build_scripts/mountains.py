# What nature adds at the end of the road out of Minute City: real-looking boulders, snow on the ground, firs with snow on them, and the mountains behind the castle towers (their shape: mountain_shape.py).
# blender -b --factory-startup --python mountains.py -- kit          -> assets\models\mountains.glb and pictures mountains_*.png. Then run town_kit.py, which packs it into home_kit.glb
import sys, os
BS = r'C:\BlenderAndAI\tools\build_scripts'+'\\'
if 'kit' not in sys.argv: sys.argv.append('kit')
exec(open(BS+'station.py', encoding='utf8').read().split('\n# ------------------------------------------------ the train.')[0]); exec(open(BS+'mountain_shape.py').read())

# ------------------------------------------------ paints: bare rock (tiles), and one picture for the whole mountain, seen from above
def rock_tex(n=512):
    a, b, c_, f = smooth(n, 40), smooth(n, 12), smooth(n, 4), smooth(n, 1.1); moss = np.clip(smooth(n, 14)+.5*c_-1.5, 0, 1)[..., None]
    col = np.array([.43, .41, .385])*(1+.025*a+.05*b+.07*c_+.09*f)[..., None]; save_tex('rock', col*(1-moss*.75)+np.array([.27, .30, .15])*(1+.12*f)[..., None]*moss*.75)
def mountain_tex(n=1024):
    v, u = np.mgrid[0:n, 0:n]/(n-1); x, z = X0+u*(X1-X0), MZ+HALFZ-v*2*HALFZ; h = height(x, z); dz, dx = np.gradient(h, 2*HALFZ/(n-1), (X1-X0)/(n-1)); steep = np.hypot(dx, dz)
    a, b, f = smooth(n, 30), smooth(n, 7), smooth(n, 1.6); band = np.sin(h*2.1+a*2.2+b*.8); mix = lambda p, q, t: p*(1-t[..., None])+q*t[..., None]
    rock = np.array([.41, .385, .36])*(1+.10*a+.09*b+.09*f+.05*band)[..., None]; col = mix(np.array([.235, .30, .10])*(1+.10*b+.10*f+.06*a)[..., None], rock, step((steep-.62+.16*b+(h-9)*.05)/.45))
    col = mix(col, np.array([.44, .37, .285])*(1+.09*b+.10*f)[..., None], step((2.5+.45*b-np.abs(z-way(x)))/.9))
    here = np.clip(1.9-np.abs(z-MZ)/34, 0, 1); col = mix(col, np.array([.90, .92, .96])*(1+.018*f+.012*b)[..., None], step((h+23*here-13-3.0*a-1.6*b)/4)*step((1.75+.75*here+.35*b+.15*f-steep)/.6)); save_tex('mountain', col)      # snow: deep in the pass, only high up to its left and right
def snow_tex(n=256): a, f = smooth(n, 20), smooth(n, 1.0); save_tex('snow', np.array([.90, .925, .965])*(1+.012*a+.03*f)[..., None])
def spray_tex(n=512):                                      # the firs' needles with snow on them: white from the middle of the twig outwards, in clumps
    i = bpy.data.images.load(OUT+r'\assets\textures\plants\spray_fir.png'); i.scale(n, n); p = np.array(i.pixels[:]).reshape(n, n, 4); t = step((.62+.55*smooth(n, 14)+.30*smooth(n, 3))/1.1)[..., None]*.9
    p[..., :3] = p[..., :3]*(1-t)+np.array([.88, .91, .96])*(.90+.10*np.clip(p[..., 1:2]*3, 0, 1))*t; o = bpy.data.images.new('spray_snow', n, n, alpha=True); o.pixels = p.ravel().tolist(); o.filepath_raw = OUT+r'\assets\textures\station\spray_snow.png'; o.file_format = 'PNG'; o.save(); return o
snow_tex(); SPRAY = spray_tex(); SNOW = tex_mat('Snow', 'snow.jpg', .8); rock_tex(); mountain_tex(); ROCK = tex_mat('Rock', 'rock.jpg', .95); MOUNT = tex_mat('Mountain', 'mountain.jpg', .95)

def boulder(name, seed, sx, sy, sz, cuts):                 # a ball with flat pieces broken off, sunk a little into the ground
    r = random.Random(seed); root = empty(name); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1); P = [(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(.25, .8))).normalized(), r.uniform(.60, .84)) for _ in range(cuts)]; k = [(Vector([r.uniform(-1, 1)*f for _ in range(3)]), r.uniform(0, 6), a) for f, a in ((3, .045), (4, .04), (8, .018), (9, .016), (15, .008), (17, .008))]
    for v in bm.verts:
        p = v.co.copy()
        for n, d in P: e = p.dot(n)-d; p -= n*max(0, e)*.94
        p *= 1+sum(a*math.sin(q.dot(v.co)+t) for q, t, a in k); v.co = (p.x*sx, p.y*sy, (p.z+.52)*sz)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if max(v.co.z for v in f.verts) < -.12], context='FACES'); part(name.title()+'Stone', [suv(obj('b', bm, ROCK, 38), 1.7)], root); return root
def mountain():
    root = empty('mountain'); nx, nz = 60, 116; bm = bmesh.new(); g = []
    for j in range(nz+1): g.append([bm.verts.new((x-X0, -(z-MZ), float(height(x, z))-.06)) for x, z in ((X0+(X1-X0)*i/nx, MZ-HALFZ+2*HALFZ*j/nz) for i in range(nx+1))])
    uv_ = bm.loops.layers.uv.new('UVMap')
    for j in range(nz):
        for i in range(nx):
            f = bm.faces.new((g[j+1][i], g[j+1][i+1], g[j][i+1], g[j][i])); f.smooth = True
            for l in f.loops: l[uv_].uv = (l.vert.co.x/(X1-X0), (l.vert.co.y+HALFZ)/(2*HALFZ))
    me = bpy.data.meshes.new('MountainMesh'); bm.to_mesh(me); bm.free(); me.materials.append(MOUNT); o = bpy.data.objects.new('MountainMesh', me); S.collection.objects.link(o); o.parent = root; return root
def capped(name, seed, *a):                                # a boulder with snow lying on top
    root = boulder(name, seed, *a); o = root.children[0]; o.data.materials.append(SNOW); r = random.Random(seed)
    for f in o.data.polygons: f.material_index = int(f.normal.z > .60 and f.center.z > .25)
    bm = bmesh.new(); bm.from_mesh(o.data); top = [f for f in bm.faces if f.material_index]; new = bmesh.ops.duplicate(bm, geom=top)['geom']; bmesh.ops.delete(bm, geom=top, context='FACES')
    for v in {v for f in new if isinstance(f, bmesh.types.BMFace) for v in f.verts}: v.co += Vector((v.normal.x*.02, v.normal.y*.02, -.012 if v.is_boundary else .075))
    bm.to_mesh(o.data); bm.free(); return root
def fir_snow():                                            # the village's fir, with snow on its branches
    had = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=OUT+r'\assets\models\slim\village_kit.glb'); new = set(bpy.data.objects)-had; root = next(o for o in new if o.name.split('.')[0] == 'tree_fir'); mine = {root, *root.children_recursive}
    for o in new-mine: bpy.data.objects.remove(o)
    for o in mine:
        for s in o.material_slots:
            for q in s.material.node_tree.nodes:
                if q.type == 'TEX_IMAGE' and 'spray_fir' in q.image.name and '_n' not in q.image.name: q.image = SPRAY; s.material.name = 'SpraySnow'
    root.name = 'tree_snow'; return root
def drifts():                                              # snow on the ground at the foot of the pass: a soft sheet that dips under the grass where it ends
    root = empty('snow'); x0, x1, hz, d = 153.0, 187.0, 34.0, .6; nx, nz = int((x1-x0)/d), int(2*hz/d); xs = np.linspace(x0, x1, nx+1); zs = np.linspace(MZ-hz, MZ+hz, nz+1); X, Z = np.meshgrid(xs, zs); n_ = rough(X*3.1, Z*3.1)*.5+rough(X*1.3+40, Z*1.3)*.5
    road = step((2.6-np.abs(Z-MZ-1.2*np.sin(np.clip((X-155.5)/15.5, 0, 1)*2*np.pi)))/1.6); H = .16*np.clip((X-158.5)/9, -1, 1)+.045*n_-.07*road*step((172-X)/6)+.02; H = np.where(H > .2, .2+(H-.2)*.4, H); H[:, 0] = H[0] = H[-1] = -.1; Y = np.maximum(height(X, Z), 0)+H
    bm = bmesh.new(); g = [[bm.verts.new((X[j, i]-X0, -(Z[j, i]-MZ), float(Y[j, i]))) for i in range(nx+1)] for j in range(nz+1)]
    for j in range(nz):
        for i in range(nx):
            if max(H[j:j+2, i:i+2].ravel()) > -.02: bm.faces.new((g[j+1][i], g[j+1][i+1], g[j][i+1], g[j][i])).smooth = True
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); part('Drifts', [suv(obj('d', bm, SNOW, 180), 2.2)], root); return root
ROOTS = [boulder('rock_round', 4, .95, .80, .78, 9), boulder('rock_tall', 11, .72, .66, 1.22, 11), mountain(), capped('rock_snow', 4, .95, .80, .78, 9), fir_snow(), drifts()]
bpy.context.view_layer.update(); ALL = [o for r in ROOTS for o in (r, *r.children_recursive)]
for o in [o for o in S.objects if o not in ALL]: bpy.data.objects.remove(o)
print('tris', {o.name: sum(len(p.vertices)-2 for p in o.data.polygons) for o in ALL if o.data})
for o in S.objects: o.select_set(True)
f_ = OUT+r'\assets\models\mountains.glb'; bpy.ops.export_scene.gltf(filepath=f_, use_selection=True, export_format='GLB', export_animations=False, export_image_format='JPEG', export_image_quality=80); print('GLB', os.path.getsize(f_)//1024, 'KB')
# ---- pictures
for r, x in zip(ROOTS, (3.5, 5.6, 7, 7.6, 9.5, 7)): r.location = (x, 0 if x == 7 else -4, 0)
S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True; b_ = S.world.node_tree.nodes['Background'].inputs; b_[0].default_value = (.74, .58, .51, 1); b_[1].default_value = .8
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); return o
l = bpy.data.lights.new('Sun', 'SUN'); l.energy = 3; l.angle = .06; l.color = (1, .84, .66); aim(bpy.data.objects.new('Sun', l), (-9, -13, 11), (0, 0, 0)); bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, -.02)); bpy.context.object.data.materials.append(mat('Lawn', (.16, .30, .10), 0, .9))
S.render.engine = 'CYCLES'; S.view_settings.view_transform = 'AgX'; S.render.resolution_x, S.render.resolution_y = 1100, 620; S.cycles.samples = 24; S.cycles.use_denoising = True
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'
for n, loc, tgt, lens in (('pass', (-22, 1, 3.2), (30, 0, 12), 26), ('rocks', (2.5, -12.5, 2.6), (6.2, -4, 1.2), 32)):
    c_ = bpy.data.cameras.new(n); c_.lens = lens; c_.clip_end = 500; S.camera = aim(bpy.data.objects.new(n, c_), loc, tgt); S.render.filepath = os.path.join(os.environ.get('NC_OUT', OUT+r'\renders'), 'mountains_%s.png' % n); bpy.ops.render.render(write_still=True)
print('ALLDONE'); sys.stdout.flush(); os._exit(0)
