import bpy
from math import *
from mathutils import Vector, Quaternion
HERE = r'C:\BlenderAndAI\tools\build_scripts'; OUT = r'C:\BlenderAndAI'; S = bpy.context.scene; X = 8.8
assert 'GlassGoose' not in bpy.data.objects
with bpy.data.libraries.load(HERE+r'\goose_only.blend') as (a, b): b.objects = [n for n in a.objects if n == 'GlassGoose' or n.startswith('Goose')]
for o in b.objects: S.collection.objects.link(o)
for m in [m for m in bpy.data.materials if m.name[-4:-3] == '.' and m.name[:-4] in bpy.data.materials]: m.user_remap(bpy.data.materials[m.name[:-4]]); bpy.data.materials.remove(m)
F = bpy.data.objects['GlassGoose']; F.location = (X, 0, 0); F.rotation_euler.z = radians(32)
sw = bpy.data.objects['Sweep']; print('SWEEP', [round(v, 2) for v in sw.bound_box[0]], [round(v, 2) for v in sw.bound_box[6]])
for v in sw.data.vertices:
    if v.co.x > 6: v.co.x = 14
# drumming: one stick up while the other lands, 24-frame loop (front is -Y)
f = lambda x, y, z: Vector((y, -x, z))
def loop(o, path, fn, n=48):
    for k in range(n+1): setattr(o, path, fn(k/n)); o.keyframe_insert(path, frame=1+k)
    for fc in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves: fc.modifiers.new('CYCLES')
up = lambda t: max(0, sin(2*pi*t))**1.5            # flap twice while the neck shoots out, then stand and glare
for n, s in (('L', 1), ('R', -1)):
    o = bpy.data.objects['GooseWing_'+n]; o.rotation_mode = 'QUATERNION'; q_ = f(-.82, s*.39, .56).rotation_difference(f(-.45, s*1.0, .75)); loop(o, 'rotation_quaternion', lambda t: Quaternion().slerp(q_, up(t)*(.5+.5*cos(12*pi*t+pi)) if t < .5 else 0))
o = bpy.data.objects['GooseNeck']; o.rotation_mode = 'QUATERNION'; q_ = f(.12, 0, 1).rotation_difference(f(.62, 0, .80)); loop(o, 'rotation_quaternion', lambda t: Quaternion().slerp(q_, up(t)))
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); return o
for loc, e, sx, sy, col in (((-1.2, -1.6, 1.7), 34, .9, 1.5, (1, .95, .88)), ((1.3, -1.4, .9), 15, .6, 1.5, (.85, .92, 1)), ((0, .6, 2.2), 24, 1.6, .5, (1, 1, 1))):
    l = bpy.data.lights.new('A', 'AREA'); l.shape = 'RECTANGLE'; l.size = sx; l.size_y = sy; l.energy = e; l.color = col; aim(bpy.data.objects.new('Light', l), Vector(loc)+Vector((X, 0, 0)), (X, 0, .25))
c = bpy.data.cameras.new('Cam_Goose'); c.lens = 80; S.camera = aim(bpy.data.objects.new('Cam_Goose', c), (X, -2.5, .66), (X+.01, 0, .325))
S.frame_set(1); bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=OUT+r'\assets\blender\toy_assets.blend')
print('ALLDONE')
