# The test room's exit door: the houses' own red door and frame, as a small model of its own -> assets\models\exit_door.glb
# blender -b --python exit_door.py        origin = floor, in the plane of the wall; front faces -Y; "ExitDoor" turns on its hinge
import sys, os; sys.argv.append('kit')
exec(open(r'C:\BlenderAndAI\tools\build_scripts\world.py', encoding='utf8').read().split('\ndef cottage(')[0])
root = empty('exit_door'); part('ExitFrame', door('ExitDoor', root, .27, .50, 0, 0, RED), root)
used = {n.image for o in root.children for m in o.data.materials for n in m.node_tree.nodes if n.type == 'TEX_IMAGE'}
for i in used: i.scale(256, 256); i.pack()
for o in S.objects: o.select_set(o == root or o.parent == root)
for o in root.children: o.location *= K*UP; o.data.transform(Matrix.Scale(K*UP, 4))
f_ = OUT+r'\assets\models\exit_door.glb'
bpy.ops.export_scene.gltf(filepath=f_, use_selection=True, export_format='GLB', export_animations=False, export_image_format='JPEG')
print('EXITDOOR', os.path.getsize(f_)//1024, 'KB', [(o.name, tuple(round(v, 3) for v in o.location), tuple(round(v, 2) for v in o.dimensions)) for o in root.children])
