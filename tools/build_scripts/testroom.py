# The old test room: light panels with glowing blue lines, two boxes to jump on, and now a gap in two walls with the dark forest behind it (forest_gate.py). For the time being it is what you come to when you walk into the forest behind Clock Repair.
# blender -b --factory-startup --python testroom.py      -> assets\models\testroom_inside.glb and a picture       (origin = middle of the floor; the front wall, towards +z in the game, is at -Y)
import sys, os
BS = r'C:\BlenderAndAI\tools\build_scripts'+'\\'
sys.argv.append('kit'); exec(open(BS+'station.py', encoding='utf8').read().split('\n# ------------------------------------------------ the train.')[0])
H, T = 6.0, 4.5                                            # half the room, its height
def grid(name, base, tint, line, cells, width, glow, minor):      # one square picture holds 2 x 2 cells: panels in two shades, and the lines that glow
    n = 512; v, u = (np.mgrid[0:n, 0:n]+.5)/n*2; d = np.minimum(np.abs(u-np.round(u)), np.abs(v-np.round(v))); m = np.minimum(np.abs(u*4-np.round(u*4)), np.abs(v*4-np.round(v*4)))/4; soft = lambda q, w: np.clip((w-q)*n/2+.5, 0, 1)
    major, fine = soft(d, width), soft(m, .003)*minor; check = ((np.floor(u)+np.floor(v)) % 2)[..., None]; line = np.array(line); col = np.array(base)*(1-check*.35)+np.array(tint)*check*.35; k = np.clip(major+fine*.5, 0, 1)[..., None]*.35
    save_tex(name, col*(1-k)+line*k); save_tex(name+'_glow', line*np.clip(major*glow+np.exp(-d/.03)*.3*glow+fine*.25, 0, 1)[..., None])
    mt = tex_mat(name, name+'.jpg', .35); nt = mt.node_tree; b = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED'); i = nt.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(TEX+name+'_glow.jpg'); nt.links.new(i.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.0; return mt, 2*cells
PANEL = grid('grid', (.86, .88, .90), (.74, .76, .79), (.45, .85, 1), 1.0, .012, .9, 1); CRATE = grid('grid_box', (.60, .64, .70), (.60, .64, .70), (.40, .90, 1), .25, .03, 1, 0)
def plane(name, pts, uvs, m):
    me = bpy.data.meshes.new(name); me.from_pydata(pts, [], [(0, 1, 2, 3)]); me.materials.append(m[0]); L = me.uv_layers.new(name='UVMap').data
    for l, q in zip(L, uvs): l.uv = (q[0]/m[1], q[1]/m[1])
    q = bpy.data.objects.new(name, me); S.collection.objects.link(q); q.parent = root; return q
root = empty('testroom_inside')
sq = lambda a, b: [(-a, -b), (a, -b), (a, b), (-a, b)]; plane('Floor', [(x, y, 0) for x, y in sq(H, H)], sq(H, H), PANEL); plane('Ceiling', [(x, y, T) for x, y in sq(H, H)[::-1]], sq(H, H)[::-1], PANEL)
up = [(-H, 0), (H, 0), (H, T), (-H, T)]; GW, GH = 2.7, 3.7      # the gap: half its width, its height
def gapped(name, s):
    fs = [[(a, c), (b, c), (b, d), (a, d)] for a, b, c, d in ((-H, -GW, 0, T), (GW, H, 0, T), (-GW, GW, GH, T))]; me = bpy.data.meshes.new(name); me.from_pydata([(s*x, s*H, z) for f in fs for x, z in f], [], [(4*i, 4*i+1, 4*i+2, 4*i+3) for i in range(3)]); me.materials.append(PANEL[0]); L = me.uv_layers.new(name='UVMap').data
    for l, q in zip(L, [q for f in fs for q in f]): l.uv = (q[0]/PANEL[1], q[1]/PANEL[1])
    q = bpy.data.objects.new(name, me); S.collection.objects.link(q); q.parent = root
gapped('WallBack', 1); gapped('WallFront', -1); plane('WallRight', [(H, -x, z) for x, z in up], up, PANEL); plane('WallLeft', [(-H, x, z) for x, z in up], up, PANEL)
for x, y, hx, hy, h in ((-3.4, -1.4, .8, .8, .5), (3.2, -1.0, 1.2, .8, .8)):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); q = obj('Furniture', bm, CRATE[0], 30); q.data.transform(T3((0, 0, h/2)) @ Matrix.Diagonal((2*hx, 2*hy, h, 1))); suv(q, CRATE[1]); q.location = (x, y, 0); q.parent = root
exec(open(BS+'forest_gate.py', encoding='utf8').read())
i_ = bpy.data.images.load(OUT+r'\assets\textures\plants\dirt_patch.png'); w_ = i_.size[0]; a_ = np.array(i_.pixels[:]).reshape(w_, w_, 4)[int(.32*w_):int(.72*w_), int(.32*w_):int(.72*w_), :3]; a_ = np.vstack([a_, a_[::-1]]); save_tex('soil', np.hstack([a_, a_[:, ::-1]]))      # the path's own dirt, mirrored so that it tiles
def soil(par):
    m = tex_mat('Soil', 'soil.jpg', .95); q = plane('GateSoil', [(-3.2, 0, -.01), (3.2, 0, -.01), (3.2, 5, -.01), (-3.2, 5, -.01)], [(-3.2, 0), (3.2, 0), (3.2, 5), (-3.2, 5)], (m, 2.3)); q.parent = par
    p = [(-3.2, .02), (-3.2, 5), (3.2, 5), (3.2, .02)]                                              # and night all round, so that no gap between the trees shows the outside
    for i, f in enumerate([[(*p[j], 0), (*p[j+1], 0), (*p[j+1], T), (*p[j], T)] for j in range(3)]+[[(*c, T) for c in p]]): plane('GateNightGlass', f, [(0, 0)]*4, (bpy.data.materials['Dark'], 1)).parent = par
for way, y, turn in (('Back', H, 0), ('Front', -H, pi)):      # a gap in each wall, and the dark forest behind it. It hides together with its wall
    w_ = forest_gate(way+'Way', ((-2.6, 1.75, .85, 7), (2.65, 1.85, .85, 7), (-2.3, 2.8, .95, 12), (2.4, 2.9, .9, 12), (-1.0, 3.8, 1.0, 3), (1.1, 3.9, 1.0, 4))); soil(w_); w_.parent = root; w_.location = (0, y, 0); w_.rotation_euler.z = turn
bpy.context.view_layer.update(); keep = {root, *root.children_recursive}
for q in [q for q in S.objects if q not in keep]: bpy.data.objects.remove(q)
for i in {n.image for q in keep if q.data for m in q.data.materials for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image}:
    if i.size[0] > 512: i.scale(512, 512); i.pack()
for q in S.objects: q.select_set(True)
f_ = OUT+r'\assets\models\testroom_inside.glb'; bpy.ops.export_scene.gltf(filepath=f_, use_selection=True, export_format='GLB', export_animations=False, export_image_format='AUTO', export_image_quality=85); print('GLB', os.path.getsize(f_)//1024, 'KB', [q.name for q in root.children_recursive])
print('ALLDONE'); sys.stdout.flush(); os._exit(0)
