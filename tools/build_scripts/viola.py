# Viola, the bandleader who battles for fun south of Peppercorn's path, the first woman among the denizens: copper braids with ribbons, a teal band jacket,
# a pleated skirt, a little cap with a feather, and a baton. With the clips a fighter needs (Attack = she gives the beat; Hit and Defeat are Marbles', see friend.py).
# blender -b --factory-startup --python viola.py            -> assets\models\viola.glb; set NC_OUT to a folder for pictures
import sys, os
SP = r'C:\BlenderAndAI\tools\build_scripts'
exec(open(SP+r'\weapons.py').read().split('# ------------------------------------------------ SWORD')[0])
from mathutils.bvhtree import BVHTree
T3 = Matrix.Translation; R3 = Matrix.Rotation
bpy.ops.import_scene.gltf(filepath=OUT+r'\assets\models\slim\nutcracker_mini_red.glb')
arm = next(o for o in S.objects if o.type == 'ARMATURE'); arm.data.pose_position = 'REST'; bpy.context.view_layer.update()
for o in [o for o in bpy.data.objects if o.name.startswith('Icosphere')]: bpy.data.objects.remove(o)
P = {o.name.split('_', 1)[1]: o for o in S.objects if o.type == 'MESH'}; bpy.data.objects.remove(P.pop('Beard'))
for m in list(bpy.data.materials): m.name = m.name.split('.')[0]
def paint(name, col, rough=.45):
    m = bpy.data.materials[name]; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    for l in list(b.inputs['Base Color'].links)+list(b.inputs['Emission Color'].links): m.node_tree.links.remove(l)
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Sheen Weight'].default_value = 0; b.inputs['Emission Strength'].default_value = 0
def onto(part, objs):                                      # they become part of that piece of the figure
    o = P[part]
    with bpy.context.temp_override(active_object=o, object=o, selected_objects=[o]+objs, selected_editable_objects=[o]+objs): bpy.ops.object.join()
TEAL_ = (.008, .165, .185); paint('NC2_JacketRed', TEAL_, .5); paint('NC2_RedLacquer', TEAL_, .3); paint('NC2_BandBrown', (.88, .82, .68), .5); paint('NC2_Gum', (.62, .05, .07), .35)
HAIR, HAIR2 = mat('ViolaHair', (.36, .075, .016), 0, .5), mat('ViolaBrow', (.17, .035, .010), 0, .55); TEAL, CREAM, CORAL = mat('ViolaTeal', TEAL_, 0, .5), mat('ViolaCream', (.90, .84, .70), 0, .6), mat('ViolaCoral', (.85, .13, .085), 0, .5)
GOLD, ROSE, DARK = mat('ViolaGold', (.86, .55, .13), .9, .3), mat('ViolaCheek', (.86, .27, .20), 0, .7), mat('ViolaLash', (.012, .008, .008), 0, .4)
# ---- off with the soldier's hat, the white hair, the moustache and the heavy eyelids; her brows are copper, and her nose is smaller
h = P['Head']; W = h.matrix_world; h.data.materials.append(HAIR2); names = [m.name for m in h.data.materials]; bm = bmesh.new(); bm.from_mesh(h.data); gone = []
for f in bm.faces:
    n, z = names[f.material_index], (W @ f.calc_center_median()).z
    if n in ('NC2_HatBlack', 'NC2_VisorGloss', 'NC2_Plume', 'NC2_Silk', 'NC2_MustachePaint', 'GAME_NC2_Lid', 'NC2_EyeWhite', 'NC2_IrisRing', 'NC2_Iris', 'NC2_Pupil') or n == 'NC2_GoldGloss' or n == 'NC2_BlackLacquer' and z < .1235: gone.append(f)
    elif n == 'NC2_BlackLacquer': f.material_index = len(names)-1
nose = {v for f in bm.faces if names[f.material_index] == 'GAME_NC2_Nose' for v in f.verts}; Wi = W.inverted()
for v in nose: p = W @ v.co; p.x *= .72; p.z = .1125+(p.z-.1125)*.66; p.y = -.0315+(p.y+.0315)*.62; v.co = Wi @ p
bmesh.ops.delete(bm, geom=gone, context='FACES'); bm.to_mesh(h.data); bm.free()
tree = BVHTree.FromPolygons([W @ v.co for v in h.data.vertices], [list(f.vertices) for f in h.data.polygons])
def front(x, z): q = tree.ray_cast(Vector((x, -.2, z)), Vector((0, 1, 0))); return q[0].y if q[0] else -.030
def tube(pts, rad, m, seg=10, flat=1.0):                   # a roll along these points; rad = how thick at each
    pts = [Vector(p) for p in pts]; rs = []
    for i, p in enumerate(pts):
        t = (pts[min(len(pts)-1, i+1)]-pts[max(0, i-1)]).normalized(); u = t.cross(Vector((0, 1, 0))); u = u.normalized() if u.length > 1e-4 else Vector((1, 0, 0)); v = u.cross(t); r = rad[i] if isinstance(rad, (list, tuple)) else rad
        rs.append([p+u*r*cos(2*pi*k/seg)+v*r*flat*sin(2*pi*k/seg) for k in range(seg)])
    return obj('tube', rings(rs), m, 70)
