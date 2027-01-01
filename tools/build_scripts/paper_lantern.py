# The Paper Lantern, an uncommon find in the wood around Lantern Village: a ribbed paper lantern in the town's green and purple, lit from inside. It has no face.
# blender -b --factory-startup --python paper_lantern.py             -> four test pictures in the folder NC_OUT
# add "-- final" to also write assets\models\paper_lantern.glb. The tassel is a part of its own (LanternTassel), so that it can swing.
import sys, os
SP = r'C:\BlenderAndAI\tools\build_scripts'; HERE = os.environ.get('NC_OUT', SP)
exec(open(SP+r'\rats.py').read().split('# ------------------------------------------------ 1. CANDY CANE')[0].replace("os.path.dirname(os.path.abspath(__file__))", "SP"))
s_ = open(SP+r'\fairy.py').read(); final = 'final' in sys.argv
LEAF = wood('LanternGreen', (.13, .40, .20), .26, .45, .2); PLUM = wood('LanternPlum', (.36, .17, .52), .24, .45, .2)
SILK = mat('TasselPlum', (.34, .14, .50), 0, .7, 0, 0); BRASSY = mat('LanternBrass', (.80, .56, .20), .25, .4, 0, .3)
PANES, BOTTOM, TOP, WIDE = 12, .165, .525, .205                       # twelve folds of paper between two wooden caps

# ---- the paper: warm in the middle, where the light is; a purple band above and below, and a row of firs around the belly. It is also its own glow
W_, H_ = 1024, 512; x_, y_ = np.meshgrid((np.arange(W_)+.5)/W_, (np.arange(H_)+.5)/H_)
rng_ = np.random.default_rng(5); f_ = rng_.standard_normal((H_, W_)); fy, fx = np.fft.fftfreq(H_)[:, None], np.fft.fftfreq(W_)[None, :]
fib = np.fft.ifft2(np.fft.fft2(f_)*np.exp(-2*pi**2*((fy*1.3)**2+(fx*7)**2))).real; fib /= fib.std()
mid = np.exp(-((y_-.46)/.34)**2)[..., None]; rgb = np.array([.92, .42, .10])*(1-mid)+np.array([1, .74, .31])*mid
def paint(mask, col):
    global rgb; k = np.clip(mask, 0, 1)[..., None]; rgb = rgb*(1-k)+np.array(col)*k
def firs(n, off, foot, tall, wide, col):                              # n little firs, three tiers each
    u = ((x_*n+off) % 1-.5)/n*3.1; t = (y_-foot)/tall; m = np.zeros_like(x_)
    for a, b, w in ((.12, .56, 1), (.38, .78, .78), (.62, 1, .55)):
        half = wide*w*np.clip((b-t)/(b-a), 0, 1); m = np.maximum(m, np.clip((half-np.abs(u))/.006, 0, 1)*(t >= a)*(t <= b))
    m = np.maximum(m, (np.abs(u) < .014)*(t >= 0)*(t <= .2)); paint(m, col)
firs(9, .5, .25, .30, .085, (.33, .50, .20)); firs(9, 0, .22, .42, .115, (.07, .29, .13))
paint(np.clip((.225-y_)/.004, 0, 1), (.07, .29, .13))
for a, b in ((0, .13), (.84, 1)): paint(np.clip((y_-a)/.004+1, 0, 1)*np.clip((b-y_)/.004, 0, 1), (.33, .14, .50))
for a in (.150, .815): paint(np.clip((.007-np.abs(y_-a))/.003, 0, 1), (.98, .88, .62))
star = lambda n, off, h, r: np.clip((r-np.hypot(((x_*n+off) % 1-.5)/n*3.1, y_-h))/.004, 0, 1)
paint(star(9, 0, .74, .015), (1, .96, .80)); paint(star(9, .5, .67, .011), (1, .96, .80)); rgb = np.clip(rgb*(1+.035*fib[..., None]), 0, 1)
im = bpy.data.images.new('LanternPaper', W_, H_); im.pixels.foreach_set(np.dstack([rgb, np.ones((H_, W_))]).astype(np.float32).ravel()); im.pack()
PAPER = mat('LanternPaper', (1, 1, 1), 0, .85, 0, 0); t_ = PAPER.node_tree; n_ = t_.nodes.new('ShaderNodeTexImage'); n_.image = im
b_ = next(x for x in t_.nodes if x.type == 'BSDF_PRINCIPLED'); t_.links.new(n_.outputs[0], b_.inputs['Base Color']); t_.links.new(n_.outputs[0], b_.inputs['Emission Color']); b_.inputs['Emission Strength'].default_value = 1.05

