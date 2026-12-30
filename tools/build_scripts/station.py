# Pine Block Station: steam train, track, platform, stone station house, kerb and name sign (all in game metres, fronts face -Y).
# blender -b --python station.py -- full   -> assets\blender\station.blend, renders\station_*.png      (round and riveted)
# blender -b --python station.py -- kit    -> assets\models\station_kit.glb                            (same shapes, few triangles, for the games)
import sys, os
exec(open(r'C:\BlenderAndAI\tools\build_scripts\world.py', encoding='utf8').read().split('\nONLY_KIT = {}')[0])
FULL = not KIT; random.seed(12)
TEX = OUT+r'\assets\textures\station'+'\\'; os.makedirs(TEX, exist_ok=True)

# ------------------------------------------------ textures: tileable stone wall, slates, gravel
def smooth(n, s):
    f = np.fft.fftfreq(n)[:, None]; g = np.fft.fftfreq(n)[None, :]; a = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n)))*np.exp(-2*pi**2*s*s*(f*f+g*g))).real; return a/a.std()
def save_tex(name, a):
    h, w = a.shape[:2]; im = bpy.data.images.new(name, w, h); im.pixels.foreach_set(np.dstack([np.clip(a, 0, 1), np.ones((h, w))]).astype(np.float32).ravel()); im.file_format = 'JPEG'; im.filepath_raw = TEX+name+'.jpg'; S.render.image_settings.quality = 82; im.save(quality=82)
def slope(h, k): dx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))*k; dy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))*k; n = np.dstack([-dx, -dy, np.ones_like(h)]); return n/np.linalg.norm(n, axis=2, keepdims=True)*.5+.5
def stone_tex(n=1024):                                     # rough-cut blocks in uneven courses, pale mortar
    r = random.Random(5); yy, xx = np.mgrid[0:n, 0:n].astype(float); wx, wy = smooth(n, 14)*3.2, smooth(n, 14)*3.2; X = (xx+wx) % n; Y = (yy+wy) % n
    hs = [r.uniform(.8, 1.25) for _ in range(9)]; hs = np.cumsum([0]+[q/sum(hs)*n for q in hs]); H = np.zeros((n, n)); C = np.zeros((n, n, 3)); fine, mid = smooth(n, 1.3), smooth(n, 7)
    for a, b in zip(hs, hs[1:]):
        ws = []
        while sum(ws) < 4.6: ws.append(r.uniform(.55, 1.15))
        ws = np.cumsum([0]+[q/sum(ws)*n for q in ws]); off = r.random()*n
        for c, d in zip(ws, ws[1:]):
            xr = (X-off) % n; m = (Y >= a) & (Y < b) & (xr >= c) & (xr < d); e = np.minimum(np.minimum(Y-a, b-Y), np.minimum(xr-c, d-xr)); t = np.clip((e-3.5)/9, 0, 1); t = t*t*(3-2*t)
            base = np.array(r.choice([(.50, .47, .43), (.56, .52, .46), (.43, .42, .41), (.60, .55, .47), (.48, .43, .38)]))*r.uniform(.88, 1.08); H[m] = (t*(.75+.12*mid+.05*fine))[m]
            C[m] = ((base[None, None]*(1+.075*mid+.06*fine)[..., None])*t[..., None]+np.array([.40, .375, .34])*(1+.05*fine)[..., None]*(1-t[..., None]))[m]
    save_tex('stone', C); save_tex('stone_n', slope(H, 4.5)[::2, ::2])
def slate_tex(n=512, rows=8, cols=8):
    r = random.Random(3); C = np.zeros((n, n, 3)); yy, xx = np.mgrid[0:n, 0:n]; f = smooth(n, 1.5); q = smooth(n, 12); h, w = n//rows, n//cols
    for i in range(rows):
        for j in range(cols):
            m = (yy//h == i) & (((xx+(i % 2)*w//2) % n)//w == j); u = ((xx+(i % 2)*w//2) % w)[m]; v = (yy % h)[m]; edge = np.minimum(np.minimum(u, w-1-u)/2.5, 1)*np.minimum(v/3, 1); col = np.array(r.choice([(.20, .23, .27), (.24, .26, .29), (.17, .20, .24), (.25, .24, .28)]))*r.uniform(.88, 1.12)
            C[m] = col[None]*((1+.08*f+.06*q)[m]*(.40+.60*edge)*(1.10-.26*v/h))[:, None]
    save_tex('slate', C)
def gravel_tex(n=512, k=1500):
    best = np.full((n, n), 9e9); who = np.zeros((n, n), int); r = random.Random(8); R = 26
    for i in range(k):
        cx, cy, s = r.randrange(n), r.randrange(n), r.uniform(.75, 1.3); gy, gx = np.mgrid[-R:R+1, -R:R+1]; d = np.hypot(gx, gy*r.uniform(.8, 1.3))/s; iy, ix = (gy+cy) % n, (gx+cx) % n; m = d < best[iy, ix]; best[iy[m], ix[m]] = d[m]; who[iy[m], ix[m]] = i
    pal = np.array([r.choice([(.36, .33, .30), (.44, .41, .37), (.28, .26, .25), (.50, .46, .40)]) for _ in range(k)])*np.array([r.uniform(.8, 1.15) for _ in range(k)])[:, None]
    save_tex('gravel', pal[who]*(np.clip(1.25-best/13, .22, 1.05)*(1+.06*smooth(n, 1.2)))[..., None])
if not os.path.exists(TEX+'gravel.jpg') or 'tex' in sys.argv: stone_tex(); slate_tex(); gravel_tex()
def tex_mat(name, tex, rough, nrm=False):
    global TEXD; keep, TEXD = TEXD, TEX; m = natural(name, tex, None, rough, nrm); TEXD = keep; return m
STONE = tex_mat('Stone', 'stone.jpg', .9, True); SLATE = tex_mat('Slate', 'slate.jpg', .6); GRAVEL = tex_mat('Gravel', 'gravel.jpg', .95)
TRIM = mat('StoneTrim', (.60, .55, .46), 0, .85); IRON = mat('Iron', (.022, .024, .028), .55, .42); GRN = mat('EngineGreen', (.018, .095, .050), .15, .30); WRED = mat('EngineRed', (.38, .022, .018), .1, .42); STEEL = mat('Steel', (.50, .50, .52), .9, .32)
BRASS = mat('Brass', (.80, .52, .16), .9, .28); COAL = mat('Coal', (.012, .012, .014), .1, .55); MAROON = mat('CoachRed', (.23, .018, .022), .1, .32); IVORY = mat('Ivory', (.80, .72, .54), 0, .45); ROOFG = mat('RoofGrey', (.13, .135, .145), .1, .6)

# ------------------------------------------------ helpers, in metres
def suv(o, tile):                                          # square-on mapping, so that courses line up round corners
    me = o.data; L = (me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap')).data
    for p in me.polygons:
        n = [abs(q) for q in p.normal]; d = n.index(max(n)); a, b = ((1, 2), (0, 2), (0, 1))[d]
        for i in p.loop_indices: q = me.vertices[me.loops[i].vertex_index].co; L[i].uv = (q[a]/tile, q[b]/tile)
    return o
def bx(c, s, m, b=0, tile=0, M=None):                      # box; bevelled only where it shows
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x*s[0], v.co.y*s[1], v.co.z*s[2]))
    if b: bev(bm, b, 2 if FULL else 1)
    o = xform(obj('bx', bm, m, 40), (M or T3(c)))
    return suv(o, tile) if tile else uv(o, 'XYZ'[list(s).index(max(s))], size=1.4)
