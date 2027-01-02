# The snowy pass behind Minute City's castle towers (its shape: mountain_shape.py): the mountains, the ground you walk on there, and the place of Brass, who mends clocks too but keeps to himself:
# a log cabin with a roof beside it over a fire pit, logs to sit on, and a rail fence. Also the wooden bridge over the frozen stream, its ice, and the treasure chest on the ledge. Everything is built in metres, fronts face -Y.
# blender -b --factory-startup --python mountain_pass.py -- kit          -> assets\models\pass_kit.glb and pictures pass_*.png. Then slim_all.ps1 pass_kit
import sys, os
BS = r'C:\BlenderAndAI\tools\build_scripts'+'\\'
if 'kit' not in sys.argv: sys.argv.append('kit')
exec(open(BS+'station.py', encoding='utf8').read().split('\n# ------------------------------------------------ the train.')[0]); exec(open(BS+'mountain_shape.py', encoding='utf8').read())
from math import hypot
SNOW = tex_mat('Snow', 'snow.jpg', .8); ROCK = tex_mat('Rock', 'rock.jpg', .95)

# ------------------------------------------------ the mountains: one picture, seen from above
mix = lambda p, q, t: p*(1-t[..., None])+q*t[..., None]
SOUTH = MZ+HALFZ                                           # how far south the mountains reach
NORTH_WAYS = [tuple(p[:2]) for p in UP_[::3]]+[tuple(p[:2]) for p in DOWN_[::3]]
def mountain_tex(n=1024):
    v, u = np.mgrid[0:n, 0:n]/(n-1); x, z = X0+u*(X1-X0), SOUTH-v*(SOUTH-NORTH); h = seen(height, .5, (X0, X1, NORTH, SOUTH))(x, z); dz, dx = np.gradient(h, (SOUTH-NORTH)/(n-1), (X1-X0)/(n-1)); steep = np.hypot(dx, dz)
    a, b, f = smooth(n, 30), smooth(n, 7), smooth(n, 1.6); band = np.sin(h*2.1+a*2.2+b*.8)
    rock = np.array([.41, .385, .36])*(1+.10*a+.09*b+.09*f+.05*band)[..., None]; col = mix(np.array([.235, .30, .10])*(1+.10*b+.10*f+.06*a)[..., None], rock, step((steep-.62+.16*b+(h-9)*.05)/.45))
    here = np.maximum(np.clip(1.9-np.abs(z-MZ)/34, 0, 1), np.clip(1.9-np.minimum(near_way(x, z, NORTH_WAYS), np.hypot(x-241, z-14)-6)/20, 0, 1)*step((x-174)/14)); col = mix(col, np.array([.90, .92, .96])*(1+.018*f+.012*b)[..., None], step((h+23*here-13-3.0*a-1.6*b)/4)*step((1.75+.75*here+.35*b+.15*f-steep)/.6)); save_tex('mountain', col)      # snow: deep in the pass, only high up to its left and right
def inside_(x, z, h, r=2.72): return np.where(near_way(x, z, [(242.1, 68.2), (243.2, 77.6)]) < r, np.minimum(h, HIDE-.25), h)      # the rock stays out of the airship: you can look into it
def mountain():
    root = empty('mountain'); nx, nz = 84, 180; bm = bmesh.new(); g = []
    for j in range(nz+1): g.append([bm.verts.new((x-X0, -(z-MZ), float(inside_(x, z, height(x, z), 3.9))-.06-1.3*float(step((6.5-outside(x, z))/3)))) for x, z in ((X0+(X1-X0)*i/nx, NORTH+(SOUTH-NORTH)*j/nz) for i in range(nx+1))])      # well below the finer ground around the road
    uv_ = bm.loops.layers.uv.new('UVMap')
    for j in range(nz):
        for i in range(nx):
            f = bm.faces.new((g[j+1][i], g[j+1][i+1], g[j][i+1], g[j][i])); f.smooth = True
            for l in f.loops: l[uv_].uv = (l.vert.co.x/(X1-X0), (l.vert.co.y+HALFZ)/(SOUTH-NORTH))
    me = bpy.data.meshes.new('MountainMesh'); bm.to_mesh(me); bm.free(); me.materials.append(MOUNT); o = bpy.data.objects.new('MountainMesh', me); S.collection.objects.link(o); o.parent = root; return root
# ------------------------------------------------ the ground up there: snow with the road and Brass's path trodden into it, one picture with its finer grain painted in
GX0, GX1, GZ0, GZ1 = 153.0, 257.0, -8.0, 99.0
_trail, _stub, _spur, _door = [tuple(p[:2]) for p in TRAIL_[::3]]+[LEDGE[:2]], [tuple(p[:2]) for p in STUB_[::3]], SPUR, [SPUR[-1], (189.0, 51.2), (CABIN[0], 50.0), (CABIN[0], 49.0)]
_hide = [tuple(STUB_[-1][:2]), (237.0, 67.5), (236.6, 72.5), (235.0, 77.4)]; _gap = [tuple(np.array(BLOCK[:2])+_d*a+_side_*b) for a, b in ((-4.5, .2), (0, 1.5), (4.0, .5))]      # round their yard, and the gap somebody dug beside the roadblock
_side = seen(lambda x, z: np.minimum(np.minimum(near_way(x, z, _hide)-1.5, np.minimum(np.hypot((x-237.5)*.8, z-72)-3.0, near_way(x, z, _gap)-.9)), np.minimum(np.minimum(near_way(x, z, _spur)-.85, near_way(x, z, _door)-.60), np.minimum(near_way(x, z, _trail)-.55, np.minimum(near_way(x, z, _stub)-1.45, np.hypot((x-FIRE[0])*.92, z-FIRE[1]-.2)-2.35)))))
_south_side = _side; _north = seen(lambda x, z: np.minimum(np.minimum(near_way(x, z, [tuple(p[:2]) for p in UP_[::2]])-1.35, near_way(x, z, [tuple(p[:2]) for p in DOWN_[::2]])-1.35), np.minimum(near_way(x, z, [tuple(p[:2]) for p in INTO_[::2]]+[(241.5, 17.5), (243.5, 13.5)])-.60, near_way(x, z, [(239.5, 19.5), (238.0, 14.0), (240.0, 9.5)])-.35)))      # the road over to the next village, and thin tracks into the yetis' hollow
_side = lambda x, z: np.minimum(_south_side(x, z), _north(x, z))
def paths_(x, z, wob=0):                                   # 1 on a trodden path ... 0 in deep snow
    return step((.45+wob-np.minimum(roadd(x, z)-1.45+9*(1-step((x-157)/3)), _side(x, z)))/.85)
