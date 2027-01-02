# Paints the natural plant textures used by world.py -> assets\textures\plants   (blender -b --python plant_textures.py)
# Twigs and fir sprays are modelled leaf by leaf, then photographed flat (colour + alpha, and a normal map).
import bpy, os, random, math
import numpy as np
from math import sin, cos, pi
from mathutils import Vector, Matrix
D = r'C:\BlenderAndAI\assets\textures\plants'; os.makedirs(D, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; rng = np.random.default_rng(3)

def save(name, a, jpg=False):
    h, w = a.shape[:2]; a = np.clip(a, 0, 1); a = a if a.shape[2] == 4 else np.dstack([a, np.ones((h, w))])
    im = bpy.data.images.new(name, w, h, alpha=True); im.pixels.foreach_set(a.astype(np.float32).ravel())
    im.file_format = 'JPEG' if jpg else 'PNG'; im.filepath_raw = D+'\\'+name+('.jpg' if jpg else '.png'); im.save(); return im
def noise(n, su, sv):
    f = np.fft.fftfreq(n)[:, None]; g = np.fft.fftfreq(n)[None, :]
    a = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n)))*np.exp(-2*pi**2*((f*sv)**2+(g*su)**2))).real; return a/a.std()
def normal(h, k):
    dx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))*k; dy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))*k; n = np.dstack([-dx, -dy, np.ones_like(h)]); return n/np.linalg.norm(n, axis=2, keepdims=True)*.5+.5
def ramp(t, cols): t = np.clip(t, 0, 1)*(len(cols)-1); i = np.minimum(t.astype(int), len(cols)-2); f = (t-i)[..., None]; c = np.array(cols); return c[i]*(1-f)+c[i+1]*f

# ---- bark, grain along U, tileable
N = 512
h = .56+.17*noise(N, 62, 7)+.12*noise(N, 34, 3.2)+.07*noise(N, 12, 1.3)+.03*noise(N, 2.5, 1.2); h = np.clip(h-.5*np.clip(.42-h, 0, 1), 0, 1)      # long furrows and fibres
c = ramp(h, [(.10, .075, .06), (.27, .21, .165), (.44, .37, .30), (.56, .50, .43)])*(1+.05*noise(N, 40, 40)[..., None]); lich = np.clip(noise(N, 18, 18)-1.5, 0, 1)[..., None]*.6
save('bark_apple', c*(1-lich)+np.array([.50, .54, .42])*lich, True); save('bark_apple_n', normal(h, 5), True)
g_ = c.mean(2, keepdims=True); save('bark_dead', (g_*.80+c*.20)*np.array([1.18, 1.14, 1.06])*(1-.5*lich)+np.array([.40, .44, .36])*lich*.5, True); save('bark_dead_n', normal(h, 6), True)      # the same, long dead and grey
h = .56+.16*noise(N, 17, 10)+.12*noise(N, 8, 5)+.07*noise(N, 3, 2.2)+.04*noise(N, 1.2, 1); h = np.clip(h-.6*np.clip(.42-h, 0, 1), 0, 1)      # flaky scales
save('bark_fir', ramp(h, [(.09, .06, .05), (.25, .17, .125), (.40, .29, .22), (.50, .40, .32)]), True); save('bark_fir_n', normal(h, 5), True)
# ---- apple skin (U around, V up) and petal (V from centre to edge)
u = np.arange(256)/256; v = np.arange(256)/256; st = noise(256, 3, 60)
sk = np.clip(.76+.22*np.sin(2*pi*u[None, :])+.16*st-.9*np.clip(v[:, None]-.80, 0, 1)*3-.25*np.clip(.2-v[:, None], 0, 1)*4, 0, 1); a = ramp(sk, [(.62, .60, .16), (.80, .50, .16), (.72, .13, .08), (.50, .03, .04)])
sp = (np.random.default_rng(1).random((256, 256)) > .994)[..., None]; save('apple_skin', a*(1-.35*sp)+np.array([.9, .8, .5])*.35*sp, True)
for n, inner, outer in (('petal_pink', (.99, .93, .88), (.92, .50, .62)), ('petal_white', (.93, .95, .78), (.98, .96, .95)), ('petal_red', (.40, .01, .03), (.78, .05, .08))):
    t = np.clip(v[:, None]*1.15, 0, 1)**1.2; a = (np.array(inner)*(1-t)[..., None]+np.array(outer)*t[..., None])*np.ones((256, 256, 1)); save(n, a*(1-.05*np.clip(noise(256, 2, 50), 0, 2))[..., None], True)