def bar(a, b, w, h, m):                                    # flat bar between two points (in the YZ plane mostly)
    a, b = Vector(a), Vector(b); d = b-a; return bx(None, (w, d.length+h, h), m, 0, 0, T3((a+b)/2) @ d.to_track_quat('Y', 'Z').to_matrix().to_4x4())
def pr(pts, x0, x1, m, b=0, tile=0):                       # outline in (y, z), extruded along x
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x0, y, z)) for y, z in pts]); r = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in r['geom']:
        if isinstance(v, bmesh.types.BMVert): v.co.x = x1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if b: bev(bm, b, 1)
    o = obj('pr', bm, m, 40); return suv(o, tile) if tile else uv(o, 'X', size=1.4)
def station_leaf(kind, h, col, light, glass):              # the station's two doors, front towards -Y, seen from outside and (station_inside.py) from the waiting room: a hole for the window, with the glass deep in it
    ww, wh, wz, pw, ph, pz, px, bz, bw, bx_, kz = {'front': (.62, .30, 1.71, .34, .95, .80, .24, 1.35, .70, -.18, 1.07), 'platform': (.74, .80, 1.60, .36, .72, .60, .25, 1.08, .80, -.12, 1.08)}[kind]
    d = carve([arch(1.14, h, -.060, 0, col, 0, 14 if FULL else 9)], bx((0, 0, wz), (ww, .4, wh), col))+[bx((x, -.065, pz), (pw, .03, ph), light) for x in (-px, px)]
    d += [bx((s*(ww/2+.018), -.055, wz), (.045, .060, wh+.08), light) for s in (1, -1)]+[bx((0, -.055, wz+s*(wh/2+.018)), (ww, .058, .045), light) for s in (1, -1)]+[bx((0, -.018, wz), (ww+.01, .012, wh+.01), glass)]
    if kind == 'platform': d += [bx((0, -.034, wz), (.045, .024, wh), light), bx((0, -.034, wz), (ww, .022, .045), light)]
    return d+[bx((bx_, -.070, bz), (bw, .02, .06), BRASS), sphere((.43, -.105, kz), .055, BRASS, 1, 10)]
def cyl(c, r, l, m, to='Y', seg=32): return rod(c, r, l, m, to, .012 if r > .1 else .003, seg)
def turned(prof, m, c, to='Z', seg=48, angle=40):
    o = lathe('t', prof, m, seg, angle=angle)
    if prof[0][0] == prof[-1][0] > .05:                    # a hoop: open in the middle
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 4], context='FACES'); bm.to_mesh(o.data); bm.free()
    return xform(uv(o, 'Z', True, 1.4), T3(c) @ TO[to])
def pipe(pts, r, m, seg=10): return tube(pts, lambda t: r, m, seg)
GILT = mat('GoldLeaf', (.95, .62, .13), .35, .30)
def text(s, h, m, depth=.02, font='georgiab.ttf', fine=1):                              # letters stand upright and face -Y, centred
    c = bpy.data.curves.new('txt', 'FONT'); c.body = s; c.size = h; c.extrude = depth/2 if FULL else 0; c.resolution_u = 4 if FULL else fine; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.font = bpy.data.fonts.load('C:\\Windows\\Fonts\\'+font, check_existing=True)
    t = bpy.data.objects.new('txt', c); S.collection.objects.link(t); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t); me.materials.clear(); me.materials.append(m)
    if not me.uv_layers: me.uv_layers.new(name='UVMap')
    o = bpy.data.objects.new('txt', me); S.collection.objects.link(o); return xform(o, R3(pi/2, 4, 'X'))
def arc_roof(w, h0, h1, y0, y1, m, n=10, t=.07):           # gently curved roof across the train
    n = n*2 if FULL else n; top = [(-w/2+w*k/n, h0+(h1-h0)*(1-(2*k/n-1)**2)) for k in range(n+1)]; return prism(top+[(x, z-t) for x, z in reversed(top)], y0, y1, m, 0, 'Y')

# ------------------------------------------------ the train. a = distance along the track, front = larger a (y = -a). Rails' top is .22 up
RAIL = .22
def wheel(x, a, r, spokes, m=WRED, weight=False):
    s = 1 if x > 0 else -1; h = RAIL+r; w = .065
    g = [turned([(r-.12, -w), (r-.02, -w), (r, -w+.02), (r, w-.02), (r-.02, w), (r-.12, w), (r-.12, -w)], STEEL, (x, -a, h), 'X', 40, 30), turned([(r-.20, -w*.7), (r-.115, -w*.7), (r-.115, w*.72), (r-.20, w*.72), (r-.20, -w*.7)], m, (x, -a, h), 'X', 40, 30), cyl((x, -a, h), r*.20, .20, m, 'X', 20)]
    for k in range(spokes): q = 2*pi*(k+.5)/spokes; g.append(bx(None, (.05, .055, r-.24), m, 0, 0, T3((x, -a, h)) @ R3(q, 4, 'X') @ T3((0, 0, (r-.12)/2))))
    if weight: g.append(xform(pr([(cos(pi*.18+pi*.64*k/6)*(r-.17), sin(pi*.18+pi*.64*k/6)*(r-.17)) for k in range(7)], -.06, .06, m), T3((x, -a, h))))
    return g
def axle(a, r, spokes, **k): return wheel(.75, a, r, spokes, **k)+wheel(-.75, a, r, spokes, **k)+[cyl((0, -a, RAIL+r), .07, 1.45, IRON, 'X', 10)]
def buffers(a, s):
    g = [bx((0, -a, 1.12), (2.45, .10, .42), WRED, .015)]
    for x in (-.86, .86): g += [cyl((x, -a-.14*-s*-1, 1.12), .085, .28, IRON, 'Y', 14), cyl((x, -a-s*.30, 1.12), .20, .05, STEEL, 'Y', 20)]
    return g+[bx((0, -a-s*.12, 1.06), (.07, .20, .14), STEEL)]