def smooth(P_, n=8):                                       # a soft line through a few points
    P_ = [Vector(p) for p in P_]; Q = [2*P_[0]-P_[1]]+P_+[2*P_[-1]-P_[-2]]; out = []
    for i in range(1, len(Q)-2):
        a, b, c, e = Q[i-1:i+3]
        for k in range(n): t = k/n; out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-e)*t*t+(3*b-a-3*c+e)*t**3))
    return out+[P_[-1]]
def egg(c, r, m, M=None, n=8, seg=14): o = lathe('egg', ball(1, 0, n), m, seg); return xform(o, T3(c) @ (M or Matrix()) @ Matrix.Diagonal((*r, 1)))
new = []
# ---- big eyes with lashes, rosy cheeks
EYE = [mat(n, c, 0, .12, 0, .6) for n, c in (('ViolaEyeWhite', (.93, .92, .88)), ('ViolaIris', (.10, .27, .07)), ('ViolaPupil', (.006, .006, .008)))]
for s in (1, -1):
    M = T3((s*.0120, -.0268, .1165)) @ R3(s*.38, 4, 'Z')
    for r, dep, y, m, dz in ((.0076, .0052, 0, 0, 0), (.0049, .0016, -.0046, 1, -.0002), (.0030, .0010, -.0058, 2, -.0002), (.0011, .0006, -.0064, 0, .0019)):
        new.append(xform(lathe('eye', ball(1, 0, 8), EYE[m], 18), M @ T3((-.0012*s*(y != 0)+(.0014 if dz > .001 else 0), y, dz)) @ Matrix.Diagonal((r, dep, r*1.05, 1))))
    on = lambda a, k=1.0, out=0: M @ Vector((s*.0079*k*cos(a), -.0014-out, .0083*k*sin(a)))
    new.append(tube([on(radians(a)) for a in range(14, 167, 12)], .00085, DARK, 8))
    for a in (18, 42, 66): new.append(tube([on(radians(a)), on(radians(a-3), 1.22, .0008), on(radians(a+3), 1.42, .0010)], [.0008, .0006, .0002], DARK, 6))
    x, z = s*.0215, .1055; new.append(egg((x, front(x, z)+.0004, z), (.0046, .0011, .0034), ROSE, R3(s*.55, 4, 'Z')))