import sys
if 'bark' in sys.argv: print('ALLDONE'); os._exit(0)
# ---- one leaf blade: midrib, side veins, mottling
x = np.abs(2*(np.arange(256)+.5)/256-1)[None, :]; t = ((np.arange(256)+.5)/256)[:, None]
ph = (t-.42*x**.9)*10; vein = np.exp(-(((ph % 1)-.5)/.055)**2)*(1-.75*x)*(t > .04); rib = np.exp(-(x/(.030*(1.25-t)))**2); net = np.clip(noise(256, 2.4, 2.4), -1.5, 1.5)
m = 1+.55*rib+.28*vein+.05*net+.07*noise(256, 26, 26)-.10*np.exp(-((((ph+.17) % 1)-.5)/.12)**2); leafim = save('_leaf', np.dstack([m*.60, m*.60, m*.52]))

def material(tex):
    m = bpy.data.materials.new('m'); m.use_nodes = True; n = m.node_tree.nodes; n.clear(); L = m.node_tree.links; o = n.new('ShaderNodeOutputMaterial'); d = n.new('ShaderNodeBsdfDiffuse'); a = n.new('ShaderNodeAttribute'); a.attribute_name = 'Col'; L.new(d.outputs[0], o.inputs[0])
    if tex:
        i = n.new('ShaderNodeTexImage'); i.image = tex; tex.colorspace_settings.name = 'Non-Color'; k = n.new('ShaderNodeVectorMath'); k.operation = 'MULTIPLY'; s = n.new('ShaderNodeVectorMath'); s.operation = 'SCALE'; s.inputs['Scale'].default_value = 1.7
        L.new(i.outputs[0], k.inputs[0]); L.new(a.outputs[0], k.inputs[1]); L.new(k.outputs[0], s.inputs[0]); L.new(s.outputs[0], d.inputs[0])
    else: L.new(a.outputs[0], d.inputs[0])
    return m
MLEAF, MPLAIN = material(leafim), material(None)
nm = bpy.data.materials.new('nrm'); nm.use_nodes = True; n_ = nm.node_tree.nodes; n_.clear(); L_ = nm.node_tree.links; e_ = n_.new('ShaderNodeEmission'); g_ = n_.new('ShaderNodeNewGeometry'); v_ = n_.new('ShaderNodeVectorMath'); v_.operation = 'MULTIPLY_ADD'; v_.inputs[1].default_value = (.5,)*3; v_.inputs[2].default_value = (.5,)*3; o_ = n_.new('ShaderNodeOutputMaterial'); L_.new(g_.outputs['Normal'], v_.inputs[0]); L_.new(v_.outputs[0], e_.inputs[0]); L_.new(e_.outputs[0], o_.inputs[0])
class Buf:
    def __init__(s): s.v = []; s.f = []; s.uv = []; s.c = []
    def grid(s, rows, uvs, col):                          # rows of points -> quads
        b = len(s.v); w = len(rows[0])
        for r, q in zip(rows, uvs): s.v += r; s.uv += q; s.c += [col]*w
        for i in range(len(rows)-1):
            for j in range(w-1): s.f.append((b+i*w+j, b+i*w+j+1, b+i*w+w+j+1, b+i*w+w+j))
    def make(s, m):
        if not s.v: return
        me = bpy.data.meshes.new('b'); me.from_pydata(s.v, [], s.f); U = me.uv_layers.new(name='UVMap').data; A = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
        for l in me.loops: U[l.index].uv = s.uv[l.vertex_index]
        A.data.foreach_set('color', np.array([(*c, 1) for c in s.c], np.float32).ravel()); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.materials.append(m); o = bpy.data.objects.new('b', me); S.collection.objects.link(o)
def stem(B, P, w0, w1, col):
    rows = []; n = len(P)
    for i, p in enumerate(P):
        t = (P[min(i+1, n-1)]-P[max(0, i-1)]).normalized(); s = Vector((t.y, -t.x, 0)); w = w0+(w1-w0)*i/(n-1); rows.append([p-s*w, p+Vector((0, 0, w)), p+s*w])
    B.grid(rows, [[(0, 0)]*3]*n, col)
