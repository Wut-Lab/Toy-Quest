# Gregg, who runs the keepsake shop in Minute City: the green denizen without a badge on the hat, with frizzy hair and a brown leather apron.
# blender -b --factory-startup --python gregg.py            -> assets\models\gregg.glb; set NC_OUT to a folder for pictures
import sys, os, random
SP = r'C:\BlenderAndAI\tools\build_scripts'
exec(open(SP+r'\weapons.py').read().split('# ------------------------------------------------ SWORD')[0])
from mathutils.bvhtree import BVHTree
T3 = Matrix.Translation; R3 = Matrix.Rotation; rnd = random.Random(9)
bpy.ops.import_scene.gltf(filepath=OUT+r'\assets\models\slim\nutcracker_mini_green.glb')
arm = next(o for o in S.objects if o.type == 'ARMATURE'); arm.data.pose_position = 'REST'; bpy.context.view_layer.update()
for o in [o for o in bpy.data.objects if o.name.startswith('Icosphere')]: bpy.data.objects.remove(o)
P = {o.name.split('_', 1)[1]: o for o in S.objects if o.type == 'MESH'}
for m in list(bpy.data.materials): m.name = m.name.split('.')[0]
def onto(part, objs):                                                    # they become part of that piece of the figure
    o = P[part]
    with bpy.context.temp_override(active_object=o, object=o, selected_objects=[o]+objs, selected_editable_objects=[o]+objs): bpy.ops.object.join()
# ---- off with the badge, the loose golden piece in the middle of the hat's front, and the plume that was stuck behind it
h = P['Head']; W = h.matrix_world; bm = bmesh.new(); bm.from_mesh(h.data); bm.faces.ensure_lookup_table(); gold = [i for i, m in enumerate(h.data.materials) if m.name == 'NC2_GoldGloss']; key = lambda v: tuple(round(q*2e4) for q in v.co)
face_at = {}
for f in bm.faces:
    if f.material_index in gold:
        for v in f.verts: face_at.setdefault(key(v), []).append(f)
seen, gone = set(), []
for f in bm.faces:
    if f.material_index not in gold or f in seen: continue
    todo, isle = [f], []; seen.add(f)
    while todo:
        q = todo.pop(); isle.append(q)
        for v in q.verts:
            for n in face_at[key(v)]:
                if n not in seen: seen.add(n); todo.append(n)
    ps = [W @ v.co for q in isle for v in q.verts]
    if max(abs(p.x) for p in ps) < .017 and max(p.y for p in ps) < -.02 and min(p.z for p in ps) > .14: gone += isle
print('badge faces', len(gone)); gone += [f for f in bm.faces if h.data.materials[f.material_index].name == 'NC2_Plume']; bmesh.ops.delete(bm, geom=gone, context='FACES'); bm.to_mesh(h.data); bm.free()
# ---- frizzy hair: little springs all over the old hair, standing out in every direction
hair = [i for i, m in enumerate(h.data.materials) if m.name == 'NC2_Silk'][0]; tris = []
for f in h.data.polygons:
    if f.material_index == hair: tris.append((W @ f.center, (W.to_3x3() @ f.normal).normalized(), f.area))
SILK = h.data.materials[hair]; mid = Vector((0, .004, .114))
def spring(p, d, l, r, thick, turns, seg=3, per=5):
    u = d.orthogonal().normalized(); v = d.cross(u); n = int(turns*per); a0 = rnd.uniform(0, 6.28); pts = []
    for i in range(n+1): t = i/n; a = a0+2*pi*turns*t; w = r*(.5+.8*t); pts.append(p+d*l*t+(u*cos(a)+v*sin(a))*w)
    out = []
    for i, q in enumerate(pts):
        t = (pts[min(n, i+1)]-pts[max(0, i-1)]).normalized(); a = t.orthogonal().normalized(); b = t.cross(a); k = thick*(1 if i < n else .5); out.append([q+(a*cos(2*pi*j/seg)+b*sin(2*pi*j/seg))*k for j in range(seg)])
    return obj('curl', rings(out), SILK, 80)