_high = seen(height); _steep = seen(lambda x, z: np.hypot(height(x+.4, z)-height(x-.4, z), height(x, z+.4)-height(x, z-.4))/.8)
_bed = seen(lambda x, z: np.minimum(near_way(x, z, STREAM)-1.15, np.hypot(x-POND[0], z-POND[1])-POND[2]))      # how far from the ice
def ground_tex(n=2048):
    v, u = np.mgrid[0:n, 0:n].astype(np.float32)/(n-1); x, z = GX0+u*(GX1-GX0), GZ1-v*(GZ1-GZ0); a, b, c, f = smooth(n, 60), smooth(n, 14), smooth(n, 4), smooth(n, 1.1)
    col = np.array([.90, .925, .965], np.float32)*(1+.010*a+.010*b+.016*f)[..., None]
    band = np.sin(_high(x, z)*3.4+a*1.6+b*.7); rock = np.array([.41, .385, .36], np.float32)*(1+.10*a+.08*b+.07*c+.08*f+.07*band)[..., None]      # layers of rock where it is too steep for snow to lie
    col = mix(col, rock, step((_steep(x, z)-9*((x > 206) & (z < 74) | (x > 224) | (z < 34) & (x > 174))-1.05-.95*np.maximum(step((x-205)/7), np.maximum(step((z-88)/6), step((44-z)/6)*step((z-31)/5)))+.16*b+.14*c+.10*band)/.45))
    k = paths_(x, z, .30*a+.20*b+.08*c)*step(_bed(x, z)/.8); mud = np.array([.40, .325, .25], np.float32)*(1+.09*b+.08*c+.10*f)[..., None]; slush = np.array([.70, .69, .69], np.float32)*(1+.04*c+.05*f)[..., None]
    col = mix(col, slush, k*.85); col = mix(col, mud, step((k-.52+.20*b+.14*c+.05*f)/.34)*step(k*5-.6)*.92)      # packed snow at the edges, bare earth where most feet go
    ash = step((1.25+.12*b-np.hypot(x-FIRE[0], z-FIRE[1]))/.6)*.45; save_tex('pass_ground', mix(col, np.array([.23, .20, .18], np.float32)*(1+.1*f)[..., None], ash))
def ground():
    root = empty('snow'); d = .5; nx, nz = int((GX1-GX0)/d), int((GZ1-GZ0)/d); X, Z = np.meshgrid(np.linspace(GX0, GX1, nx+1), np.linspace(GZ0, GZ1, nz+1)); n_ = rough(X*3.1, Z*3.1)*.5+rough(X*1.3+40, Z*1.3)*.5; XF = X-9*step((32-Z)/3); up = step((XF-160)/5)      # (the road north comes down a little further in)
    low = .16*np.clip((XF-158.5)/9, -1, 1)+.045*n_-.07*step((2.6-np.minimum(np.abs(Z-way(X)), near_way(X, Z, NORTH_WAYS)))/1.6)+.02      # by the towers the snow ends in ragged edges, and the earth of the road shows
    low = low-.16*step((163.5-X)/1.5)*(Z < 30)            # none on the lawn of Lantern Village
    out_ = outside(X, Z); wet = step(_bed(X, Z)/.8); deep = (.035+.022*np.clip(n_, -1.5, 1.5)-.028*paths_(X, Z)+np.clip(out_/4, 0, 1)*(.10+.10*np.clip(n_, -1, 1.5)))*wet; H = low*(1-up)+deep*up; H = np.where(H > .2, .2+(H-.2)*.4, H)
    edge = np.minimum(np.minimum(X-GX0, GX1-X), np.minimum(Z-GZ0, GZ1-Z)); H = H-1.6*step(1-edge/2.5); hi = height(X, Z); H = H-.9*step((out_-6-1.2*np.clip(n_, -1.5, 1.5))/2.5)*step((1.2-hi)/.8)*(X > 160); Y = inside_(X, Z, np.maximum(hi, 0)+H)      # at the foot it thins out into the grass
    cliff = _steep(X+d/2, Z+d/2) > 1.75; cut_ = (X > 206) & (Z < 74) | (X > 224) | (Z < 34) & (X > 174); cliff &= (X < 202); fld = np.where(cut_, _steep(X, Z)+.30*rough(X*1.6, Z*1.6)-2.1, -1.0); fld = np.where((Z < 50) & (X > 174), np.minimum(_steep(X, Z)-1.25, out_-1.0+.28*rough(X*.7+9, Z*.7)), fld)      # the bank below the ledge, and the walls of the cut beyond Brass's place
    bm = bmesh.new(); more = {}; g = [[bm.verts.new((X[j, i]-X0, -(Z[j, i]-MZ), float(Y[j, i]))) for i in range(nx+1)] for j in range(nz+1)]; uv_ = bm.loops.layers.uv.new('UVMap')
    for j in range(nz):
        for i in range(nx):
            if XF[j, i] < 166 and Y[j:j+2, i:i+2].max() < -.02 or out_[j, i] > (17 if cut_[j, i] else 9): continue
            c4 = fld[j:j+2, i:i+2]
            if c4.max() > 0:                               # where the snow gives way to rock in the cut and round the hideout: cut along that line
                def cut_at(p, q):                          # the point between two corners where it changes
                    k = (min(p, q), max(p, q))
                    if k not in more: (j0, i0), (j1, i1) = k; t = fld[j0, i0]/(fld[j0, i0]-fld[j1, i1]); more[k] = bm.verts.new(g[j0][i0].co.lerp(g[j1][i1].co, min(.97, max(.03, t))))
                    return more[k]
                for tri in (((j+1, i), (j+1, i+1), (j, i+1)), ((j+1, i), (j, i+1), (j, i))):
                    for rocky in (False, True):
                        P = []
                        for p, q in zip(tri, tri[1:]+tri[:1]):
                            if (fld[p] > 0) == rocky: P.append(g[p[0]][p[1]])
                            if (fld[p] > 0) != (fld[q] > 0): P.append(cut_at(p, q))
                        if len(P) < 3: continue
                        f = bm.faces.new(P); f.smooth = True; f.normal_update(); side = abs(f.normal.x) > abs(f.normal.y); f.material_index = int(rocky)
                        for l in f.loops: c = l.vert.co; l[uv_].uv = ((c.y if side else c.x)/3.4, c.z/3.4) if rocky else ((c.x+X0-GX0)/(GX1-GX0), (c.y+GZ1-MZ)/(GZ1-GZ0))
                continue
            f = bm.faces.new((g[j+1][i], g[j+1][i+1], g[j][i+1], g[j][i])); f.smooth = True
            for l in f.loops: l[uv_].uv = ((l.vert.co.x+X0-GX0)/(GX1-GX0), (l.vert.co.y+GZ1-MZ)/(GZ1-GZ0))
            if cliff[j, i]:                                # a rock face: seen from above, the picture would be drawn out into streaks here
                f.material_index = 1; f.normal_update(); side = abs(f.normal.x) > abs(f.normal.y)
                for l in f.loops: c = l.vert.co; l[uv_].uv = ((c.y if side else c.x)/3.4, c.z/3.4)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); o = obj('d', bm, GROUND, 180); o.data.materials.append(ROCK); part('Drifts', [o], root); return root
# ------------------------------------------------ the frozen stream: a fall that froze on its way down the rock, the stream below it and the pond it runs into
ICE_M = mat('Ice', (.50, .74, .84), 0, .10); ICE_D = mat('IceDeep', (.30, .56, .70), 0, .16); FROST = mat('Frost', (.86, .93, .97), 0, .55)
w = lambda x, z, y=0: Vector((x-X0, -(z-MZ), y))           # the game's coordinates -> here
def sheet(rows, m, closed=False):
    bm = bmesh.new(); V = [[bm.verts.new(p) for p in q] for q in rows]
    for a, b in zip(V, V[1:]):
        for i in range(len(a)-1): bm.faces.new((a[i], a[i+1], b[i+1], b[i])).smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = obj('ice', bm, m, 60)
    if sum(p.normal.z for p in o.data.polygons) < 0: o.data.flip_normals()
    return suv(o, 2.0)