def leaf(B, p, ang, L, W, col, teeth, roll, bend, z):
    M = Matrix.Translation(p) @ Matrix.Rotation(ang-pi/2, 4, 'Z') @ Matrix.Rotation(roll, 4, 'Y'); rows, uvs = [], []; N_ = 60
    for i in range(N_+1):
        t = i/N_; w = W/2*max(0, sin(pi*t**.82))**.80*(1-.18*t)+.0008; e = 1+teeth*((t*17) % 1-.5); r = []; q = []
        for s in (-1, -.66, -.33, 0, .33, .66, 1):
            k = w*s*(e if abs(s) == 1 else 1); y = L*t; r.append(M @ Vector((k+bend*L*t*t, y, z+.10*abs(k)+.035*L*sin(pi*t)-.05*L*t*t+.006*sin(t*21+s*2)*abs(s)))); q.append((.5+s*.5*min(1, w/(W/2)), t))
        rows.append(r); uvs.append(q)
    B.grid(rows, uvs, col)
def shoot(name, opaque=False):                                          # colour + normal pictures of whatever is in the scene
    S.render.film_transparent = True; S.render.resolution_x = S.render.resolution_y = 1024; out = []
    for tag, over, vt in (('', None, 'Standard'), ('_n', nm, 'Raw')):
        bpy.context.view_layer.material_override = over; S.view_settings.view_transform = vt; S.render.filepath = D+'\\_tmp.png'; bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(D+'\\_tmp.png', check_existing=False); a = np.empty(1024*1024*4, np.float32); im.pixels.foreach_get(a); out.append(a.reshape(1024, 1024, 4)); bpy.data.images.remove(im)
    if opaque: save(name, out[0][..., :3], True); save(name+'_n', out[1][..., :3], True); print('TEX', name); [bpy.data.objects.remove(o) for o in list(S.objects) if o.type == 'MESH']; return
    a = out[0]; rgb = a[..., :3].copy(); full = a[..., 3] > .5       # push leaf colour out past the edges so no dark fringe shows
    n = out[1][..., :3].copy(); n[~full] = (.5, .5, 1)
    if full.any(): rgb[~full] = 0
    w = full.astype(np.float32)
    for _ in range(48):
        s = sum(np.roll(rgb*w[..., None], d, ax) for d, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1))); c = sum(np.roll(w, d, ax) for d, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1))); new = (w == 0) & (c > 0); rgb[new] = s[new]/c[new][:, None]; w[new] = 1
    rgb[w == 0] = a[..., :3][full].mean(0); save(name, np.dstack([rgb, a[..., 3]])); save(name+'_n', n, True)
    print('TEX', name, 'cover', round(float(full.mean()), 2)); [bpy.data.objects.remove(o) for o in list(S.objects) if o.type == 'MESH']

cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 1; co = bpy.data.objects.new('c', cam); co.location = (0, .5, 3); S.collection.objects.link(co); S.camera = co
S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); S.render.engine = 'CYCLES'; S.cycles.samples = 48; S.cycles.use_denoising = False
p_ = bpy.context.preferences.addons['cycles'].preferences; p_.compute_device_type = 'OPTIX'; p_.get_devices()
for d in p_.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'

def twig(name, seed, n, L, ratio, teeth, base, wood):
    random.seed(seed); B, T = Buf(), Buf(); P = [Vector((.03*sin(i/20*5), i/20*.80, 0)) for i in range(21)]; stem(T, P, .008, .003, wood)
    for i in range(n):
        t = .06+.94*i/(n-1); p = P[min(20, int(t*20))]; s = 1 if i % 2 else -1; a = pi/2-s*(1.12-.75*t**3+random.uniform(-.22, .22)); l = L*(.80+.35*sin(pi*min(1, t*.9+.1)))*random.uniform(.85, 1.1)
        if i == n-1: a = pi/2+.08; l = min(L, .19)
        d = Vector((cos(a), sin(a), 0)); q = p+d*L*.13; stem(T, [p, q], .0035, .0028, tuple(c*1.2 for c in base)); k = random.uniform(.72, 1.25); y = random.uniform(-.04, .10)
        col = (base[0]*k+max(0, y)*.55, base[1]*k+max(0, y)*.35, base[2]*k); leaf(B, q, a, l, l*ratio, col, teeth, random.uniform(-.55, .55), random.uniform(-.14, .14), .02+.004*random.randint(0, 14))
    B.make(MLEAF); T.make(MPLAIN); shoot(name)
