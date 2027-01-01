# Lieutenant Rind, the rat soldiers' boss (rat_captain in all file names, from when he was a captain): the rat soldier's own model and moves (rats.py), in a dark coat with a red cape, a cocked hat instead of the cap, and a patch over one eye. Taller in the games (scale in SPECIES).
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
# three feathers, red, black and white, cut like Howard's (guide.py): a folded blade with snips along its edges and a pale stem; longer than his, and falling back at the tips
def feather(k, mat, stem, base, head, length, wide, rise):
    n = 30; out = Vector((cos(head), sin(head), 0)); P = [Vector(base)]; T = []
    for i in range(n+1):                                   # it rises, then bends over more and more
        t = i/n; e = math.radians(rise-(rise+32)*t**1.5); d = out*cos(e)+Vector((0, 0, sin(e))); T.append(d); P.append(P[-1]+d*(length/n))
    flat_ = Vector((-sin(head), cos(head), 0)); bm = bmesh.new(); R = []
    for i in range(n+1):
        t = i/n; w = wide*max(0, math.sin(pi*min(1, max(0, (t-.16)/.84))**.8))**.75 if t > .16 else .003; up = flat_.cross(T[i]).normalized()*-1
        if up.z < 0 or i and up.dot(last) < 0: up = -up
        last = up; side = (flat_*.80+up*.60).normalized()*(-1 if flat_.x > 0 else 1); fold = side.cross(T[i]).normalized(); row = []
        for e in (-1, 1): cut = .52 if (i in (12, 19, 25) if e < 0 else i in (14, 22)) else 1; row.append(bm.verts.new(P[i]+side*e*w*cut+fold*w*.32*cut))
        R.append((row[0], bm.verts.new(P[i]), row[1]))
    for p, q in zip(R, R[1:]): bm.faces.new((p[0], p[1], q[1], q[0])); bm.faces.new((p[1], p[2], q[2], q[1]))
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=.004); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); add('CapFeather%d' % k, bm, [mat], 'Head', False)
    roll(P[:n-1:2], .0042, stem, 'CapStem%d' % k, 'Head', 6)
FRED, FBLK, FWHT = flat('FeatherRed', (.56, .018, .022), .85), flat('FeatherBlack', (.016, .016, .020), .8), flat('FeatherWhite', (.86, .83, .76), .9)
QUILL, QUILLD = flat('FeatherStem', (.80, .74, .60), .6), flat('FeatherStemDark', (.45, .36, .24), .6)
ROOT = (.070, .035, Z+.070)                               # all three come from this one spot and fan out a little
feather(0, FRED, QUILL, ROOT, 1.75, .41, .048, 76); feather(1, FBLK, QUILL, ROOT, .95, .42, .048, 74); feather(2, FWHT, QUILLD, ROOT, .30, .40, .048, 64)
# the cape: pinned to the top of both pauldrons with a gold clasp, over their backs and down behind his arms to his heels, wider below; it goes with his body.
# No wind-up key: that is "hidden" under the cape.
bpy.data.objects.remove(bpy.data.objects['RatKey'])
#        height at the sides, height in the middle, half its width, how far back its edges are, how far back its middle is
FALL = [(.503, .486, .122, .004, .128), (.502, .470, .150, .040, .140), (.480, .445, .176, .066, .150), (.430, .400, .192, .078, .158), (.350, .330, .208, .084, .170), (.250, .240, .224, .088, .184), (.150, .145, .238, .090, .198), (.055, .055, .250, .092, .212)]
def fall(t):                                               # the same numbers, smoothly in between
    f = min(t, .9999)*(len(FALL)-1); i = int(f); g = f-i; P = [FALL[max(0, min(len(FALL)-1, i+d))] for d in (-1, 0, 1, 2)]; return [.5*(2*b_+(c_-a_)*g+(2*a_-5*b_+4*c_-d_)*g*g+(3*b_-a_-3*c_+d_)*g**3) for a_, b_, c_, d_ in zip(*P)]
