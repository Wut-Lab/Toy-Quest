# Captain Rind, the rat soldiers' boss: the rat soldier's own model and moves (rats.py), in a dark coat with a red cape, a cocked hat instead of the cap, and a patch over one eye. Taller in the games (scale in SPECIES).
# blender -b --factory-startup --python rat_captain.py          -> assets\models\rat_captain.glb and a picture
import bpy, bmesh, os, sys, math, numpy as np
from mathutils import Vector, Matrix
from math import pi, cos, sin
OUT = r'C:\BlenderAndAI'; S = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=OUT+r'\game_versions\v2\godot\rat_soldier.glb'); rig = bpy.data.objects['RatSoldier']
for o in [o for o in bpy.data.objects if o.name.startswith('Icosphere')]: bpy.data.objects.remove(o)
def tint(im, gain, name):                                  # the same painted grain in another colour
    a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); a = a.reshape(-1, 4); v = a[:, :3].mean(1); v = v/v.mean(); n = bpy.data.images.new(name, *im.size); b = np.ones_like(a); b[:, :3] = np.clip(v[:, None]*np.array(gain), 0, 1); n.pixels.foreach_set(b.ravel()); n.pack(); return n
NEW = {}
def recolour(m, gain, name):
    if name not in NEW:
        k = m.copy(); k.name = name; t = [n for n in k.node_tree.nodes if n.type == 'TEX_IMAGE' and any(l.to_socket.name == 'Base Color' for l in n.outputs[0].links)]
        if t: t[0].image = tint(t[0].image, gain, name)
        else: next(n for n in k.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (*[c**2.2 for c in gain], 1)
        NEW[name] = k
    return NEW[name]
def flat(name, col, rough=.5, metal=0): m = bpy.data.materials.new(name); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; return m
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    for s in o.material_slots:
        n = s.material.name if s.material else ''
        if n.startswith('Wood_Purple'): s.material = recolour(s.material, (.115, .135, .20), 'CaptainNavy')
        elif n.startswith('Wood_Grey'): s.material = recolour(s.material, (.30, .285, .285), 'CaptainFur')
        elif n.startswith('BowSatin'): s.material = flat('CaptainBow', (.42, .02, .02))
GOLD = next(m for m in bpy.data.materials if m.name.startswith('Gold')); NAVY = NEW['CaptainNavy']; RED = flat('CaptainRed', (.36, .012, .016), .7); REDD = flat('CaptainRedDark', (.16, .006, .010), .8); BLACK = flat('CaptainBlack', (.010, .010, .013), .45); FEA = flat('CaptainFeather', (.62, .06, .05), .8)
H = bpy.data.objects['RatHead']; bm = bmesh.new(); bm.from_mesh(H.data); hat = [i for i, s in enumerate(H.material_slots) if s.material.name.startswith(('CaptainNavy', 'Wood_Yellow'))]; zs = [v.co.z for f in bm.faces if f.material_index in hat for v in f.verts]; print('HAT', min(zs), max(zs))
lo = min(zs)-.004; gone = [f for f in bm.faces if f.calc_center_median().z > lo and f.material_index in hat or all(v.co.z > lo+.03 for v in f.verts) and abs(f.calc_center_median().x) < .12 and f.calc_center_median().z > .86]; bmesh.ops.delete(bm, geom=gone, context='FACES'); bm.to_mesh(H.data); bm.free()
bpy.data.objects.remove(bpy.data.objects['RatFeather'])
def add(name, bm, mats, bone, smooth=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in mats]; [setattr(p, 'use_smooth', smooth) for p in me.polygons]; o = bpy.data.objects.new(name, me); S.collection.objects.link(o)
    me.uv_layers.new(name='UVMap'); o.vertex_groups.new(name=bone).add(range(len(me.vertices)), 1, 'REPLACE'); o.parent = rig; o.modifiers.new('Armature', 'ARMATURE').object = rig; return o
# the cocked hat: a crown, and a brim turned up in front and behind with a gold edge
Z = lo+.005; bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=1, matrix=Matrix.Translation((0, .005, Z)) @ Matrix.Diagonal((.118, .122, .105, 1))); add('CapCrown', bm, [NAVY], 'Head')
def brim(s, e=0, top=.165, mats=(NAVY,)):
    bm = bmesh.new(); n = 24; A, B = [], []
    for k in range(n+1):
        u = 2*k/n-1; x = u*.235; h = top*(1-abs(u)**2.2)+.035*abs(u)**3+.01; y = .005+s*(.128*math.sqrt(max(0, 1-(u*.98)**2))+.006+e); A.append(bm.verts.new((x, y, Z-.018))); B.append(bm.verts.new((x, y+s*.030*(1-u*u), Z-.018+h)))
    for k in range(n): bm.faces.new((A[k], A[k+1], B[k+1], B[k])[::s])
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=.010); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm, [v for v in B]
def roll(pts, r, m, name, bone, seg=7):
    bm = bmesh.new(); P = [Vector(p) for p in pts]; R = []
    for i, p in enumerate(P):
        t = (P[min(i+1, len(P)-1)]-P[max(i-1, 0)]).normalized(); a = t.cross(Vector((0, 1, .01))).normalized(); b = t.cross(a); R.append([bm.verts.new(p+(a*cos(2*pi*k/seg)+b*sin(2*pi*k/seg))*r) for k in range(seg)])
    for p, q in zip(R, R[1:]):
        for k in range(seg): bm.faces.new((p[k], p[(k+1) % seg], q[(k+1) % seg], q[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return add(name, bm, [m], bone)
for s, top in ((-1, .165), (1, .185)):
    bm, B = brim(s, 0, top); edge = [(2*k/24-1) for k in range(25)]; pts = [(u*.235, .005+s*(.128*math.sqrt(max(0, 1-(u*.98)**2))+.006)+s*.030*(1-u*u), Z-.018+top*(1-abs(u)**2.2)+.035*abs(u)**3+.01) for u in edge]; add('CapBrim%d' % (s+1), bm, [NAVY], 'Head'); roll(pts, .0085, GOLD, 'CapEdge%d' % (s+1), 'Head')
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=.036, radius2=.036, depth=.016, matrix=Matrix.Translation((0, -.168, Z+.065)) @ Matrix.Rotation(pi/2, 4, 'X')); add('CapBadge', bm, [GOLD], 'Head', False)
bm = bmesh.new(); [bm.verts.new(p) for p in ((-.018, -.179, Z+.053), (.020, -.179, Z+.056), (.020, -.179, Z+.076))]; bm.faces.new(bm.verts[:]); bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=.006); add('CapCheese', bm, [RED], 'Head', False)
for k in range(3):                                         # a big red plume at the back of it
    bm = bmesh.new(); L, R = [], []; n = 9
    for i in range(n+1): t = i/n; c = Vector((.05+.03*k+.13*t, .09+.17*t, Z+.06+.17*math.sin(t*2.2)+.03*k*t)); w = .030*math.sin(pi*min(1, t*.92+.08))+.003; L.append(bm.verts.new(c+Vector((0, -w, w*.5)))); R.append(bm.verts.new(c+Vector((0, w, -w*.5))))
    for i in range(n): bm.faces.new((L[i], L[i+1], R[i+1], R[i]))
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=.006); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); add('CapPlume%d' % k, bm, [FEA], 'Head')
# the cape, from his shoulders to his heels, wider below; it goes with his body
bm = bmesh.new(); g = []; n, m_ = 18, 9
for j in range(m_+1):
    t = j/m_; row = []
    for i in range(n+1): a = pi*(.02+.96*i/n); r = .165+.085*t+.016*t*cos(i*2.1); row.append(bm.verts.new((r*cos(a)*1.02, .020+r*sin(a)*.95, .490-.43*t)))
    g.append(row)
