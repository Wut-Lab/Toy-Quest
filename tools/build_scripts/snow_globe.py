# The Snow Globe, something to use up: shake it in a battle and a blizzard blows in the faces of the other side. A foot of turned wood with a gold trim around its base, a glass ball, and in it a tiny nutcracker by a house between firs.
# Stands on the ground, about 0.4 m high. It rises out of the chest in the yetis' hollow (mountain_pass.py) and out of the great clock's (forest.py).
# blender -b --factory-startup --python snow_globe.py         -> assets\models\snow_globe.glb and the picture snow_globe.png
import sys, os, numpy as np
SP = r'C:\BlenderAndAI\tools\build_scripts'
exec(open(SP+r'\weapons.py').read().split('# ------------------------------------------------ SWORD')[0])
pi = math.pi; r_ = open(SP+r'\rats.py').read(); exec(r_[r_.index('N = '):r_.index('def uv(')].split('PINE = ')[0]); T3 = Matrix.Translation; R3 = Matrix.Rotation
def uv(o, *a, **k): return o                         # plain paints only: no pictures to load
exec(r_[r_.index('def bev('):r_.index("def empty(")])
s_ = open(SP+r'\fairy.py').read(); exec(s_[s_.index('def curve('):s_.index('def make_fairy(')])
GLASS = mat('GlobeGlass', (.80, .90, 1.0), 0, .04); GLASS.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .09
RED_, GOLD_, SNOW_, GREEN_, WOOD_, ROOF = [mat('Globe'+n, c, m, r, 0, k) for n, c, m, r, k in (('Red', (.55, .020, .025), 0, .30, .6), ('Gold', (.90, .58, .16), .9, .28, 0), ('Snow', (.90, .93, .97), 0, .7, 0), ('Green', (.025, .20, .07), 0, .5, 0), ('Wood', (.42, .20, .08), 0, .6, 0), ('Roof', (.06, .16, .42), 0, .45, 0))]
def turned(n, prof, m, seg=40): return lathe(n, prof, m, seg)
BALL, ZC = .165, .235                                      # the glass ball and how high its middle is
GRAIN = wood('Globe', (.80, .50, .24), .72, .42, .3); im = bpy.data.images['Wood_Globe']; im.scale(256, 256); im.pack()
foot = [(.146, .016), (.153, .020), (.155, .027), (.152, .035), (.141, .043), (.135, .052), (.133, .064), (.136, .073), (.139, .080), (.138, .088), (.131, .094), (.118, .096), (.100, .092)]
def grained(o):                                            # the grain runs around the foot, the way a lathe shows it
    L = o.data.uv_layers.new(name='UVMap').data; run = [0]
    for a, b in zip(foot, foot[1:]): run.append(run[-1]+math.hypot(b[0]-a[0], b[1]-a[1]))
    far = lambda q: run[min(range(len(foot)), key=lambda i: math.hypot(foot[i][0]-q.xy.length, foot[i][1]-q.z))]
    for p in o.data.polygons:
        a0 = math.atan2(p.center.y, p.center.x)
        for i in p.loop_indices: q = o.data.vertices[o.data.loops[i].vertex_index].co; a = a0+(math.atan2(q.y, q.x)-a0+math.pi) % (2*math.pi)-math.pi; L[i].uv = (a/(2*math.pi)*2, far(q)/.15+.1)
    return o
g = [grained(turned('base', foot, GRAIN, 48)), turned('trim', [(0, 0), (.156, 0), (.1615, .003), (.1625, .009), (.1610, .015), (.1555, .019), (.140, .019)], GOLD_, 48)]
r0 = BALL-.006; zs = [-.72+(.50)*i/8 for i in range(9)]     # the snow in it: a bowl with a soft hill on top
g.append(turned('snow', [(0, ZC-r0*.72)]+[(r0*math.sqrt(1-q*q), ZC+r0*q) for q in zs]+[(r0*.70, ZC-r0*.17), (r0*.35, ZC-r0*.11), (0, ZC-r0*.09)], SNOW_))
for x, y, k in ((-.052, .030, 1), (.066, .048, .72), (-.104, -.012, .5)):
    z = ZC-.040; g.append(xform(turned('stem', [(0, 0), (.008, 0), (.008, .035), (0, .035)], WOOD_, 10), T3((x, y, z))))
    for i in range(3): g.append(xform(turned('tier', [(0, .020+.030*i), ((.046-.011*i)*k, .020+.030*i), (.004*k, .020+(.030*i+.046)*1), (0, .066+.030*i)], GREEN_, 14), T3((x, y, z)) @ Matrix.Diagonal((1, 1, k, 1)))); g.append(xform(turned('cap', [(.0, .051+.030*i), ((.024-.006*i)*k, .046+.030*i), (.004*k, .0695+.030*i), (0, .070+.030*i)], SNOW_, 14), T3((x, y, z)) @ Matrix.Diagonal((1, 1, k, 1))))