def drape(inner):                                          # from half way down it is split in the middle, and the two halves part to let his tail out
    bm = bmesh.new(); n, m_ = 14, 20; G = {}; part = lambda t: .30*max(0, (t-.5)/.5)**.8
    for side in (-1, 1):
        for j in range(m_+1):
            t = j/m_; zs_, zm, W, F, K = fall(t)
            for i in range(n+1):
                if side > 0 and not i and t <= .5: G[side, j, 0] = G[-1, j, 0]; continue      # still one piece here
                a = side*(part(t)+(pi/2-part(t))*i/n); q = cos(a)**.8 if i < n else 0; f = .011*t*cos(i*1.75); G[side, j, i] = bm.verts.new(((W+f*.5)*sin(a)*(1-inner*.02), F+(K-F)*q+f*q-inner*.004, zs_+(zm-zs_)*q))
        for j in range(m_):
            for i in range(n): bm.faces.new([G[side, *k] for k in ((j, i), (j, i+1), (j+1, i+1), (j+1, i))][::side*(-1 if inner else 1)])
    return bm, [G[-1, 0, i].co.copy() for i in range(n, 0, -1)]+[G[1, 0, i].co.copy() for i in range(n+1)], [[G[sd, m_, i].co.copy() for i in range(n, 0, -1)]+[G[sd, j, 0].co.copy() for j in range(m_, m_//2-1, -1)] for sd in (-1, 1)]
bm, top_, hems = drape(0); add('CapCape', bm, [RED], 'Body'); bm = drape(1)[0]; add('CapCapeIn', bm, [REDD], 'Body'); roll(top_, .0085, GOLD, 'CapCollar', 'Body')
for k, P in enumerate(hems):                               # a gold border along the bottom and up both sides of the split
    bm = bmesh.new(); R = []; u = Vector((0, 0, 1))
    for i, p in enumerate(P):
        t = (P[min(i+1, len(P)-1)]-P[max(i-1, 0)]).normalized(); u = (u-t*u.dot(t)).normalized(); v = t.cross(u); R.append([bm.verts.new(p+(u*cos(2*pi*j/7)+v*sin(2*pi*j/7))*.0068) for j in range(7)])
    for p, q in zip(R, R[1:]): [bm.faces.new((p[j], p[(j+1) % 7], q[(j+1) % 7], q[j])) for j in range(7)]
    bm.faces.new(R[0]); bm.faces.new(R[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); add('CapHem%d' % k, bm, [GOLD], 'Body')
bm = bmesh.new()
for s in (-1, 1): [bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=r, radius2=r*.8, depth=h, matrix=Matrix.Translation((s*.122, .002, z))) for r, h, z in ((.022, .012, .504), (.013, .008, .513))]
add('CapClasp', bm, [GOLD], 'Body', False)
# plain round paws, without the pink fingers
for n in ('RatArm_L', 'RatArm_R'):
    o = bpy.data.objects[n]; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if o.material_slots[f.material_index].material.name.startswith('Wood_Pink')], context='FACES'); bm.to_mesh(o.data); bm.free()
# one eye behind a patch
E_ = [v.co.copy() for p in H.data.polygons if H.material_slots[p.material_index].material.name.startswith('RatEyeGlow') for v in [H.data.vertices[i] for i in p.vertices]]; e = [v for v in E_ if v.x > 0]; c = sum(e, Vector())/len(e); print('EYE', c)
bm = bmesh.new(); N = Vector((c.x*.9, c.y-.02, .0)).normalized(); M = Matrix.Translation(c+N*.014) @ N.to_track_quat('Z', 'Y').to_matrix().to_4x4(); bmesh.ops.create_uvsphere(bm, u_segments=18, v_segments=8, radius=1, matrix=M @ Matrix.Diagonal((.050, .050, .022, 1))); add('CapPatch', bm, [BLACK], 'Head')
# its strap: once around the head, over the brow on one side and under the ear on the other, tied behind with two loose ends
from mathutils.bvhtree import BVHTree
h_ = bmesh.new(); h_.from_mesh(H.data); bmesh.ops.delete(h_, geom=[f for f in h_.faces if f.material_index >= len(H.material_slots) or not H.material_slots[f.material_index].material.name.startswith('CaptainFur')], context='FACES'); SKIN = BVHTree.FromBMesh(h_)
SX, SY = -.50, -.20; lift = lambda x, y: c.z+SX*(x-c.x)+SY*(y-c.y); O = Vector((0, 0, lift(0, 0))); up = Vector((-SX, -SY, 1)).normalized(); ring = []
for k in range(56):
    a = 2*pi*k/56; d = Vector((cos(a), sin(a), SX*cos(a)+SY*sin(a))).normalized(); p = SKIN.ray_cast(O+d*.5, -d)[0]; ring.append((p if p else O+d*.13, d))
def band(name, pts, w, lift_, closed=True):
    bm = bmesh.new(); R = [[bm.verts.new(p+d*q+up*s*w) for s, q in ((-1, -.002), (-1, lift_), (1, lift_), (1, -.002))] for p, d in pts]; n = len(R)
    for i in range(n if closed else n-1):
        for j in range(3): bm.faces.new((R[i][j], R[(i+1) % n][j], R[(i+1) % n][j+1], R[i][j+1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return add(name, bm, [STRAP], 'Head', False)
STRAP = flat('CaptainStrap', (.045, .020, .011), .6); band('CapStrap', ring, .0095, .0055)
k_ = ring[14][0]+Vector((0, .008, 0)); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=1, matrix=Matrix.Translation(k_) @ Matrix.Diagonal((.017, .010, .014, 1)))
for s in (-1, 1):
    q = [k_+Vector((s*(.006+.022*t), .004+.012*math.sin(t*pi), -.062*t)) for t in (0, .35, .7, 1)]; V = [[bm.verts.new(p+Vector((e*.008, 0, e*s*.003))) for e in (-1, 1)] for p in q]; f = [bm.faces.new((a[0], a[1], b[1], b[0])) for a, b in zip(V, V[1:])]; bmesh.ops.solidify(bm, geom=f, thickness=.004)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); add('CapKnot', bm, [STRAP], 'Head')
# the buckle where his belts cross: a scalloped gold plate with a beaded edge, dark enamel, and a simple rat's face on it
BC = Vector((0, -.137, .392)); ENA = flat('CaptainEnamel', (.17, .008, .012), .25); IVO = flat('CaptainIvory', (.72, .68, .58), .45)
def disc(bm, x, z, r, y0, y1, seg=20, sz=1, wave=0):       # flat to the front, from depth y0 to y1 in front of the chest
    f, g = ([bm.verts.new(BC+Vector((x+(r+wave*cos(12*a))*q*cos(a), -y, z+(r+wave*cos(12*a))*q*sin(a)*sz))) for a in (2*pi*k/seg for k in range(seg))] for y, q in ((y0, 1), (y1, .94)))
    bm.faces.new(g); [bm.faces.new((f[k], f[(k+1) % seg], g[(k+1) % seg], g[k])) for k in range(seg)]
def ball(bm, x, y, z, r, sx=1, sz=1, sy=.6, u=10, v=6): bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=1, matrix=Matrix.Translation(BC+Vector((x, -y, z))) @ Matrix.Diagonal((r*sx, r*sy, r*sz, 1)))
bm = bmesh.new(); disc(bm, 0, 0, .0435, -.012, .008, 48, 1, .0022); [ball(bm, .0375*cos(a), .0085, .0375*sin(a), .0036, u=6, v=4) for a in (2*pi*k/20 for k in range(20))]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); add('CapBuckle', bm, [GOLD], 'Body', False)
bm = bmesh.new(); disc(bm, 0, 0, .0325, .0, .0095, 32); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); add('CapBuckleIn', bm, [ENA], 'Body', False)
bm = bmesh.new(); [ball(bm, s*.0150, .0095, .0135, .0095) for s in (-1, 1)]; ball(bm, 0, .0095, .0015, .0165, .98, .92, .40, 16, 8); ball(bm, 0, .0100, -.0125, .0092, .85, 1.25, .75, 12, 8); add('CapRatFace', bm, [IVO], 'Body')
bm = bmesh.new(); [ball(bm, s*.0068, .0155, .0035, .0030, 1, 1.15) for s in (-1, 1)]; ball(bm, 0, .0160, -.0205, .0036, 1.15, .9, .8); add('CapRatEyes', bm, [BLACK], 'Body')
bm = bmesh.new(); [ball(bm, s*.0150, .0140, .0135, .0052, sy=.35) for s in (-1, 1)]; add('CapRatEars', bm, [ENA], 'Body')
# a gold chain around his neck, lying on the coat and hanging in a loop around the buckle
COAT = bpy.data.objects['RatBody']; h_ = bmesh.new(); h_.from_mesh(COAT.data); SKIN = BVHTree.FromBMesh(h_); way = []
for k in range(241):
    a = 2*pi*k/240; x, q = .088*cos(a), sin(a)
    if q >= 0: z = .482-.142*q**.85; p = SKIN.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)))[0]; way.append(Vector((x, (p.y if p else -.05)-.0065, z)))
    else: way.append(Vector((x, -.055*q if abs(q) > .5 else .0275*abs(q)/.5, .490)))