def ice():
    root = empty('ice'); r = random.Random(6); g = []; L = _curve([(x, z, ICE) for x, z in STREAM], .6)[:, :2]; T = np.gradient(L, axis=0); T /= np.hypot(*T.T)[:, None]
    g.append(sheet([[w(*(p+np.array([-t[1], t[0]])*u*1.75), ICE+.012*math.sin(i*1.7+u*3)) for u in (-1, -.5, 0, .5, 1)] for i, (p, t) in enumerate(zip(L, T))], ICE_M))
    px, pz, R = POND; g.append(sheet([[w(px+cos(a)*R*k*1.22, pz+math.sin(a)*R*k*1.22, ICE-.004) for a in [2*pi*q/40 for q in range(41)]] for k in (.02, .4, .75, 1)], ICE_D))
    for _ in range(9):                                     # cracks, white with frost, and a few drifts blown over the ice
        a, k = r.uniform(0, 6.28), r.uniform(.1, .7); x, z, t = px+cos(a)*R*k, pz+math.sin(a)*R*k, r.uniform(0, 6.28)
        for _ in range(4): q, v = (x+cos(t)*.55, z+math.sin(t)*.55), t+r.uniform(-.7, .7); g.append(bar(w(x, z, ICE+.004), w(*q, ICE+.004), .03, .012, FROST)); (x, z), t = q, v
    for x, z, s in ((px-3.0, pz+1.9, 1.2), (px+1.2, pz-3.2, 1.1), (200.6, 75.6, .7), (209.4, 78.0, .8)): g.append(xform(sphere((0, 0, 0), s, SNOW, .10, 14), T3(w(x, z, ICE-.03))))
    # the fall: ribs of ice side by side, each following the rock
    fall = np.linspace(211.4, 219.5, 26)
    for k in range(9):
        off, rad = (k-4)*.36+r.uniform(-.07, .07), r.uniform(.17, .34); top_ = 219.5-abs(k-4)*.35-r.uniform(0, .8); P = [(x, 77.0+off*(1.0-.25*(x-211.4)/8)+.10*math.sin(x*1.3+k)) for x in fall if x < top_]
        g.append(tube([tuple(w(x, z, max(ICE-.05, float(_high(x, z)))+.10+.12*math.sin(k*2.6))) for x, z in P], lambda t, rad=rad, k=k: rad*(1.25-.45*t)*(1+.26*math.sin(t*15+k*2)+.10*math.sin(t*37+k)), (ICE_M, ICE_D, ICE_M, FROST)[k % 4], 9))
    for k in range(15): a = r.uniform(-1.9, 1.9); s = r.uniform(.14, .34); g.append(xform(sphere((0, 0, 0), s, (FROST, ICE_M)[k % 2], .8, 9), T3(w(211.2+r.uniform(-.5, .5), 77+a, ICE+.05))))
    part('IceSheet', g, root); return root
def icicles(a, b, n, r, long=.42):                         # hanging from a line
    out = []
    for k in range(n): p = Vector(a).lerp(Vector(b), (k+r.uniform(.2, .8))/n); h = r.uniform(.3, 1)*long; out.append(turned([(1e-4, -h), (.012, -h*.7), (.030, 0), (1e-4, .01)], ICE_M, tuple(p), 'Z', 7))
    return out
PLANK, PLANK2 = wood('Weathered', (.46, .31, .18), .6, .6, .10), wood('WeatheredDark', (.38, .25, .145), .6, .6, .10)
def snow_bridge():                                         # round logs with planks across, a rail on each side: built along Y, its floor at 0
    root = empty('snow_bridge'); r = random.Random(9); HL, HW = BRIDGE_[3]+.25, BRIDGE_[4]+.42; g = []
    for x in (-1.05, 0, 1.05): g += log((x, -HL-.35, -.24), (x, HL+.35, -.24), .15, LOGD, 12)
    n = 19
    for k in range(n): y = -HL+2*HL*(k+.5)/n; g.append(bx(None, (2*HW+r.uniform(-.10, .10), 2*HL/n-.025, .07), r.choice((PLANK, PLANK, PLANK2)), .008, 0, T3((r.uniform(-.03, .03), y, -.045+r.uniform(-.006, .006))) @ RZ(r.uniform(-.012, .012))))
    for s in (1, -1):
        X = s*(HW-.10)
        for y in (-HL+.15, 0, HL-.15): g += log((X, y, -.35), (X, y, 1.06), .085, LOGD, 10)+[snowy(T3((X, y, 1.06)), .22, .22, .08, 3, .01)]
        g += log((X, -HL-.05, .92), (X, HL+.05, .92), .060, LOG, 9)+log((X, -HL-.05, .48), (X, HL+.05, .48), .050, LOG, 9)
        g += [snowy(T3((X, q*HL/2, .965)), .11, HL*.86, .05, 5+q, .015) for q in (1, -1)]+[snowy(T3((s*(HW-.30), q*HL*.48, -.012)), .38, HL*.85, .07, 11+q+s, .10) for q in (1, -1)]
        g += icicles((s*(HW+.02), -HL+.3, -.09), (s*(HW+.02), HL-.3, -.09), 17, r)
    part('BridgeWood', g, root); return root
def chest(id_='Ledge', loot='', gold=True):                             # the same treasure chest as in the dark forest (forest.py), here with 'Ledge' in its parts' names
    s = open(BS+'forest.py', encoding='utf8').read(); a = s.index("CRED = mat("); s = '\n'.join(q for q in s[a:s.index("CH2 = chest_at(")].replace('Clearing', id_).replace("('spare_spring', 'patch_kit')", loot or "('spare_spring', 'patch_kit')").split('\n') if not q.startswith('def chest_at')); G_ = globals(); root = empty('Chest'+id_)
    def one(name, obs): o = join(name, obs) if len(obs) > 1 else obs[0]; o.name = o.data.name = name; return o
    space = dict(G_, join=one, chest_at=lambda k: root, root=root); exec(s, space)
    if not gold: return root
    GOLD_ = mat('ChestGold', (1.0, .62, .06), .25, .30); k_ = [cyl((cx, cy, -.09+.036*i), rr, h, GOLD_, 'Z', 28) for i, (cx, cy) in enumerate(((0, 0), (.018, -.012), (-.012, .014), (.010, .010))) for rr, h in ((.115, .030), (.085, .036))]
    q = space['own'](id_+'Loot2', k_+[cyl((0, 0, .135), .115, .030, GOLD_, 'Y', 28), cyl((0, 0, .135), .085, .036, GOLD_, 'Y', 28)], root); q.matrix_local = T3((0, 0, .42)); return root