def engine():
    g = [bx((0, -8.2, .98), (1.05, 7.9, .40), WRED)]; BH = 2.56; DR = (5.5, 7.3, 9.1)
    for a in DR: g += axle(a, .80, 14, weight=True)
    for a in (10.5, 11.62): g += axle(a, .42, 9)
    for s in (1, -1):                                      # cylinders, rods, running boards
        x = s*1.08; pin = RAIL+.80-.26
        g += [turned([(1e-4, -.56), (.24, -.56), (.30, -.52), (.30, .52), (.24, .56), (1e-4, .56)], IRON, (x, -11.06, 1.10), 'Y', 28), cyl((x, -11.06, 1.55), .17, 1.0, IRON, 'Y', 20), cyl((x, -11.06, 1.10), .305, .05, BRASS, 'Y', 28), bx((x-s*.18, -11.06, 1.45), (.30, .9, .55), IRON)]
        g += [bar((s*.90, -DR[0], pin), (s*.90, -DR[2], pin), .055, .12, STEEL), bar((s*.99, -DR[1], pin), (s*.99, -9.95, 1.10), .05, .11, STEEL), bar((s*1.0, -9.85, 1.10), (s*1.0, -10.6, 1.10), .05, .05, STEEL), bx((s*1.0, -9.95, 1.10), (.12, .24, .26), STEEL)]
        g += [cyl((s*.94, -a, pin), .085, .16, STEEL, 'X', 14) for a in DR]+[bx((s*1.0, -10.1, 1.10+q), (.10, 1.0, .05), STEEL) for q in (-.17, .17)]
        g += [bar((s*1.05, -DR[1], pin+.05), (s*1.05, -8.75, 1.62), .035, .06, STEEL), bar((s*1.05, -8.75, 1.62), (s*1.05, -10.6, 1.55), .035, .06, STEEL), bar((s*1.05, -8.75, 1.40), (s*1.05, -8.75, 1.86), .05, .09, STEEL)]
        g += [bx((s*1.10, -8.35, 1.93), (.46, 6.7, .05), IRON), bx((s*1.32, -8.35, 1.90), (.03, 6.7, .11), WRED), bar((s*1.10, -11.68, 1.92), (s*1.10, -12.12, 1.36), .44, .04, IRON)]
        g += [pipe([(s*.87, -5.3, 2.98), (s*.90, -11.8, 2.98)], .020, BRASS, 8)]+[cyl((s*.84, -a, 2.98), .018, .12, BRASS, 'X', 8) for a in (6.4, 8.2, 10.0, 11.6)]
        g += [pipe([(s*.70, -11.35, 2.35), (s*.98, -11.3, 2.15), (s*1.08, -11.2, 1.75)], .10, IRON, 12), bx((s*1.18, -4.35, .80), (.30, .45, .05), IRON), bx((s*1.18, -4.35, 1.25), (.30, .40, .05), IRON), bx((s*1.02, -4.35, 1.2), (.04, .45, 1.2), IRON)]
        g += [cyl((s*1.06, -6.9, 2.15), .16, .75, GRN, 'Y', 16)]                                   # air reservoir on the running board
    # boiler, smokebox, front door
    g += [turned([(1e-4, 0), (.80, 0), (.80, 1.35), (.76, 1.38), (.74, 5.9), (1e-4, 5.9)], GRN, (0, -4.95, BH), 'Y', 56), turned([(1e-4, 0), (.79, 0), (.79, 1.25), (.76, 1.30), (1e-4, 1.30)], IRON, (0, -10.80, BH), 'Y', 56)]
    g += [turned([(.60, 0), (.60, .03), (.54, .06), (.30, .13), (1e-4, .16)], IRON, (0, -12.08, BH), 'Y', 40), cyl((0, -12.27, BH), .06, .08, BRASS, 'Y', 12), bar((-.55, -12.17, BH+.18), (.2, -12.2, BH+.18), .03, .05, STEEL), bar((-.55, -12.17, BH-.18), (.2, -12.2, BH-.18), .03, .05, STEEL)]
    g += [turned([(r, -.03), (r+.018, -.03), (r+.018, .03), (r, .03)], BRASS, (0, -a, BH), 'Y', 56) for a, r in ((5.0, .80), (6.33, .795), (7.9, .755), (9.4, .75), (10.8, .79))]
    if FULL: g += [sphere((.79*cos(q), -a, BH+.79*sin(q)), .014, IRON, 1, 6) for a in (10.9, 12.0) for q in [2*pi*k/40 for k in range(40)]]
    # chimney, domes, valves, bell, whistle
    g += [turned([(.34, 0), (.27, .08), (.225, .20), (.22, .72), (.25, .80), (.29, .84), (.29, .90), (.24, .92), (.18, .92), (.18, .30)], IRON, (0, -11.45, BH+.70), 'Z', 32), turned([(.292, 0), (.305, .02), (.292, .05)], BRASS, (0, -11.45, BH+1.54), 'Z', 32)]
    g += [turned([(.46, 0), (.37, .09), (.34, .20), (.34, .46), (.27, .60), (.14, .67), (1e-4, .69)], BRASS, (0, -8.6, BH+.69), 'Z', 32), turned([(.42, 0), (.34, .09), (.31, .18), (.31, .36), (.24, .48), (1e-4, .53)], GRN, (0, -10.0, BH+.69), 'Z', 28), turned([(.40, 0), (.30, .10), (.28, .36), (.20, .44), (1e-4, .46)], GRN, (0, -7.15, BH+.71), 'Z', 28)]
    g += [cyl((s*.13, -5.75, BH+.98), .055, .40, BRASS, 'Z', 12) for s in (1, -1)]+[turned([(.12, 0), (.105, .03), (.075, .12), (.06, .17), (1e-4, .19)], BRASS, (0, -6.25, BH+.95), 'Z', 20), pipe([(-.15, -6.25, BH+.78), (-.15, -6.25, BH+1.14), (.15, -6.25, BH+1.14), (.15, -6.25, BH+.78)], .020, IRON, 8)]
    # cab
    F, Z0, Z1 = 5.0, 1.62, 3.55
    for s in (1, -1):
        x = s*1.30; g += [bx((x, -4.35, 2.13), (.05, 1.30, 1.02), GRN), bx((x, -3.82, 3.05), (.05, .24, .92), GRN), bx((x, -4.90, 3.05), (.05, .20, .92), GRN), bx((x, -4.35, 3.46), (.05, 1.30, .14), GRN), bx((x+s*.03, -4.35, 2.66), (.03, 1.32, .045), BRASS), bx((x+s*.03, -4.35, 1.68), (.02, 1.20, .03), BRASS), bx((x+s*.01, -4.42, 3.02), (.03, .035, .74), BRASS)]
        g += [bx((s*1.03, -F, 3.02), (.50, .05, .98), GRN), bx((s*1.04, -F-.03, 3.12), (.26, .02, .46), GLOW), pipe([(s*1.33, -3.66, 1.3), (s*1.33, -3.66, 2.9)], .02, BRASS, 8)]
        g.append(xform(text('24', .42, BRASS, .02), T3((s*1.335, -4.36, 2.17)) @ RZ(s*pi/2)))
    g += [bx((0, -F, 2.1), (2.58, .05, .92), GRN), bx((0, -4.9, 2.55), (1.5, .08, 1.7), IRON), bx((0, -4.35, 1.64), (2.5, 1.35, .08), IRON), arc_roof(2.86, 3.52, 3.86, -5.18, -3.42, ROOFG)]
    # front beam, lamps
    g += buffers(12.15, 1)
    def headlamp(x, a, z, r): return [cyl((x, -a, z), r, .20, IRON, 'Y', 20), cyl((x, -a-.10, z), r+.012, .03, BRASS, 'Y', 20), cyl((x, -a-.115, z), r*.82, .015, GLOW, 'Y', 20), cyl((x, -a, z+r+.03), r*.4, .08, IRON, 'Z', 10)]
    return g+headlamp(0, 12.0, BH+.98, .15)+[bx((0, -12.0, BH+.80), (.10, .18, .16), IRON)]+headlamp(-.86, 12.12, 1.50, .11)+headlamp(.86, 12.12, 1.50, .11)