def belly(h): return .088+(WIDE-.088)*max(0, 1-abs(2*h-1)**2.5)**.55   # its outline, h = 0..1 from the bottom up
def skin():                                                           # every fold bulges between two hoops
    bm = bmesh.new(); L = bm.loops.layers.uv.new('UVMap'); seg, sub = 40, 4; n = PANES*sub; R = []
    for k in range(n+1):
        h = k/n; r = belly(h)+.0125*sin(pi*(k % sub)/sub); R.append([bm.verts.new((r*cos(2*pi*j/seg), r*sin(2*pi*j/seg), BOTTOM+(TOP-BOTTOM)*h)) for j in range(seg)])
    for k in range(n):
        for j in range(seg):
            f = bm.faces.new((R[k][j], R[k][(j+1) % seg], R[k+1][(j+1) % seg], R[k+1][j]))
            for l, (a, b) in zip(f.loops, ((j, k), (j+1, k), (j+1, k+1), (j, k+1))): l[L].uv = (a/seg, b/n)
    return obj('skin', bm, PAPER, 40)
def turned(p, m, seg=32): return uv(lathe('turned', p, m, seg, angle=35), 'Z', True)

def make_lantern():
    root = empty('PaperLantern'); T, B = TOP, BOTTOM; b = [skin()]
    for k in range(1, PANES): h = k/PANES; r = belly(h); b.append(uv(obj('hoop', rings([[Vector(((r+.0032*cos(a))*cos(u), (r+.0032*cos(a))*sin(u), B+(T-B)*h+.0032*sin(a))) for a in [2*pi*q/4 for q in range(4)]] for u in [2*pi*j/40 for j in range(41)]]), DARKW, 60), 'X'))
    b.append(turned([(1e-4, T+.060), (.030, T+.058), (.046, T+.046), (.092, T+.026), (.112, T+.012), (.112, T-.004), (.100, T-.012), (1e-4, T-.012)], LEAF))
    b.append(turned([(.1135, T+.010), (.1165, T+.004), (.1135, T-.002)], BRASSY))
    b.append(turned([(1e-4, B+.012), (.100, B+.012), (.108, B+.004), (.108, B-.010), (.080, B-.024), (.030, B-.030), (1e-4, B-.031)][::-1], LEAF))
    b.append(turned([(1e-4, T+.082), (.012, T+.080), (.019, T+.070), (.019, T+.062), (.012, T+.054), (1e-4, T+.054)], PLUM, 24))
    b.append(tube([(.030*sin(a), 0, T+.108-.030*cos(a)) for a in [2*pi*k/24 for k in range(25)]], lambda t: .0055, BRASSY, 8))      # the ring it hangs by
    part('LanternBody', b, root, (0, 0, .34)); z = B-.028
    t = [tube([(0, 0, z+.004), (0, 0, z-.022)], lambda t: .0035, SILK, 8), xform(turned([(1e-4, .015), (.010, .012), (.0155, 0), (.010, -.012), (1e-4, -.015)], PLUM, 20), T3((0, 0, z-.030)))]
    t.append(turned([(1e-4, z-.042), (.012, z-.044), (.017, z-.052), (.014, z-.060), (.019, z-.075), (.025, z-.112), (.026, z-.128), (1e-4, z-.126)], SILK, 24))
    t.append(turned([(.0150, z-.055), (.0180, z-.059), (.0155, z-.064)], BRASSY, 20))
    for k in range(14):                                               # its threads
        a = 2*pi*k/14; d = Vector((cos(a), sin(a), 0)); t.append(tube([d*.017+Vector((0, 0, z-.066)), d*.0235+Vector((0, 0, z-.100)), d*.027+Vector((0, 0, z-.134))], lambda t: .0042, SILK, 5))
    part('LanternTassel', t, root, (0, 0, z)); face_front(root); return root
DARKW = mat('LanternHoop', (.20, .10, .07), 0, .6, 0, 0)
toy, NAME = make_lantern(), 'paper_lantern'; exec(open(SP+r'\toy_views.py').read())
