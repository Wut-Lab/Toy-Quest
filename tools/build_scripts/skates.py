# Roller Skates, a permanent upgrade: a painted plate on four wooden wheels under each boot, with a toe strap and a winding key at the heel.
# Modelled on the nutcracker, in the space of his leg bones: the games hang SkateL on Leg_L and SkateR on Leg_R and lift him by HEIGHT (LIFT in the games).
# blender -b --factory-startup --python skates.py -- [final]   picture: skates.png; final writes assets\models\roller_skates.glb
import sys, os
SP = r'C:\BlenderAndAI\tools\build_scripts'
exec(open(SP+r'\keepsakes.py').read().split('# ---- Old Ribbon')[0])      # its tools, its paints, and him standing still
HEIGHT = .014
RED = mat('SkateRed', (.60, .035, .035), 0, .33, 0, .5); CREAM = mat('SkateCream', (.90, .78, .50), 0, .4, 0, .3); STRAP = mat('SkateStrap', (.055, .16, .42), 0, .55)
for o in him:
    if o.type == 'MESH' and (o.name.startswith('Leg_R') or o.name.startswith('Hips')): o.hide_viewport = True      # out of the way of the rays
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
HIP = where('Leg_L'); C = Vector((HIP.x, -.006, 0))
sole = [outer(.004, 2*pi*k/40, (C.x, C.y))[0] for k in range(40)]; assert all(sole)
X0, X1, Y0, Y1 = min(p.x for p in sole), max(p.x for p in sole), min(p.y for p in sole), max(p.y for p in sole); print('sole', [round(v, 4) for v in (X0, X1, Y0, Y1)], 'hip', [round(v, 4) for v in HIP])
MX = (X0+X1)/2
def plate(z0, z1, k, m): return obj('plate', rings([[(C.x+(p.x-C.x)*k, C.y+(p.y-C.y)*k, z) for p in sole] for z in (z0, z1)]), m, 40)
parts = [plate(-.0042, .0012, 1.05, RED), plate(-.0056, -.0042, .90, CREAM)]
for y in (Y0+.012, Y1-.010):                        # two axles, four wheels
    parts.append(tube([Vector((MX-.0150, y, -.0088)), Vector((MX+.0150, y, -.0088))], lambda t: .0016, BRASS, 10))
    parts.append(box((MX, y, -.0066), (.0090, .0070, .0040), BRASS, .0010))
    for s in (1, -1):
        side = T3((MX+s*.0135, y, -.0088)) @ R3(pi/2, 4, 'Y')
        parts += [xform(lathe('wheel', [(1e-4, -.0036), (.0042, -.0036), (.0052, -.0024), (.0052, .0024), (.0042, .0036), (1e-4, .0036)], CREAM, 22), side),
                  xform(lathe('hub', [(1e-4, -.0042), (.0020, -.0042), (.0020, .0042), (1e-4, .0042)], RED, 12), side)]
parts.append(xform(lathe('stop', ball(.0042, 0, 8), RED, 14), T3((MX, Y0-.0005, -.0056))))      # the brake at the toe
def over(y, a):                                     # his boot seen from above, a = -90 .. 90 degrees
    d = Vector((sin(a), 0, cos(a))); return hit(Vector((MX, y, .003))+d*.036, -d)[0]      # started low, under the cuff
y = Y0+.0095; P = [over(y, a) for a in [pi*(j/20-.5)*.98 for j in range(21)]]; P = [p+(p-Vector((MX, y, .003))).normalized()*.0009 for p in P if p]
parts.append(strip(P, lambda i: Vector((0, 1, 0)), lambda t: .0090, .0008, STRAP))
top = max(P, key=lambda p: p.z); parts.append(box((top.x, y, top.z+.0010), (.0075, .0066, .0018), BRASS, .0007))
z = .0075; back = hit(Vector((MX, .2, z)), (0, -1, 0))[0]; B = T3(back) @ R3(-pi/2, 4, 'X')      # the key, which you see from behind
k = [lathe('collar', [(1e-4, -.001), (.0042, -.001), (.0046, .0012), (.0020, .0024)], BRASS, 18), lathe('shaft', [(.0015, 0), (.0015, .0085)], BRASS, 10)]
for s in (1, -1): k.append(tube([Vector((s*.0056+.0044*cos(t), .0040*sin(t), .0100)) for t in [2*pi*j/20 for j in range(21)]], lambda t: .0013, BRASS, 8))
for o in k: xform(o, B)
left = finish('SkateL', parts+k, HIP)
right = left.copy(); right.data = left.data.copy(); right.name = 'SkateR'; S.collection.objects.link(right); right.location = where('Leg_R')      # the two are alike
print('SKATES tris', sum(len(p.vertices)-2 for p in left.data.polygons), 'paints', len(left.data.materials), 'lowest', round(min(v.co.z for v in left.data.vertices)+HIP.z, 4), 'sideways', [round(f(v.co.x for v in left.data.vertices), 4) for f in (min, max)])
if 'final' in sys.argv:
    for o in S.objects: o.select_set(o in (left, right))
    old = [o.location.copy() for o in (left, right)]
    for o in (left, right): o.location = (0, 0, 0)
    bpy.ops.export_scene.gltf(filepath=OUT+r'\assets\models\roller_skates.glb', use_selection=True, export_format='GLB', export_animations=False)
    for o, l in zip((left, right), old): o.location = l
# ---- pictures: from in front and from behind
for o in him: o.hide_viewport = False
S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True; next(n for n in S.world.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.30, .36, .42, 1)
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); return o
for loc in ((-.5, -.9, .6), (.6, .9, .6)):
    l = bpy.data.lights.new('A', 'AREA'); l.size = .5; l.energy = 9; aim(bpy.data.objects.new('L', l), loc, (0, 0, .03))
c = bpy.data.cameras.new('c'); c.lens = 85; S.camera = cam = aim(bpy.data.objects.new('c', c), (0, -1, .1), (0, 0, .03))
S.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'; S.cycles.samples = 16; S.cycles.use_denoising = True; S.render.resolution_x = 520; S.render.resolution_y = 420; shots = []
for i, A in enumerate((.75, pi-.6)):
    t = Vector((0, 0, .032)); cam.location = t+Vector((sin(A)*.42, -cos(A)*.42, .10)); cam.rotation_euler = (t-cam.location).to_track_quat('-Z', 'Y').to_euler()
    S.render.filepath = f = os.path.join(os.environ['TEMP'], f'skates_{i}.png'); bpy.ops.render.render(write_still=True); shots.append(f)
import numpy as np
def px(f): i = bpy.data.images.load(f); a = np.empty(520*420*4, np.float32); i.pixels.foreach_get(a); return a.reshape(420, 520, 4)
im = bpy.data.images.new('sheet', 1040, 420); im.pixels.foreach_set(np.hstack([px(f) for f in shots]).ravel()); im.filepath_raw = SP+r'\skates.png'; im.file_format = 'PNG'; im.save(); print('ALLDONE')
