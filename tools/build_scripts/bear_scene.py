import bpy
from math import *
from mathutils import Vector, Quaternion
HERE = r'C:\BlenderAndAI\tools\build_scripts'; OUT = r'C:\BlenderAndAI'; S = bpy.context.scene; X = 6.6
assert 'TeddyDrummer' not in bpy.data.objects
with bpy.data.libraries.load(HERE+r'\bear_only.blend') as (a, b): b.objects = [n for n in a.objects if n == 'TeddyDrummer' or n.startswith('Bear')]
for o in b.objects: S.collection.objects.link(o)
for m in [m for m in bpy.data.materials if m.name[-4:-3] == '.' and m.name[:-4] in bpy.data.materials]: m.user_remap(bpy.data.materials[m.name[:-4]]); bpy.data.materials.remove(m)
F = bpy.data.objects['TeddyDrummer']; F.location = (X, 0, 0); F.rotation_euler.z = radians(26)
sw = bpy.data.objects['Sweep']; print('SWEEP', [round(v, 2) for v in sw.bound_box[0]], [round(v, 2) for v in sw.bound_box[6]])
for v in sw.data.vertices:
    if v.co.x > 6: v.co.x = 14
# drumming: one stick up while the other lands, 24-frame loop (front is -Y)
f = lambda x, y, z: Vector((y, -x, z))
QL = f(.150, .034, .160).rotation_difference(f(.203, -.044, -.050)); QR = f(.187, .060, -.040).rotation_difference(f(.150, -.050, .110))
def loop(o, path, fn, n=24):
    for k in range(n+1): setattr(o, path, fn(k/n)); o.keyframe_insert(path, frame=1+k)
    for fc in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves: fc.modifiers.new('CYCLES')
hit = lambda t: (.5-.5*cos(2*pi*t))
for n, q, g in (('L', QL, lambda t: hit(t)**1.6), ('R', QR, lambda t: hit(t)**.7)):
    o = bpy.data.objects['BearArm_'+n]; o.rotation_mode = 'QUATERNION'; loop(o, 'rotation_quaternion', lambda t, q=q, g=g: Quaternion().slerp(q, g(t)))
loop(bpy.data.objects['BearHead'], 'rotation_euler', lambda t: (radians(2)*sin(4*pi*t), radians(3.5)*sin(2*pi*t), 0))
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); return o
for loc, e, sx, sy, col in (((-1.2, -1.6, 1.7), 34, .9, 1.5, (1, .95, .88)), ((1.3, -1.4, .9), 15, .6, 1.5, (.85, .92, 1)), ((0, .6, 2.2), 24, 1.6, .5, (1, 1, 1))):
    l = bpy.data.lights.new('A', 'AREA'); l.shape = 'RECTANGLE'; l.size = sx; l.size_y = sy; l.energy = e; l.color = col; aim(bpy.data.objects.new('Light', l), Vector(loc)+Vector((X, 0, 0)), (X, 0, .25))
c = bpy.data.cameras.new('Cam_Bear'); c.lens = 80; S.camera = aim(bpy.data.objects.new('Cam_Bear', c), (X, -2.5, .66), (X+.01, 0, .31))
S.frame_set(1); bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=OUT+r'\assets\blender\toy_assets.blend')
print('ALLDONE')