def stage():                                               # a level piece of the same for the battle screen up here
    root = empty('snow_stage'); bm = bmesh.new(); uv_ = bm.loops.layers.uv.new('UVMap'); r = 17; g = []
    for j in range(35): g.append([bm.verts.new((i-r, j-r, max(0, hypot(i-r, j-r)-7)**2*.021*(1+.5*math.sin(i*1.3)*math.cos(j*1.1)))) for i in range(35)])
    for j in range(34):
        for i in range(34):
            f = bm.faces.new((g[j][i], g[j][i+1], g[j+1][i+1], g[j+1][i])); f.smooth = True
            for l in f.loops: l[uv_].uv = (l.vert.co.x/2.2, l.vert.co.y/2.2)
    part('StageSnow', [obj('s', bm, SNOW, 180)], root)
    bm = bmesh.new(); uv_ = bm.loops.layers.uv.new('UVMap'); r_ = random.Random(4); rim = [(3.6*(1+.10*math.sin(3*a+1)+.05*math.sin(7*a))*cos(a)*1.4, 1.55*(1+.10*math.sin(2*a)+.06*math.sin(5*a+2))*math.sin(a)) for a in [2*pi*k/48 for k in range(48)]]
    c_ = bm.verts.new((0, 0, .02)); V = [bm.verts.new((x, y, .012)) for x, y in rim]
    for a, b in zip(V, V[1:]+V[:1]): f = bm.faces.new((c_, a, b)); [setattr(l[uv_], 'uv', (l.vert.co.x/2.2, l.vert.co.y/2.2)) for l in f.loops]
    part('StageTrodden', [obj('t', bm, TRODDEN, 180)], root); return root

# ------------------------------------------------ Brass's place
LOG, LOGD, ENDS = wood('LogBrown', (.36, .185, .085), .5, .5, .15), wood('LogDark', (.27, .135, .060), .5, .5, .15), mat('LogEnd', (.66, .46, .25), 0, .7); BR = .15; PITCH = .265
def log(a, b, r, m=LOG, seg=10, caps=True):                # a round log from a to b, with pale ends
    a, b = Vector(a), Vector(b); d = b-a; M = T3((a+b)/2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); o = [xform(rod((0, 0, 0), r, d.length, m, 'Z', .004, seg), M)]
    return o+([xform(rod((0, 0, s*(d.length/2)), r*.80, .012, ENDS, 'Z', .002, seg), M) for s in (1, -1)] if caps else [])
def snowy(M, lx, ly, h=.10, seed=1, wave=.16):             # snow lying on a board of this size: thick in the middle, a wavy, rounded edge
    r = random.Random(seed); nx, ny = max(6, int(lx/.30)), max(5, int(ly/.30)); p = [r.uniform(0, 6.28) for _ in range(6)]; bm = bmesh.new(); g = []
    for j in range(ny+1):
        row = []
        for i in range(nx+1):
            u, v = 2*i/nx-1, 2*j/ny-1; x, y = u*(lx/2-wave*(.5+.5*math.sin(v*4+p[0]))*abs(u)), v*(ly/2-wave*(.5+.5*math.sin(u*lx*1.7+p[1]))*abs(v)); e = min(1, (1-abs(u))*lx/.5, (1-abs(v))*ly/.5)
            row.append(bm.verts.new((x, y, h*math.sqrt(max(0, 1-(1-e)**2))*(1+.18*math.sin(x*2.3+p[2])*math.cos(y*2.9+p[3]))-.01)))
        g.append(row)
    for j in range(ny):
        for i in range(nx): bm.faces.new((g[j][i], g[j][i+1], g[j+1][i+1], g[j+1][i])).smooth = True
    return xform(suv(obj('snowy', bm, SNOW, 180), 2.2), M)
