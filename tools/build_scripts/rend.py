import bpy, sys
S = bpy.context.scene; fr, n, pct, out = sys.argv[-4:]
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'; S.cycles.samples = int(n); S.render.resolution_percentage = int(pct); S.frame_set(int(fr)); S.render.filepath = out; bpy.ops.render.render(write_still=True)