curls, used = [], []
for c, n, a in rnd.choices(tris, [t[2] for t in tris], k=2600):
    away = Vector((c.x, c.y-mid.y, (c.z-mid.z)*.5)).normalized()
    if n.dot(away) < .15 or any((c-q).length < .0040 for q in used): continue
    used.append(c); d = (away+Vector([rnd.gauss(0, .33) for _ in range(3)])).normalized(); curls.append(spring(c-d*.002, d, rnd.uniform(.009, .0155), rnd.uniform(.0014, .0023), rnd.uniform(.00075, .00105), rnd.uniform(1.6, 2.6)))
onto('Head', curls); print('curls', len(used))
# ---- the apron: brown leather that lies on the figure (a ray from outside finds how far out), with seams, a pocket and a strap round the neck
LEA, SEAM, STRAP = mat('ApronLeather', (.215, .095, .035), 0, .62), mat('ApronSeam', (.62, .42, .20), 0, .7), mat('ApronStrap', (.10, .040, .015), 0, .6)
def tree(parts):
    vs, fs = [], []
    for k in parts: o = P[k]; b = len(vs); vs += [o.matrix_world @ v.co for v in o.data.vertices]; fs += [[b+i for i in f.vertices] for f in o.data.polygons]
    return BVHTree.FromPolygons(vs, fs)
BODY = tree(('Spine', 'Hips', 'Leg_L', 'Leg_R')); AX = -.0005
def out_(a, z):                                                          # how far the figure reaches at this height, a = angle from the front
    d = Vector((sin(a), -cos(a), 0)); hit = BODY.ray_cast(Vector((0, AX, z))+d*.2, -d); return .2-hit[3] if hit[0] else 0
def sheet(zs, half, gap, cols=16, flare=0):                              # rows from the top down, half(z) = half its width as an angle
    G = []
    for z in zs: G.append([max(out_(half(z)*(2*c/cols-1)+e, z+dz) for e in (-.08, 0, .08) for dz in (-.002, 0, .002)) for c in range(cols+1)])
    for _ in range(3): G = [[(g[max(0, c-1)]+2*g[c]+g[min(cols, c+1)])/4 for c in range(cols+1)] for g in G]
    for i in range(1, len(G)): G[i] = [max(q, p-.0006) for q, p in zip(G[i], G[i-1])]      # it hangs down, it does not cling
    at = lambda i, c, o: Vector((sin(half(zs[i])*(2*c/cols-1))*(G[i][c]+gap+o+flare*i/len(zs)), AX-cos(half(zs[i])*(2*c/cols-1))*(G[i][c]+gap+o+flare*i/len(zs)), zs[i])); return at