CW, CD, NL = 2.75, 2.05, 10; TOPZ = NL*PITCH+.05           # half the cabin's width and depth, logs in a wall; where the roof begins
def cabin():
    root = empty('house_brass'); g = []; DW, DH = .64, 2.08; WINX, WW, WZ0, WZ1 = 1.72, .46, .95, 1.85
    g += [bx((0, 0, TOPZ/2), (2*CW-.10, 2*CD-.10, TOPZ), UMBER2)]                                            # what you would see between the logs
    def cut(a, b, holes):                                  # what is left of a log between the holes in it
        out = [(a, b)]
        for c, w in holes: out = [q for x, y in out for q in ((x, min(y, c-w)), (max(x, c+w), y)) if q[1]-q[0] > .02]
        return out
    r = random.Random(3)
    for k in range(NL):
        z = BR+PITCH*k; m = r.choice((LOG, LOG, LOGD)); holes = ([(0, DW+.08)] if z-BR < DH else [])+([(s*WINX, WW+.08) for s in (1, -1)] if WZ0-.08 < z < WZ1+.08 else [])
        for a, b in cut(-CW-.32, CW+.32, holes): g += log((a, -CD, z), (b, -CD, z), BR, m)
        g += log((-CW-.32, CD, z), (CW+.32, CD, z), BR, r.choice((LOG, LOGD)))
        z += PITCH/2
        for s in (1, -1):
            for a, b in cut(-CD-.32, CD+.32, [(.1, WW+.08)] if s > 0 and WZ0-.08 < z < WZ1+.08 else []): g += log((s*CW, a, z), (s*CW, b, z), BR, r.choice((LOG, LOG, LOGD)))
    # the gables and the roof: painted boards, one row over the next, and snow that stays on them
    A = radians(33); RH = (CD+.15)*math.tan(A); RT = TOPZ+RH; g += [pr([(-CD-.1, TOPZ-.05), (CD+.1, TOPZ-.05), (0, RT-.02)], *sorted((s*(CW-.10), s*(CW+.08))), RED, .01) for s in (1, -1)]
    L_ = (CD+.62)/cos(A); n = 6
    for s in (1, -1):
        M = T3((0, 0, RT+.06)) @ RZ(0 if s > 0 else pi) @ R3(A, 4, 'X')                                       # its own -Y runs down the slope
        for k in range(n): g.append(bx(None, (2*CW+1.1, L_/n+.10, .055), (GREEN, PINEG)[k % 2], .008, 0, M @ T3((0, -L_*(k+.5)/n, .012*(k+1))) @ R3(-.035, 4, 'X')))
        g += [snowy(M @ T3((0, -L_*.43, .10)), 2*CW+1.0, L_*.92, .15, 5+s)]
        g += [bar(*(tuple(M @ Vector((q*(CW+.56), y, -.03))) for y in (0, -L_-.02)), .07, .15, CREAM) for q in (1, -1)]
    g += log((-CW-.62, 0, RT+.05), (CW+.62, 0, RT+.05), .085, LOGD)
    # a brass clock on the gable that looks at the fire, and one over the door. Both go, unlike Tin's
    turn = lambda k: R3(2*pi*k, 4, 'Y')
    def dial(rr, h_=(3, 40)): return [cyl((0, -.03, 0), rr*1.16, .07, BRASS, 'Y', 28), cyl((0, -.072, 0), rr, .02, IVORY, 'Y', 28)]+[bx(None, (rr*(.10 if k % 3 == 0 else .05), .008, rr*.17), IRON, 0, 0, turn(k/12) @ T3((0, -.086, rr*.80))) for k in range(12)]+[bx(None, (rr*.10, .010, rr*.50), IRON, 0, 0, turn((h_[0]+h_[1]/60)/12) @ T3((0, -.090, rr*.20))), bx(None, (rr*.07, .010, rr*.76), IRON, 0, 0, turn(h_[1]/60) @ T3((0, -.096, rr*.32))), cyl((0, -.098, 0), rr*.09, .02, BRASS, 'Y', 10)]
    g += put(dial(.36), T3((-CW-.10, 0, TOPZ+.52)) @ RZ(-pi/2))+put(dial(.20), T3((0, -CD-.16, DH+.32)))
    # the door's frame, two windows with green shutters and light behind them, and a flat stone before the door
    Y = -CD-.10; g += [bx((s*(DW+.05), Y, DH/2), (.14, .34, DH), CREAM, .012) for s in (1, -1)]+[bx((0, Y, DH+.04), (2*DW+.30, .36, .13), CREAM, .012), bx((0, Y+.19, DH/2), (2*DW, .04, DH), HOLE)]
    def window(M): return put([bx((0, .06, 0), (2*WW, .03, WZ1-WZ0), GLOW)]+[bx((s*WW, 0, 0), (.10, .26, WZ1-WZ0+.16), CREAM, .010) for s in (1, -1)]+[bx((0, 0, s*(WZ1-WZ0)/2), (2*WW+.18, .28, .10), CREAM, .010) for s in (1, -1)]+[bx((0, .02, 0), (.045, .06, WZ1-WZ0), CREAM), bx((0, .02, .02), (2*WW, .06, .045), CREAM)]
        +[bx((s*(WW+.25), -.10, 0), (.34, .045, WZ1-WZ0+.10), GREEN, .010) for s in (1, -1)]+[bx((s*(WW+.25), -.13, q), (.30, .025, .07), PINEG, .006) for s in (1, -1) for q in (.28, -.28)]+[snowy(T3((0, -.10, -(WZ1-WZ0)/2+.05)), 2*WW+.14, .22, .06, 9, .04)], M)
    for s in (1, -1): g += window(T3((s*WINX, -CD-.03, (WZ0+WZ1)/2)))
    g += window(T3((CW+.03, .1, (WZ0+WZ1)/2)) @ RZ(pi/2)); g += [bx((0, Y-.42, .035), (1.55, .62, .07), TRIM, .02)]
    # the chimney at the back
    CX, CY = 1.45, CD+.36; g += [bx((CX, CY, 1.45), (.92, .62, 2.9), STONE, .02, 1.6), bx((CX, CY-.05, 3.85), (.66, .56, 2.0), STONE, .02, 1.6), bx((CX, CY-.05, 4.88), (.82, .72, .12), TRIM, .02), snowy(T3((CX, CY-.05, 4.94)), .82, .72, .10, 12, .04)]
    # ---- the roof beside it, on posts, open to the front and the side
    X0_, X1_, YF, YB, ZH, ZL = -CW-4.15, -CW-.12, -2.15, 1.95, 3.42, 2.72; sl = math.atan((ZH-ZL)/(X1_-X0_)); at = lambda x: ZL+(x-X0_)*math.tan(sl)
    for y in (YF, YB):
        for x in (X0_+.25, X1_-.18): g += log((x, y, 0), (x, y, at(x)-.10), .115, LOGD, caps=False)+[bx((x, y, .06), (.40, .40, .12), TRIM, .02)]
        g += log((X0_-.25, y, at(X0_-.25)-.02), (X1_, y, at(X1_)-.02), .10)
        for x, s in ((X0_+.25, 1), (X1_-.18, -1)): g += log((x, y, at(x)-.72), (x+s*.55, y, at(x+s*.55)-.10), .055, LOGD, 8, False)
    n = 7; W_ = (X1_-X0_+.40)/cos(sl)
    for k in range(n): g.append(bx(None, (W_/n+.09, YB-YF+.85, .05), (GREEN, PINEG)[k % 2], .008, 0, T3((X1_+.02, (YF+YB)/2, at(X1_)+.13)) @ R3(-sl, 4, 'Y') @ T3((-W_*(k+.5)/n, 0, -.010*k)) @ R3(-.03, 4, 'Y')))
    g += [snowy(T3((X1_-.10, (YF+YB)/2, at(X1_)+.17)) @ R3(-sl, 4, 'Y') @ T3((-W_*.48, 0, 0)), W_*.92, YB-YF+.80, .13, 31)]
    # under it: wood for the fire along the cabin's wall, a stump to work on with a clock he is mending, and a lantern
    for j in range(4):
        for i in range(6-(j == 3)): g += log((-CW-.70+.02*j, .35+.23*i+.11*(j % 2), .11+.20*j), (-CW-.22, .35+.23*i+.11*(j % 2), .11+.20*j), .105, (LOG, LOGD, LOG)[(i+j) % 3], 8)
    Q = Vector((-CW-.72, -.34, 0)); g += log(Q, Q+Vector((0, 0, .62)), .27, LOGD, 14)+put([bx((0, 0, .16), (.34, .20, .32), GREEN, .01), prism([(-.20, .31), (.20, .31), (0, .48)], -.12, .12, RED, .006)]+put(dial(.11, (7, 25)), T3((0, -.09, .17))), T3(Q+Vector((-.02, .04, .63))) @ RZ(.35))
    g += [bx(None, (.03, .16, .02), RED, .004, 0, T3(Q+Vector((.15, -.16, .635))) @ RZ(.6)), bx(None, (.012, .13, .012), BRASS, 0, 0, T3(Q+Vector((.07, -.21, .635))) @ RZ(.9))]
    part('BrassBody', g, root)
    # the door: planks, two brass bands, a window like a little cog, and a brass handle
    d = [bx((DW, 0, DH/2), (2*DW-.02, .09, DH-.03), GREEN, .012)]+[bx((.09+.215*k, -.05, DH/2), (.185, .02, DH-.10), GREEN if k % 2 else PINEG, .006) for k in range(6)]+[bx((DW, -.068, z), (2*DW-.08, .02, .10), BRASS, .006) for z in (.38, 1.72)]
    d = carve(d+[cyl((DW, -.075, 1.40), .19, .04, BRASS, 'Y', 20)], cyl((DW, 0, 1.40), .135, .5, BRASS, 'Y', 18))      # the window is a hole, with the glass deep in it
    d += put([]+[bx(None, (.07, .035, .07), BRASS, .004, 0, turn(k/10) @ T3((0, -.075, .20))) for k in range(10)]+[cyl((0, -.018, 0), .140, .012, GLOW, 'Y', 18), bx((0, -.034, 0), (.27, .020, .022), BRASS), bx((0, -.034, 0), (.022, .020, .27), BRASS)], T3((DW, 0, 1.40)))+[sphere((2*DW-.13, -.115, 1.0), .045, BRASS, 1, 10)]
    for o in d: o.data.transform(o.matrix_basis); o.matrix_basis = Matrix()
    q = part('BrassDoor', d, root); q.location = (-DW, -CD-.10, 0); return root
