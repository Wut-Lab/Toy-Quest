# put the fairy into toy_assets.blend beside the others, wings fluttering, and render her
import bpy, sys
from math import *
from mathutils import Vector
SP = r'C:\BlenderAndAI\tools\build_scripts'; OUT = r'C:\BlenderAndAI'; S = bpy.context.scene; X = 4.4
assert 'WindupFairy' not in bpy.data.objects
with bpy.data.libraries.load(SP+r'\fairy_only.blend') as (a, b): b.objects = [n for n in a.objects if n == 'WindupFairy' or n.startswith('Fairy')]
for o in b.objects: S.collection.objects.link(o)
for m in [m for m in bpy.data.materials if m.name[-4:-3] == '.' and m.name[:-4] in bpy.data.materials]: m.user_remap(bpy.data.materials[m.name[:-4]]); bpy.data.materials.remove(m)   # share the woods already here
F = bpy.data.objects['WindupFairy']; F.location = (X, 0, 0); F.rotation_euler.z = radians(26)
def loop(o, path, idx, f, n=48):
    for k in range(n+1): setattr_ = getattr(o, path); setattr_[idx] = f(k/n); o.keyframe_insert(path, index=idx, frame=1+k)
    act = o.animation_data.action
    for fc in act.layers[0].strips[0].channelbags[0].fcurves: fc.modifiers.new('CYCLES')
for s, n in ((1, 'L'), (-1, 'R')): loop(bpy.data.objects['FairyWing_'+n], 'rotation_euler', 2, lambda t: s*.26*sin(2*pi*6*t))
loop(bpy.data.objects['FairyKey'], 'rotation_euler', 1, lambda t: pi*t)       # the key looks the same after half a turn
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); return o
for loc, e, sx, sy, col in (((-1.2, -1.6, 1.7), 34, .9, 1.5, (1, .95, .88)), ((1.3, -1.4, .9), 15, .6, 1.5, (.85, .92, 1)), ((0, .6, 2.2), 24, 1.6, .5, (1, 1, 1))):
    l = bpy.data.lights.new('A', 'AREA'); l.shape = 'RECTANGLE'; l.size = sx; l.size_y = sy; l.energy = e; l.color = col; aim(bpy.data.objects.new('Light', l), Vector(loc)+Vector((X, 0, 0)), (X, 0, .25))
c = bpy.data.cameras.new('Cam_Fairy'); c.lens = 80; S.camera = aim(bpy.data.objects.new('Cam_Fairy', c), (X, -2.5, .66), (X+.03, 0, .32))
S.frame_set(1); bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=OUT+r'\assets\blender\toy_assets.blend')
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'; S.cycles.samples = 200; S.render.filepath = OUT+r'\renders\windup_fairy.png'; bpy.ops.render.render(write_still=True); print('ALLDONE')
