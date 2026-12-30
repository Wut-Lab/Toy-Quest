# Shared end of the toy scripts (cog_soldier.py, watch_fairy.py): prints sizes, writes assets\models\NAME.glb with "-- final", and takes four test pictures of "toy" (into NC_OUT, if set).
bpy.context.view_layer.update(); ch = toy.children_recursive; P = [o.matrix_world @ v.co for o in ch for v in o.data.vertices]; lo, hi = [[f(p[i] for p in P) for i in range(3)] for f in (min, max)]
print('SIZE', [(round(a, 3), round(b, 3)) for a, b in zip(lo, hi)], 'tris', sum(len(p.vertices)-2 for o in ch for p in o.data.polygons), {o.name: sum(len(p.vertices)-2 for p in o.data.polygons) for o in ch})
if final:
    for o in S.objects: o.select_set(o == toy or o in ch)
    bpy.ops.export_scene.gltf(filepath=OUT+r'\assets\models'+'\\'+NAME+'.glb', use_selection=True, export_format='GLB', export_animations=False, export_image_format='JPEG')
v = s_[s_.index('# ---- test views'):s_.index("for s_, n_ in ((1, 'L')")]; exec(v)
S.cycles.samples = 24; k_ = max(1, (hi[2]-0)/.60, (hi[0]-lo[0])/.62); c.lens = 86; S.camera.location = (0, -2.35*k_, .62); S.camera.rotation_euler = (Vector((0, 0, hi[2]*.5))-S.camera.location).to_track_quat('-Z', 'Y').to_euler(); S.render.resolution_x = 800; S.render.resolution_y = 800
PICS = os.environ.get('NC_OUT', HERE)
for i, a in enumerate((28, -62, 160, 2)):
    toy.rotation_euler.z = radians(a); S.render.filepath = PICS+'\\'+NAME+f'_{i}.png'; bpy.ops.render.render(write_still=True)
print('ALLDONE')