# ---- her hair: smooth over the head, parted in the middle, with two long braids to the front
cy = -.0050; prof = [(.0290, .0965), (.0322, .1000), (.0338, .1080), (.0342, .1200), (.0340, .1310), (.0328, .1395), (.0288, .1455), (.0215, .1492), (.0110, .1510), (.0006, .1514)]; n = 84
shell = obj('hair', rings([[Vector((r*(1+.014*cos(30*2*pi*k/n))*cos(2*pi*k/n), cy+r*(1+.014*cos(30*2*pi*k/n))*sin(2*pi*k/n), z)) for k in range(n)] for r, z in prof], False), HAIR, 70)
bm = bmesh.new(); bm.from_mesh(shell.data); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if (c := f.calc_center_median()).y < cy-.006 and c.z < .1375-.35*abs(c.x)], context='FACES'); bm.to_mesh(shell.data); bm.free(); new.append(shell)
for s in (1, -1):
    for a, b, c, d, r in (((.0004, .1440), (.0100, .1405), (.0215, .1330), (.0325, .1215), .0046), ((.0006, .1475), (.0110, .1455), (.0245, .1395), (.0338, .1280), .0050), ((.0030, .1395), (.0100, .1370), (.0200, .1290), (.0305, .1170), .0036)):
        pts = smooth([(s*q[0], cy-(max(0, .0345**2-min(q[0], .0345)**2)**.5)*(.98 if q[1] < .142 else .86)-.0004, q[1]) for q in (a, b, c, d)]); m_ = len(pts); new.append(tube(pts, [r*(.45+.55*sin(pi*(.12+.80*i/(m_-1)))) for i in range(m_)], HAIR, 10, .62))
    way = smooth([(s*.0345, -.0120, .1190), (s*.0375, -.0190, .1080), (s*.0335, -.0290, .0960), (s*.0265, -.0335, .0840), (s*.0235, -.0340, .0710)], 10); L = [0]
    for p, q in zip(way, way[1:]): L.append(L[-1]+(q-p).length)
    def at(u):
        d = u*L[-1]; i = next((i for i in range(len(L)-1) if L[i+1] >= d), len(L)-2); k = (d-L[i])/(L[i+1]-L[i]); return way[i].lerp(way[i+1], k), (way[i+1]-way[i]).normalized()
    K = 13                                                 # the braid: strands that lean in from the left and the right in turn
    for i in range(K):
        u = i/(K-1); p, t = at(u); w = .0066-.0020*u; e = 1 if i % 2 else -1; side_ = t.cross(Vector((0, 1, 0))).normalized()
        new.append(egg(p+side_*e*w*.36, (w*.80, w*.72, w*1.10), HAIR, t.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ R3(e*.62, 4, 'Y'), 7, 12))
    p, t = at(1); new += [tube([p+t*.0008, p+t*.0042], [.0044, .0044], CORAL, 12), tube([p+t*.0040, p+t*.0085, p+t*.0135], [.0034, .0042, .0006], HAIR, 10)]      # tied with a ribbon, and a tuft
    b = p+t*.0024+Vector((0, -.0046, 0))
    for e in (1, -1): new += [egg(b+Vector((e*.0050, 0, .0010)), (.0050, .0018, .0033), CORAL, R3(e*-.28, 4, 'Y')), tube([b, b+Vector((e*.0030, -.0004, -.0055)), b+Vector((e*.0045, .0002, -.0100))], [.0012, .0019, .0017], CORAL, 8, .5)]
    new.append(egg(b, (.0019, .0018, .0021), CORAL)); new.append(egg((s*.0375, -.0135, .1035), (.0021, .0021, .0021), GOLD))      # and an earring
# ---- the band cap, tilted to one side: a gold note in front and a feather
C = T3((.0065, -.0035, .1490)) @ R3(radians(11), 4, 'Y') @ R3(radians(-4), 4, 'X')
cap = [lathe('cap', [(.0001, -.004), (.0205, -.004), (.0218, .0190), (.0190, .0205), (.0001, .0205)], TEAL, 40), lathe('rim', [(.0205, -.0045), (.0222, -.0042), (.0224, .0010), (.0208, .0014)], GOLD, 40), lathe('rim2', [(.0215, .0158), (.0229, .0160), (.0230, .0196), (.0214, .0200)], GOLD, 40)]
f_ = lambda x, z: Vector((x, -(.0226**2-x*x)**.5, z)); cap += [egg(f_(-.0022, .0052), (.0025, .0013, .0019), GOLD, R3(-.35, 4, 'Y')), tube([f_(-.0001, .0056), f_(-.0001, .0142)], .0007, GOLD, 8), tube([f_(-.0001, .0140), f_(.0022, .0122), f_(.0034, .0094)], [.0010, .0012, .0003], GOLD, 8)]
fe = smooth([(.0190, .0030, .0100), (.0235, .0040, .0230), (.0245, .0070, .0360), (.0180, .0110, .0460), (.0085, .0140, .0490)], 7); m_ = len(fe)
cap += [tube(fe, [.0011+.0052*sin(pi*min(1, (i/(m_-1))*.93+.05))**.8*(1+.10*(i % 2)) for i in range(m_)], CREAM, 12, .38), tube([p+Vector((0, -.0022, 0)) for p in fe[:-4]], .0006, GOLD, 6), egg((.0205, .0010, .0110), (.0032, .0032, .0032), CORAL)]
new += [xform(o, C) for o in cap]; onto('Head', new)
# ---- a pleated skirt with a gold hem and a petticoat under it
def pleats(r0, r1, z0, z1, m, n=112, k_=16, deep=.055, e=0):
    out = []
    for i in range(7):
        u = i/6; r = r0+(r1-r0)*u**.80; d = deep*u; out.append([Vector((r*(1+d*(abs(((q*k_/n) % 1)*2-1)*2-1)+e)*cos(2*pi*q/n), .002*0+r*.97*(1+d*(abs(((q*k_/n) % 1)*2-1)*2-1)+e)*sin(2*pi*q/n), z0+(z1-z0)*u)) for q in range(n)])
    return out