for j in range(m_):
    for i in range(n): bm.faces.new((g[j][i], g[j+1][i], g[j+1][i+1], g[j][i+1]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); d = bm.copy(); add('CapCape', bm, [RED], 'Body')
for v in d.verts: v.co.x *= .975; v.co.y = .020+(v.co.y-.020)*.97
bmesh.ops.reverse_faces(d, faces=d.faces); add('CapCapeIn', d, [REDD], 'Body'); roll([(.167*cos(pi*(.02+.96*i/n))*1.02, .020+.167*sin(pi*(.02+.96*i/n))*.95, .494) for i in range(n+1)], .013, GOLD, 'CapCollar', 'Body')
# one eye behind a patch
E_ = [v.co.copy() for p in H.data.polygons if H.material_slots[p.material_index].material.name.startswith('RatEyeGlow') for v in [H.data.vertices[i] for i in p.vertices]]; e = [v for v in E_ if v.x > 0]; c = sum(e, Vector())/len(e); print('EYE', c)
bm = bmesh.new(); N = Vector((c.x*.9, c.y-.02, .0)).normalized(); M = Matrix.Translation(c+N*.014) @ N.to_track_quat('Z', 'Y').to_matrix().to_4x4(); bmesh.ops.create_uvsphere(bm, u_segments=18, v_segments=8, radius=1, matrix=M @ Matrix.Diagonal((.050, .050, .022, 1))); add('CapPatch', bm, [BLACK], 'Head')
SC = [o for o in S.objects]
for o in SC: o.select_set(True)
acts = [a.name for a in bpy.data.actions]; print(acts)
f_ = OUT+r'\assets\models\rat_captain.glb'; bpy.ops.export_scene.gltf(filepath=f_, use_selection=True, export_format='GLB', export_image_format='AUTO'); print('GLB', os.path.getsize(f_)//1024, 'KB')
S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True; b_ = S.world.node_tree.nodes['Background'].inputs; b_[0].default_value = (.8, .82, .9, 1); b_[1].default_value = .8
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); return o
l = bpy.data.lights.new('Sun', 'SUN'); l.energy = 3; l.angle = .1; aim(bpy.data.objects.new('Sun', l), (-4, -6, 6), (0, 0, 0)); c_ = bpy.data.cameras.new('c'); c_.lens = 55; cam = aim(bpy.data.objects.new('c', c_), (-.9, -2.6, .95), (0, 0, .55)); S.camera = cam
S.render.engine = 'CYCLES'; S.cycles.samples = 24; S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y = 560, 700
for n, loc in (('a', (-.9, -2.6, .95)), ('b', (1.7, 2.1, 1.0))): cam.location = loc; cam.rotation_euler = (Vector((0, 0, .58))-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.render.filepath = os.path.join(os.environ.get('NC_OUT', OUT+r'\renders'), 'rat_captain_%s.png' % n); bpy.ops.render.render(write_still=True)
print('ALLDONE'); sys.stdout.flush(); os._exit(0)