def tender():
    g = [bx((0, -.85, 1.12), (2.3, 4.7, .30), IRON), bx((0, -.85, 2.02), (2.56, 4.6, 1.42), GRN, .03), bx((0, -.85, 2.76), (2.62, 4.66, .06), GRN), bx((0, -3.13, 1.42), (1.2, .5, .08), IRON)]
    for a in (-.75, .85, 2.45): g += axle(a, .50, 10)
    for s in (1, -1):
        g += [bx((s*1.06, -.85, .86), (.06, 4.3, .34), IRON), bx((s*1.29, -.85, 2.55), (.015, 4.2, .03), BRASS), bx((s*1.29, -.85, 1.48), (.015, 4.2, .03), BRASS), bx((s*1.29, -2.93, 2.01), (.015, .03, 1.08), BRASS), bx((s*1.29, 1.23, 2.01), (.015, .03, 1.08), BRASS), bx((s*1.24, -.65, 2.90), (.05, 4.2, .26), GRN)]
        g += [bx((s*1.12, -a, .74), (.10, .30, .28), IRON) for a in (-.75, .85, 2.45)]
        g.append(xform(text('P.B.R.R.', .86, GILT, .02, 'OLDENGL.TTF', 2), T3((s*1.295, -.85, 2.02)) @ RZ(s*pi/2)))      # Pine Block Rail Road
    nx, ny = (16, 30) if FULL else (7, 13); vs = [(-1.18+2.36*i/nx, -2.7+4.1*j/ny, 2.80+(.52*sin(pi*i/nx)*sin(pi*min(1, (j+.6)/ny))+random.uniform(-.09, .09) if 0 < i < nx and 0 < j < ny else 0)) for j in range(ny+1) for i in range(nx+1)]
    bm = bmesh.new(); bv = [bm.verts.new(v) for v in vs]
    for j in range(ny):
        for i in range(nx): q = j*(nx+1)+i; bm.faces.new((bv[q], bv[q+1], bv[q+nx+2])); bm.faces.new((bv[q], bv[q+nx+2], bv[q+nx+1]))
    c = obj('coal', bm, COAL, 5); c.data.uv_layers.new(name='UVMap'); g += [c, bx((0, 1.3, 2.95), (2.4, .05, .34), GRN)]; return g+buffers(-1.55, -1)
# passengers: flat dark shapes of nutcrackers against the lit windows, the same ones seen from both sides. (y, z) outlines, bottom at the window sill
PASS = mat('Passenger', (.085, .045, .035), .9, 0)
def soft(p):                                               # rounds the corners off
    return [q for i in range(len(p)) for q in ([p[i][:2]] if len(p[i]) > 2 else [tuple(p[i][k]*.75+p[i-1][k]*.25 for k in (0, 1)), tuple(p[i][k]*.75+p[(i+1) % len(p)][k]*.25 for k in (0, 1))])]      # (y, z, 1) stays sharp
H_ = [(.20, 0, 1), (.205, .10), (.245, .105, 1), (.25, .165), (.19, .195), (.085, .195), (.075, .225), (.112, .25), (.122, .31), (.10, .365), (.135, .368, 1), (.135, .392, 1), (.105, .398, 1), (.122, .56, 1), (.022, .565, 1), (.04, .62), (.012, .66)]
FRONT = soft(H_+[(-p[0], *p[1:]) for p in H_[::-1]])
SIDE = soft([(.15, 0, 1), (.155, .10), (.08, .135), (.10, .16), (.145, .20), (.135, .255), (.095, .268, 1), (.12, .278, 1), (.105, .30), (.155, .315), (.10, .345), (.10, .362, 1), (.175, .366, 1), (.10, .395, 1), (.115, .56, 1), (-.02, .565, 1), (-.03, .64), (-.07, .66), (-.075, .565, 1), (-.125, .56, 1), (-.108, .37, 1), (-.135, .31), (-.12, .22), (-.09, .195), (-.17, .185), (-.215, .15), (-.19, .10), (-.17, 0, 1)])
RIDERS = [(0, -.02, FRONT, 1, 1), (1, -.19, SIDE, 1, .92), (1, .19, SIDE, -1, .88), (3, .05, SIDE, 1, 1), (4, -.15, FRONT, 1, .96), (4, .20, FRONT, 1, .62), (6, .08, SIDE, -1, .95)]      # window, place in it, shape, which way it looks, size
def riders(x, s, a0, step): return [pr([(-(a0+1.3+step*(k+.5))+y0+y*w*c, 2.262+z*c) for y, z in shape], *sorted((x+s*.0275, x+s*.0300)), PASS) for k, y0, shape, w, c in RIDERS]
def coach():
    a0, a1 = -13.5, -2.25; L = a1-a0; m = (a0+a1)/2
    g = [bx((0, -m, 1.10), (2.4, L, .22), IRON), bx((0, -m, 2.28), (2.56, L, 2.16), MAROON, .03), arc_roof(2.80, 3.34, 3.86, -a1-.08, -a0+.08, ROOFG), bx((0, -m, .80), (1.6, 2.6, .42), IRON)]
    for c in (a0+2.0, a1-2.0):
        for a in (c-.95, c+.95): g += axle(a, .46, 9, m=IRON)
        for s in (1, -1): g += [bx((s*1.0, -c, .72), (.08, 2.7, .20), IRON)]+[bx((s*1.05, -a, .68), (.10, .30, .28), IRON) for a in (c-.95, c+.95)]
    N_ = 7; step = (L-2.6)/N_
    for s in (1, -1):
        x = s*1.285; g += [bx((x, -m, z), (.025, L-.06, h), k) for z, h, k in ((2.06, .035, BRASS), (3.16, .035, BRASS), (1.30, .030, BRASS))]
        for k in range(N_):
            a = a0+1.3+step*(k+.5); g += [bx((x, -a, 2.62), (.03, step*.74, .86), IVORY), bx((x+s*.012, -a, 2.62), (.03, step*.74-.14, .72), GLOW), bx((x+s*.022, -a, 2.80), (.03, step*.74-.12, .035), IVORY)]
            if FULL or k < N_: g.append(bx((x-s*.004, -a, 1.68), (.025, step*.80, .52), MAROON, .008))
        g += riders(x, s, a0, step)
        for a in (a0+.68, a1-.68): g += [bx((x, -a, 2.22), (.035, .78, 1.90), MAROON, .01), bx((x+s*.012, -a, 2.62), (.04, .50, .74), GLOW), bx((x+s*.02, -a+.30, 1.95), (.05, .05, .14), BRASS), pipe([(x+s*.05, -a+.46, 1.55), (x+s*.05, -a+.46, 2.7)], .017, BRASS, 8), bx((s*1.34, -a, .98), (.30, .85, .05), IRON), bx((s*1.26, -a, .62), (.26, .75, .05), IRON), bx((s*1.18, -a, .82), (.04, .7, .42), IRON)]
        g.append(xform(text('PINE BLOCK LINE', .20, BRASS, .012), T3((x+s*.014, -m, 3.25)) @ RZ(s*pi/2)))
    for a, s in ((a0, 1), (a1, -1)): g.append(bx((0, -a+s*.05, 2.25), (.9, .22, 2.0), COAL, .02))
    return g+[cyl((0, -a, 3.90), .11, .16, IRON, 'Z', 14) for a in (a0+2, m, a1-2)]+buffers(a0+.02, -1)
