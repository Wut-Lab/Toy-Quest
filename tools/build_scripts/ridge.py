# The ridge along Ridge Line Road (its shape: ridge_shape.py): one mesh, finer where it is steep, with one picture painted for it: grass on top, layered rock on the cliffs.
# blender -b --factory-startup --python ridge.py -- kit      -> assets\models\ridge.glb and a picture. Then run station.py -- kit, which packs it into station_kit.glb
import sys, os
BS = r'C:\BlenderAndAI\tools\build_scripts'+'\\'
if 'kit' not in sys.argv: sys.argv.append('kit')
exec(open(BS+'station.py', encoding='utf8').read().split('\n# ------------------------------------------------ the train.')[0]); exec(open(BS+'ridge_shape.py').read())
NX, NF, NS, NB, NT = 230, 26, 6, 16, 26; NR = NF+NS+NB+NT      # columns; rows on the face, on the ledge, on the wall behind it, and over the top
def blocks(x, h, wide=2.6, tall=1.5, lean=.30):                                          # the rock is broken into blocks lying in tilted layers: how far each one stands out (0..1), and how near the next crack is (0 = in it)
    x, h = x+.42*waves(x*.9, h*1.3)+.10*waves(h*3.7, x*3.7), h+.34*waves(h*1.1+9, x*.8)+.08*waves(x*4.1+5, h*4.1); u, v = (x+lean*h)/wide, (h+.22*x)/tall; a, b = np.floor(u), np.floor(v); d1 = np.full(u.shape, 9.); d2 = d1.copy(); out = np.zeros(u.shape); rnd_ = lambda i, j, k: np.abs(np.sin(i*127.1+j*311.7+k*74.7)*43758.5453) % 1
    for i in (-1, 0, 1):
        for j in (-1, 0, 1): c, e = a+i, b+j; d = np.maximum(np.abs(c+.5+.34*(2*rnd_(c, e, 1)-1)-u), np.abs(e+.5+.30*(2*rnd_(c, e, 2)-1)-v)); new = d < d1; d2 = np.where(new, d1, np.minimum(d2, d)); out = np.where(new, rnd_(c, e, 3), out); d1 = np.where(new, d, d1)
    return out, np.clip((d2-d1)/.10, 0, 1)
_x = np.linspace(RX0, RX1, 4000); _l = np.r_[0, np.cumsum(np.hypot(np.hypot(np.diff(_x), np.diff(foot(_x))), np.diff(ridge(_x, foot(_x)+2.6))*(np.abs(_x[1:]-12) < 7)))]; ls = np.linspace(0, _l[-1], NX+1); xs = np.interp(ls, _l, _x)      # evenly along the foot of the rock (and up the ends of the ledge), not along x: the picture is stretched nowhere
# rows: a little below the ground, up the face, along the ledge, up the wall behind it, then on over the top (where there is no ledge, they just run on)
f_ = np.r_[-.08, np.linspace(0, 1, NF)**1.15]; X = np.repeat(xs[None], NR+1, 0); L = np.repeat(ls[None], NR+1, 0); F, W = foot(xs), ramp(xs); near_ = F+f_[:, None]*W; k_ = smoothstep((xs-LX0+2.6)/1.6)*smoothstep((LX1+2.6-xs)/1.6); back = np.maximum(near_[-1]+.4, (near_[-1]+3)*(1-k_)+(wall(xs)-.03)*k_)
run = lambda a, b, n, p=1: a+np.linspace(0, 1, n+1)[1:, None]**p*(b-a); shelf_ = run(near_[-1], back, NS); wall_ = run(back, back+1.2, NB); far_ = run(wall_[-1], RZ1, NT, 1.12); Z = np.vstack([near_, shelf_, wall_, far_]); H = ridge(X, Z); H[0] = -.25
g = grown(xs)[None]*smoothstep(H/1.2)*np.maximum((1-smoothstep((np.arange(NR+1)-NF+2)/5))[:, None], ledge(xs)[None]*np.clip(np.minimum(np.arange(NR+1)-NF-NS, NF+NS+NB-np.arange(NR+1))/3, 0, 1)[:, None])
def rock_face(x, h): (a, c), (b, e) = blocks(x, h), blocks(x+40, h*1.0+17, .95, .62, -.2); m = smoothstep(.55+.75*waves(x*.6, h*.6)); return .72*a+.28*b, 1-(1-c)*(.35+.65*m)*.75-(1-e)*(1-m)*.32      # big blocks and small ones; most cracks are only hinted at
out, crack = rock_face(L, H)
push = g*(.28*waves(L*.8, H*.9)+1.05*(out-.5)-.20*(1-crack)+.05*waves(L*3.1, H*3.3)); Z2 = np.maximum(Z-push, F-.35)      # ledges and cracks: the rock steps in and out towards the road
edge = np.hypot(ridge(X, Z+.1)-ridge(X, Z-.1), ridge(X+.1, Z)-ridge(X-.1, Z))/.2      # how steep it is there
def paint(nu=4096, nv=2048):                               # u = along the road, v = the rows, evenly: a third of the picture is the face
    v, u = np.mgrid[0:nv, 0:nu].astype(np.float32); r = v/(nv-1)*NR; c = u/(nu-1)*NX; i, j = np.minimum(r.astype(int), NR-1), np.minimum(c.astype(int), NX-1); a, b = r-i, c-j
    at = lambda G: (G[i, j]*(1-b)+G[i, j+1]*b)*(1-a)+(G[i+1, j]*(1-b)+G[i+1, j+1]*b)*a
    x, z, h, st, l_ = (at(G) for G in (X, Z2, H, np.minimum(edge, 6), L)); sh, cr = rock_face(l_, h); im = bpy.data.images.load(OUT+r'\assets\textures\plants\grass_ground.jpg'); n = im.size[0]; tex = np.array(im.pixels[:], np.float32).reshape(im.size[1], n, 4)[..., :3]
    # the lawn's own picture, laid like the lawn's, so that no seam shows at the foot
    grass = tex[((-z/2.3) % 1*im.size[1]).astype(int) % im.size[1], ((x/2.3) % 1*n).astype(int) % n]
    q = lambda s: smooth(2048, s*1.7)[(h*70).astype(int) % 2048, (l_*70).astype(int) % 2048]; f1, f2, f3 = q(26), q(5), .75*q(1.0)+.5*q(.45); band = np.sin(h*5.2+f1*1.1+waves(l_*.3, h)*2)
    rock = np.array([.50, .455, .405], np.float32)*(1+.10*f1+.07*f2+.13*f3+.08*band+.42*(sh-.5)-.10*np.clip(q(9)*np.abs(q(3)), 0, 2))[..., None]*(.50+.50*smoothstep((cr-.2)/.8))[..., None]
    moss = smoothstep((f1*.6+f2*.35-.75)/.5)*.6; rock = rock*(1-moss[..., None])+np.array([.25, .30, .13])*(1+.12*f3)[..., None]*moss[..., None]
    k = smoothstep((st-1.15+.30*f2+.20*f1)/.5)[..., None]; dirt = np.exp(-((st-1.0+.3*f2)/.35)**2)[..., None]*.45*smoothstep(h/.6)[..., None]; col = grass*(1-dirt)+np.array([.36, .28, .19])*(1+.1*f3)[..., None]*dirt; col = col*(1-k)+rock*k
    save_tex('ridge', col)
