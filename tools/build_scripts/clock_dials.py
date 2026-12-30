# Paints the old-fashioned clock dials with Roman numerals -> assets\textures\clocks: dial_cream, dial_dark (carved cuckoo clocks), dial_stone (the statue in the dark forest). Hands are models, so none are painted.
# blender -b --factory-startup --python clock_dials.py
import bpy, os
import numpy as np
from math import sin, cos, pi
D = r'C:\BlenderAndAI\assets\textures\clocks'; os.makedirs(D, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; N = 512; rng = np.random.default_rng(5)
white = bpy.data.materials.new('w'); white.use_nodes = True; n = white.node_tree.nodes; n.clear(); e = n.new('ShaderNodeEmission'); o = n.new('ShaderNodeOutputMaterial'); white.node_tree.links.new(e.outputs[0], o.inputs[0])
font = bpy.data.fonts.load(r'C:\Windows\Fonts\timesbd.ttf')
def add(me): me.materials.append(white); q = bpy.data.objects.new('q', me); S.collection.objects.link(q); return q
def poly(P): me = bpy.data.meshes.new('p'); me.from_pydata([(x, y, 0) for x, y in P], [], [range(len(P))]); return add(me)
def ring(r0, r1): 
    k = 180; me = bpy.data.meshes.new('r'); me.from_pydata([(r*cos(2*pi*i/k), r*sin(2*pi*i/k), 0) for r in (r0, r1) for i in range(k)], [], [(i, (i+1) % k, k+(i+1) % k, k+i) for i in range(k)]); add(me)
def text(s, size, r, a, flat=False):
    c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.font = font; c.size = size; c.align_x = 'CENTER'; c.align_y = 'CENTER'; q = add(c); q.location = (r*sin(a), r*cos(a), 0); q.rotation_euler.z = 0 if flat else -a; return q
for r0, r1 in ((.925, .935), (.865, .872), (.50, .506)): ring(r0, r1)
for i in range(60):
    a = 2*pi*i/60; w = .011 if i % 5 == 0 else .004; u, v = (sin(a), cos(a)), (cos(a), -sin(a)); poly([(u[0]*r+v[0]*s*w, u[1]*r+v[1]*s*w) for r, s in ((.870, -1), (.930, -1), (.930, 1), (.870, 1))])
for i, t in enumerate(('XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')): q = text(t, .27, .695, 2*pi*i/12); q.scale.x = .74 if len(t) > 3 else .86
text('Minute City', .085, .27, 0, True)
c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 2; q = bpy.data.objects.new('c', c); q.location.z = 3; S.collection.objects.link(q); S.camera = q
S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1); S.render.engine = 'CYCLES'; S.cycles.samples = 24; S.view_settings.view_transform = 'Raw'
S.render.resolution_x = S.render.resolution_y = N; S.render.filepath = D+'\\_m.png'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(D+'\\_m.png'); a = np.empty(N*N*4, np.float32); im.pixels.foreach_get(a); ink = a.reshape(N, N, 4)[..., 0]; os.remove(D+'\\_m.png')
def noise(s):
    f = np.fft.fftfreq(N); a = np.fft.ifft2(np.fft.fft2(rng.standard_normal((N, N)))*np.exp(-2*pi**2*s*s*(f[:, None]**2+f[None, :]**2))).real; return a/a.std()
v, u = (np.mgrid[0:N, 0:N]+.5)/N*2-1; r = np.hypot(u, v); worn = np.clip(1-.45*np.clip(noise(5)-.7, 0, 1.5), 0, 1); ink = ink*worn
def save(name, ground, tint, stain, k):
    g = np.array(ground)*(1+.03*noise(1)+.05*noise(14))[..., None]; s = np.clip(.16*noise(34)+.55*np.clip(r-.72, 0, 1)**1.3*2.2+.05, 0, .75)[..., None]*k; g = g*(1-s)+np.array(stain)*s
    cr = np.clip(1-np.abs(noise(22))/.035, 0, 1)*np.clip(noise(60), 0, 1); g = g*(1-.30*cr[..., None]); p = g*(1-ink[..., None])+np.array(tint)*ink[..., None]
    i = bpy.data.images.new(name, N, N); i.pixels.foreach_set(np.dstack([np.clip(p, 0, 1), np.ones((N, N))]).astype(np.float32).ravel()); i.file_format = 'JPEG'; i.filepath_raw = D+'\\'+name+'.jpg'; i.save(); print('DIAL', name)
save('dial_cream', (.93, .88, .74), (.10, .075, .06), (.55, .40, .22), 1); save('dial_dark', (.24, .145, .085), (.93, .87, .70), (.09, .05, .03), 1); save('dial_stone', (.74, .74, .69), (.13, .14, .14), (.36, .41, .33), .9)
print('ALLDONE')