way = [sum((way[(i+j) % 240] for j in range(-4, 5)), Vector())/9 for i in range(240)]; way.append(way[0]); run_ = [0]
for p, q in zip(way, way[1:]): run_.append(run_[-1]+(q-p).length)
m_ = 2*round(run_[-1]/.0118/2); bm = bmesh.new()
def at_(d): d %= run_[-1]; i = next(i for i in range(240) if run_[i+1] >= d); return way[i].lerp(way[i+1], (d-run_[i])/max(1e-9, run_[i+1]-run_[i]))
for k in range(m_):                                        # every other link stands on its edge
    d = run_[-1]*k/m_; c = at_(d); t = (at_(d+.004)-at_(d-.004)).normalized(); o = Vector((c.x, c.y, 0)).normalized(); o = (o-t*o.dot(t)).normalized(); w = t.cross(o); u, v = (w, o) if k % 2 else ((w+o*.9).normalized(), (o-w*.9).normalized()); R = []
    for i in range(8):
        b = 2*pi*i/8; e = t*cos(b)*.0088+u*sin(b)*.0060; n_ = (t*cos(b)*.0060+u*sin(b)*.0088).normalized(); R.append([bm.verts.new(c+e+(n_*cos(g)+v*sin(g))*.0024) for g in (2*pi*j/4 for j in range(4))])
    for i in range(8):
        for j in range(4): bm.faces.new((R[i][j], R[(i+1) % 8][j], R[(i+1) % 8][(j+1) % 4], R[i][(j+1) % 4]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); add('CapChain', bm, [GOLD], 'Body')
SC = [o for o in S.objects]
for o in SC: o.select_set(True)
acts = [a.name for a in bpy.data.actions]; print(acts)
f_ = OUT+r'\assets\models\rat_captain.glb'; bpy.ops.export_scene.gltf(filepath=f_, use_selection=True, export_format='GLB', export_image_format='AUTO'); print('GLB', os.path.getsize(f_)//1024, 'KB')
S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True; b_ = S.world.node_tree.nodes['Background'].inputs; b_[0].default_value = (.8, .82, .9, 1); b_[1].default_value = .8
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); return o
l = bpy.data.lights.new('Sun', 'SUN'); l.energy = 3; l.angle = .1; aim(bpy.data.objects.new('Sun', l), (-4, -6, 6), (0, 0, 0)); c_ = bpy.data.cameras.new('c'); c_.lens = 55; cam = aim(bpy.data.objects.new('c', c_), (-.9, -2.6, .95), (0, 0, .55)); S.camera = cam
S.render.engine = 'CYCLES'; S.cycles.samples = 24; S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y = 560, 700
for n, loc in (('a', (-.9, -2.6, .95)), ('b', (1.7, 2.1, 1.0)), ('c', (0, -1.25, .72)), ('d', (.75, -1.9, .95)), ('e', (2.4, .2, 1.1)), ('f', (.5, 2.7, .75))): cam.location = loc; cam.rotation_euler = (Vector((0, 0, .58))-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.render.filepath = os.path.join(os.environ.get('NC_OUT', OUT+r'\renders'), 'rat_captain_%s.png' % n); bpy.ops.render.render(write_still=True)
print('ALLDONE'); sys.stdout.flush(); os._exit(0)