def train():
    root = empty('train'); part('EngineMesh', engine(), root); part('TenderMesh', tender(), root); part('CoachMesh', coach(), root); return root

# ------------------------------------------------ track: a 2.4 m piece, runs along Y
def track():
    root = empty('track'); g = []; L = 2.4
    vs = [(x, y, z) for y in (-L/2, L/2) for x, z in ((-1.85, .004), (-1.45, .10), (1.45, .10), (1.85, .004))]; me = [(k, k+1, k+5, k+4) for k in range(3)]; g.append(raw('ballast', [Vector(v) for v in vs], me, [(v[0]/1.2, v[1]/1.2) for v in vs], GRAVEL))
    bm = bmesh.new(); bm.from_mesh(g[0].data); [f.normal_flip() for f in bm.faces if f.normal.z < 0]; bm.to_mesh(g[0].data); bm.free()
    for k in range(4): g.append(bx((random.uniform(-.03, .03), -L/2+.3+.6*k, .10), (2.45, .24, .09), UMBER2, .012 if FULL else 0))
    for s in (1, -1):
        for w, z0, z1 in ((.14, .14, .16), (.03, .16, .19), (.07, .19, RAIL)):
            if FULL or w != .03: g.append(bx((s*.75, 0, (z0+z1)/2), (w, L, z1-z0+(.02 if not FULL else 0)), STEEL if w == .07 else IRON))
    part('TrackMesh', g, root); return root

# ------------------------------------------------ platform: a square-edged block, .45 m up, with a flight of steps on the station side at either end. Origin = middle of the edge at the track (+X); see PLAT and STEPS in layout.py
PW, PL_, PH = 3.6, 22.5, .45                               # width, length, height
def platform():
    root = empty('platform'); h = PL_/2; T = 2.6
    g = [bx((-PW/2, 0, PH/2), (PW, PL_, PH), STONE, 0, T)]
    g += [bx((-.17+.02, 0, PH-.045), (.38, PL_+.08, .10), TRIM, .012), bx((-PW+.12, 0, PH-.045), (.32, PL_+.08, .10), TRIM, .012)]+[bx((-PW/2, s*(h-.12), PH-.045), (PW-.5, .32, .10), TRIM, .012) for s in (1, -1)]
    g.append(bx((-.48, 0, PH+.008), (.07, PL_-.7, .008), IVORY))
    for y, w in ((-5.075, 2.45), (7.60, 2.5)):             # two treads, the platform is the third
        for k in (0, 1): z = .15*(k+1); g += [bx((-PW-.9+.45*(k+.5)+(.225 if k == 0 else 0)-(0 if k else 0), y, z/2), (.45 if k else .90, w, z-.03), STONE, 0, T), bx((-PW-.9+.45*(k+.5)-.01, y, z-.03), (.49, w+.04, .06), TRIM, .012)]
        for s in (1, -1):                                  # iron handrails
            q = y+s*w/2; g += [cyl((-PW+x, q, z0+.45), .028, .90, IRON, 'Z', 10) for x, z0 in ((-.82, .12), (.06, PH))]+[bar((-PW-.95, q, 1.00), (-PW+.10, q, PH+.90), .05, .05, IRON), sphere((-PW-.97, q, 1.00), .05, BRASS, 1, 8), sphere((-PW+.12, q, PH+.92), .05, BRASS, 1, 8)]
    for x, y, a_, w, d, h_, m in ((-3.0, 8.6, .15, 1.0, .58, .52, OAK), (-2.95, 8.55, -.12, .72, .44, .30, WALNUT), (-3.1, 9.75, .5, .62, .5, .46, UMBER2)):                      # travellers' trunks
        z = PH+(.52 if m is WALNUT else 0); M = T3((x+.75, y+.9, z+h_/2)) @ RZ(a_+pi/2); g += [bx(None, (w, d, h_), m, .02, 0, M)]+[bx(None, (.05, d+.02, h_+.02), GOLD, 0, 0, M @ T3((s*w*.32, 0, 0))) for s in (1, -1)]
    part('PlatformMesh', g, root); return root

