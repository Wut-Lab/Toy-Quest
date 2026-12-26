# The five keepsakes, modelled on the nutcracker himself, so each one already sits in the right place.
# They are in the space of the part that carries them (Ribbon: Head, the rest: Spine): the games hang them there without moving them.
# blender -b --factory-startup --python keepsakes.py -- [final] [who=goldfinch|red|blue]   pictures: keep_<who>.png; final writes assets\models\keepsakes.glb
import sys, os
SP = r'C:\BlenderAndAI\tools\build_scripts'
exec(open(SP+r'\weapons.py').read().split('# ------------------------------------------------ SWORD')[0])
r_ = open(SP+r'\rats.py').read(); T3 = Matrix.Translation; R3 = Matrix.Rotation
def uv(o, *a, **k): return o                         # plain paints only: no pictures to load
exec(r_[r_.index('def bev('):r_.index("def empty(")])
s_ = open(SP+r'\fairy.py').read(); exec(s_[s_.index('def curve('):s_.index('def make_fairy(')])
final = 'final' in sys.argv; who = next((a[4:] for a in sys.argv if a.startswith('who=')), 'goldfinch')
SATIN = mat('KeepSatin', (.62, .05, .16), 0, .38, 0, .1); SATIND = mat('KeepSatinDark', (.40, .025, .09), 0, .5); BRASS = mat('KeepBrass', (.80, .50, .16), 1, .33)
BONE = mat('KeepButton', (.93, .84, .62), 0, .25, 0, .5); THREAD = mat('KeepThread', (.93, .86, .66), 0, .8); HOLE = mat('KeepHole', (.10, .05, .03), 0, .6)
CARD = mat('KeepCard', (.80, .60, .34), 0, .85); INKR = mat('KeepInk', (.62, .06, .06), 0, .7); BOXW = mat('KeepBoxWood', (.50, .16, .07), 0, .35, 0, .4); BOXL = mat('KeepBoxLid', (.93, .80, .54), 0, .4, 0, .3)

# ---- him, standing still, to fit things to
before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=OUT+rf'\game_versions\v2\godot\nutcracker_{who}_game.glb'); him = [o for o in bpy.data.objects if o not in before]
for o in him:
    if o.animation_data: o.animation_data_clear()
for o in him:
    if o.name in ('Spine', 'Head', 'Jaw', 'Hips', 'Beard') and o.rotation_mode == 'QUATERNION': o.rotation_quaternion = (1, 0, 0, 0)
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
def where(n):
    o = bpy.data.objects.get(n)
    if o: return o.matrix_world.translation.copy()
    a = next(o for o in him if o.type == 'ARMATURE'); return a.matrix_world @ a.data.bones[n].head_local
SPINE, HEAD = where('Spine'), where('Head'); print('SPINE', [round(v, 4) for v in SPINE], 'HEAD', [round(v, 4) for v in HEAD])
def hit(origin, d):                                  # first surface of him in this direction
    ok, p, n, i, o, m = S.ray_cast(dg, Vector(origin), Vector(d).normalized()); return (p, n) if ok else (None, None)
def outer(z, a, c=(0, 0)):                           # his outline at this height; a = 0 is his front, positive towards his left
    d = Vector((sin(a), -cos(a), 0)); p, n = hit(Vector((c[0], c[1], z))+d*.3, -d); return p, d
def strip(P, side, w, t, m):                         # a band of cloth along P; side(i) = direction of its width
    rs = []; k = len(P)-1
    for i, p in enumerate(P):
        f = (P[min(i+1, k)]-P[max(i-1, 0)]).normalized(); s = side(i).normalized(); n = f.cross(s).normalized(); W = w(i/k)/2; rs.append([p+s*W+n*t, p-s*W+n*t, p-s*W-n*t, p+s*W-n*t])
    return obj('strip', rings(rs), m, 50)
def frame(p, n):                                     # x = sideways, y = up, z = away from him
    z = Vector(n).normalized(); x = Vector((0, 0, 1)).cross(z).normalized(); y = z.cross(x); return Matrix((x, y, z)).transposed().to_4x4(), T3(p)
def finish(name, parts, base):
    o = join(name, parts); o.data.transform(T3(-base)); o.location = base; return o

# ---- Old Ribbon: tied round his hat, with the bow at his left
hz = HEAD.z+.086; UP = Vector((0, 0, 1)); ring = []
for k in range(37):
    p, d = outer(hz, 2*pi*k/36); ring.append((p if p else Vector((0, 0, hz)), d))