def blade(B, p, a, l, w, col, bendz, side):               # one grass blade lying mostly flat (ground) or standing (tuft)
    rows = []; e = Vector((cos(a), sin(a), 0)); o = Vector((-e.y, e.x, 0))
    for i in range(6): t = i/5; q = p+e*l*t+o*side*l*t*t+Vector((0, 0, bendz*l*sin(pi*t*.8))); k = w*(1-t**1.6)+.0004; rows.append([q-o*k, q+Vector((0, 0, k*.8)), q+o*k])
    B.grid(rows, [[(0, 0)]*3]*6, col)
def green(k=1): h = random.random(); return tuple(c*k for c in ((.105+.07*h, .215+.05*h, .040+.01*h) if random.random() > .10 else (.27, .25, .10)))
def ground():                                             # tileable turf seen from above: soil, then thousands of blades
    random.seed(12); B = Buf(); B.grid([[Vector((-.6, -.1, -.03)), Vector((.6, -.1, -.03))], [Vector((-.6, 1.1, -.03)), Vector((.6, 1.1, -.03))]], [[(0, 0)]*2]*2, (.06, .058, .026))
    for i in range(15000):
        x, y = random.random()-.5, random.random(); a = random.random()*6.28; l = random.uniform(.022, .060); z = i/15000*.03; c = green(random.uniform(.5, 1.2)*(.55+.45*i/15000)); w = random.uniform(.0014, .0026); b = random.uniform(.1, .5); s = random.uniform(-.4, .4)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if -.57 < x+dx < .57 and -.07 < y+dy < 1.07: blade(B, Vector((x+dx, y+dy, z)), a, l, w, c, b, s)
    B.make(MPLAIN); shoot('grass_ground', True)
def tuft(name, seed, blooms):
    random.seed(seed); B = Buf(); T = Buf()
    for i in range(95): x = random.gauss(0, .15); a = pi/2-x*1.5+random.gauss(0, .16); blade(B, Vector((x, -.01, random.random()*.05)), a, random.uniform(.38, .88)*(1-abs(x)), random.uniform(.006, .011), green(random.uniform(.75, 1.35)), .02, random.uniform(-.35, .35))
    for i in range(blooms):
        x = (i-(blooms-1)/2)*.16+random.uniform(-.03, .03); y = random.uniform(.60, .86); stem(T, [Vector((x*.4, 0, .06)), Vector((x*.8, y*.6, .07)), Vector((x, y, .07))], .004, .003, (.12, .24, .05)); c = random.choice(((.85, .85, .80), (.80, .62, .10), (.55, .42, .80)))
        for k in range(11): a = 2*pi*k/11; blade(T, Vector((x, y, .09)), a, .050, .010, c, .1, 0)
        T.grid([[Vector((x-.016, y-.016, .11)), Vector((x+.016, y-.016, .11))], [Vector((x-.016, y+.016, .11)), Vector((x+.016, y+.016, .11))]], [[(0, 0)]*2]*2, (.70, .42, .03))
    B.make(MPLAIN); T.make(MPLAIN); shoot(name)