# ------------------------------------------------ the station house: 10 m wide, 4.4 m deep, front -Y, platform side +Y
SW, SD, SH, GW, GP = 5.0, 2.2, 3.5, 1.8, .35               # half width, half depth, wall height, half width of the front gable and how far it stands out
def station():
    root = empty('house_station'); T = 2.6; p = math.tan(radians(41)); R0 = SH+SD*p; q = math.tan(radians(46)); R1 = SH+GW*q; g = []
    g += [pr([(-SD, 0), (SD, 0), (SD, SH), (0, R0), (-SD, SH)], -SW, SW, STONE, 0, T)]
    g += [suv(prism([(-GW, 0), (GW, 0), (GW, SH), (0, R1), (-GW, SH)], -SD-GP, 0, STONE, 0), T), bx((0, 0, .16), (2*SW+.16, 2*SD+.16, .32), TRIM, .02), bx((0, -SD-GP/2, .16), (2*GW+.16, GP+.16, .32), TRIM, .02)]
    # corner stones, long and short in turn
    for x, y in [(s*SW, t*SD) for s in (1, -1) for t in (1, -1)]+[(s*GW, -SD-GP) for s in (1, -1)]:
        for k in range(9): l = (.52, .32) if k % 2 else (.32, .52); g.append(bx((x-math.copysign(l[0]/2-.035, x), y-math.copysign(l[1]/2-.035, y), .32+.353*(k+.5)), (l[0], l[1], .335), TRIM, .012 if FULL else 0))
    # slate roofs
    def roof(half, z, ang, y0, y1, turn):                  # two slabs; ridge along Y from y0 to y1, then turned
        L = (half+.38)/cos(ang); n = L/.35
        for s in (1, -1):
            o = bx((0, 0, 0), (y1-y0, L, .09), SLATE, 0, 2.8); M = T3((0, 0, z+.10)) @ RZ(-s*pi/2) @ T3((0, 0, 0)) @ R3(ang, 4, 'X') @ T3(((y0+y1)/2*(-s), -L/2, 0)); g.append(xform(o, turn @ M)); e = bx((0, 0, 0), (y1-y0+.04, .05, .16), WALNUT); g.append(xform(e, turn @ M @ T3((0, -L/2, -.03))))
            for y in ((y0, y1) if turn != Matrix() else (y0,)): e = bx((0, 0, 0), (.06, L, .20), WALNUT); g.append(xform(e, turn @ T3((0, 0, z+.10)) @ RZ(-s*pi/2) @ R3(ang, 4, 'X') @ T3((-s*y, -L/2, -.03))))
        g.append(xform(cyl((0, (y0+y1)/2, z+.13), .075, y1-y0+.04, ROOFG, 'Y', 12), turn))
    roof(SD, R0, radians(41), -SW-.35, SW+.35, RZ(pi/2)); roof(GW, R1, radians(46), -SD-GP-.30, 0, Matrix())
    # the stove's pipe (station_inside.py), coming out of the roof right above it: iron with brass bands and a little hat
    cx, cy = 4.30, .35; rz = R0-cy*p
    g += [turned([(.52, -.42), (.30, .16), (.23, .24)], IRON, (cx, cy, rz), 'Z', 24), cyl((cx, cy, rz+.70), .19, 1.75, IRON, 'Z', 24)]+[cyl((cx, cy, z), .22, .08, BRASS, 'Z', 24) for z in (rz+.42, rz+1.38)]
    g += [cyl((cx+.14*cos(a), cy+.14*sin(a), rz+1.66), .018, .22, IRON, 'Z', 6) for a in (.5, 2.6, 4.7)]+[turned([(.36, 0), (.37, .03), (.10, .22), (.05, .25), (1e-4, .26)], IRON, (cx, cy, rz+1.72), 'Z', 24), sphere((cx, cy, rz+2.00), .06, BRASS, 1, 8)]
    n_ = 12 if FULL else 7
    def win(w, h, M):                                      # arched window in a stone surround, the glass deep inside it
        o = [*carve([arch(w+.34, h+.17, -.09, .05, TRIM, 0, n_)], arch(w, h, -.2, .2, TRIM, 0, n_)), arch(w+.01, h+.005, -.015, 0, GLOW, 0, n_), bx((0, -.03, h/2), (.05, .04, h-.02), CREAM), bx((0, -.03, h*.40), (w, .04, .05), CREAM), bx((0, -.03, h-w/2), (w, .04, .05), CREAM), bx((0, -.09, -.06), (w+.46, .22, .13), TRIM, .015)]; return put(o, M)
    for s in (1, -1):
        for x in (2.65, 4.0): g += win(.78, 1.62, T3((s*x, -SD, 1.05)))
        g += win(.80, 1.70, T3((s*SW, 0, 1.05)) @ RZ(s*pi/2)); g += win(.50, .95, T3((s*SW, 0, 3.55)) @ RZ(s*pi/2))
        for x in (1.75, 3.55): g += win(.78, 1.62, T3((s*x, SD, 1.05)) @ RZ(pi))
    # front door (its own part, so that it can swing) and step
    fy = -SD-GP; g += [arch(1.62, 2.62, fy-.08, fy+.05, TRIM, 0, n_), xform(arch(1.16, 2.24, fy-.09, fy, HOLE, 0, n_), T3((0, 0, .15))), bx((0, fy-.38, .075), (2.0, .80, .15), TRIM, .02)]
    d = put(station_leaf('front', 2.22, GREEN, PINEG2, GLOW), T3((0, fy-.085, .15)))
    part('StationDoor', d, root, (-.57, fy-.12, .15))
    # platform door (swings too): built like one at the front, then turned to the back. Its sill is the platform's height
    g += [xform(o, T3((0, SD, 0)) @ RZ(pi)) for o in (arch(1.62, 2.90, -.05, .05, TRIM, 0, n_), xform(arch(1.16, 2.30, -.06, 0, HOLE, 0, n_), T3((0, 0, .45))))]
    d = put(station_leaf('platform', 2.28, GREEN, PINEG2, GLOW), T3((0, -SD-.055, .45)))
    o = part('StationRearDoor', d, root, (-.57, -SD-.09, .45)); o.location = RZ(pi) @ o.location; o.rotation_euler.z = pi
    # clock in the gable
    c = T3((0, fy, SH+.52)); g += [xform(o, c) for o in [cyl((0, -.03, 0), .52, .14, TRIM, 'Y', 36), cyl((0, -.10, 0), .43, .05, CREAM, 'Y', 36), bx((0, -.14, .13), (.035, .015, .30), COAL), bx(None, (.045, .015, .24), COAL, 0, 0, T3((-.085, -.14, .05)) @ R3(radians(-60), 4, 'Y')), cyl((0, -.14, 0), .035, .03, BRASS, 'Y', 10)]+[bx(None, (.03, .012, .07), COAL, 0, 0, R3(2*pi*k/12, 4, 'Y') @ T3((0, -.13, .36))) for k in range(12)]]
    # name boards: over the door and on the platform side
    for M in (T3((0, fy-.06, 3.06)), T3((0, SD+.06, 3.62)) @ RZ(pi)):
        w = 3.1; g += [xform(o, M) for o in (bx((0, 0, 0), (w, .08, .42), GREEN, .012), bx((0, -.03, .20), (w+.06, .08, .05), BRASS), bx((0, -.03, -.20), (w+.06, .08, .05), BRASS), T3 and xform(text('Pine Block Station', .27, IVORY, .02), T3((0, -.05, 0))))] if M[1][3] < 0 else []
    # canopy over the platform: iron brackets, slates, a pointed wooden edge
    y1 = SD+2.35; z0, z1 = 3.45, 3.05; w = 9.2; ln = math.hypot(y1-SD, z0-z1); g.append(xform(bx((0, 0, 0), (w, ln, .07), SLATE, 0, 2.8), T3((0, (SD+y1)/2, (z0+z1)/2)) @ R3(-math.atan2(z0-z1, y1-SD), 4, 'X')))
    k_ = 46 if FULL else 30; vs, fs = [], []
    for k in range(k_): x0 = -w/2+w*k/k_; x1 = x0+w/k_; b = len(vs); vs += [(x0, y1, z1+.06), (x1, y1, z1+.06), (x1, y1, z1-.14), ((x0+x1)/2, y1, z1-.26), (x0, y1, z1-.14)]; fs.append((b, b+4, b+3, b+2, b+1))
    for yq, fl in ((.02, 1), (-.01, 0)): g.append(raw('edge', [Vector((x, y+yq, z)) for x, y, z in vs], [f if fl else f[::-1] for f in fs], [(x, z) for x, y, z in vs], CREAM))
    for x in (-4.3, -2.65, -.95, .95, 2.65, 4.3): g += [bx((x, SD+.04, 2.75), (.09, .08, 1.3), IRON), bar((x, SD, 3.34), (x, y1-.05, 2.96), .06, .08, IRON), pipe([(x, SD+.06+1.55*(1-cos(t)), 2.15+.86*sin(t)) for t in [pi/2*k/6 for k in range(7)]], .035, IRON, 8)]
    M = T3((0, y1+.05, z1-.10)) @ RZ(pi); g += [xform(bx((0, 0, .02), (2.9, .05, .40), GREEN, .01), M), xform(text('Pine Block Station', .25, IVORY, .02), M @ T3((0, -.035, .02)))]
    part('StationBody', g, root); return root