paint(); RIDGE = tex_mat('Ridge', 'ridge.jpg', .95)
root = empty('ridge'); bm = bmesh.new(); G = [[bm.verts.new((X[j, i], -Z2[j, i], H[j, i]-.03*(H[j, i] < .02))) for i in range(NX+1)] for j in range(len(Z))]; uv_ = bm.loops.layers.uv.new('UVMap')
for j in range(NR):
    for i in range(NX):
        if j > NF+1 and H[j:j+2, i:i+2].max() < .01: continue      # flat ground needs no second skin
        f = bm.faces.new((G[j+1][i], G[j+1][i+1], G[j][i+1], G[j][i])); f.smooth = True
        for l, (a, b) in zip(f.loops, ((j+1, i), (j+1, i+1), (j, i+1), (j, i))): l[uv_].uv = (b/NX, a/NR)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); me = bpy.data.meshes.new('RidgeMesh'); bm.to_mesh(me); bm.free(); me.materials.append(RIDGE); me.set_sharp_from_angle(angle=radians(30)); o = bpy.data.objects.new('RidgeMesh', me); S.collection.objects.link(o); o.parent = root
exec(open(BS+'forest_gate.py', encoding='utf8').read()); gate = forest_gate('forest_gate')
for q in [q for q in S.objects if q not in (root, o, gate, *gate.children)]: bpy.data.objects.remove(q)
bpy.context.view_layer.update(); print('tris', sum(len(p.vertices)-2 for p in me.polygons), 'highest', round(float(H.max()), 1))
for q in S.objects: q.select_set(True)
p_ = OUT+r'\assets\models\ridge.glb'; bpy.ops.export_scene.gltf(filepath=p_, use_selection=True, export_format='GLB', export_animations=False, export_image_format='JPEG', export_image_quality=80); print('GLB', os.path.getsize(p_)//1024, 'KB')
# ---- a quick picture
S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True; b_ = S.world.node_tree.nodes['Background'].inputs; b_[0].default_value = (.74, .62, .58, 1); b_[1].default_value = 1.1
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); return o
l = bpy.data.lights.new('Sun', 'SUN'); l.energy = 2; l.angle = .3; aim(bpy.data.objects.new('Sun', l), (30, 20, 40), (0, -70, 0)); bpy.ops.mesh.primitive_plane_add(size=400, location=(0, -70, -.02)); gm = natural('Turf', 'grass_ground.jpg', None, .95); bpy.context.object.data.materials.append(gm)
S.render.engine = 'BLENDER_EEVEE'; S.view_settings.view_transform = 'AgX'; S.render.resolution_x, S.render.resolution_y = 1100, 620
for n, loc, tgt in (('along', (22, -lane3(22)+3, 4.6), (12, -69, 3.4)), ('gate', (.6, -5.5, 2.1), (0, 0, 1.5)), ('over', (48, -40, 30), (12, -74, 0))):
    c_ = bpy.data.cameras.new(n); c_.lens = 24; c_.clip_end = 500; S.camera = aim(bpy.data.objects.new(n, c_), loc, tgt); S.render.filepath = os.path.join(os.environ.get('NC_OUT', OUT+r'\renders'), 'ridge_%s.png' % n); bpy.ops.render.render(write_still=True)
print('ALLDONE'); sys.stdout.flush(); os._exit(0)