def cobble(n=1024, g=9):                                  # periodic Voronoi stones, domed, with earth in the joints
    q = np.random.default_rng(21); P = np.stack(np.meshgrid(np.arange(g), np.arange(g)), -1)+.5+q.uniform(-.27, .27, (g, g, 2)); P[1::2, :, 0] += .5
    c = (np.arange(n)+.5)/n*g; X, Y = np.meshgrid(c, c); F1 = np.full((n, n), 9.); F2 = F1.copy(); I = np.zeros((n, n), int)
    for dy in range(-1, g+1):
        for dx in range(-2, g+2):
            j = (dy % g)*g+dx % g; px, py = P[dy % g, dx % g]+np.array([dx-dx % g, dy-dy % g]); d = np.hypot(X-px, Y-py); m = d < F1; F2 = np.where(m, F1, np.minimum(F2, d)); I = np.where(m, j, I); F1 = np.where(m, d, F1)
    e = np.clip((F2-F1-.09+.03*noise(n, 9, 9))/.42, 0, 1); h = (1-(1-e)**2.6)*(.90+.10*q.random(g*g)[I])+.012*noise(n, 5, 5)*(e > 0); t = q.random((g*g, 1)); base = np.array([.40, .385, .37])*(1-t)+np.array([.47, .42, .355])*t; base = base*q.uniform(.68, 1.18, (g*g, 1))
    k = np.clip(e*7, 0, 1)[..., None]; col = base[I]*(1+.06*noise(n, 7, 7)+.05*noise(n, 1.5, 1.5))[..., None]*(.72+.32*h[..., None]); soil = np.array([.20, .165, .115])*(1+.12*noise(n, 3, 3)[..., None]); save('cobble', col*k+soil*(1-k), True); save('cobble_n', normal(h, 16), True); print('TEX cobble')
def dirt(n=512):                                          # worn earth, ragged soft edge in the alpha
    a = np.clip(noise(n, 12, 12)*.09+noise(n, 2, 2)*.07+noise(n, 45, 45)*.05, -.3, .3); col = np.array([.365, .275, .18])*(1+a)[..., None]; peb = np.clip(noise(n, 3.5, 3.5)-2.1, 0, .6)[..., None]*1.4; col = col*(1-peb)+np.array([.52, .48, .42])*peb
    y, x = np.mgrid[-1:1:n*1j, -1:1:n*1j]; rr = np.hypot(x, y); al = np.clip((.80-rr+.10*noise(n, 40, 40)+.055*noise(n, 7, 7))/.20, 0, 1)*np.clip((.985-np.maximum(abs(x), abs(y)))/.05, 0, 1); save('dirt_patch', np.dstack([col, al])); print('TEX dirt')
def farm():                                                # the farm by Lantern Village: a bunch of ripe wheat, and one broad crinkled leaf for cabbages and pumpkins
    random.seed(8); B, T = Buf(), Buf()
    for i in range(30):
        x = random.gauss(0, .15); lean = x*.55+random.gauss(0, .05); h = random.uniform(.60, .82)*(1-.35*abs(x)); z = random.random()*.06; c = random.uniform(.80, 1.2); gold = (.50*c, .345*c, .105*c)
        P = [Vector((x+lean*(j/8)**2, -.01+h*j/8, z)) for j in range(9)]; stem(T, P, .0046, .0032, gold)
        if i % 2: blade(B, P[random.randint(1, 4)], pi/2+random.choice((-1, 1))*random.uniform(.25, .6), random.uniform(.20, .34), .0065, tuple(v*random.uniform(.85, 1.1) for v in gold), .02, random.uniform(-.5, .5))
        d = (P[-1]-P[-2]).normalized(); o = Vector((-d.y, d.x, 0)); ear = tuple(v*random.uniform(1.05, 1.35) for v in gold); n = 9
        for j in range(n):                                 # the ear: fat grains in two rows, each with a long fine beard
            q = P[-1]+d*.0155*j
            for s in (-1, 1): a = math.atan2(d.y, d.x); blade(B, q+Vector((0, 0, .02+.002*j)), a+s*.48, .034, .0082*(1-.35*j/n), ear, .1, -s*.3); blade(B, q+d*.02, a+s*.20, .085, .0013, tuple(v*1.1 for v in ear), 0, 0)
    B.make(MPLAIN); T.make(MPLAIN); shoot('wheat_bunch')
    random.seed(4); B, T = Buf(), Buf(); leaf(B, Vector((0, .05, .02)), pi/2, .92, .96, (.155, .270, .085), .03, 0, 0, 0); stem(T, [Vector((0, -.01, .2)), Vector((0, .4, .2)), Vector((0, .93, .2))], .017, .003, (.36, .43, .22))
    for k in range(1, 8):
        for s in (-1, 1): y = .06+.095*k; l = .40*sin(pi*min(1, .18+.10*k))**.8; stem(T, [Vector((0, y, .2)), Vector((s*l*.55, y+.09, .2)), Vector((s*l, y+.20, .2))], .0065, .0015, (.30, .40, .18))
    B.make(MLEAF); T.make(MPLAIN); shoot('leaf_broad')
