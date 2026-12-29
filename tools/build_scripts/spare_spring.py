# The Spare Spring, something to use up: a plain coil spring, every coil in another bright toy color.
# Stands on the ground, about 0.4 m high. It rises out of the treasure chest in the dark forest (forest.py); elsewhere the games only need its picture.
# blender -b --factory-startup --python spare_spring.py       -> assets\models\spare_spring.glb and the picture spare_spring.png
import sys, os
SP = r'C:\BlenderAndAI\tools\build_scripts'
exec(open(SP+r'\weapons.py').read().split('# ------------------------------------------------ SWORD')[0])
r_ = open(SP+r'\rats.py').read(); T3 = Matrix.Translation; R3 = Matrix.Rotation
def uv(o, *a, **k): return o                         # plain paints only: no pictures to load
exec(r_[r_.index('def bev('):r_.index("def empty(")])
s_ = open(SP+r'\fairy.py').read(); exec(s_[s_.index('def curve('):s_.index('def make_fairy(')])
COLORS = [mat('Spring%d' % i, c, 0, .30, 0, .6) for i, c in enumerate(((.72, .025, .03), (.90, .25, .015), (.92, .62, .02), (.06, .46, .10), (.02, .22, .70), (.30, .06, .55)))]
R, W, H, TURNS, N = .150, .027, .40, 6, 36                 # half its width, the wire, its height, coils, points per coil
def coil(a):                                               # the first and last coils lie flat, as on any spring
    s = lambda q: q*q*(3-2*q); t = a/TURNS; lift = lambda t: 0 if t <= 0 else 1 if t >= 1 else t+.12*(s(t)-t)*2
    return Vector((R*cos(2*pi*a), R*sin(2*pi*a), W+(H-2*W)*lift((t-.10)/.80)))
k = [tube([coil(c+i/N) for i in range(N+1)], lambda t: W, m, 12) for c, m in enumerate(COLORS)]                          # one color per coil
for a in (0, TURNS): k.append(xform(lathe('end', ball(W, 0, 8), COLORS[0 if a == 0 else -1], 12), T3(tuple(coil(a)))))   # rounded ends
o = join('SpareSpringMesh', k); e = bpy.data.objects.new('spare_spring', None); S.collection.objects.link(e); o.parent = e; print('SPRING tris', sum(len(p.vertices)-2 for p in o.data.polygons), [round(v, 3) for v in o.dimensions])
for q in S.objects: q.select_set(q in (o, e))
bpy.ops.export_scene.gltf(filepath=OUT+r'\assets\models\spare_spring.glb', use_selection=True, export_format='GLB', export_animations=False)
S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True; next(n for n in S.world.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.42, .48, .55, 1)
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); return o
l = bpy.data.lights.new('A', 'AREA'); l.size = 1; l.energy = 40; aim(bpy.data.objects.new('L', l), (-1, -1.7, 1.7), (0, 0, .2)); c = bpy.data.cameras.new('c'); c.lens = 70; S.camera = aim(bpy.data.objects.new('c', c), (-.75, -1.55, .75), (0, 0, .24))
S.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'; S.cycles.samples = 40; S.cycles.use_denoising = True; S.render.resolution_x = 700; S.render.resolution_y = 560; S.render.filepath = SP+r'\spare_spring.png'; bpy.ops.render.render(write_still=True); print('ALLDONE')
