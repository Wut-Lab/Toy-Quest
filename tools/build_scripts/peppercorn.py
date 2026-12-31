# Peppercorn, who battles for fun behind the clock repair shop: a red denizen with black hair and beard, the green ones' coat stripes and round glasses,
# with the clips a fighter needs (Attack = a mighty sneeze, Hit, Defeat; the last two are Marbles', see friend.py) next to the denizens' own.
# blender -b --factory-startup --python peppercorn.py            -> assets\models\peppercorn.glb; set NC_OUT to a folder for pictures
import sys, os, re
SP = r'C:\BlenderAndAI\tools\build_scripts'
exec(open(SP+r'\weapons.py').read().split('# ------------------------------------------------ SWORD')[0])
from mathutils.bvhtree import BVHTree
T3 = Matrix.Translation; R3 = Matrix.Rotation
bpy.ops.import_scene.gltf(filepath=OUT+r'\assets\models\slim\nutcracker_mini_red.glb')
arm = next(o for o in S.objects if o.type == 'ARMATURE'); arm.data.pose_position = 'REST'; bpy.context.view_layer.update()
for o in [o for o in bpy.data.objects if o.name.startswith('Icosphere')]: bpy.data.objects.remove(o)
P = {o.name.split('_', 1)[1]: o for o in S.objects if o.type == 'MESH'}
for m in list(bpy.data.materials): m.name = m.name.split('.')[0]
def paint(name, col, rough=.45):
    m = bpy.data.materials[name]; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    for l in list(b.inputs['Base Color'].links)+list(b.inputs['Emission Color'].links): m.node_tree.links.remove(l)
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Sheen Weight'].default_value = 0; b.inputs['Emission Strength'].default_value = 0
def onto(part, objs):                                                    # they become part of that piece of the figure
    o = P[part]
    with bpy.context.temp_override(active_object=o, object=o, selected_objects=[o]+objs, selected_editable_objects=[o]+objs): bpy.ops.object.join()
HAIR = (.012, .011, .013); paint('NC2_Silk', HAIR, .55); paint('NC2_MustachePaint', HAIR, .5)
paint('NC2_BandBrown', (.010, .010, .012), .4)                           # the bars on his coat: the green one's, but black
WHITE = mat('PepperWhite', (.90, .89, .85), 0, .5); BLACK_ = bpy.data.materials['NC2_BandBrown']
o = P['Spine']; W_ = o.matrix_world; o.data.materials.append(WHITE); n_ = 0       # and their gold trim is white
for f in o.data.polygons:
    c = W_ @ f.center
    if o.data.materials[f.material_index].name.startswith('NC2_Gold') and c.y < -.008 and .0605 < c.z < .0865 and abs(c.x) < (.029 if c.z < .0775 else .0225): f.material_index = len(o.data.materials)-1; n_ += 1
print('trim', n_)
# ---- a bushier beard with a white stripe down the middle, like a skunk's
o = P['Beard']; M_ = o.matrix_world; bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(M_); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True, smooth=.6)
zs = [v.co.z for v in bm.verts]; top, low = max(zs), min(zs); my = sum(v.co.y for v in bm.verts)/len(bm.verts)
for v in bm.verts:
    u = (top-v.co.z)/(top-low); full = sin(pi*min(1, u*.80+.10))**.8; x, y_ = v.co.x, v.co.y
    lock = 1+.06*sin(x*700+3*sin(u*5))*min(1, u*4)+.045*sin(u*17+x*160)*min(1, u*4)               # locks of hair
    v.co.x = x*(1+.34*full)*lock; v.co.y = my+(y_-my)*(1+.80*full)*lock-.0020*full; v.co.z -= .003*u
def hw(z): u = (top-z)/(top-low); return .0046*max(0, 1-(u/.86)**2.2)**.75+.0005*sin(u*21) if u < .84 else 0      # half as wide as the white patch: broad under his lip, running out in a point
geo = lambda: bm.verts[:]+bm.edges[:]+bm.faces[:]
for k in range(1, 26): bmesh.ops.bisect_plane(bm, geom=geo(), plane_co=(0, 0, top-(top-low)*k/26), plane_no=(0, 0, 1))
for v in bm.verts:                                         # its edge runs along the hair
    w = hw(v.co.z)
    if .0006 < w and abs(abs(v.co.x)-w) < .0011: v.co.x = w*(1 if v.co.x > 0 else -1)
