# World pieces: houses, fence, streetlight (painted-toy look) and trees, bushes (natural look: the world's real raw material). Modelled at toy size (nutcracker = .45 tall), then scaled 4x to game metres.
# blender -b --python world.py -- [draft|final|kit]     kit = lighter copies for the games + the village scene (map from layout.py)
#    fronts face -Y; doors are separate parts hinged at their own origin
import sys, os
SP = r'C:\BlenderAndAI\tools\build_scripts'
exec(open(SP+r'\rats.py', encoding='utf8').read().split('# ------------------------------------------------ 1. CANDY CANE')[0].replace("os.path.dirname(os.path.abspath(__file__))", "SP"))
s_ = open(SP+r'\fairy.py', encoding='utf8').read(); exec(s_[s_.index('def spline('):s_.index('def make_fairy(')])
FINAL = 'final' in sys.argv; K = 4; UP = 1.25; LAMP_W = 420          # candle-warm light, fades with distance squared
KIT = 'kit' in sys.argv
if KIT:                                                    # game copies: same shapes, far fewer faces
    _lathe, _tube = lathe, tube
    def lathe(name, prof, m, seg=40, flute=0, depth=0, angle=35): return _lathe(name, prof, m, seg if seg <= 8 else max(8, round(seg*.45)), flute, depth, max(angle, 50))
    def tube(pts, rad, m, seg=16): return _tube(pts, rad, m, max(5, seg//2))
    bev.__defaults__ = (1,)
RED2 = wood('RedDeep', (.58, .06, .07), .30); BARK = wood('Bark', (.40, .22, .11), .40, .55, .1)
LEAF = wood('Leaf', (.20, .52, .18), .30); LEAF2 = wood('LeafLight', (.38, .64, .20), .28); PINEG = wood('Fir', (.05, .33, .19), .34); PINEG2 = wood('FirLight', (.10, .43, .25), .34)
OAK = wood('Oak', (.56, .34, .17), .42, .5, .15); WALNUT = wood('Walnut', (.40, .22, .105), .42, .5, .15); UMBER = wood('Umber', (.22, .115, .055), .40, .5, .15); UMBER2 = wood('UmberLight', (.30, .16, .075), .40, .5, .15)
GLOW = mat('WindowGlow', (1, .60, .18), 0, .25, .45, 1); HOLE = mat('DoorDark', (.03, .018, .012), 0, .8)
BERRY = mat('BerryRed', (.72, .02, .03), 0, .22, 0, 1)
RZ = lambda a: R3(a, 4, 'Z')

def sphere(c, r, m, squash=1, n=16):
    if KIT: n = 5 if r < .03 else 8
    return xform(uv(lathe('ball', ball(r, 0, n, squash), m, 14 if r < .02 else 20 if r < .04 else 32), 'Z', True), T3(c))    # small balls need fewer sides
# ------------------------------------------------ natural plants (textures from plant_textures.py)
TEXD = OUT+r'\assets\textures\plants'+'\\'
def natural(name, tex, cut=None, rough=.55, nrm=True, strength=1):     # photo-style material; cut = alpha cutoff for leaf cards
    m = mat(name, (1, 1, 1), 0, rough); t = m.node_tree; b = next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED'); i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(TEXD+tex)
    if KIT and tex.endswith('.png') and 'dirt' not in tex: i.image.scale(512, 512)
    i.image.pack(); i.location = (-700, 300); t.links.new(i.outputs[0], b.inputs['Base Color'])
    if nrm:
        j = t.nodes.new('ShaderNodeTexImage'); j.image = bpy.data.images.load(TEXD+tex.split('.')[0]+'_n.jpg'); j.image.colorspace_settings.name = 'Non-Color'
        if KIT and tex.endswith('.png'): j.image.scale(512, 512)
        j.image.pack(); j.location = (-700, -200); q = t.nodes.new('ShaderNodeNormalMap'); q.inputs['Strength'].default_value = strength; q.location = (-350, -200); t.links.new(j.outputs[0], q.inputs['Color']); t.links.new(q.outputs[0], b.inputs['Normal'])
    if cut:
        l = t.nodes.new('ShaderNodeMath'); l.operation = 'LESS_THAN'; l.inputs[1].default_value = cut; o = t.nodes.new('ShaderNodeMath'); o.operation = 'SUBTRACT'; o.inputs[0].default_value = 1; t.links.new(i.outputs[1], l.inputs[0]); t.links.new(l.outputs[0], o.inputs[1]); t.links.new(o.outputs[0], b.inputs['Alpha'])
    m.use_backface_culling = False; return m
TW_APPLE = natural('Leaves_Apple', 'twig_apple.png', .4, .48); TW_BERRY = natural('Leaves_Berry', 'twig_berry.png', .4, .36); TW_ROSE = natural('Leaves_Rose', 'twig_rose.png', .4, .5); SPRAY = natural('Needles_Fir', 'spray_fir.png', .35, .5)
BARK_A = natural('Bark_Apple', 'bark_apple.jpg', None, .85); BARK_F = natural('Bark_Fir', 'bark_fir.jpg', None, .88); SKIN = natural('Apple_Skin', 'apple_skin.jpg', None, .28, False)
PETALS = {k: natural('Petal_'+k, f'petal_{k}.jpg', None, .55, False) for k in ('pink', 'white', 'red')}; STAMEN = mat('Stamen', (.86, .55, .06), 0, .7); HAW = mat('RealBerry', (.50, .012, .016), 0, .20)
qt = Matrix.Scale(.25, 4)                                  # plants are laid out in metres, then shrunk to toy size like everything else
def basis(x, y, z): return Matrix((x, y, z)).transposed().to_4x4()
def rvec(): return Vector((random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1))).normalized()
def raw(name, vs, fs, uvs, m, nr=None):
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); U = me.uv_layers.new(name='UVMap').data
    for l in me.loops: U[l.index].uv = uvs[l.vertex_index]
    me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.materials.append(m)
    if nr: me.normals_split_custom_set_from_vertices(nr)
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o); return o
def cards(L, m, curl=.18, fold=.10, soft=.62):             # L = (base, grow direction, face direction, size, outward); a bent card per twig, shaded softly as one crown
    vs, fs, uvs, nr = [], [], [], []
    if KIT:                                                # flat quads, a few less, a little bigger
        random.shuffle(L); L = [(p, z, f, sz*1.13, o) for p, z, f, sz, o in L[:int(len(L)*.74)]]
        for p, z, f, sz, out in L:
            z = z.normalized(); x = f.cross(z)
            if x.length < .05: x = z.orthogonal()
            x.normalize(); y = z.cross(x); b = len(vs); e = random.choice((0, 1))
            for t, u in ((0, 0), (1, 0), (1, 1), (0, 1)): vs.append(p+(x*(u-.5)+z*t-y*curl*.7*t)*sz); uvs.append((abs(e-u), t)); nr.append((y*(1-soft)+out*soft).normalized())
            fs.append((b, b+1, b+2, b+3))
        return raw('cards', vs, fs, uvs, m, nr)
    for p, z, f, sz, out in L:
        z = z.normalized(); x = f.cross(z)
        if x.length < .05: x = z.orthogonal()
        x.normalize(); y = z.cross(x); b = len(vs); flip = random.random() < .5; cu = curl*random.uniform(.4, 1.5)
        for i in range(3):
            for j in range(3):
                u = (j-1)*.5; t = i/2; vs.append(p+(x*u+z*t-y*(cu*t*t+fold*abs(u)*2))*sz); uvs.append((.5-u if flip else .5+u, t)); g = (y+z*(2*cu*t)+x*(fold*2*(1 if u > 0 else -1 if u < 0 else 0))).normalized(); nr.append((g*(1-soft)+out*soft).normalized())
        for i in range(2):
            for j in range(2): q = b+i*3+j; fs.append((q, q+3, q+4, q+1))
    return raw('cards', vs, fs, uvs, m, nr)