FIRE_ = [mat('Fire%d' % i, c, 0, .6, 0, 1) for i, c in enumerate(((1, .20, .02), (1, .52, .06), (1, .86, .38)))]; EMBER = mat('Embers', (.9, .10, .01), 0, .8, 0, 1)
for m, c, k in zip(FIRE_+[EMBER], ((1, .16, .01), (1, .42, .04), (1, .75, .28), (1, .10, .01)), (2.4, 3.2, 3.6, 1.6)): b_ = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); b_.inputs['Emission Color'].default_value = (*c, 1); b_.inputs['Emission Strength'].default_value = k
def fire_pit():
    root = empty('fire_pit'); r = random.Random(8); g = []
    for k in range(11):                                    # a ring of field stones
        a = 2*pi*k/11+r.uniform(-.06, .06); s = r.uniform(.17, .23); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1); cut_ = [(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(.4, .6))).normalized(), r.uniform(.62, .85)) for _ in range(6)]
        for v in bm.verts:
            for n, d in cut_: e = v.co.dot(n)-d; v.co -= n*max(0, e)*.9
            v.co = Vector((v.co.x*s*1.15, v.co.y*s*.9, (v.co.z+.45)*s*.95))
        g.append(xform(suv(obj('st', bm, ROCK, 40), 1.2), T3((.66*cos(a), .66*sin(a), 0)) @ RZ(a+pi/2)))
    g += [cyl((0, 0, .015), .56, .05, mat('Ash', (.075, .066, .060), 0, .95), 'Z', 20), cyl((0, 0, .035), .34, .04, EMBER, 'Z', 14)]
    for k in range(5): a = 2*pi*k/5+.3; g += log((.46*cos(a), .46*sin(a), .06), (-.07*cos(a), -.07*sin(a), .46), .062, (LOGD, UMBER)[k % 2], 8)
    part('PitStones', g, root); f = []
    for i, (n, R, h) in enumerate(((7, .24, .62), (5, .15, .80), (3, .07, .60))):                                      # tongues of flame, three colours deep
        for k in range(n):
            a = 2*pi*k/n+.5*i; q = r.uniform(.8, 1.15); prof = [(1e-4, 0), (.085, .06), (.10, .17), (.075, .32), (.035, .48), (1e-4, .62)]; o = turned([(x*(1.1-.22*i), y*h/.62*q) for x, y in prof], FIRE_[i], (0, 0, 0), 'Z', 9); f.append(xform(o, T3((R*cos(a), R*sin(a), .10)) @ RZ(a) @ R3(-.16+.05*i, 4, 'Y')))
    flame = empty('camp_flame'); part('FireFlame', f, flame); return root, flame      # (the flames are a piece of their own: they flicker)
def sign_():                                               # where the path leaves the road. He isn't fond of visitors
    root = empty('brass_sign'); g = log((0, .05, -.05), (0, .05, 1.62), .075, LOGD, 9)+[bx((0, -.05, 1.24), (1.30, .07, .62), OAK, .014), bx((0, -.045, 1.24), (1.38, .05, .70), GREEN, .014), snowy(T3((0, -.02, 1.59)), 1.40, .16, .07, 4, .02), snowy(T3((0, .05, 1.63)), .2, .2, .07, 8, .01)]
    g += [xform(text('Brass', .26, BRASS, .012), T3((0, -.092, 1.36))), xform(text('No visitors.', .125, IVORY, .010), T3((0, -.092, 1.13))), xform(text('(Well... knock first.)', .078, IVORY, .010), T3((0, -.092, 1.005)))]; part('BrassSignBoard', g, root); return root
SIGNS = []
def roadblock():                                           # two striped boards on trestles right across the road, a sign, a lantern at each end, and the snow it is all about
    root = empty('roadblock'); g = []; W = 2.75; r = random.Random(3)      # the half on the right is gone: somebody dug a way past
    for x in (-W+.25, -.25):
        for s in (1, -1): g += log((x, s*.42, -.10), (x, -s*.05, 1.32), .065, LOGD, 9)
        g += log((x, -.24, .42), (x, .24, .42), .040, LOGD, 8)
    for z in (.62, 1.10):                                  # the boards, their stripes slanting towards the middle
        e = .18 if z > 1 else -.02; g.append(bx(((e-W)/2, -.135, z), (W+e, .05, .27), CREAM, .008)); n = 5
        for k in range(n):
            x = -W+.22+(W-.44)*k/(n-1); t = .09
            for y in (-.172, -.110): g.append(prism([(x-.14-t, z-.128), (x+.14-t, z-.128), (x+.14+t, z+.128), (x-.14+t, z+.128)], y, y+.012, RED, 0))
        g.append(snowy(T3((-W/2, -.135, z+.135)), W-.1, .10, .05, 6, .02)) if z > 1 else None
    for name, lines in (('road_sign_shut', ('Road closed', 'The snow won. We are digging.')), ('road_sign_open', ('Road open', 'Lantern Village: left, then left.'))):      # the board on it: until the way north is clear, and afterwards
        b_ = empty(name); q_ = [bx((0, -.215, .93), (1.72, .06, .74), GREEN, .014), bx((0, -.235, .93), (1.62, .06, .64), OAK, .012), snowy(T3((0, -.21, 1.30)), 1.74, .14, .07, 4, .02)]
        q_ += [xform(text(lines[0], .215, IVORY, .012), T3((0, -.272, 1.09))), xform(text(lines[1], .088 if len(lines[1]) < 32 else .080, IVORY, .010), T3((0, -.272, .885))), xform(text('Rook and Bastion'+('. We won!' if 'open' in name else ''), .078, IVORY, .010), T3((0, -.272, .735)))]
        for o in q_: o.matrix_basis = T3((-1.38, 0, 0)) @ o.matrix_basis
        part(name.title().replace('_', ''), q_, b_); SIGNS.append(b_)
    for s in (-1,): x = s*(W-.25); g += [bx((x, 0, 1.33), (.20, .20, .05), IRON, .006), cyl((x, 0, 1.46), .078, .20, GLOW, 'Z', 12), bx((x, 0, 1.58), (.22, .22, .045), IRON, .006), cyl((x, 0, 1.63), .045, .07, IRON, 'Z', 10)]+[bx((x+a*.082, b*.082, 1.46), (.018, .018, .21), IRON) for a in (1, -1) for b in (1, -1)]
    # the slide: heaps of snow from wall to wall, and two shovels that somebody left in it
    for x, y, a, b, h in ((-2.3, 2.2, 1.6, 1.4, 1.35), (-1.4, 2.1, 1.3, 1.1, .85), (-1.3, 1.3, 1.1, .7, .45), (3.3, 1.2, .9, 1.9, .75), (3.2, -.9, .6, 1.0, .40)): o = sphere((0, 0, 0), 1, SNOW, 1, 18); g.append(suv(xform(o, T3((x, y, -.15)) @ Matrix.Diagonal((a, b, h, 1))), 2.2))
    for x, t in ((-1.75, .22), (-.95, -.30)): M = T3((x, 1.25, .30)) @ R3(t, 4, 'Y') @ R3(-.30, 4, 'X'); g += [xform(rod((0, 0, .55), .024, 1.10, PLANK, 'Z', .003, 9), M), bx(None, (.26, .035, .034), PLANK, .006, 0, M @ T3((0, 0, 1.10))), bx(None, (.25, .022, .32), RED, .006, 0, M @ T3((0, 0, -.08)))]
    for x, y, t, l, q in ((2.75, .55, 1.25, 1.5, .55), (2.45, 1.75, .5, 1.1, .10)):                            # what broke off lies in the snow at the side
        M = T3((x, y, .22 if q < .3 else .62)) @ RZ(t) @ R3(-q, 4, 'Y') @ R3(1.1, 4, 'X'); g.append(bx(None, (l, .05, .27), CREAM, .008, 0, M))
        for k in range(3): u = -l/2+l*(k+.5)/3; g += [xform(prism([(u-.23, -.128), (u+.05, -.128), (u+.23, .128), (u-.05, .128)], v, v+.012, RED, 0), M) for v in (-.037, .025)]
    part('RoadblockWood', g, root); return root