if 'farm' in sys.argv: farm(); os.remove(D+'\\_tmp.png'); os.remove(D+'\\_leaf.png'); print('ALLDONE', flush=True); os._exit(0)
if 'ground' in sys.argv:
    ground(); tuft('grass_tuft', 3, 0); tuft('grass_flowers', 6, 5); cobble(); dirt(); os.remove(D+'\\_tmp.png'); os.remove(D+'\\_leaf.png'); print('ALLDONE'); os._exit(0)
def oak():                                                 # the same twig with lobed leaves, going brown
    global leaf; plain = leaf
    def leaf(B, p, ang, L, W, col, teeth, roll, bend, z):
        M = Matrix.Translation(p) @ Matrix.Rotation(ang-pi/2, 4, 'Z') @ Matrix.Rotation(roll, 4, 'Y'); rows, uvs = [], []; N_ = 72; u = random.random(); col = (col[0]*(1+.9*u*u), col[1], col[2]*(1-.3*u))
        for i in range(N_+1):
            t = i/N_; w = W/2*(max(0, sin(pi*min(1, t**1.25)))**.62*(.66+.34*cos(2*pi*(4.2*t**.9-.55)))+.012); r = []; q = []      # four round lobes on each side, widest above the middle
            for s in (-1, -.66, -.33, 0, .33, .66, 1): k = w*s; y = L*(t+.07*abs(s)*sin(pi*t)); r.append(M @ Vector((k+bend*L*t*t, y, z+.12*abs(k)+.03*L*sin(pi*t)+.006*sin(t*19+s*2)*abs(s)))); q.append((.5+s*.5*min(1, w/(W/2)), t))
            rows.append(r); uvs.append(q)
        B.grid(rows, uvs, col)
    twig('twig_oak', 11, 13, .37, .62, 0, (.170, .175, .045), (.13, .10, .07)); leaf = plain
def birch():                                               # pale bark with dark streaks running round the trunk, and twigs of small light leaves
    h = .6+.10*noise(N, 40, 40)+.05*noise(N, 2, 30); streak = np.clip(noise(N, 2.2, 20)-1.25, 0, 1)*1.5; scar = np.clip(noise(N, 9, 26)-1.75, 0, 1)*2.2; dark = np.clip(streak+scar, 0, 1)[..., None]
    c = ramp(h+.05*noise(N, 5, 60), [(.62, .55, .47), (.80, .77, .71), (.90, .88, .83), (.93, .92, .88)]); save('bark_birch', c*(1-dark)+np.array([.085, .070, .062])*dark, True); save('bark_birch_n', normal(h-.35*dark[..., 0], 4), True)
    twig('twig_birch', 21, 19, .215, .74, .13, (.150, .270, .050), (.20, .11, .08))
if 'birch' in sys.argv: birch(); os.remove(D+'\\_tmp.png'); os.remove(D+'\\_leaf.png'); print('ALLDONE'); os._exit(0)
def poplar():                                              # gray-green bark with dark furrows along the trunk, and heart-shaped leaves, some turned over to show their silvery backs
    global leaf; plain = leaf
    h = .62+.10*noise(N, 60, 9)+.05*noise(N, 20, 2.5)+.03*noise(N, 2, 2); fur = np.clip(noise(N, 46, 5)-.85, 0, 1)*1.3; knot = np.clip(noise(N, 5, 11)-2.1, 0, 1)*1.2; dark = np.clip(fur+knot, 0, 1)[..., None]
    c = ramp(h, [(.24, .245, .19), (.38, .39, .30), (.50, .505, .41), (.60, .60, .52)]); save('bark_poplar', c*(1-.78*dark)+np.array([.10, .088, .070])*.78*dark, True); save('bark_poplar_n', normal(h-.5*dark[..., 0], 5), True)
    def leaf(B, p, ang, L, W, col, teeth, roll, bend, z):
        M = Matrix.Translation(p) @ Matrix.Rotation(ang-pi/2, 4, 'Z') @ Matrix.Rotation(roll, 4, 'Y'); rows, uvs = [], []; N_ = 60; col = (.21, .29, .165) if random.random() < .16 else col
        for i in range(N_+1):
            t = i/N_; w = W/2*1.62*(t+.004)**.36*(1-t)**.92+.0006; e = 1+teeth*((t*15) % 1-.5); r = []; q = []      # broad and round near the stalk, then drawn out to a point
            for s in (-1, -.66, -.33, 0, .33, .66, 1): k = w*s*(e if abs(s) == 1 else 1); r.append(M @ Vector((k+bend*L*t*t, L*(t-.09*abs(s)*(1-t)**5), z+.12*abs(k)+.03*L*sin(pi*t)))); q.append((.5+s*.5*min(1, w/(W/2)), t))
            rows.append(r); uvs.append(q)
        B.grid(rows, uvs, col)
    twig('twig_poplar', 33, 15, .255, .80, .05, (.085, .205, .060), (.20, .17, .10)); leaf = plain
