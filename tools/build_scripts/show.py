import bpy, sys
def go():
    for w in bpy.context.window_manager.windows:
        for a in w.screen.areas:
            if a.type == 'VIEW_3D':
                sp = a.spaces.active; sp.shading.type = 'RENDERED'; sp.region_3d.view_perspective = 'CAMERA'
                sp.overlay.show_overlays = False
                r = next(r for r in a.regions if r.type == 'WINDOW')
                with bpy.context.temp_override(window=w, area=a, region=r): bpy.ops.view3d.view_center_camera()
def shot():
    w = bpy.context.window_manager.windows[0]
    with bpy.context.temp_override(window=w): bpy.ops.screen.screenshot(filepath=sys.argv[-1])
bpy.context.scene.cycles.preview_samples = 64; bpy.context.scene.cycles.use_preview_denoising = True
bpy.app.timers.register(go, first_interval=1.5); bpy.app.timers.register(shot, first_interval=16)