# ------------------------------------------------ name sign at the entrance, and kerb stones (2 m)
def sign(name, below, board, post, lane, above='Pine Block', way='Station Lane'):                 # the front names the place, the back names the lane that leads away from it
    root = empty(name); g = []
    for s in (1, -1): g += [cyl((s*1.42, 0, 1.30), .085, 2.60, post, 'Z', 24), cyl((s*1.42, 0, 2.62), .11, .06, CREAM, 'Z', 24), sphere((s*1.42, 0, 2.72), .09, GOLD, 1, 12), turned([(.20, 0), (.20, .10), (.12, .22), (.085, .24)], TRIM, (s*1.42, 0, 0), 'Z', 20)]
    g += [bx((0, 0, 2.05), (2.70, .10, .92), board, .02), bx((0, 0, 2.53), (2.80, .16, .07), PINE, .012), bx((0, 0, 1.57), (2.80, .16, .07), PINE, .012)]
    for M, a, c in ((Matrix(), above, below), (RZ(pi), way, lane)): g += [xform(text(a, .44, IVORY, .03), M @ T3((0, -.06, 2.25)))]+[xform(text(c, .34, IVORY, .03), M @ T3((0, -.06, 1.83)))] if c else [xform(text(a, .47, IVORY, .03), M @ T3((0, -.06, 2.05)))]
    part('SignMesh', g, root); return root
# wall lamp: the street light's lantern, smaller, hung from an iron-black arm. Origin = on the wall behind the flame, front -Y
WL, WOUT = 3.4, .44                                        # size of the lantern compared with the toy-size one, how far it hangs from the wall
def wall_lamp():
    root = empty('wall_lamp'); r0, r1, h = .054, .080, .150; zl = -.088; zc = zl+h+.008; hexa = lambda pr_, m, a=30: xform(lathe('hex', pr_, m, 6, angle=a), RZ(pi/6)); M = T3((0, -WOUT, 0)) @ Matrix.Scale(WL, 4)
    g = [hexa([(1e-4, zl-.012), (r0+.010, zl-.012), (r0+.014, zl-.006), (r0+.014, zl+.002), (r0+.006, zl+.006), (1e-4, zl+.006)], GOLD), hexa([(r1-.010, zl+h-.002), (r1+.010, zl+h-.002), (r1+.014, zl+h+.004), (r1+.010, zl+h+.010), (r1-.010, zl+h+.010)], GOLD), sphere((0, 0, zl-.022), .013, GOLD, 1, 10)]
    for k in range(6): a = pi/6+k*pi/3; c, s = cos(a), sin(a); g.append(tube([(c*(r0+.002), s*(r0+.002), zl), (c*(r1+.002), s*(r1+.002), zl+h)], lambda t: .0046, GOLD, 8))
    g += [hexa([(r1-.02, zc-.004), (r1+.020, zc-.004), (r1+.024, zc+.002), (r1+.018, zc+.010), (.050, zc+.042), (.030, zc+.060), (.026, zc+.070), (1e-4, zc+.070)], DARK), rod((0, 0, zc+.076), .021, .014, GOLD, b=.003, seg=20), rod((0, 0, zl+.012), .022, .010, GOLD, b=.003, seg=20), rod((0, 0, zl+.036), .013, .044, WAX, b=.003, seg=20)]
    g = [xform(o, M) for o in g]; top = (zc+.083)*WL
    g += [bx((0, -.02, top-.02), (.13, .04, .52), DARK, .01), pipe([(0, -.03, top-.12), (0, -.16, top+.06), (0, -WOUT*.75, top+.13), (0, -WOUT, top+.10), (0, -WOUT, top-.02)], .020, GOLD, 10), sphere((0, -.05, top+.16), .032, GOLD, 1, 10), sphere((0, -.05, top-.20), .032, GOLD, 1, 10)]
    part('WallLampPost', g, root); part('WallLampGlass', [xform(hexa([(r0, zl+.004), (r1, zl+h)], LGLASS), M)], root)
    part('WallLampFlame', [xform(lathe('flame', [(1e-4, 0), (.0070, .005), (.0110, .015), (.0100, .027), (.0058, .041), (.0022, .052), (1e-4, .060)], FLAME, 16, angle=180), M @ T3((0, 0, -.024)))], root); return root