if 'poplar' in sys.argv: poplar(); os.remove(D+'\\_tmp.png'); os.remove(D+'\\_leaf.png'); print('ALLDONE', flush=True); os._exit(0)
if 'oak' in sys.argv: oak(); os.remove(D+'\\_tmp.png'); os.remove(D+'\\_leaf.png'); print('ALLDONE'); os._exit(0)
twig('twig_apple', 2, 17, .30, .56, .07, (.115, .235, .050), (.16, .11, .07))
twig('twig_berry', 5, 25, .205, .54, .0, (.055, .150, .042), (.20, .09, .06))
twig('twig_rose', 8, 21, .24, .60, .11, (.095, .215, .065), (.16, .17, .07))

oak()
def spray():                                              # flat fir branchlet with real needles
    random.seed(4); T, B = Buf(), Buf(); br = (.17, .10, .055)
    def needles(P, L, fresh):
        n = len(P)
        for i in range(n-1):
            seg = P[i+1]-P[i]; d = seg.normalized(); cnt = max(1, int(seg.length/.0052))
            for j in range(cnt):
                p = P[i]+seg*(j+random.random())/cnt; tt = (i+j/cnt)/(n-1)
                for s in (1, -1, random.choice((-.35, .35, 0))):
                    a = math.atan2(d.y, d.x)+s*random.uniform(.70, 1.05)*(1-.45*tt**4); l = L*random.uniform(.8, 1.1)*(1-.45*tt**5); w = .0033; e = Vector((cos(a), sin(a), 0)); o = Vector((-e.y, e.x, 0)); z = .004+random.random()*.02; k = random.uniform(.65, 1.2); g = max(0, tt-.72)*fresh
                    col = ((.066+.20*g)*k, (.180+.28*g)*k, (.080+.05*g)*k); up = Vector((0, 0, random.uniform(-.1, .35)*l))
                    B.grid([[p-o*w*.6, p+Vector((0, 0, w)), p+o*w*.6], [p+e*l*.6+up*.6-o*w, p+e*l*.6+up*.6+Vector((0, 0, w)), p+e*l*.6+up*.6+o*w], [p+e*l+up-o*w*.15, p+e*l+up, p+e*l+up+o*w*.15]], [[(0, 0)]*3]*3, col)
    M = [Vector((.012*sin(i*.6), i/16*.93, 0)) for i in range(17)]; stem(T, M, .0085, .003, br); needles(M, .052, .8)
    y = .07; s = 1
    while y < .86:
        l = min(.43, .50*(1-y)**.72)*random.uniform(.88, 1.06); a = .92+random.uniform(-.08, .08); p = Vector((0, y, 0)); P = []
        for i in range(8): t = i/7; b = pi/2-s*(a-.28*t); P.append(p.copy()); p = p+Vector((cos(b), sin(b), 0))*l/7
        stem(T, P, .0048, .002, br); needles(P, .047, 1)
        if l > .26:
            for f, sg in ((3, 1), (4, -1)):
                q = P[f].copy(); R = []; b0 = pi/2-s*a+sg*.75
                for i in range(5): R.append(q.copy()); q = q+Vector((cos(b0), sin(b0), 0))*l*.40/4
                stem(T, R, .0035, .0018, br); needles(R, .040, 1)
        y += .052; s = -s
    T.make(MPLAIN); B.make(MPLAIN); shoot('spray_fir')
spray()
for f in ('_tmp.png', '_leaf.png'): os.remove(D+'\\'+f)
print('ALLDONE')