rr = sorted((p.xy-HEAD.xy).length for p, d in ring)[18]; print('hat radius', round(rr, 4), [round((outer(HEAD.z+h/1000, 1.2)[0].xy-HEAD.xy).length, 4) if outer(HEAD.z+h/1000, 1.2)[0] else None for h in range(60, 135, 6)])
C = Vector((HEAD.x, HEAD.y, hz)); band = [C+d*(rr+.0008) for p, d in ring]
b = [strip(band, lambda i: UP, lambda t: .0085, .0007, SATIN)]
a = 1.05; d = Vector((sin(a), -cos(a), 0)); M, T = frame(C+d*(rr+.0020), d); B = T @ M; X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)); q = []
for s in (1, -1):
    L = .026; loop = [Vector((s*L*(1-cos(t))/2, .004*(1-cos(t))/2, .0055*sin(t)+.0015)) for t in [2*pi*j/28 for j in range(29)]]
    q.append(strip(loop, lambda i: Y, lambda t: .0065+.0115*sin(pi*t), .0006, SATIN))
    tail = curve([Vector((0, 0, .002)), Vector((s*.008, -.012, .004)), Vector((s*.012, -.024, .0025)), Vector((s*.019, -.035, .005))], 14)
    q.append(strip(tail, lambda i: Vector((1, s*.35, 0)), lambda t: .0055+.0045*t, .0006, SATIND))
q.append(box((0, 0, .0035), (.0085, .0100, .0060), SATIND, .0022))
for o in q: xform(o, B)
ribbon = finish('OldRibbon', b+q, HEAD)

# ---- Worn Key: a winding key in his back
p, n = hit(SPINE+Vector((0, .3, .030)), (0, -1, 0)); print('back', p); M, T = frame(p, (0, 1, 0)); B = T @ M
k = [lathe('collar', [(.0035, -.004), (.0100, -.004), (.0112, .0005), (.0085, .0030), (.0040, .0038)], BRASS, 28), lathe('shaft', [(.0034, -.004), (.0034, .024)], BRASS, 16), xform(lathe('hub', ball(.0062, 0, 10), BRASS, 20), T3((0, 0, .025)))]
for s in (1, -1): k.append(tube([Vector((s*.0170+.0125*cos(t), .0110*sin(t), .029+.0)) for t in [2*pi*j/32 for j in range(33)]], lambda t: .0036, BRASS, 10))
for o in k: xform(o, B)
key = finish('WornKey', k, SPINE)

# ---- Lucky Button: sewn on his chest, at his left, beside the beard
def chest(x, z): p, n = hit((x, -.3, SPINE.z+z), (0, 1, 0)); return p
p = chest(.0300, .050); print('chest', p); n = Vector((.42, -1, .05)); M, T = frame(p+n.normalized()*.0012, n); B = T @ M
k = [lathe('button', [(1e-4, -.003), (.0100, -.003), (.0122, -.0010), (.0122, .0016), (.0108, .0030), (.0092, .0028), (.0080, .0016), (1e-4, .0014)], BONE, 32)]
for x, y in ((1, 1), (1, -1), (-1, 1), (-1, -1)): k.append(xform(lathe('hole', [(1e-4, 0), (.0017, 0), (.0017, .0006), (1e-4, .0006)], HOLE, 12), T3((x*.0034, y*.0034, .0013))))
for s in (1, -1): k.append(tube([Vector((-.0034, -s*.0034, .0016)), Vector((0, 0, .0036)), Vector((.0034, s*.0034, .0016))], lambda t: .0010, INKR, 6))
for o in k: xform(o, B)
button = finish('LuckyButton', k, SPINE)

# ---- Music Box: rides on his back, with a little crank
p, n = hit(SPINE+Vector((0, .3, .022)), (0, -1, 0)); M, T = frame(p, (0, 1, 0)); B = T @ M; D = .022
k = [box((0, 0, D/2-.002), (.046, .030, D), BOXW, .0022), box((0, .0165, D/2-.002), (.050, .0045, D+.004), BOXL, .0016), box((0, -.0160, D/2-.002), (.050, .0040, D+.004), BOXL, .0016)]
k += [tube([Vector((.022, 0, D/2)), Vector((.031, 0, D/2)), Vector((.0325, .002, D/2)), Vector((.0325, .012, D/2))], lambda t: .0013, BRASS, 8), xform(lathe('knob', ball(.0036, 0, 8), BOXL, 14), T3((.0345, .0125, D/2)))]
for x, y in ((-.006, -.006), (.007, -.004)):         # a golden note on it
    k += [xform(lathe('note', ball(.0036, 0, 8, .5), BRASS, 14), T3((x, y, D-.0018))), box((x+.0029, y+.0075, D-.0012), (.0013, .0150, .0016), BRASS, .0003)]