def arrow_board(w, h, s, col):                             # a board sawn to a point on its right (s = 1) or left; its middle at 0
    p = [(-w/2, -h/2), (w/2-h*.45, -h/2), (w/2+h*.10, 0), (w/2-h*.45, h/2), (-w/2, h/2)]; return prism([(s*x, z) for x, z in p][::s], -.025, .025, col, .010)
def slide():                                               # snow right across the road that leads north, up to your chest and higher, and a small board stuck into it. The boulders in it are the games' own (layout.py)
    root = empty('slide'); g = []
    for x, y, a, b, h in ((0, 0, 2.6, 1.9, 1.75), (-2.4, .3, 2.0, 1.7, 2.1), (2.5, -.2, 2.1, 1.8, 2.3), (-4.2, .6, 1.6, 1.8, 2.5), (4.3, .1, 1.5, 1.9, 2.6), (-.9, -1.5, 1.5, 1.0, .75), (1.7, -1.7, 1.2, .9, .6), (.6, 1.7, 1.9, 1.1, .8)): o = sphere((0, 0, 0), 1, SNOW, 1, 20); g.append(suv(xform(o, T3((x, y, -.2)) @ Matrix.Diagonal((a, b, h, 1))), 2.2))
    B = T3((-.75, -2.25, 0)) @ R3(.07, 4, 'Y'); g += log((-.75, -2.22, -.1), (-.72, -2.22, 1.05), .045, LOGD, 8)
    g += [xform(q, B) for q in (bx((0, -.06, .92), (1.34, .045, .44), OAK, .010), snowy(T3((0, -.06, 1.14)), 1.30, .10, .05, 4, .02), xform(text('Still digging', .150, IVORY, .010), T3((0, -.095, .985))), xform(text('Mind the boulders', .078, IVORY, .010), T3((0, -.095, .815))))]
    part('Slide', g, root); return root
def fork_sign():                                           # at the second fork: on to Lantern Village, or to the yetis
    root = empty('fork_sign'); g = log((0, .05, -.3), (0, .05, 2.15), .062, LOGD, 9)+[snowy(T3((0, .05, 2.15)), .22, .22, .05, 2, .02)]
    for s, z, col, a, b in ((-1, 1.78, GREEN, 'Lantern Village', 'Softly, please'), (1, 1.28, OAK, 'Yetis', 'They only want a hug')):
        M = T3((s*.34, -.045, z)) @ R3(-.035*s, 4, 'Y'); g += [xform(q, M) for q in (arrow_board(1.55, .42, s, col), snowy(T3((-.06*s, 0, .205)), 1.15, .09, .04, 5, .02), xform(text(a, .165 if len(a) < 10 else .150, IVORY, .010), T3((-.05*s, -.034, .065))), xform(text(b, .078, IVORY, .010), T3((-.05*s, -.034, -.125))))]
    part('ForkSign', g, root); return root
def log_seat():
    root = empty('log_seat'); g = log((-.98, 0, .235), (.98, 0, .235), .235, LOGD, 16); r = random.Random(2)
    g += [bx((0, .02, .462), (1.80, .27, .02), ENDS, .006)]+[x for s in (1, -1) for x in log((s*.62, -.30, .07), (s*.62, .30, .07), .085, LOG, 8)]+log((.45, .17, .26), (.62, .36, .40), .05, LOGD, 8); part('SeatLog', g, root); return root
def rail_fence():                                          # 2 m from x = 0 to x = 2, and a post to end it
    root = empty('rail_fence'); post_ = lambda x: log((x, 0, -.05), (x, 0, 1.02), .085, LOGD, 9)+[snowy(T3((x, 0, 1.02)), .22, .22, .08, 3, .01)]
    g = post_(0)+log((-.06, .02, .42), (2.06, -.02, .46), .055, LOG, 8)+log((-.06, -.02, .82), (2.06, .02, .79), .055, LOG, 8)+[snowy(T3((1.0, 0, .862)), 1.70, .10, .045, 6, .015)]; part('RailWood', g, root)
    end = empty('rail_post'); part('RailEnd', post_(0), end); return root, end

def strip_tex(n=1024):                                     # the thin strip between Lantern Village and Minute City: rock, grass at its foot, snow along its back
    x0, x1, z0, z1 = STRIP; m = n//4; v, u = np.mgrid[0:m, 0:n].astype(float); x, z = x0+u/(n-1)*(x1-x0), z1-v/(m-1)*(z1-z0); h = ridgeh(x, z); dz, dx = np.gradient(h, (z1-z0)/(m-1), (x1-x0)/(n-1)); steep = np.hypot(dx, dz)
    a, b, f = [smooth(n, s)[:m] for s in (34, 8, 1.7)]; band = np.sin(h*2.1+a*2.2+b*.8); rock = np.array([.41, .385, .36])*(1+.10*a+.09*b+.09*f+.05*band)[..., None]
    col = mix(np.array([.235, .30, .10])*(1+.10*b+.10*f+.06*a)[..., None], rock, step((h-.5-.5*b)/1.1)); save_tex('mountain_strip', mix(col, np.array([.90, .92, .96])*(1+.018*f+.012*b)[..., None], step((h-7.0-1.1*a-.9*b)/1.6)*step((2.7+.5*b+.3*f-steep)/.7)))
def strip_():
    root = empty('mountain_strip'); x0, x1, z0, z1 = STRIP; nx, nz = 144, 36; bm = bmesh.new(); H = ridgeh(*np.meshgrid(np.linspace(x0, x1, nx+1), np.linspace(z0, z1, nz+1)))
    g = [[bm.verts.new((x0+(x1-x0)*i/nx-X0, -(z0+(z1-z0)*j/nz-MZ), float(H[j, i]))) for i in range(nx+1)] for j in range(nz+1)]; uv_ = bm.loops.layers.uv.new('UVMap')
    for j in range(nz):
        for i in range(nx):
            if max(H[j, i], H[j, i+1], H[j+1, i], H[j+1, i+1]) < -.05: continue
            f = bm.faces.new((g[j+1][i], g[j+1][i+1], g[j][i+1], g[j][i])); f.smooth = True
            for l in f.loops: l[uv_].uv = ((l.vert.co.x+X0-x0)/(x1-x0), (l.vert.co.y+z1-MZ)/(z1-z0))
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); me = bpy.data.meshes.new('StripMesh'); bm.to_mesh(me); bm.free(); me.materials.append(STRIPM); o = bpy.data.objects.new('StripMesh', me); S.collection.objects.link(o); o.parent = root; return root

exec(open(BS+'hideout.py', encoding='utf8').read()); exec(open(BS+'lantern_village.py', encoding='utf8').read())
mountain_tex(); ground_tex(); strip_tex(); STRIPM = tex_mat('MountainStrip', 'mountain_strip.jpg', .95); MOUNT = tex_mat('Mountain', 'mountain.jpg', .95); GROUND = tex_mat('PassGround', 'pass_ground.jpg', .88); TRODDEN = mat('Trodden', (.40, .37, .36), 0, .95)
ROOTS = [mountain(), strip_(), ground(), ice(), snow_bridge(), chest(), chest('Den', "('snow_globe', 'snow_globe')", False), roadblock(), *SIGNS, slide(), fork_sign(), *VILLAGE_KIT, stage(), cabin(), *fire_pit(), sign_(), log_seat(), *rail_fence(), *HIDEOUT]
bpy.context.view_layer.update(); ALL = [o for r in ROOTS for o in (r, *r.children_recursive)]
for o in [o for o in S.objects if o not in ALL]: bpy.data.objects.remove(o)
for i in {n.image for q in ALL if q.data for m in q.data.materials for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image}:
    if i.size[0] > 512 and i.name.split('.')[0] not in ('pass_ground', 'mountain', 'mountain_strip'): i.scale(512, 512); i.pack()