def slab(c, s, m, M=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); o = obj('slab', bm, m, 0); o.data.transform((M or Matrix()) @ T3(c) @ Matrix.Diagonal((*s, 1))); return o
H_ = T3((.050, -.006, ZC-.040)) @ R3(.35, 4, 'Z'); g += [slab((0, 0, .030), (.070, .056, .062), WOOD_, H_), slab((-.012, -.029, .020), (.016, .004, .032), RED_, H_), slab((.017, -.029, .034), (.014, .004, .014), GOLD_, H_)]      # a house no bigger than a walnut
for s in (1, -1): g += [slab((0, 0, 0), (.084, .046, .007), ROOF, H_ @ T3((0, s*.018, .072)) @ R3(-s*.72, 4, 'X')), slab((0, 0, .006), (.080, .042, .006), SNOW_, H_ @ T3((0, s*.018, .072)) @ R3(-s*.72, 4, 'X'))]
# the nutcracker: red coat, gold belt and shoulders, white beard, tall black hat with a red feather
COAT, SKIN, BEARD, BLACK_, TROUS = RED_, mat('GlobeSkin', (.86, .52, .36), 0, .45, 0, .3), mat('GlobeBeard', (.92, .92, .90), 0, .6), mat('GlobeBlack', (.012, .012, .016), 0, .3, 0, .5), mat('GlobeTrousers', (.86, .84, .78), 0, .5)
NUT = T3((-.040, -.072, ZC-.026)) @ R3(-.30, 4, 'Z') @ Matrix.Scale(1.24, 4); k = []
def bit(prof, m, at=(0, 0, 0), turn=None, seg=14): k.append(xform(turned('bit', prof, m, seg), NUT @ T3(at) @ (turn or Matrix())))
bead = lambda r, z=0: ball(r, z, 5)
bit([(0, 0), (.020, 0), (.020, .005), (0, .005)], GOLD_, seg=20)
for s in (-1, 1):
    bit([(0, .005), (.0078, .005), (.0070, .020), (.0076, .021), (0, .021)], BLACK_, (s*.0088, 0, 0), seg=10); bit([(0, .020), (.0062, .020), (.0068, .036), (0, .036)], TROUS, (s*.0088, 0, 0), seg=10)
    arm = T3((s*.0195, 0, .060)) @ R3(-s*.16, 4, 'Y'); bit([(0, -.024), (.0052, -.024), (.0062, 0), (0, .004)], COAT, turn=arm, seg=10); bit([(0, -.025), (.0060, -.025), (.0060, -.021), (0, -.021)], GOLD_, turn=arm, seg=10); bit(bead(.0054, -.028), BEARD, turn=arm, seg=8); bit([(0, .0065), (.0060, .0050), (.0086, .0005), (.0086, -.0020), (0, -.0020)], GOLD_, turn=arm, seg=12)
    bit(bead(.0021), BLACK_, (s*.0056, -.0118, .0785), seg=6)
bit([(0, .034), (.0185, .034), (.0165, .043), (.0150, .047), (.0175, .062), (.0120, .067), (0, .067)], COAT); bit([(.0162, .0435), (.0172, .0445), (.0168, .0485), (.0150, .0490)], GOLD_)
for z in (.053, .059): bit(bead(.0021), GOLD_, (0, -.0165, z), seg=6)
bit([(0, .064), (.0115, .065), (.0132, .071), (.0132, .084), (0, .086)], SKIN); bit(bead(.0030), SKIN, (0, -.0138, .0755), seg=8)
bit([(0, -.017), (.0035, -.015), (.0080, -.006), (.0088, .001), (0, .004)], BEARD, (0, -.0088, .0700), Matrix.Diagonal((1.15, .75, 1, 1)))      # the beard, and the hair behind
bit([(0, -.011), (.0140, -.010), (.0146, .006), (0, .008)], BEARD, (0, .0030, .0765))
for s in (-1, 1): bit(bead(.0036), BEARD, (s*.0042, -.0135, .0715), Matrix.Diagonal((1.5, .7, .7, 1)), 8)
bit([(0, .083), (.0150, .083), (.0152, .086), (0, .086)], GOLD_); bit([(0, .085), (.0142, .085), (.0160, .110), (.0150, .112), (0, .112)], BLACK_); bit([(.0155, .1065), (.0166, .1075), (.0168, .1105), (.0150, .1125)], GOLD_)
bit(bead(.0034), GOLD_, (0, -.0150, .0975), seg=8); bit([(0, -.008), (.0030, -.004), (.0036, .004), (0, .012)], COAT, (0, -.0140, .1100), seg=8); g += k
import random; rr = random.Random(7)
for i in range(44):                                        # flakes, still in the air
    while True:
        p = Vector([rr.uniform(-1, 1) for _ in range(3)])*(BALL-.016)
        if p.length < BALL-.018 and p.z > -.012 and not (abs(p.x+.040) < .042 and p.y < -.045 and p.z < .125): break      # none in front of the nutcracker's face
    g.append(xform(turned('flake', ball(rr.uniform(.0028, .0048), 0, 3), SNOW_, 6), T3((p.x, p.y, ZC+p.z))))
o = join('SnowGlobeMesh', g); e = bpy.data.objects.new('snow_globe', None); S.collection.objects.link(e); o.parent = e
gl = turned('SnowGlobeGlass', ball(BALL, ZC, 20), GLASS, 40); gl.name = gl.data.name = 'SnowGlobeGlass'; gl.parent = e
print('GLOBE tris', [sum(len(p.vertices)-2 for p in q.data.polygons) for q in (o, gl)], [round(v, 3) for v in o.dimensions])
for q in S.objects: q.select_set(q in (o, gl, e))
bpy.ops.export_scene.gltf(filepath=OUT+r'\assets\models\snow_globe.glb', use_selection=True, export_format='GLB', export_animations=False)
S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True; next(n for n in S.world.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.42, .48, .55, 1)
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); return o
l = bpy.data.lights.new('A', 'AREA'); l.size = 1; l.energy = 40; aim(bpy.data.objects.new('L', l), (-1, -1.7, 1.7), (0, 0, .2)); c = bpy.data.cameras.new('c'); c.lens = 100; S.camera = aim(bpy.data.objects.new('c', c), (-.75, -1.55, .75), (0, 0, .20))
S.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'; S.cycles.samples = 40; S.cycles.use_denoising = True; S.render.resolution_x = 700; S.render.resolution_y = 560; S.render.filepath = SP+r'\snow_globe.png'; bpy.ops.render.render(write_still=True); print('ALLDONE')