sk = pleats(.0262, .0425, .0545, .0352, TEAL); inner = [[Vector((v.x*.965, v.y*.965, v.z)) for v in ring] for ring in sk[::-1]]
skirt = [obj('skirt', rings(sk+inner, False), TEAL, 32)]
hem = [[Vector((v.x*1.004, v.y*1.004, v.z)) for v in ring] for ring in (pleats(.0262, .0425, .0545, .0352, None)[-1],)]; low = pleats(.0262, .0428, .0545, .0352, None)[-1]
skirt.append(obj('hem', rings([[Vector((v.x*k, v.y*k, v.z+dz)) for v in low] for k, dz in ((.955, .0034), (1.003, .0034), (1.022, .0002), (.955, 0))]+[[Vector((v.x*.955, v.y*.955, v.z+.0034)) for v in low]], False), GOLD, 32))
pet = pleats(.0240, .0405, .0520, .0328, None, k_=22, deep=.075); skirt.append(obj('petticoat', rings(pet+[[Vector((v.x*.96, v.y*.96, v.z)) for v in ring] for ring in pet[::-1]], False), CREAM, 32)); onto('Hips', skirt)
# ---- lace at her collar, with a brooch
def frill(z0, z1, w0, w1, y0): return obj('frill', rings([[Vector((x_*w, y_, z)) for x_, y_ in [(q/12-1, y0-.0016-.0011*cos(q*pi)) for q in range(25)]+[(1-q/12, y0+.0012) for q in range(25)]] for z, w in ((z0, w0), ((z0+z1)/2, (w0+w1)/2+.0010), (z1, w1))]), CREAM, 40)
yb = min((P['Spine'].matrix_world @ v.co).y for v in P['Spine'].data.vertices); onto('Spine', [frill(.0700, .0610, .0060, .0072, yb-.0002), frill(.0765, .0680, .0066, .0086, yb-.0016), frill(.0835, .0750, .0060, .0096, yb-.0030), egg((0, yb-.0058, .0800), (.0028, .0016, .0028), GOLD), egg((0, yb-.0072, .0800), (.0016, .0010, .0016), CORAL)])
# ---- the baton, held like a pencil
fa = P['ForeArm_R']; vs = [fa.matrix_world @ v.co for v in fa.data.vertices]; z0 = min(p.z for p in vs); lowest = [p for p in vs if p.z < z0+.010]; hc = sum(lowest, Vector())/len(lowest); d = Vector((.20, -.86, .48)).normalized()
onto('ForeArm_R', [tube([hc-d*.010, hc+d*.006, hc+d*.040], [.0013, .0012, .0007], CREAM, 8), egg(hc-d*.0115, (.0031, .0031, .0031), CORAL), egg(hc+d*.0405, (.0011, .0011, .0011), GOLD)])
# ---- clips: up goes the baton, and down for the first beat; the rest and the way it is saved are friend.py's
clips = open(SP+r'\friend.py').read().split('# ---- clips')[1]
beat = """clip('Attack', [(0, {}), (.18, {'Spine': (-10, 0, 0), 'Head': (-8, 0, 0), 'UpperArm_L': (-125, 0, 0), 'UpperArm_R': (-140, 0, 0), 'ForeArm_L': (-25, 0, 0), 'ForeArm_R': (-25, 0, 0), 'up': .002}), (.26, {'Spine': (-12, 0, 0), 'Head': (-10, 0, 0), 'UpperArm_L': (-140, 0, 0), 'UpperArm_R': (-155, 0, 0), 'ForeArm_L': (-20, 0, 0), 'ForeArm_R': (-20, 0, 0), 'up': .003}),
  (.34, {'Hips': (6, 0, 0), 'Spine': (14, 0, 0), 'Head': (8, 0, 0), 'UpperArm_L': (-40, 0, 0), 'UpperArm_R': (-55, 0, 0), 'ForeArm_L': (-10, 0, 0), 'ForeArm_R': (-10, 0, 0)}), (.50, {'Hips': (4, 0, 0), 'Spine': (10, 0, 0), 'UpperArm_L': (-60, 0, 0), 'UpperArm_R': (-75, 0, 0), 'ForeArm_L': (-20, 0, 0), 'ForeArm_R': (-20, 0, 0)}), (.80, {})])
"""
a, b = clips.index("clip('Attack'"), clips.index("clip('Hit'"); clips = '#'+clips[:a]+beat+clips[b:]
exec(clips.replace("'Friend_", "'Viola_").replace(r'\friend.glb', r'\viola.glb').replace("'FRIEND tris'", "'VIOLA tris'").replace(r'\\f_', r'\\vi_').replace("'\\\\f_{n}", "'\\\\vi_{n}"))