def limb(P, rad, m, seg=8, rep=2, size=1.1, flare=0):      # bark-wrapped branch; flare = root swelling at the start
    if KIT: seg = max(3, seg//2+1); P = P if len(P) < 5 else P[:-1:2]+[P[-1]]
    P = [Vector(p) for p in P]; n = len(P); vs, fs, uvs = [], [], []; up = None; d = 0; ph = random.random()*6.28
    for i, p in enumerate(P):
        t = (P[min(i+1, n-1)]-P[max(0, i-1)]).normalized(); up = up or t.orthogonal().normalized(); up = (up-t*up.dot(t)).normalized(); s = t.cross(up); d += (p-P[i-1]).length if i else 0; r = rad(i/(n-1))
        for k in range(seg+1):
            a = 2*pi*k/seg; q = r*(1+flare*math.exp(-d*5.5)*(.75+.55*sin(a*4+ph)+.25*sin(a*7+ph*2)))*(1+.05*sin(a*3+d*3+ph)*(flare > 0)); vs.append(p+(up*cos(a)+s*sin(a))*q); uvs.append((d/size, k/seg*rep))
    for i in range(n-1):
        for k in range(seg): q = i*(seg+1)+k; fs.append((q, q+1, q+seg+2, q+seg+1))
    return raw('limb', vs, fs, uvs, m)
def bend(a, b, sag=.12, wob=.05, n=6):                     # natural line between two points
    a, b = Vector(a), Vector(b); L = (b-a).length; j = [rvec()*wob*L*sin(pi*i/n) for i in range(n+1)]; return [a.lerp(b, i/n)+Vector((0, 0, sag*L*sin(pi*i/n)))+j[i]*.5 for i in range(n+1)]
def crown(B, size, dens, floor=None):                      # twigs growing over and inside a cloud of balls
    L = []; mid = sum((Vector(c)*r for c, r in B), Vector())/sum(r for c, r in B)
    for c, r in B:
        c = Vector(c)
        for _ in range(int(dens*4*pi*r*r)):
            d = rvec(); p = c+d*r*random.uniform(.58, .96)
            if floor is not None and p.z < floor: continue
            if any((p-Vector(c2)).length < r2*.52 for c2, r2 in B if (Vector(c2)-c).length > 1e-6): continue
            o = (d*.65+(p-mid).normalized()*.5+Vector((0, 0, .15))).normalized(); t = rvec()+Vector((0, 0, -.12)); t = (t-d*t.dot(d)).normalized(); up = random.uniform(.15, 1.1); z = (t+d*up).normalized(); f = (d+rvec()*.45+Vector((0, 0, .25))).normalized(); s = size*random.uniform(.78, 1.15); L.append((p-z*s*.45, z, f, s, o))
    return L
def surface(B, n, gap, low, k=1.0, zmin=-1):               # well-spaced points on the outside of the cloud
    R = []; tries = 0
    while len(R) < n and tries < 9000:
        tries += 1; c, r = random.choice(B); d = rvec(); p = Vector(c)+d*r*k
        if p.z < low or d.z < zmin or any((p-q).length < gap for q, _ in R) or any((p-Vector(c2)).length < r2*k*.98 for c2, r2 in B if c2 != c): continue
        R.append((p, d))
    return R
def flowers(L, m, lod=5):
    if KIT: lod = 2                                  # L = (centre, facing, radius): five cupped petals round a boss of stamens
    vs, fs, uvs, g = [], [], [], []
    for p, d, R in L:
        M = T3(p) @ along(d) @ RZ(random.random()*6.28)
        for k in range(5):
            A = M @ RZ(2*pi*k/5+random.uniform(-.08, .08)); b = len(vs); cup = random.uniform(.25, .5)
            for i in range(lod+1):
                t = i/lod; w = .56*sin(pi*(.07+.87*t))**.62
                for j in (-1, 0, 1): vs.append(A @ Vector((R*(.10+.90*t-(.10*t if j == 0 else 0)), R*w*j, R*(cup*t*t+.10*abs(j)*t+.015*k)))); uvs.append((.5+.5*j, t))
            for i in range(lod):
                for j in range(2): q = b+i*3+j; fs.append((q, q+3, q+4, q+1))
        g.append(xform(lathe('boss', [(R*.20, 0), (R*.24, R*.09), (R*.13, R*.17), (1e-4, R*.18)], STAMEN, 8), M))
    return [raw('petals', vs, fs, uvs, m)]+g
def planter(w, y, z):                                      # living window box: twigs and small blooms, toy units
    L = [(Vector((random.uniform(-.5, .5)*w, y+random.uniform(-.018, .018), z)), Vector((random.gauss(0, .45), random.gauss(-.35, .3), 1)), Vector((0, -1, .3)), random.uniform(.055, .078), Vector((0, -.6, .8))) for _ in range(max(9, int(w*75)))]
    F = [(Vector(((k-2.5)*w/6.2+random.uniform(-.006, .006), y-.020+random.uniform(-.012, .008), z+random.uniform(.038, .062))), Vector((random.uniform(-.3, .3), -1, random.uniform(.3, .8))).normalized(), .0155) for k in range(6)]; return [cards(L, TW_ROSE)]+flowers(F[::2], PETALS['red'], 2)+flowers(F[1::2], PETALS['white'], 2)
def arch(w, h, y0, y1, m, b=.006, n=14, axis='Z'):         # round-topped slab standing on z=0
    r = w/2; return prism([(-r, 0), (r, 0)]+[(r*cos(pi*k/n), h-r+r*sin(pi*k/n)) for k in range(n+1)], y0, y1, m, b, axis)
def disc(r, y0, y1, m, b=.005, seg=36):                    # round slab facing -Y
    return rod((0, (y0+y1)/2, 0), r, abs(y1-y0), m, 'Y', b, seg, 'flat')
def put(os_, M): return [xform(o, M) for o in os_]
def ring(r, w, y, m, seg=36):                              # hoop facing -Y
    return xform(lathe('hoop', [(r+w*cos(a), w*sin(a)) for a in [2*pi*k/10 for k in range(11)]], m, seg, angle=80), T3((0, y, 0)) @ TO['Y'])
def carve(os_, cutter):                                    # cuts a hole through these pieces
    for o in os_:
        q = o.modifiers.new('hole', 'BOOLEAN'); q.operation = 'DIFFERENCE'; q.solver = 'EXACT'; q.object = cutter; cutter.data.materials.clear(); cutter.data.materials.append(o.data.materials[0]); bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me; me.set_sharp_from_angle(angle=radians(40))
    bpy.data.objects.remove(cutter); return os_
def framed(make, n):                                       # the windows draw as much luck as their first version did (n pieces), so that the trees made after them stay as they are
    luck = random.getstate(); o = make(); random.setstate(luck); [random.random() for _ in range(2*n)]; return o
def window(w, h, shutters=None, box_=None):                # square window on the wall plane y=0: the glass lies on the wall, deep inside its frame
    o = framed(lambda: [box((s*(w/2+.011), -.012, 0), (.023, .048, h+.045), PINE, .005) for s in (1, -1)]+[box((0, -.012, s*(h/2+.011)), (w+.002, .046, .023), PINE, .005) for s in (1, -1)]
        +[box((0, -.003, 0), (w+.004, .008, h+.004), GLOW, 0), box((0, -.011, 0), (.012, .014, h+.002), PINE, .002), box((0, -.011, 0), (w+.002, .013, .012), PINE, .002), box((0, -.024, -h/2-.028), (w+.085, .066, .024), PINE, .007)], 5)
    if shutters:
        for s in (1, -1):
            x = s*(w/2+.070); o += [box((x, -.012, 0), (.082, .026, h+.040), shutters, .006, 'Z')]+[box((x, -.027, z), (.060, .012, .014), CREAM, .004) for z in (-h*.32, h*.32)]
    if box_:
        o.append(box((0, -.052, -h/2-.055), (w+.05, .075, .055), box_, .010))
        o += planter(w+.02, -.052, -h/2-.032)
    return o
def porthole(r):
    rim = lambda: xform(uv(lathe('rim', [(r, -.045), (r+.030, -.045), (r+.030, .038), (r+.024, .045), (r+.005, .045), (r, .040), (r, -.045)], PINE, 36, angle=50), 'Z', True), T3((0, .005, 0)) @ TO['Y'])
    return framed(lambda: [rim(), disc(r+.002, -.010, .04, GLOW, 0), box((0, -.017, 0), (.012, .014, 2*r), PINE, .002), box((0, -.017, 0), (2*r, .013, .012), PINE, .002)], 4)
def door(name, root, w, h, z, y, m, fan=False):            # frame + dark opening stay with the house; the door itself is its own part; fan = hinges that reach its edge, and a half-round window at the top
    fr = [xform(arch(w+.075, h+.040, y-.028, y+.10, PINE, .009), T3((0, 0, z))), xform(arch(w+.004, h+.002, y-.033, y, HOLE, 0), T3((0, 0, z)))]
    part(name, leaf(w, h, z, y, m, fan), root, (-w/2, y-.045, z)); return fr
def leaf(w, h, z, y, m, fan=False, glass=GLOW):            # the door itself; the rooms' doors (station_inside.py) are made here as well, so both sides look alike
    d = [xform(arch(w-.004, h-.003, y-.056, y-.034, m, .005), T3((0, 0, z)))]
    for u in (-1, 1): d.append(box((u*w/6, y-.057, z+h*.44), (.004, .003, h*.80), HOLE, .001))
    for v in (.20, .66):
        x0 = -w/2+.002 if fan else -w*.45; d.append(box(((x0+w*.19)/2, y-.060, z+h*v), (w*.19-x0, .009, .022), GOLD, .003))
        if fan: d.append(rod((x0+.004, y-.062, z+h*v), .0085, .046, GOLD, seg=16, b=.002))      # its pin
    if fan:                                                # a half-round hole with a wooden rim, and the glass deep in it
        r = .086; M = T3((0, 0, z+h-w/2+.015)); half = lambda r, y0, y1, m_: xform(prism([(r*cos(pi*k/20), r*sin(pi*k/20)) for k in range(21)], y-y0, y-y1, m_, 0), M); d = carve(d, half(r, .10, 0, m))
        d += [xform(prism([(q*cos(pi*k/20), q*sin(pi*k/20)) for q, ks in ((r+.017, range(21)), (r, range(20, -1, -1))) for k in ks], y-.066, y-.046, PINE, .002), M), xform(box((0, y-.056, -.007), (2*r+.040, .024, .017), PINE, .003), M), half(r+.002, .044, .040, glass)]
        d += [xform(box((0, y-.048, r/2), (.008, .010, r), PINE, 0), M @ R3(a, 4, 'Y')) for a in (-pi/4, 0, pi/4)]+[half(.019, .055, .042, PINE)]
    d.append(sphere((w*.35, y-.072, z+h*.46), .017, GOLD, 1, 10)); return d

def coarse(on): bev.__defaults__ = (1 if on or KIT else 3,)       # cheaper edges for pieces repeated many times

def cottage(name='House_Cottage', pre='Cottage', W=.52, D=.42, H=.60, planks=6, rows=6, cols=8, wall=CREAM, gable=YEL, post_=RED, sh=(RED, RED2, RED), under=RED2, trim=CREAM, chim=BLUE, lodge=False):
    coarse(False); Z0 = .05
    root = empty(name); ang = radians(43); RZ_ = Z0+H+W*math.tan(ang)
    g = [box((0, 0, Z0/2), (2*W+.14, 2*D+.14, Z0), GREY, .014)]
    for k in range(planks): g.append(box((0, 0, Z0+H*(k+.5)/planks), (2*W, 2*D, H/planks), wall, .011, 'X'))      # stacked planks
    for k in range(round(W*math.tan(ang)/.121)):           # gable planks get shorter as they climb
        z0 = Z0+H+k*.121; z1 = min(z0+.121, RZ_-.004); a, b_ = [(RZ_-z)/math.tan(ang) for z in (z0, z1)]
        g.append(prism([(-a, z0), (a, z0), (b_, z1), (-b_, z1)], -D, D, gable, .009))
    for x in (1, -1):
        for y in (1, -1): g += [rod((x*W, y*D, Z0+H/2), .040, H, post_, seg=24)]
    # ---- roof
    L = (W+.13)/cos(ang); y1 = D+.10
    for s in (1, -1):
        d = Vector((s*cos(ang), 0, -sin(ang))); n = Vector((s*sin(ang), 0, cos(ang))); x_ = n.cross(-d); top = Vector((0, 0, RZ_+.012))
        M = Matrix((x_, n, -d)).transposed().to_4x4(); put_ = lambda o: g.append(xform(o, T3(top) @ M))
        put_(box((0, .015, -L/2), (2*y1, .030, L), under, .006, 'X'))
        for e in (1, -1): put_(box((e*(y1+.004), .010, -L/2), (.034, .078, L+.02), trim, .010, 'Z'))
        coarse(True)
        for r in range(rows):                              # rounded wooden shingles, bottom row first
            z = -L+.012+r*(L-.09)/(rows-1); odd = r % 2; cnt = cols-odd; w = (2*y1-.03)/cols
            for c in range(cnt):
                u = (c-(cnt-1)/2)*w; hw = w/2-.003; hh = .075; tp = min(.165, -z-.052); pts = [(hw*cos(pi+pi*k/8), hh*.62*sin(pi+pi*k/8)) for k in range(9)]+[(hw, tp), (-hw, tp)]
                o = prism([(x, z_+.045) for x, z_ in pts], 0, .020, sh[(c*2+r) % 3], .004, 'Z'); put_(xform(o, T3((u, .036, z)) @ R3(.09, 4, 'X')))
    coarse(False)
    g.append(rod((0, 0, RZ_+.050), .036, 2*y1+.05, trim, 'Y', .008, 24))
    for e in (1, -1): g.append(sphere((0, e*(y1+.045), RZ_+.050), .044, GOLD, 1, 12))
    # ---- chimney
    g += [box((.27, .16, RZ_-.10), (.15, .15, .42), chim, .010, 'Z'), box((.27, .16, RZ_+.105), (.195, .195, .040), trim, .010), rod((.27, .16, RZ_+.150), .048, .07, GREY, seg=24), rod((.27, .16, RZ_+.187), .036, .006, HOLE, seg=20)]
    if lodge:                                              # porch, upstairs window, two windows a side
        yd = -D-.31; g += [box((0, -D-.17, .025), (1.10, .32, .05), UMBER2, .010, 'X'), box((0, yd-.045, .013), (.38, .10, .026), GREY, .008)]
        g += door(pre+'Door', root, .27, .50, Z0, -D, RED)
        for s in (1, -1):
            g += put(window(.17, .20, None, GREEN), T3((s*.37, -D, .42))); g.append(rod((s*.48, yd+.035, .355), .028, .61, UMBER, seg=20)); g.append(rod((s*.20, yd+.035, .155), .022, .21, UMBER, seg=20)); g.append(sphere((s*.20, yd+.035, .280), .026, GOLD, 1, 10))
            g += [box((s*.34, yd+.035, z), (.28, .024, .022), OAK, .005) for z in (.10, .225)]+[rod((s*x, yd+.035, .163), .010, .115, OAK, seg=12, b=.002) for x in (.255, .305, .355, .405)]
            for y in (.225, -.225): g += put(window(.16, .21, GREEN), T3((s*W, y, .42)) @ RZ(s*pi/2))
            g += put(window(.17, .21, GREEN), T3((s*.30, D, .42)) @ RZ(pi))
        g.append(box((0, yd+.035, .672), (1.08, .040, .040), UMBER, .007, 'X'))
        a = .40; d = Vector((0, -cos(a), -sin(a))); n = Vector((0, -sin(a), cos(a))); M = T3((0, -D+.01, .815)) @ Matrix((n.cross(-d), n, -d)).transposed().to_4x4(); PL = .405
        g.append(xform(box((0, .012, -PL/2), (1.16, .024, PL), under, .006, 'X'), M)); coarse(True)
        for r in range(3):
            cnt = 9-r % 2; w = 1.15/9
            for c in range(cnt):
                hw = w/2-.003; tp = min(.150, PL-.005-r*.130-.045); pts = [(hw*cos(pi+pi*k/8), .046*sin(pi+pi*k/8)) for k in range(9)]+[(hw, tp), (-hw, tp)]
                g.append(xform(prism([(x, z_+.045) for x, z_ in pts], 0, .018, sh[(c*2+r) % 3], .004, 'Z'), M @ T3(((c-(cnt-1)/2)*w, .028, -PL-.012+r*.130)) @ R3(.09, 4, 'X')))
        coarse(False); g += put(window(.19, .19, GREEN), T3((0, -D, 1.010))); g += put(porthole(.085), RZ(pi) @ T3((0, -D, 1.0)))
        part(pre+'Body', g, root); return root
    # ---- door, windows, step
    g += door('CottageDoor', root, .25, .49, Z0, -D, GREEN); g.append(box((0, -D-.12, .020), (.36, .15, .040), GREY, .012))
    for s in (1, -1): g += put(window(.15, .19, None, BLUE), T3((s*.325, -D, .40)))
    g += put(porthole(.075), T3((0, -D, .83)))
    for s in (1, -1): g += put(window(.22, .22, GREEN), T3((s*W, 0, .38)) @ RZ(s*pi/2))
    g += put(window(.22, .22, GREEN), T3((0, D, .38)) @ RZ(pi))
    part('CottageBody', g, root); return root

def tower():
    root = empty('House_Round'); R = .43; Z0 = .05; H = .90; z1 = Z0+H
    g = [lathe('base', [(1e-4, 0), (R+.10, 0), (R+.115, .015), (R+.115, .035), (R+.10, Z0), (1e-4, Z0)], GREY, 56)]
    g[0] = uv(g[0], 'X')
    wall = [(1e-4, Z0), (R, Z0)]; n = 5
    for k in range(n):                                     # soft grooves, as if turned on a lathe
        a = Z0+H*k/n; b_ = Z0+H*(k+1)/n; wall += [(R-.010, a+.002), (R, a+.012), (R, b_-.012), (R-.010, b_-.002)]
    g.append(uv(lathe('wall', wall+[(1e-4, z1)], BLUE, 64), 'Z', True))
    band = lambda z, h, m, e=.012: lathe('band', [(R-.02, z-h/2), (R+e*.6, z-h/2), (R+e, z-h/2+.006), (R+e, z+h/2-.006), (R+e*.6, z+h/2), (R-.02, z+h/2)], m, 64)
    g += [uv(band(Z0+.045, .09, CREAM), 'Z', True), band(Z0+.10, .022, GOLD, .018), uv(band(z1-.05, .10, CREAM), 'Z', True), band(z1-.115, .022, GOLD, .018)]
    for k in range(20): a = 2*pi*(k+.5)/20; g.append(sphere(((R+.016)*cos(a), (R+.016)*sin(a), z1-.05), .017, RED, 1, 8))
    # ---- stacked bell roof: every tier sits inside the one below, like stacking rings
    tiers = [(.60, .205, .455), (.475, .19, .345), (.36, .18, .235), (.245, .18, .125), (.135, .17, .030)]; z = z1-.015
    for k, (r0, h, r1) in enumerate(tiers):
        p = [(1e-4, z), (r0-.03, z), (r0-.008, z+.006), (r0, z+.022), (r0-.008, z+.042)]+[(r1+(r0-.012-r1)*(1-t)**1.35, z+.042+(h-.042)*t) for t in [j/8 for j in range(1, 9)]]+[(1e-4, z+h)]
        g.append(uv(lathe('tier', p, GREEN if k % 2 == 0 else PINEG2, 56), 'Z', True)); z += h-.045
    z += .045; g += [rod((0, 0, z+.02), .020, .09, GOLD, seg=20), sphere((0, 0, z+.085), .046, GOLD, 1, 14)]
    # ---- door, windows, step
    g += door('RoundDoor', root, .25, .49, Z0, -R-.015, RED); g.append(uv(xform(lathe('step', [(1e-4, 0), (.19, 0), (.20, .012), (.20, .030), (.19, .040), (1e-4, .040)], GREY, 40), T3((0, -R-.115, 0))), 'X'))
    for a, z_, r in ((0, .725, .070), (62, .50, .092), (-62, .50, .092), (180, .50, .092)): g += put(porthole(r), RZ(radians(a)) @ T3((0, -R-.004, z_)))
    part('RoundBody', g, root); return root

def fir():
    root = empty('Tree_Fir'); random.seed(5); H = 4.6; U = Vector((0, 0, 1)); L = []
    T = [Vector((.03*sin(i*.5), .025*cos(i*.7)-.025, H*.985*i/18)) for i in range(19)]; g = [limb(T, lambda t: .115*(1-t)**.85+.008, BARK_F, 14, 2, 1.0, .55)]; at = lambda z: T[min(18, int(z/(H*.985)*18+.5))]; z = .62; az = 0
    while z < H-.22:
        f = (z-.62)/(H-.62); R0 = 1.42*(1-f)**.88+.13; n = 7 if f < .75 else 5; az += .9
        for k in range(n):                                 # a whorl of drooping boughs with flat sprays along each
            a = az+2*pi*k/n+random.uniform(-.22, .22); R = R0*random.uniform(.84, 1.10); h = Vector((cos(a), sin(a), 0)); el = -.16+.75*f**1.4+random.uniform(-.06, .06); q = at(z); zz = z+random.uniform(-.05, .05)
            pt = lambda s: Vector((q.x, q.y, zz))+h*R*s+U*(R*(el*s-.16*sin(pi*s*.9)+.10*s*s)); g.append(limb([pt(i/4) for i in range(5)], lambda t: (.006+.013*R)*(1-.8*t), BARK_F, 5, 1, .6)); sp = min(.52, R*.62+.10); m = max(1, round(R*.80/.21)); sd = h.cross(U)
            for i in range(m+1):
                s = .16+.60*i/m if m else .5; d = (pt(min(1, s+.1))-pt(s-.1)).normalized(); face = (U+h*.25+rvec()*.28).normalized(); o = (h*.75+U*.65).normalized()
                for e in (1, -1): zd = (d*.72+sd*e*random.uniform(.55, .95)+U*random.uniform(-.16, .10)).normalized(); L.append((pt(s)-zd*.03, zd, face, sp*random.uniform(.82, 1.08), (o+sd*e*.35).normalized()))
            d = (pt(1)-pt(.8)).normalized(); L.append((pt(1)-d*sp*.55, d, (U+rvec()*.2).normalized(), sp*1.02, (h*.8+U*.6).normalized()))
        z += .185-.07*f
    for k in range(7): a = k*2.4; h = Vector((cos(a), sin(a), 0)); L.append((Vector((*T[18].xy, H-.42+.03*k)), (U+h*(.75-.10*k)).normalized(), (h+U*.3).normalized(), .30, (h+U*.5).normalized()))
    g.append(cards(L, SPRAY, .10, .07, .70)); part('FirMesh', put(g, qt), root); return root

def apple():
    root = empty('Tree_Apple'); random.seed(6)
    T = curve([Vector(p) for p in ((0, 0, 0), (.05, .02, .55), (-.05, .01, 1.15), (.03, 0, 1.75))], 14); g = [limb(T, lambda t: .175*(1-.38*t), BARK_A, 16, 3, 1.0, .60)]
    B = [((0, 0, 2.95), .92), ((.84, -.10, 2.45), .66), ((-.82, .12, 2.50), .68), ((.12, -.72, 2.48), .60), ((-.08, .74, 2.52), .66), ((-.26, -.18, 3.60), .52), ((.45, .35, 3.25), .55)]
    for i, (c, r) in enumerate(B):                         # limbs to each leafy mass, then smaller branches out through it
        s = T[14 if i in (0, 5, 6) else 10+i % 3]; c = Vector(c); P = bend(s, c-Vector((0, 0, r*.15)), -.06, .10, 7); g.append(limb(P, lambda t: .085*(1-.62*t), BARK_A, 9, 2, .9))
        for k in range(6): d = rvec(); d.z = abs(d.z)*.7+.05; q = P[random.randint(3, 7)]; W = bend(q, c+d.normalized()*r*.86, .05, .12, 5); g.append(limb(W, lambda t: .030*(1-.78*t), BARK_A, 6, 1, .7))
    g.append(cards(crown(B, .42, 27), TW_APPLE))
    for p, d in surface(B, 24, .34, 1.95, .93, -.75):      # apples hang from their stalks
        o = lathe('apple', [(1e-4, -.052), (.016, -.060), (.036, -.057), (.060, -.030), (.070, .006), (.062, .040), (.040, .057), (.018, .054), (1e-4, .038)], SKIN, 16, angle=180); U_ = o.data.uv_layers.new(name='UVMap').data
        for f in o.data.polygons:
            a0 = math.atan2(f.center.y, f.center.x)
            for i in f.loop_indices: v = o.data.vertices[o.data.loops[i].vertex_index].co; a = math.atan2(v.y, v.x) if v.xy.length > .001 else a0; a = a0+(a-a0+pi) % (2*pi)-pi; U_[i].uv = (a/(2*pi), (v.z+.06)/.118)
        M = T3(p+d*.07-Vector((0, 0, .06))) @ R3(random.uniform(-.25, .25), 4, 'X') @ RZ(random.random()*6.28) @ Matrix.Scale(random.uniform(.88, 1.08), 4); g += [xform(o, M), xform(limb([(0, 0, .035), (.006, 0, .08), (.016, 0, .13)], lambda t: .005, BARK_A, 5, 1), M)]
    part('AppleMesh', put(g, qt), root); return root

def stems(B, n): return [limb(bend((random.uniform(-.07, .07), random.uniform(-.07, .07), 0), Vector(c)+rvec()*r*.6+Vector((0, 0, r*.15)), .08, .12, 5), lambda t: .017*(1-.7*t), BARK_A, 6, 1, .6) for c, r in B for _ in range(n)]
def berry_bush():
    root = empty('Bush_Berry'); random.seed(3); B = [((0, .04, .44), .56), ((.56, -.06, .32), .42), ((-.56, -.04, .34), .44), ((.14, -.42, .28), .36), ((-.1, .4, .32), .4)]
    g = stems(B, 5)+[cards(crown(B, .33, 62, .09), TW_BERRY)]
    for p, d in surface(B, 34, .17, .14, .95, -.2):        # berries in little bunches
        for k in range(random.randint(3, 6)): q = p+d*random.uniform(-.01, .035)+rvec()*.032; g.append(xform(lathe('berry', ball(.0185*random.uniform(.85, 1.1), 0, 5), HAW, 8, angle=180), T3(q)))
    part('BerryMesh', put(g, qt), root); return root

def flower_bush():
    root = empty('Bush_Flower'); random.seed(9); B = [((0, 0, .42), .56), ((.34, .10, .34), .40), ((-.34, -.08, .34), .40), ((.05, -.30, .30), .38)]
    g = stems(B, 5)+[cards(crown(B, .32, 66, .09), TW_ROSE)]; F = [(p+d*.050, (d+Vector((0, 0, .35))+rvec()*.25).normalized(), random.uniform(.058, .080)) for p, d in surface(B, 38, .16, .18, .96, -.1)]
    g += flowers([f for i, f in enumerate(F) if i % 3], PETALS['pink'])+flowers(F[::3], PETALS['white']); part('FlowerMesh', put(g, qt), root); return root

# ------------------------------------------------ streetlight: turned wooden post, brass and glass lantern, candle inside
LGLASS = mat('Lamp_Glass', (.05, .04, .025), 0, .04); LGLASS.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .10; WAX = mat('Lamp_Wax', (.95, .86, .66), 0, .5)
FLAME = mat('Lamp_Flame', (1, .50, .13), 0, .5, 26)
def lamp():
    root = empty('Streetlight'); zl = .640
    post = [(1e-4, 0), (.092, 0), (.096, .010), (.096, .030), (.086, .040), (.070, .044), (.066, .060), (.060, .085), (.044, .110), (.036, .122), (.040, .134), (.036, .146), (.030, .160), (.027, .30), (.024, .50), (.023, .560), (.030, .572), (.034, .584), (.030, .596), (.026, .606), (.040, .622), (.044, .630), (1e-4, .632)]
    g = [uv(lathe('post', post, DARK, 32), 'Z', True)]
    for z, r_ in ((.043, .073), (.134, .041), (.330, .0275), (.584, .035)): g.append(lathe('band', [(r_-.008, z-.007), (r_+.001, z-.007), (r_+.005, z), (r_+.001, z+.007), (r_-.008, z+.007)], GOLD, 32))
    g.append(rod((0, 0, .530), .008, .200, GOLD, 'X', .003, 14)); g += [sphere((s*.104, 0, .530), .0125, GOLD, 1, 10) for s in (1, -1)]
    r0, r1, h = .054, .080, .150; hexa = lambda pr, m, a=30: xform(lathe('hex', pr, m, 6, angle=a), RZ(pi/6))
    g += [hexa([(1e-4, zl-.012), (r0+.010, zl-.012), (r0+.014, zl-.006), (r0+.014, zl+.002), (r0+.006, zl+.006), (1e-4, zl+.006)], GOLD), hexa([(r1-.010, zl+h-.002), (r1+.010, zl+h-.002), (r1+.014, zl+h+.004), (r1+.010, zl+h+.010), (r1-.010, zl+h+.010)], GOLD)]
    for k in range(6): a = pi/6+k*pi/3; c, s = cos(a), sin(a); g.append(tube([(c*(r0+.002), s*(r0+.002), zl), (c*(r1+.002), s*(r1+.002), zl+h)], lambda t: .0046, GOLD, 8))
    zc = zl+h+.008; g += [hexa([(r1-.02, zc-.004), (r1+.020, zc-.004), (r1+.024, zc+.002), (r1+.018, zc+.010), (.050, zc+.042), (.030, zc+.060), (.026, zc+.070), (1e-4, zc+.070)], DARK), rod((0, 0, zc+.076), .021, .014, GOLD, b=.003, seg=20), sphere((0, 0, zc+.098), .017, GOLD, 1, 12)]
    g += [rod((0, 0, zl+.012), .022, .010, GOLD, b=.003, seg=20), rod((0, 0, zl+.036), .013, .044, WAX, b=.003, seg=20), rod((0, 0, zl+.062), .0012, .010, BLACK, b=.0003, seg=6)]
    part('LampPost', g, root); part('LampGlass', [hexa([(r0, zl+.004), (r1, zl+h)], LGLASS)], root)
    fz = zl+.064; fl = part('LampFlame', [xform(lathe('flame', [(1e-4, 0), (.0070, .005), (.0110, .015), (.0100, .027), (.0058, .041), (.0022, .052), (1e-4, .060)], FLAME, 16, angle=180), T3((0, 0, fz)))], root, (0, 0, fz)); fl.visible_shadow = False
    l = bpy.data.lights.new('LampLight', 'POINT'); l.energy = LAMP_W; l.color = (1, .60, .27); l.shadow_soft_size = .035; l.use_custom_distance = True; l.cutoff_distance = 16; o = bpy.data.objects.new('LampLight', l); o.location = (0, 0, fz+.024); o.parent = root; S.collection.objects.link(o); return root

def fence_post():                                          # end post; the fence section carries one at its left end
    root = empty('Fence_Post'); part('PostMesh', post(0), root); return root
def post(x): return [rod((x, 0, .125), .027, .25, RED, seg=24), rod((x, 0, .253), .034, .014, CREAM, seg=24), sphere((x, 0, .283), .027, GOLD, 1, 12)]
def fence():                                               # 2 m section running from x=0 to x=2: repeat every 2 m, finish with a post
    root = empty('Fence_Section'); g = post(0); n = 5; W = .5
    for z in (.075, .165): g.append(box((W/2, .010, z), (W, .018, .030), PINE, .005))
    for k in range(n):
        x = W*(k+1)/(n+1); w = .029; h = (.205, .218, .224, .218, .205)[k]
        g.append(xform(prism([(-w, 0), (w, 0), (w, h-.034), (w*.55, h-.010), (0, h), (-w*.55, h-.010), (-w, h-.034)], -.017, .001, CREAM, .004, 'Z'), T3((x, 0, .012))))
        g += [xform(rod((0, 0, 0), .0055, .006, GOLDD, 'Y', *((0, 5) if KIT else (.002, 10))), T3((x, -.018, z))) for z in (.075, .165)]
    part('FenceMesh', g, root); return root

for im in [i for i in bpy.data.images if i.name.startswith('Wood_')]:
    p_ = os.path.join(bpy.app.tempdir, im.name+'.jpg'); im.filepath_raw = p_; im.file_format = 'JPEG'; im.save(); j = bpy.data.images.load(p_); j.pack(); im.user_remap(j); nm_ = im.name; bpy.data.images.remove(im); j.name = nm_
# ------------------------------------------------ pieces only the village needs (sizes in game metres / 4)
def stall():                                               # striped market table; its top is 0.8 m up so you can hop on
    root = empty('Market_Stall'); g = [box((0, -.125+.25*(k+.5)/4, .1925), (.60, .0605, .015), PINE, .004) for k in range(4)]+[box((s*.27, t*.10, .0925), (.032, .032, .185), BLUE, .005, 'Z') for s in (1, -1) for t in (1, -1)]
    g += [box(((k-4.5)*.054, -.113, .118), (.052, .012, .125), RED if k % 2 else CREAM, .003, 'Z') for k in range(10)]+[box((0, 0, .06), (.52, .19, .012), OAK, .003)]+[sphere((x, y, .083), .017, m, 1, 8) for x, y, m in ((-.18, .02, YEL), (-.13, -.02, BERRY), (.10, .03, BLUE), (.16, -.01, GREEN))]
    part('StallMesh', g, root); return root
def crate():
    root = empty('Crate'); g = [box((0, 0, .050), (.146, .146, .090), UMBER, .003)]+[box((0, (k-1.5)*.040, .099), (.160, .037, .011), PINE, .003) for k in range(4)]
    for z in (.020, .052, .083):
        for s in (1, -1): g += [box((0, s*.076, z), (.160, .010, .026), PINE, .003), box((s*.076, 0, z), (.010, .144, .026), PINE, .003)]
    part('CrateMesh', g, root); return root
def bench():                                               # simple slatted bench for two; its seat is .45 m up
    root = empty('Bench'); g = [box((0, -.047+.0313*k, .1065), (.466, .028, .012), OAK, .003, 'X') for k in range(4)]+[box((0, .0455, z), (.466, .012, .027), OAK, .003, 'X') for z in (.150, .186, .222)]
    for s in (1, -1):
        g += [rod((s*.222, -.048, .083), .0125, .166, UMBER, seg=20), rod((s*.222, .062, .124), .0125, .248, UMBER, seg=20), box((s*.222, .005, .092), (.020, .100, .018), UMBER, .003), box((s*.222, .002, .170), (.032, .136, .012), WALNUT, .004), sphere((s*.222, .062, .256), .016, GOLD, 1, 10)]
        g.append(box((s*.222, .005, .040), (.014, .100, .014), UMBER, .003))
    g.append(box((0, .005, .040), (.44, .016, .014), UMBER, .003, 'X')); part('BenchMesh', g, root); return root
def grass(name, m):                                        # three crossed cards, lit like the ground they stand on
    root = empty(name); vs, fs, uvs = [], [], []
    for k in range(3):
        a = pi*k/3+.3; x = Vector((cos(a), sin(a), 0)); o = Vector((-x.y, x.x, 0))*.008*(k-1); b = len(vs)
        for u, t in ((-.5, 0), (.5, 0), (.5, 1), (-.5, 1)): vs.append(x*u*.115+o+Vector((0, 0, t*.115-.003))); uvs.append((u+.5, t))
        fs.append((b, b+1, b+2, b+3))
    part(name+'Mesh', [raw('g', vs, fs, uvs, m, [Vector((0, 0, 1))]*len(vs))], root); return root
def terrain(V_):                                           # turf, worn earth and the cobbled "+", true size; map z = -y here
    from mathutils import noise as nz
    root = empty('Ground'); rd, en = V_['road'], V_['end']; TURF = natural('Turf', 'grass_ground.jpg', None, .95); COB = natural('Cobble', 'cobble.jpg', None, .78); DIRT = natural('Dirt', 'dirt_patch.png', None, .95, False)
    t = DIRT.node_tree; t.links.new(next(x for x in t.nodes if x.type == 'TEX_IMAGE').outputs[1], next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Alpha']); DIRT.surface_render_method = 'BLENDED'
    n = 64; nx = 100; L = 52; vs = [Vector((-L+2*L*i/n, -L+2*L*j/n, 0)) for j in range(n+1) for i in range(nx+1)]; w = nx+1      # reaches further east, under the path
    turf = raw('TurfMesh', vs, [(j*w+i, j*w+i+1, j*w+w+i+1, j*w+w+i) for j in range(n) for i in range(nx)], [(v.x/2.3, v.y/2.3) for v in vs], TURF); col = turf.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    for v, c in zip(vs, col.data): a = nz.noise(v*.11)+.5*nz.noise(v*.31); y = nz.noise(v*.07+Vector((9, 9, 0))); q = max(.5, min(1, .82+.26*a)); c.color = (min(1, q*(1+.20*max(0, y))), q, q*(1-.22*max(0, y)), 1)
    turf.parent = root; random.seed(2); vs, fs, uvs = [], [], []
    for x, z, w_, l, rot in V_['dirt']:
        M = T3((x, -z, .006+.004*random.random())) @ RZ(radians(rot)); b = len(vs)
        for u, v in ((0, 0), (1, 0), (1, 1), (0, 1)): vs.append(M @ Vector(((u-.5)*w_, (v-.5)*l, 0))); uvs.append((u, v))
        fs.append((b, b+1, b+2, b+3))
    raw('DirtMesh', vs, fs, uvs, DIRT).parent = root; g = []
    for i_, (x, z, r) in enumerate(V_.get('lawns', [])):   # a small round of turf on the worn earth, slightly raised, ragged edge
        N_ = 40; vs = [Vector((x, -z, .045))]
        for q, h in ((.6, .040), (1, .018)): vs += [Vector((x+r*q*e*cos(a), -z+r*q*e*sin(a), h)) for a in (2*pi*k/N_ for k in range(N_)) for e in (1+.22*nz.noise(Vector((cos(a)*2.4, sin(a)*2.4, 5+i_))),)]
        fs = [(0, 1+k, 1+(k+1) % N_) for k in range(N_)]+[(1+k, 1+N_+k, 1+N_+(k+1) % N_, 1+(k+1) % N_) for k in range(N_)]
        o_ = raw('LawnMesh', vs, fs, [(v.x/2.3, v.y/2.3) for v in vs], TURF); o_.parent = root
        for c in o_.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT').data: c.color = (1, 1, .92, 1)
    def strip(d0, d1, ax):                                 # slightly crowned, with an uneven edge
        N_ = max(2, round(abs(d1-d0)/.55)); vs, fs, uvs = [], [], []
        for i in range(N_+1):
            d = d0+(d1-d0)*i/N_; e = 0 if i not in (0, N_) or abs(d) < en-.1 else random.uniform(-.25, .25)
            for k, o in enumerate((-1, -.5, 0, .5, 1)): q = o*rd+(random.uniform(-.05, .05) if abs(o) == 1 and abs(d) > rd+.2 else 0); f_ = e+(random.uniform(-.3, .3) if abs(d) > en-.1 else 0); p = Vector((q, d+f_, .020+.030*(1-o*o))) if ax else Vector((d+f_, q, .020+.030*(1-o*o) if abs(d) > rd+.01 else .020+.030*(1-o*o))); vs.append(p); uvs.append((p.x/2.1, p.y/2.1))
        for i in range(N_):
            for k in range(4): b = i*5+k; fs.append((b, b+1, b+6, b+5))
        o_ = raw('strip', vs, fs, uvs, COB); bm = bmesh.new(); bm.from_mesh(o_.data); [f.normal_flip() for f in bm.faces if f.normal.z < 0]; bm.to_mesh(o_.data); bm.free(); return o_
    g += [strip(-en, en, 1), strip(-en, -rd+.10, 0), strip(rd-.10, en, 0)]; part('RoadMesh', g, root); ST = [mat('Kerb_'+k, c, 0, .85) for k, c in (('A', (.36, .345, .33)), ('B', (.28, .275, .27)), ('C', (.42, .375, .31)))]; g = []
    def stone(x, y, a, sx, sy, h, sink=.35):
        o = _lathe('stone', ball(1, 0, 4, 1), random.choice(ST), 7, angle=75); j = Vector((random.random()*9, 0, 0))
        for v in o.data.vertices: v.co *= 1+.22*nz.noise(v.co*1.3+j); v.co.z = min(v.co.z, .62)
        g.append(xform(o, T3((x, y, h*(1-sink)*.5)) @ RZ(a) @ Matrix.Diagonal((sx, sy, h, 1))))
    for ax in (0, 1):                                      # kerb stones along both edges of each arm
        for sg in (-1, 1):
            for e in (-1, 1):
                d = rd+.12
                while d < en: l = random.uniform(.17, .27); q = e*(rd+.05+random.uniform(-.03, .03)); x, y = (q, sg*(d+l)) if ax else (sg*(d+l), q); stone(x, y, (pi/2 if ax else 0)+random.uniform(-.12, .12), l, random.uniform(.10, .14), random.uniform(.07, .11)); d += 2*l+.02
    for x, z, f, L_ in V_['paths']:                        # stepping stones to each door
        if x > 66: continue                                # the town's streets are paved
        u = Vector((sin(radians(f)), -cos(radians(f)), 0)); s_ = Vector((-u.y, u.x, 0))
        for k in range(5): p = Vector((x, -z, 0))+u*(k/4-.5)*(L_-.55)+s_*(.13*(-1)**k); stone(p.x, p.y, random.random()*3, random.uniform(.24, .31), random.uniform(.19, .25), .050, .2)
    for x, z, s in V_.get('pebbles', []): stone(x, -z, random.random()*3, s*random.uniform(.9, 1.4), s, s*.8)      # loose stones along the trail
    part('KerbMesh', g, root); return root

ONLY_KIT = {}
if KIT:
    import json; VIL = json.load(open(OUT+r'\assets\village.json')); random.seed(7)
    TUFT, TUFTF = natural('Grass_Tuft', 'grass_tuft.png', .4, .8), natural('Grass_Flowers', 'grass_flowers.png', .4, .8)
    ONLY_KIT = {'fence_stall': stall(), 'fence_crate': crate(), 'fence_bench': bench(), 'fence_grass': grass('Grass', TUFT), 'fence_grassf': grass('GrassFlowers', TUFTF)}      # "fence" in the key = keeps its size (not enlarged)
ROOTS = {**ONLY_KIT, 'streetlight': lamp(), 'fence': fence(), 'fence_post': fence_post(), 'house_cottage': cottage(), 'house_lodge': cottage('House_Lodge', 'Lodge', .66, .50, .74, 7, 7, 9, WALNUT, OAK, UMBER, (UMBER, UMBER2, UMBER), UMBER, OAK, GREY, True), 'house_round': tower(), 'tree_fir': fir(), 'tree_apple': apple(), 'bush_berry': berry_bush(), 'bush_flower': flower_bush()}
for n, r in ROOTS.items():                                 # real game size, no leftover scale
    k_ = K if n.startswith('fence') else K*UP              # roomier world around the 1.8 m nutcrackers; the fence was already right
    for o in r.children_recursive:
        o.location *= k_
        if o.type == 'MESH': o.data.transform(Matrix.Scale(k_, 4))
bpy.context.view_layer.update()
for n, r in ROOTS.items():
    ch_ = r.children_recursive; ch = [o for o in ch_ if o.type == 'MESH']; P = [o.matrix_world @ v.co for o in ch for v in o.data.vertices]
    print('SIZE', n, [(round(min(p[i] for p in P), 2), round(max(p[i] for p in P), 2)) for i in range(3)], 'tris', sum(len(p.vertices)-2 for o in ch for p in o.data.polygons), [o.name for o in ch])
    if FINAL:
        for o in S.objects: o.select_set(o == r or o in ch_)
        bpy.ops.export_scene.gltf(filepath=OUT+rf'\assets\models\{n}.glb', use_selection=True, export_format='GLB', export_animations=False, export_image_format='AUTO', export_lights=True, export_import_convert_lighting_mode='COMPAT')

if KIT:
    names = {'fence_stall': 'stall', 'fence_crate': 'crate', 'fence_bench': 'bench', 'fence_grass': 'grass_tuft', 'fence_grassf': 'grass_flowers'}; ROOTS = {names.get(k, k): v for k, v in ROOTS.items()}; ROOTS['ground'] = terrain(VIL)
    for o in [o for o in S.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)
    for n, r in ROOTS.items(): r.name = n
    for o in S.objects: o.select_set(any(o == r or o.parent == r for r in ROOTS.values()))
    VIL['put'] = {k: v for k, v in VIL['put'].items() if k in ROOTS}      # the station's pieces: station.py
    f_ = OUT+r'\assets\models\village_kit.glb'; bpy.ops.export_scene.gltf(filepath=f_, use_selection=True, export_format='GLB', export_animations=False, export_image_format='AUTO', export_vertex_color='ACTIVE', export_all_vertex_colors=False)
    tris = {n: sum(len(p.vertices)-2 for o in r.children for p in o.data.polygons) for n, r in ROOTS.items()}; print('KIT', os.path.getsize(f_)//1024, 'KB', tris, 'village total', sum(tris[k]*len(v) for k, v in VIL['put'].items())+tris['ground'])
    # ---- the village itself, as a Blender scene
    pts = bpy.data.collections.new('Village'); S.collection.children.link(pts)
    for k, L_ in VIL['put'].items():
        for x, z, rot, sc, sx, *_ in L_:
            for o in ROOTS[k].children:
                c = bpy.data.objects.new(o.name, o.data); c.matrix_world = T3((x, -z, 0)) @ RZ(radians(rot)) @ Matrix.Diagonal((sc*sx, sc, sc, 1)) @ T3(o.location); c.visible_shadow = 'Flame' not in o.name; pts.objects.link(c)
    for n, r in ROOTS.items():
        if n != 'ground':
            for o in list(r.children)+[r]: bpy.data.objects.remove(o)
    for x, y, z in VIL['lamps']: l = bpy.data.lights.new('LampLight', 'POINT'); l.energy = LAMP_W; l.color = (1, .60, .27); l.shadow_soft_size = .035; o = bpy.data.objects.new('LampLight', l); o.location = (x, -z, y+.02); pts.objects.link(o)
    for q in VIL['npcs']:
        old = set(S.objects); bpy.ops.import_scene.gltf(filepath=OUT+rf"\assets\models\nutcracker_mini_{q['color']}.glb"); new = [o for o in S.objects if o not in old]; e = empty('Denizen_'+q['name']); x, z = q['route'][0]
        for o in new:
            if o.parent is None: o.parent = e
            if o.name.startswith('Icosphere'): o.hide_render = True; o.hide_viewport = True
        e.scale = (7.6*q['size'],)*3; e.location = (x, -z, .03); e.rotation_euler.z = radians(q['face'])
    S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True; bgn = S.world.node_tree.nodes['Background'].inputs; bgn[0].default_value = (.36, .42, .62, 1); bgn[1].default_value = .55
    def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); return o
    l = bpy.data.lights.new('Sun', 'SUN'); l.energy = 2.6; l.angle = .05; l.color = (1, .74, .50); aim(bpy.data.objects.new('Sun', l), (-20, -13, 11), (0, 0, 0))
    def cam(n, loc, tgt, lens): c = bpy.data.cameras.new(n); c.lens = lens; c.clip_end = 300; return aim(bpy.data.objects.new(n, c), loc, tgt)
    C = [cam('Cam_Above', (-6, -52, 40), (0, 0, 0), 40), cam('Cam_Street', (.6, -13.5, 2.3), (0, 4, 1.6), 28), cam('Cam_Gate', (3.6, -.2, 2.2), (17, -5, 1.4), 30), cam('Cam_Path', (27.5, .6, 2.6), (46, 0, .8), 26)]
    S.camera = C[1]; S.render.engine = 'CYCLES'; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.render.resolution_x, S.render.resolution_y = 1600, 900
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
    for d in p.devices: d.use = d.type != 'CPU'
    S.cycles.device = 'GPU'; S.cycles.use_denoising = True; S.cycles.samples = 48; S.cycles.transparent_max_bounces = 48; bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=OUT+r'\assets\blender\village.blend')
    for i, c in enumerate(C): S.camera = c; S.render.filepath = OUT+r'\renders\village_%s.png' % ('above', 'street', 'gate', 'path')[i]; bpy.ops.render.render(write_still=True)
    print('ALLDONE'); sys.stdout.flush(); os._exit(0)
# ---- display scene, with a nutcracker for scale
for n, x, y, a in (('tree_fir', -10.8, .6, 0), ('house_cottage', -6.6, .4, 14), ('house_lodge', 0, .8, 0), ('house_round', 6.6, .6, -12), ('tree_apple', 10.8, .5, 0), ('bush_berry', -4.9, -3.6, 0), ('bush_flower', 4.6, -3.6, 0)):
    ROOTS[n].location = (x*UP, y*UP, 0); ROOTS[n].rotation_euler.z = radians(a)
ROOTS['fence'].location = (-2, -8, 0); ROOTS['fence_post'].location = (2, -8, 0)
f2 = empty('Fence_Section_copy', None, (0, -8, 0)); m_ = bpy.data.objects.new('FenceMesh_copy', bpy.data.objects['FenceMesh'].data); m_.parent = f2; S.collection.objects.link(m_)
old = set(S.objects); bpy.ops.import_scene.gltf(filepath=OUT+r'\assets\models\nutcracker_mini_red.glb'); new = [o for o in S.objects if o not in old]; bpy.context.view_layer.update()
P = [o.matrix_world @ v.co for o in new if o.type == 'MESH' and not o.name.startswith('Icosphere') for v in o.data.vertices]; h = max(p.z for p in P)-min(p.z for p in P); print('mini height', round(h, 3))
ROOTS['streetlight'].location = (4.7, -3.2, 0); LAMP2 = empty('Streetlight_copy', None, (-4.3, -6.6, 0))
for o in ROOTS['streetlight'].children: c_ = bpy.data.objects.new(o.name+'_copy', o.data); c_.location = o.location; c_.parent = LAMP2; c_.visible_shadow = o.visible_shadow; S.collection.objects.link(c_)
ref = empty('ScaleNutcracker')
for o in new:
    if o.parent is None: o.parent = ref
ref.scale = (1.8/h,)*3; ref.location = (-3.0, -8, 0)
gm = mat('Ground', (.30, .33, .30), 0, .8); bm = bmesh.new(); prof = [(-60, 0), (30, 0)]+[(30+15*sin(a), 15-15*cos(a)) for a in [pi/2*k/12 for k in range(1, 13)]]+[(45, 60)]
A_ = [bm.verts.new((-120, y, z)) for y, z in prof]; B_ = [bm.verts.new((120, y, z)) for y, z in prof]
for k in range(len(prof)-1): bm.faces.new((A_[k], B_[k], B_[k+1], A_[k+1]))
obj('Backdrop', bm, gm, 60); S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True; bgn = S.world.node_tree.nodes['Background'].inputs; bgn[0].default_value = (.55, .68, .85, 1); bgn[1].default_value = .55
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); return o
l = bpy.data.lights.new('Sun', 'SUN'); l.energy = 3.4; l.angle = .12; l.color = (1, .93, .82); aim(bpy.data.objects.new('Sun', l), (-7, -10, 12), (0, 0, 1))
def cam(n, loc, tgt, lens): c = bpy.data.cameras.new(n); c.lens = lens; return aim(bpy.data.objects.new(n, c), Vector(loc)*UP, Vector(tgt)*UP)
C = [cam('Cam_All', (0, -30, 8.0), (0, 0, 2.3), 42), cam('Cam_Lodge', (-6.5, -12.5, 6.5), (0, .3, 2.6), 42), cam('Cam_Fir', (-9.3, -9, 3.4), (-10.8, .6, 2.2), 55), cam('Cam_Apple', (9.4, -9, 3.2), (10.8, .5, 2.3), 55), cam('Cam_Berry', (-5.9, -9.2, 2.0), (-4.9, -3.6, .5), 60), cam('Cam_Rose', (3.6, -9.2, 2.0), (4.6, -3.6, .5), 60), cam('Cam_Lamp', (1.6, -9.5, 2.6), (3.75, -2.5, 2.1), 50)]
S.camera = C[0]; S.render.engine = 'CYCLES'; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.render.resolution_x, S.render.resolution_y = 1600, 900
def dusk(): l.energy = .12; l.color = (.55, .68, 1); bgn[0].default_value = (.10, .16, .34, 1); bgn[1].default_value = .42
if FINAL:
    bpy.context.preferences.filepaths.save_version = 0; S.cycles.transparent_max_bounces = 64; bpy.ops.wm.save_as_mainfile(filepath=OUT+r'\assets\blender\world_assets.blend')
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'; S.cycles.use_denoising = True; S.cycles.transparent_max_bounces = 64; S.cycles.samples = 128 if FINAL else 40
D_ = sys.argv[-1]
def shoot(c, path, pct=100): S.camera = c; S.render.resolution_percentage = pct; S.render.filepath = path; bpy.ops.render.render(write_still=True)
if FINAL:
    shoot(C[0], OUT+r'\renders\world_assets.png'); dusk(); shoot(C[0], OUT+r'\renders\world_assets_dusk.png'); shoot(C[-1], OUT+r'\renders\streetlight.png'); S.camera = C[0]; S.render.filepath = ''; bpy.ops.wm.save_as_mainfile(filepath=OUT+r'\assets\blender\world_assets_dusk.blend')
else:
    for i, c in enumerate(C): shoot(c, D_+rf'\w{i}.png', 50 if i else 100)
    dusk(); shoot(C[0], D_+r'\d0.png'); shoot(C[-1], D_+r'\d1.png', 60)
print('ALLDONE')