bm.transform(M_.inverted()); bm.to_mesh(o.data); bm.free(); o.data.materials.append(WHITE)
for f in o.data.polygons:
    c = M_ @ f.center; f.use_smooth = True
    if abs(c.x) < hw(c.z)-.00015: f.material_index = len(o.data.materials)-1
# ---- round glasses with dark rims, a little way down his nose
def tube(pts, r, m, seg=8, close=False):
    pts = [Vector(p) for p in pts]; rs = []
    for i, p in enumerate(pts):
        a, b = (pts[i-1], pts[(i+1) % len(pts)]) if close else (pts[max(0, i-1)], pts[min(len(pts)-1, i+1)]); t = (b-a).normalized(); u = t.cross(Vector((0, 1, 0)) if close else Vector((0, 0, 1))); u = u.normalized() if u.length > 1e-4 else Vector((1, 0, 0)); v = u.cross(t)
        rs.append([p+u*r*cos(2*pi*k/seg)+v*r*sin(2*pi*k/seg) for k in range(seg)])
    return obj('tube', rings(rs+[rs[0]] if close else rs, not close), m, 60)
o = P['Head']; tree = BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [list(f.vertices) for f in o.data.polygons])
def front(x, z): h = tree.ray_cast(Vector((x, -.2, z)), Vector((0, 1, 0))); return h[0].y if h[0] else 0
def side(y, z): h = tree.ray_cast(Vector((.2, y, z)), Vector((-1, 0, 0))); return h[0].x if h[0] else 0
RIM = mat('PepperRims', (.45, .24, .05), 1, .28); X, Z, R = .0128, .1160, .0098
face = min(front(x, z) for x in (.004, .009, .0128, .018, .022) for z in (Z-.008, Z, Z+.008)); y = face-.0022; print('face at', round(face, 4), 'nose', round(front(0, Z), 4), 'side', [round(side(q, Z+.003), 4) for q in (-.03, -.02, -.01, 0)])
g = [tube([(s*X+R*cos(2*pi*k/28), y, Z+R*sin(2*pi*k/28)) for k in range(28)], .0013, RIM, 8, True) for s in (1, -1)]
ny = min(front(0, Z+.004), front(.001, Z+.003))-.0016; g.append(tube([(-(X-R)-.0004, y, Z+.002), (-.0018, min(y, ny), Z+.0048), (.0018, min(y, ny), Z+.0048), (X-R+.0004, y, Z+.002)], .0012, RIM))
w = max(side(q, Z+.003) for q in (-.028, -.02)); g += [tube([(s*(X+R), y, Z+.003), (s*(w+.0016), y+.003, Z+.0035), (s*(w+.0016), -.004, Z+.0035)], .0011, RIM) for s in (1, -1)]
onto('Head', g)
# ---- clips: the sneeze is his own, the rest and the way it is saved are friend.py's
clips = open(SP+r'\friend.py').read().split('# ---- clips')[1]
sneeze = """clip('Attack', [(0, {}), (.20, {'Spine': (-12, 0, 0), 'Head': (-16, 0, 0), 'Jaw': (10, 0, 0), 'UpperArm_L': (-50, 0, 0), 'UpperArm_R': (-50, 0, 0), 'ForeArm_L': (-45, 0, 0), 'ForeArm_R': (-45, 0, 0), 'up': .001}), (.27, {'Spine': (-15, 0, 0), 'Head': (-20, 0, 0), 'Jaw': (14, 0, 0), 'UpperArm_L': (-55, 0, 0), 'UpperArm_R': (-55, 0, 0), 'ForeArm_L': (-50, 0, 0), 'ForeArm_R': (-50, 0, 0), 'up': .002}),
  (.34, {'Hips': (10, 0, 0), 'Spine': (22, 0, 0), 'Head': (16, 0, 0), 'Jaw': (4, 0, 0), 'UpperArm_L': (35, 0, 0), 'UpperArm_R': (35, 0, 0)}), (.50, {'Hips': (8, 0, 0), 'Spine': (18, 0, 0), 'Head': (12, 0, 0), 'UpperArm_L': (28, 0, 0), 'UpperArm_R': (28, 0, 0)}), (.80, {})])
"""
a, b = clips.index("clip('Attack'"), clips.index("clip('Hit'"); clips = '#'+clips[:a]+sneeze+clips[b:]
exec(clips.replace("'Friend_", "'Pepper_").replace(r'\friend.glb', r'\peppercorn.glb').replace("'FRIEND tris'", "'PEPPER tris'").replace(r'\\f_', r'\\pc_').replace("'\\\\f_{n}", "'\\\\pc_{n}"))
