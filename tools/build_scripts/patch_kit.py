# The Patch Kit, something to use up: a painted wooden sewing box with a stitched felt heart on the front, and a spool of thread with its needle beside it.
# Front faces -Y, stands on the ground, about 0.5 m wide. Only its picture is used in the games (icons/pic_patch_kit.webp, made from the Game Guide's).
# blender -b --factory-startup --python patch_kit.py       -> assets\models\patch_kit.glb and the picture patch_kit.png
import sys, os
SP = r'C:\BlenderAndAI\tools\build_scripts'
exec(open(SP+r'\weapons.py').read().split('# ------------------------------------------------ SWORD')[0])
r_ = open(SP+r'\rats.py').read(); T3 = Matrix.Translation; R3 = Matrix.Rotation
def uv(o, *a, **k): return o                         # plain paints only: no pictures to load
exec(r_[r_.index('def bev('):r_.index("def empty(")])
s_ = open(SP+r'\fairy.py').read(); exec(s_[s_.index('def curve('):s_.index('def make_fairy(')])
RED = mat('KitRed', (.60, .035, .035), 0, .33, 0, .5); CREAM = mat('KitCream', (.93, .82, .58), 0, .45, 0, .3); FELT = mat('KitFelt', (.055, .22, .55), 0, .95); THREAD = mat('KitThread', (.95, .90, .74), 0, .8)
BLUE = mat('KitBlue', (.05, .20, .52), 0, .7); BRASS = mat('KitBrass', (.80, .50, .16), 1, .33); STEEL = mat('KitSteel', (.75, .78, .82), 1, .25)
W, D, H = .46, .28, .24
k = [box((0, 0, H/2), (W, D, H), RED, .022), box((0, 0, H+.030), (W+.03, D+.03, .060), CREAM, .020)]                              # box and lid
k.append(tube([Vector((-.085+.17*i/14, 0, H+.060+.062*sin(pi*i/14)**.6)) for i in range(15)], lambda t: .011, BRASS, 10))         # its handle
for s in (1, -1): k.append(xform(lathe('foot', ball(.013, 0, 8), BRASS, 12), T3((s*.085, 0, H+.061))))
heart = lambda r, j, n: (r*sin(2*pi*j/n)**3, r*(13*cos(2*pi*j/n)-5*cos(4*pi*j/n)-2*cos(6*pi*j/n)-cos(8*pi*j/n))/16)
def slab(pts, y0, y1, m): return obj('slab', rings([[Vector((x, y, z)) for x, z in pts] for y in (y0, y1)]), m, 25)
C = H*.50; y = -D/2
k.append(box((0, y-.002, C), (.225, .010, .200), CREAM, .004)); k.append(slab([(p[0], p[1]+C+.006) for p in (heart(.078, j, 32) for j in range(32))], y-.006, y-.017, FELT))      # a patch, and the heart sewn onto it
for j in range(20):                                  # its stitches
    a, b = (heart(.064, (j+q)/20*32, 32) for q in (.22, .72)); k.append(tube([Vector((a[0], y-.018, a[1]+C+.007)), Vector((b[0], y-.018, b[1]+C+.007))], lambda t: .0034, THREAD, 6))
S0 = T3((.325, -.085, 0))                            # the spool
k += [xform(lathe('spool', [(1e-4, 0), (.066, 0), (.066, .020), (.040, .030), (.040, .130), (.066, .140), (.066, .160), (1e-4, .160)], CREAM, 26), S0), xform(lathe('wound', [(.041, .030)]+[(.056+.003*(i % 2), .032+.096*i/16) for i in range(17)]+[(.041, .130)], BLUE, 26), S0)]
N = S0 @ T3((-.012, -.066, .085)) @ R3(.42, 4, 'Y'); k.append(xform(lathe('needle', [(1e-4, -.115), (.0042, -.090), (.0052, .095), (.0040, .108), (1e-4, .112)], STEEL, 8), N))
o = join('PatchKitMesh', k); e = bpy.data.objects.new('patch_kit', None); S.collection.objects.link(e); o.parent = e; print('KIT tris', sum(len(p.vertices)-2 for p in o.data.polygons), [round(v, 3) for v in o.dimensions])
for q in S.objects: q.select_set(q in (o, e))
bpy.ops.export_scene.gltf(filepath=OUT+r'\assets\models\patch_kit.glb', use_selection=True, export_format='GLB', export_animations=False)
S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True; next(n for n in S.world.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.42, .48, .55, 1)
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); return o
l = bpy.data.lights.new('A', 'AREA'); l.size = 1; l.energy = 40; aim(bpy.data.objects.new('L', l), (-1, -1.7, 1.7), (.1, 0, .15)); c = bpy.data.cameras.new('c'); c.lens = 70; S.camera = aim(bpy.data.objects.new('c', c), (-.75, -1.55, .75), (.08, 0, .15))
S.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'; S.cycles.samples = 40; S.cycles.use_denoising = True; S.render.resolution_x = 700; S.render.resolution_y = 560; S.render.filepath = SP+r'\patch_kit.png'; bpy.ops.render.render(write_still=True); print('ALLDONE')