k.append(xform(box((0, 0, 0), (.0145, .0034, .0016), BRASS, .0003), T3((.0034, .0095, D-.0012)) @ R3(.15, 4, 'Z')))
for sx in (1, -1):                                   # straps over his shoulders
    P = []
    for u in range(9):
        y = .030-.060*u/8; q_, n_ = hit((sx*.0290, SPINE.y+y, SPINE.z+.2), (0, 0, -1)); P.append(q_ if q_ and q_.z > SPINE.z+.045 else None)
    P = [v for v in P if v]
    if len(P) > 3: k.append(('strap', P))
straps = [v for v in k if isinstance(v, tuple)]; k = [v for v in k if not isinstance(v, tuple)]
for o in k: xform(o, B)
music = finish('MusicBox', k, SPINE)

# ---- Name Tag: a luggage label hanging on his chest
p = chest(.0300, .060); n = Vector((.40, -1, .10)); M, T = frame(p+n.normalized()*.0030, n); B = T @ M @ R3(-.14, 4, 'Z'); w, h = .0105, .0340
pts = [(-w, -h), (w, -h), (w, -.007), (.0045, 0), (-.0045, 0), (-w, -.007)]
def slab(pts, z0, z1, m): return obj('slab', rings([[(x, y, z0) for x, y in pts], [(x, y, z1) for x, y in pts]]), m, 20)
k = [slab(pts, -.0008, .0008, CARD), xform(lathe('eye', [(.0012, -.0012), (.0028, -.0012), (.0028, .0014), (.0012, .0014)], BRASS, 16), T3((0, -.0050, 0)))]
k.append(tube(curve([Vector((0, -.0050, .0016)), Vector((.0030, .0040, .0022)), Vector((.0006, .0120, .0005)), Vector((-.0030, .0040, .0020)), Vector((0, -.0050, .0016))], 24), lambda t: .0008, THREAD, 6))
k.append(slab([(r*sin(pi*j/5), -.0165+r*cos(pi*j/5)) for j in range(10) for r in [.0062 if j % 2 == 0 else .0027]], .0006, .0013, INKR))
for y in (-.0262, -.0298): k.append(slab([(-.0070, y), (.0070, y), (.0070, y+.0013), (-.0070, y+.0013)], .0006, .0011, INKR))
for o in k: xform(o, B)
tag = finish('NameTag', k, SPINE)

all_ = [ribbon, key, button, music, tag]
for o in all_: print('KEEP', o.name, 'tris', sum(len(p.vertices)-2 for p in o.data.polygons), 'paints', len(o.data.materials))
if final:
    old = [o.location.copy() for o in all_]
    for o in S.objects: o.select_set(o in all_)
    for o in all_: o.location = (0, 0, 0)
    bpy.ops.export_scene.gltf(filepath=OUT+r'\assets\models\keepsakes.glb', use_selection=True, export_format='GLB', export_animations=False)
    for o, l in zip(all_, old): o.location = l
# ---- pictures: from the front and from behind
S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (.30, .36, .42, 1)
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); return o
for loc in ((-.5, -.9, .9), (.6, .9, .9)):
    l = bpy.data.lights.new('A', 'AREA'); l.size = .5; l.energy = 9; aim(bpy.data.objects.new('L', l), loc, (0, 0, .2))
c = bpy.data.cameras.new('c'); c.lens = 85; cam = aim(bpy.data.objects.new('c', c), (0, -1, .3), (0, 0, .2)); S.camera = cam
S.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'; S.cycles.samples = 16; S.cycles.use_denoising = True; S.render.resolution_x = 340; S.render.resolution_y = 460; shots = []
for back in (0, 1):
    for o in all_:
        for q in all_: q.hide_render = q != o
        A = .45 if not back else pi-.45; t = Vector((0, 0, .245)); cam.location = t+Vector((sin(A)*.92, -cos(A)*.92, .10)); cam.rotation_euler = (t-cam.location).to_track_quat('-Z', 'Y').to_euler()
        f = os.path.join(os.environ['TEMP'], f'keep_{who}_{back}_{o.name}.png'); S.render.filepath = f; bpy.ops.render.render(write_still=True); shots.append(f)
import numpy as np
def px(f): i = bpy.data.images.load(f); a = np.empty(340*460*4, np.float32); i.pixels.foreach_get(a); return a.reshape(460, 340, 4)
sheet = np.vstack([np.hstack([px(f) for f in shots[5:]]), np.hstack([px(f) for f in shots[:5]])]); im = bpy.data.images.new('sheet', 1700, 920); im.pixels.foreach_set(sheet.ravel()); im.filepath_raw = SP+rf'\keep_{who}.png'; im.file_format = 'PNG'; im.save()
print('ALLDONE')
