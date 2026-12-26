# The bench as a model of its own -> assets\models\bench.glb, renders\bench.png       blender -b --python bench.py
import sys, os
exec(open(r'C:\BlenderAndAI\tools\build_scripts\world.py', encoding='utf8').read().split('\nONLY_KIT = {}')[0])
root = bench(); o = root.children[0]; o.data.transform(Matrix.Scale(K, 4)); bpy.context.view_layer.update()
for q in S.objects: q.select_set(q in (root, o))
bpy.ops.export_scene.gltf(filepath=OUT+r'\assets\models\bench.glb', use_selection=True, export_format='GLB', export_animations=False, export_image_format='AUTO')
print('BENCH', [round(v, 2) for v in o.dimensions], sum(len(p.vertices)-2 for p in o.data.polygons), 'tris', os.path.getsize(OUT+r'\assets\models\bench.glb')//1024, 'KB')
gm = mat('Ground', (.30, .33, .30), 0, .8); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=60); obj('Backdrop', bm, gm, 60)
S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True; b = S.world.node_tree.nodes['Background'].inputs; b[0].default_value = (.55, .68, .85, 1); b[1].default_value = .55
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); return o
l = bpy.data.lights.new('Sun', 'SUN'); l.energy = 3.4; l.angle = .12; l.color = (1, .93, .82); aim(bpy.data.objects.new('Sun', l), (-7, -10, 12), (0, 0, 1))
c = bpy.data.cameras.new('Cam'); c.lens = 50; S.camera = aim(bpy.data.objects.new('Cam', c), (-2.0, -3.9, 1.9), (0, 0, .5))
S.render.engine = 'CYCLES'; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.render.resolution_x, S.render.resolution_y = 1280, 800
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'; S.cycles.use_denoising = True; S.cycles.samples = 64; S.render.filepath = OUT+r'\renders\bench.png'; bpy.ops.render.render(write_still=True); print('ALLDONE')
