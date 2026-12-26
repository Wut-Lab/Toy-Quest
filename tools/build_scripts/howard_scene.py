import bpy,sys,math
from mathutils import Vector
v=sys.argv[-1]; sc=bpy.context.scene; cam=bpy.data.objects['Camera']; sc.camera=cam; cam.constraints.clear()
rig=bpy.data.objects['Guide_Rig']; rig.rotation_mode='XYZ'
ang,at,frm,lens,w,h={'front':(0,(0,0,.114),(.0,-1.0,.15),120,900,1100),'side':(-70,(0,0,.114),(.0,-1.0,.15),120,900,1100),'back':(160,(0,0,.114),(.0,-1.0,.15),120,900,1100),'face':(8,(0,0,.158),(.0,-.8,.17),150,1000,1100)}[v]
rig.rotation_euler[2]=math.radians(ang); cam.location=frm; cam.rotation_euler=(Vector(at)-Vector(frm)).to_track_quat('-Z','Y').to_euler(); cam.data.lens=lens
sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage=w,h,100; sc.cycles.samples=64; sc.cycles.use_denoising=True
sc.render.filepath=bpy.path.abspath('//')+r'..\..\renders\howard_'+v+'.png'; bpy.ops.render.render(write_still=True)
