# Two clumps of glowing mushrooms for the dark forest's battle screen (at_forest in layout.py), the same as in the forest itself (forest.py).
# blender -b --factory-startup --python glow_shrooms.py      -> assets\models\glow_shrooms.glb: glow_shroom_teal, glow_shroom_violet (origin = on the ground)
exec(open(r'C:\BlenderAndAI\tools\build_scripts\forest.py', encoding='utf8').read().split('\nr = random.Random(12)')[0])
root.name = 'glow_shrooms'
for k, n in enumerate(('glow_shroom_teal', 'glow_shroom_violet')):
    r = random.Random(5+k); g = []
    for i in range(5):
        a, d = i*2.4, 0 if i == 0 else r.uniform(.13, .36); h = .42 if i == 0 else r.uniform(.12, .28)
        for q in shroom(h, h*r.uniform(.42, .58), k, r.uniform(.05, .28), a): q.data.transform(T3((cos(a)*d, sin(a)*d, 0))); g.append(q)
    q = join(n+'_mesh', g); e = empty(n); e.parent = root; q.parent = e
keep = {root, *root.children_recursive}
for q in [q for q in S.objects if q not in keep]: bpy.data.objects.remove(q)
for q in S.objects: q.select_set(True)
f_ = OUT+r'\assets\models\glow_shrooms.glb'; bpy.ops.export_scene.gltf(filepath=f_, use_selection=True, export_format='GLB', export_animations=False); print('GLB', os.path.getsize(f_)//1024, 'KB', {q.name: len(q.data.polygons) for q in root.children_recursive if q.data}); print('ALLDONE'); sys.stdout.flush(); os._exit(0)