def cloth(at, rows, cols, thick, m):
    bm = bmesh.new(); F = [[bm.verts.new(at(i, c, thick)) for c in range(cols+1)] for i in range(rows)]; B = [[bm.verts.new(at(i, c, 0)) for c in range(cols+1)] for i in range(rows)]
    for i in range(rows-1):
        for c in range(cols): bm.faces.new((F[i][c], F[i+1][c], F[i+1][c+1], F[i][c+1])); bm.faces.new((B[i][c], B[i][c+1], B[i+1][c+1], B[i+1][c]))
    rim = [(i, 0) for i in range(rows)]+[(rows-1, c) for c in range(1, cols+1)]+[(i, cols) for i in range(rows-2, -1, -1)]+[(0, c) for c in range(cols-1, 0, -1)]
    for (i, c), (j, d) in zip(rim, rim[1:]+rim[:1]): bm.faces.new((F[i][c], B[i][c], B[j][d], F[j][d]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return obj('cloth', bm, m, 40)
def cord(pts, r, m, seg=6):
    pts = [Vector(p) for p in pts]; o = []
    for i, p in enumerate(pts): t = (pts[min(len(pts)-1, i+1)]-pts[max(0, i-1)]).normalized(); u = t.cross(Vector((0, 0, 1))); u = u.normalized() if u.length > 1e-3 else Vector((1, 0, 0)); v = u.cross(t); o.append([p+u*r*cos(2*pi*k/seg)+v*r*sin(2*pi*k/seg) for k in range(seg)])
    return obj('cord', rings(o), m, 60)
zb = [.0885-.0365*i/9 for i in range(10)]; hb = lambda z: .50+.32*min(1, max(0, (.0885-z)/.030)); bib = sheet(zb, hb, .0012); TH = .0014
def stitch(at, rows, cols, dot=.0016):                                   # seams just inside the edge
    ln = [at(i, 1, TH+.0001) for i in range(rows)]+[at(rows-1, c, TH+.0001) for c in range(2, cols)]+[at(i, cols-1, TH+.0001) for i in range(rows-1, -1, -1)]; return cord(ln, .00042, SEAM, 4)
spine = [cloth(bib, 10, 16, TH, LEA), cord([bib(0, c, TH*.5)+Vector((0, 0, .0002)) for c in range(17)], .0013, STRAP), stitch(bib, 10, 16)]
for s in (0, 16):                                                        # the strap goes up over the shoulders and behind the neck
    p = bib(0, s, TH*.5); q = 1 if p.x > 0 else -1; spine.append(cord([p, p+Vector((q*.0005, .0015, .0050)), (q*.0170, -.0120, .0965), (q*.0185, .0020, .0975), (q*.0120, .0150, .0965), (0, .0190, .0955)], .0013, STRAP))
onto('Spine', spine)
zs = [.0580-.0390*i/11 for i in range(12)]; hs = lambda z: 1.32-.12*max(0, (.040-z)/.02); skirt = sheet(zs, hs, .0016, 24, .0022)
hips = [cloth(skirt, 12, 24, TH, LEA), stitch(skirt, 12, 24)]
ring_ = lambda a, z=.0560: Vector((sin(a)*(out_(a, z)+.0030), AX-cos(a)*(out_(a, z)+.0030), z)); hips.append(cord([ring_(2*pi*k/40) for k in range(41)], .0016, STRAP))
pock = lambda i, c, o: skirt(3+i, 7+c, TH+.0002+o); hips += [cloth(pock, 5, 10, .0012, LEA), cord([pock(0, c, .0010) for c in range(11)], .0008, SEAM, 5), cord([pock(i, 0, .0012) for i in range(5)]+[pock(4, c, .0012) for c in range(1, 11)]+[pock(i, 10, .0012) for i in range(3, -1, -1)], .00042, SEAM, 4)]
onto('Hips', hips)
# ---- saved with the denizens' own clips
arm.data.pose_position = 'POSE'; ad = arm.animation_data; S.render.fps = 24
for t in list(ad.nla_tracks):
    if t.name == 'Jump': ad.nla_tracks.remove(t)
ad.action = None; arm.name = 'Gregg_Rig'
for k, o in P.items(): o.name = o.data.name = 'Gregg_'+k
for o in S.objects: o.select_set(o == arm or o.parent == arm)
f_ = OUT+r'\assets\models\gregg.glb'; bpy.ops.export_scene.gltf(filepath=f_, use_selection=True, export_format='GLB', export_animations=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_optimize_animation_size=True, export_image_format='AUTO')
print('GREGG tris', {k: sum(len(p.vertices)-2 for p in o.data.polygons) for k, o in P.items()}, 'KB', os.path.getsize(f_)//1024, 'tracks', [t.name for t in ad.nla_tracks])
if 'NC_OUT' not in os.environ: sys.exit()
for t in ad.nla_tracks: t.mute = True
S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (.42, .48, .55, 1)
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
l = bpy.data.lights.new('A', 'AREA'); l.size = .4; l.energy = 3.2; lo = bpy.data.objects.new('L', l); S.collection.objects.link(lo); c = bpy.data.cameras.new('c'); c.lens = 85; c.clip_start = .01; co = bpy.data.objects.new('c', c); S.collection.objects.link(co); S.camera = co
S.render.engine = 'BLENDER_EEVEE'; S.render.resolution_x = 560; S.render.resolution_y = 700
for n, a, act, fr in (('0front', 0, None, 1), ('1three', .65, None, 1), ('2back', pi-.4, None, 1), ('3walk', -.7, 'Walk', 7)):
    for q in ad.nla_tracks: q.mute = q.name != act
    S.frame_set(fr); d = .62; aim(co, (d*sin(a), -d*cos(a), .16), (0, 0, .102)); aim(lo, (d*sin(a-.6), -d*cos(a-.6), .5), (0, 0, .1)); S.render.filepath = os.environ['NC_OUT']+f'\\gregg_{n}.png'; bpy.ops.render.render(write_still=True)
print('ALLDONE')