# the station's shop stall: the village's striped table, with an awning. Nothing to sell yet: three parcels with a question mark
def shop_stall():
    root = empty('shop_stall'); t = stall(); g = []
    for o in list(t.children): o.data.transform(Matrix.Scale(K, 4)); o.parent = None; g.append(o)
    bpy.data.objects.remove(t)
    for s in (1, -1): g += [cyl((s*1.16, y, z/2), .045, z, GREEN, 'Z', 14) for y, z in ((-.50, 2.30), (.50, 2.62))]+[sphere((s*1.16, y, z+.03), .065, GOLD, 1, 10) for y, z in ((-.50, 2.34), (.50, 2.66))]
    n = 8; ln = math.hypot(1.36, .40); M = T3((0, -.06, 2.50)) @ R3(math.atan2(.40, 1.36), 4, 'X')
    for k in range(n): x = -1.32+2.64*(k+.5)/n; m = RED if k % 2 else CREAM; g += [xform(bx((x, 0, 0), (2.64/n, ln, .035), m), M), xform(pr([(-.01, 0), (.01, 0), (.01, -.20), (-.01, -.20)], x-1.32/n, x+1.32/n, m), T3((0, -.06-ln/2*cos(.286), 2.50-ln/2*sin(.286)+.01)))]
    g += [bx((0, -.56, 1.98), (1.30, .05, .34), GREEN, .012), xform(text('Shop', .27, IVORY, .02), T3((0, -.595, 1.98)))]+[bx((s*.86, -.53, 2.0), (.52, .025, .03), GREEN) for s in (1, -1)]
    for x, w, a in ((-.78, .36, .12), (0, .42, -.08), (.78, .34, .2)): Q = T3((x, .03, .80+w/2)) @ RZ(a); g += [bx(None, (w, w, w), OAK, .012, 0, Q), bx(None, (w+.012, .06, w+.012), RED, 0, 0, Q @ T3((0, .06, 0))), xform(text('?', w*.80, IVORY, .02), Q @ T3((0, -w/2-.012, 0)))]
    part('ShopMesh', g, root); return root
def kerb():
    root = empty('kerb'); g = []; x = 0
    while x < 1.98:
        l = min(random.uniform(.30, .52), 2-x); l = 2-x if 2-x-l < .2 else l; g.append(bx(None, (l-.03, random.uniform(.17, .22), .20), TRIM, .03, 0, T3((x+l/2, random.uniform(-.015, .015), random.uniform(-.01, .015))) @ RZ(random.uniform(-.05, .05)))); x += l
    part('KerbSt', g, root); return root

ROOTS = {'train': train(), 'track': track(), 'platform': platform(), 'house_station': station(), 'station_sign': sign('station_sign', 'Station', GREEN, RED, 'East'), 'village_sign': sign('village_sign', 'Village', RED, GREEN, 'East'), 'lane_sign': sign('lane_sign', 'Station', GREEN, RED, 'South'), 'town_sign': sign('town_sign', '', BLUE, RED, 'South', 'Minute City'), 'ridge_sign': sign('ridge_sign', '', RED, GREEN, 'Road', 'Minute City', 'Ridge Line'), 'wall_lamp': wall_lamp(), 'shop_stall': shop_stall(), 'kerb': kerb()}
for o in [o for o in S.objects if o not in ROOTS.values() and o.parent not in ROOTS.values()]: bpy.data.objects.remove(o)
bpy.context.view_layer.update()
for n, r in ROOTS.items():
    ch = r.children; P = [o.matrix_world @ v.co for o in ch for v in o.data.vertices]; print('SIZE', n, [(round(min(p[i] for p in P), 2), round(max(p[i] for p in P), 2)) for i in range(3)], 'tris', {o.name: (sum(len(p.vertices)-2 for p in o.data.polygons), len(o.data.materials)) for o in ch})
if KIT:
    bpy.ops.import_scene.gltf(filepath=OUT+r'\assets\models\ridge.glb')      # the ridge along Ridge Line Road (ridge.py)
    f_ = OUT+r'\assets\models\station_kit.glb'; bpy.ops.export_scene.gltf(filepath=f_, export_format='GLB', export_animations=False, export_image_format='AUTO'); print('KIT', os.path.getsize(f_)//1024, 'KB'); sys.stdout.flush(); os._exit(0)
# ------------------------------------------------ show scene: laid out as in the game (x = towards the track here)
def copies(r, places):
    for M in places:
        for o in r.children: c = bpy.data.objects.new(o.name, o.data); c.matrix_world = M @ T3(o.location); S.collection.objects.link(c)
    for o in list(r.children)+[r]: bpy.data.objects.remove(o)
copies(ROOTS['track'], [T3((7.6, 2.4*k, 0)) for k in range(-14, 15)]); ROOTS['train'].location = (7.6, 0, 0); ROOTS['platform'].location = (5.8, .75, 0); ROOTS['house_station'].rotation_euler.z = -pi/2; ROOTS['house_station'].location = (0, 2, 0); ROOTS['station_sign'].rotation_euler.z = -pi/2; ROOTS['station_sign'].location = (-9, -6.5, 0); ROOTS['kerb'].location = (-9, -9, 0); ROOTS['shop_stall'].location = (-1.0, -7.3, 0); ROOTS['shop_stall'].rotation_euler.z = pi; ROOTS['village_sign'].location = (-9, -12.5, 0); ROOTS['village_sign'].rotation_euler.z = -pi/2
ROOTS['lane_sign'].location = (-9, -16, 0); copies(ROOTS['wall_lamp'], [T3((-2.55, 2+s*1.08, 2.02)) @ RZ(-pi/2) for s in (1, -1)])
gm = natural('Turf', 'grass_ground.jpg', None, .95); vs = [Vector((x*60, y*60, 0)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; raw('Turf', vs, [(0, 1, 2, 3)], [(v.x/2.3, v.y/2.3) for v in vs], gm)
S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True; b = S.world.node_tree.nodes['Background'].inputs; b[0].default_value = (.50, .62, .85, 1); b[1].default_value = .6
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); return o
l = bpy.data.lights.new('Sun', 'SUN'); l.energy = 3.2; l.angle = .06; l.color = (1, .86, .68); aim(bpy.data.objects.new('Sun', l), (-14, -18, 15), (0, 0, 0))
def cam(n, loc, tgt, lens): c = bpy.data.cameras.new(n); c.lens = lens; return aim(bpy.data.objects.new(n, c), loc, tgt)
C = [cam('Cam_Engine', (-.6, -19, 3.0), (7.4, -7.0, 1.9), 34), cam('Cam_Station', (-15, -8, 3.4), (1.5, 0, 2.3), 30), cam('Cam_Platform', (4.4, -10.5, 2.25), (5.4, 4, 1.9), 24), cam('Cam_Coach', (4.6, 6.2, 2.5), (8.0, 9.6, 2.45), 30), cam('Cam_Door', (-7.2, .4, 1.9), (-2.4, 2.2, 1.9), 30), cam('Cam_Steps', (-3.6, -8.6, 2.6), (3.6, -3.2, .9), 28), cam('Cam_Stall', (-3.6, -2.0, 1.9), (-.7, -7.5, 1.3), 30)]
S.camera = C[0]; S.render.engine = 'CYCLES'; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.render.resolution_x, S.render.resolution_y = 1280, 720
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'; S.cycles.use_denoising = True; S.cycles.samples = 48; bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=OUT+r'\assets\blender\station.blend')
for c in C: S.camera = c; S.render.filepath = OUT+r'\renders\%s.png' % c.name.replace('Cam_', 'station_').lower(); bpy.ops.render.render(write_still=True)
print('ALLDONE'); sys.stdout.flush(); os._exit(0)