print('tris', {o.name: sum(len(p.vertices)-2 for p in o.data.polygons) for o in ALL if o.data})
for o in S.objects: o.select_set(True)
f_ = OUT+r'\assets\models\pass_kit.glb'; bpy.ops.export_scene.gltf(filepath=f_, use_selection=True, export_format='GLB', export_animations=False, export_image_format='JPEG', export_image_quality=82); print('GLB', os.path.getsize(f_)//1024, 'KB')
# ---- pictures: everything where the games put it
PY = TOP; R = {r.name: r for r in ROOTS}
def copy_(k, x, z, rot):
    n = empty(k+'_c', None, w(x, z, PY)); n.rotation_euler.z = radians(rot)
    for c in R[k].children: q = c.copy(); S.collection.objects.link(q); q.parent = n
R['house_brass'].location = w(*CABIN, PY); R['fire_pit'].location = R['camp_flame'].location = w(*FIRE, PY); R['brass_sign'].location = w(*SIGN_AT[:2], PY); R['brass_sign'].rotation_euler.z = radians(SIGN_AT[2]); R['snow_stage'].location = (0, 0, -60); R['snow_bridge'].location = w(*BRIDGE_[:2], float(climb(*BRIDGE_[:2]))+.05); R['snow_bridge'].rotation_euler.z = radians(BRIDGE_[2]); R['roadblock'].location = w(*BLOCK[:2], BLOCK[3]); R['roadblock'].rotation_euler.z = radians(BLOCK[2]); R['road_sign_open'].location = (0, 0, -60); R['road_sign_shut'].location = w(*BLOCK[:2], BLOCK[3]); R['road_sign_shut'].rotation_euler.z = radians(BLOCK[2]); R['slide'].location = w(*SLIDE, float(climb(*SLIDE))); R['fork_sign'].location = w(*FORK_SIGN[:2], float(climb(*FORK_SIGN[:2]))); R['fork_sign'].rotation_euler.z = radians(FORK_SIGN[2]); R['lantern_gate'].location = w(*VGATE[:2], .02); R['lantern_gate'].rotation_euler.z = radians(VGATE[2]); R['ChestDen'].location = w(*DEN_CHEST[:2], float(climb(*DEN_CHEST[:2]))); R['ChestDen'].rotation_euler.z = radians(DEN_CHEST[2]); R['ChestLedge'].location = w(*CHEST_AT[:2], PY); R['ChestLedge'].rotation_euler.z = radians(CHEST_AT[2])
for k, x, z, t, h in HIDE_PUT: R[k].location = w(x, z, float(climb(x, z))-h); R[k].rotation_euler.z = radians(t)
for x, z, t in SEAT_LOGS: copy_('log_seat', x, z, t)
for k in range(4): copy_('rail_fence', RAILS[0]+2*k, RAILS[2], 0); copy_('rail_fence', RAILS[1]-2*k-2, RAILS[2], 0)
for k in ('log_seat', 'rail_fence', 'rail_post'): R[k].location = (0, 0, -60)
R['village_stream'].location = R['foot_bridge'].location = w(*FOOTBRIDGE[:2], 0); R['lookout'].location = w(*LOOKOUT[:2], 0); R['great_lantern'].location = w(139, 4, 0); R['way_lantern'].location = w(145, 7, 0)
l = bpy.data.lights.new('F', 'POINT'); l.energy = 160; l.color = (1, .55, .22); lo = bpy.data.objects.new('F', l); lo.location = w(*FIRE, PY+.9); S.collection.objects.link(lo)
S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True; b_ = S.world.node_tree.nodes['Background'].inputs; b_[0].default_value = (.74, .62, .60, 1); b_[1].default_value = .8
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); return o
l = bpy.data.lights.new('Sun', 'SUN'); l.energy = 3; l.angle = .06; l.color = (1, .84, .66); aim(bpy.data.objects.new('Sun', l), (-9, -5, 6), (0, 0, 0))
S.render.engine = 'CYCLES'; S.view_settings.view_transform = 'AgX'; S.render.resolution_x, S.render.resolution_y = 1100, 620; S.cycles.samples = 24; S.cycles.use_denoising = True
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'
for x, y, z in HIDE_LAMPS: l = bpy.data.lights.new('H', 'POINT'); l.energy = 60; l.color = (1, .6, .28); lo = bpy.data.objects.new('H', l); lo.location = w(x, z, y); S.collection.objects.link(lo)
for n, loc, tgt, lens in (('lb_in', w(165.5, 5.5, 2.4), w(152, 2.0, 2.6), 24), ('lb_out', w(145.5, 6.5, 2.2), w(155, 1.5, 2.4), 24), ('lb_bridge', w(149.2, 9.0, 2.2), w(152.2, 3.6, .5), 30), ('lv_gate', w(170.5, 4.6, 1.9), w(160, 4, 2.0), 26), ('lv_great', w(147.5, 6.2, 2.0), w(139, 4, 2.2), 30), ('lv_way', w(148.6, 9.4, 1.7), w(145, 7, 1.7), 32), ('n_slide', w(228.5, 60.5, 13.4), w(232, 50, 11.4), 24), ('n_fork2', w(230.6, 42, 14), w(226.5, 27, 12.5), 22), ('n_den', w(233, 27, 16), w(244, 10, 12), 20), ('n_down', w(212, 24.5, 15.5), w(186, 8, 5), 22), ('n_gate', w(173, 5.5, 3.4), w(163, 4, .9), 26), ('n_top', w(215, 25, 120), w(215, 24.9, 0), 34), ('hide1', w(234.0, 60.8, 14.2), w(239, 74, 12.9), 20), ('hide2', w(230.6, 72.5, 14.0), w(242.5, 73.0, 13.2), 20), ('hide3', w(236.9, 71.0, 13.7), w(234.9, 80, 13.6), 24), ('hide5', w(235.2, 75.7, 12.9), w(235.25, 79, 12.6), 28), ('hide4', w(226, 60, 27), w(239, 74, 12), 26), ('road', w(158, 70, 3.4), w(186, 68, 4), 20), ('home', w(200.0, 62, 12.0), w(187.8, 48, 9.7), 24), ('bridge', w(201, 85.5, 8.2), w(208, 73, 5), 24), ('block', w(219.6, 53.6, 12.0), w(227, 54.6, 10.8), 24), ('fork', w(204.5, 66.6, 10.6), w(214, 55, 9), 22), ('over', w(150, 104, 38), w(192, 66, 3), 26), ('top', w(188, 69.4, 95), w(188, 69.3, 0), 30)):
    c_ = bpy.data.cameras.new(n); c_.lens = lens; c_.clip_end = 500; S.camera = aim(bpy.data.objects.new(n, c_), loc, tgt); S.render.filepath = os.path.join(os.environ.get('NC_OUT', OUT+r'\renders'), 'pass_%s.png' % n); os.environ.get('NC_ONLY', '') in n and bpy.ops.render.render(write_still=True)
print('ALLDONE'); sys.stdout.flush(); os._exit(0)
