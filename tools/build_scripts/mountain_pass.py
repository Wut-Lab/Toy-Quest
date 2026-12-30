# The snowy pass behind Minute City's castle towers (its shape: mountain_shape.py): the mountains, the ground you walk on there, and the place of Brass, who mends clocks too but keeps to himself:
# a log cabin with a roof beside it over a fire pit, logs to sit on, and a rail fence. Everything is built in metres, fronts face -Y.
# blender -b --factory-startup --python mountain_pass.py -- kit          -> assets\models\pass_kit.glb and pictures pass_*.png. Then slim_all.ps1 pass_kit
import sys, os
BS = r'C:\BlenderAndAI\tools\build_scripts'+'\\'
if 'kit' not in sys.argv: sys.argv.append('kit')
exec(open(BS+'station.py', encoding='utf8').read().split('\n# ------------------------------------------------ the train.')[0]); exec(open(BS+'mountain_shape.py', encoding='utf8').read())
from math import hypot
SNOW = tex_mat('Snow', 'snow.jpg', .8); ROCK = tex_mat('Rock', 'rock.jpg', .95)

# ------------------------------------------------ the mountains: one picture, seen from above
mix = lambda p, q, t: p*(1-t[..., None])+q*t[..., None]
def mountain_tex(n=1024):
    v, u = np.mgrid[0:n, 0:n]/(n-1); x, z = X0+u*(X1-X0), MZ+HALFZ-v*2*HALFZ; h = height(x, z); dz, dx = np.gradient(h, 2*HALFZ/(n-1), (X1-X0)/(n-1)); steep = np.hypot(dx, dz)
    a, b, f = smooth(n, 30), smooth(n, 7), smooth(n, 1.6); band = np.sin(h*2.1+a*2.2+b*.8)
    rock = np.array([.41, .385, .36])*(1+.10*a+.09*b+.09*f+.05*band)[..., None]; col = mix(np.array([.235, .30, .10])*(1+.10*b+.10*f+.06*a)[..., None], rock, step((steep-.62+.16*b+(h-9)*.05)/.45))
    here = np.clip(1.9-np.abs(z-MZ)/34, 0, 1); col = mix(col, np.array([.90, .92, .96])*(1+.018*f+.012*b)[..., None], step((h+23*here-13-3.0*a-1.6*b)/4)*step((1.75+.75*here+.35*b+.15*f-steep)/.6)); save_tex('mountain', col)      # snow: deep in the pass, only high up to its left and right
def mountain():
    root = empty('mountain'); nx, nz = 78, 150; bm = bmesh.new(); g = []
    for j in range(nz+1): g.append([bm.verts.new((x-X0, -(z-MZ), float(height(x, z))-.06-.25*float(step((PASS_END+3-x)/2)*step(1-outside(x, z)/1.5)))) for x, z in ((X0+(X1-X0)*i/nx, MZ-HALFZ+2*HALFZ*j/nz) for i in range(nx+1))])      # a little lower under the ground you walk on
    uv_ = bm.loops.layers.uv.new('UVMap')
    for j in range(nz):
        for i in range(nx):
            f = bm.faces.new((g[j+1][i], g[j+1][i+1], g[j][i+1], g[j][i])); f.smooth = True
            for l in f.loops: l[uv_].uv = (l.vert.co.x/(X1-X0), (l.vert.co.y+HALFZ)/(2*HALFZ))
    me = bpy.data.meshes.new('MountainMesh'); bm.to_mesh(me); bm.free(); me.materials.append(MOUNT); o = bpy.data.objects.new('MountainMesh', me); S.collection.objects.link(o); o.parent = root; return root
# ------------------------------------------------ the ground up there: snow with the road and Brass's path trodden into it, one picture with its finer grain painted in
GX0, GX1, GZ0, GZ1 = 153.0, 203.0, 33.0, 93.0
def paths_(x, z, wob=0):                                   # 1 on a trodden path ... 0 in deep snow
    road = np.abs(z-way(x))/np.hypot(1, .35)*step((x-157)/3)+9*(1-step((x-157)/3)); spur = near_way(x, z, SPUR); door = near_way(x, z, [SPUR[-1], (189.0, 51.2), (CABIN[0], 50.0), (CABIN[0], 49.0)])
    d = np.minimum(np.minimum(road-1.45, spur-.85), door-.60); d = np.minimum(d, np.hypot((x-FIRE[0])*.92, z-FIRE[1]-.2)-2.35); return step((.45+wob-d)/.85)*step((PASS_END-.5-x)/2)
def ground_tex(n=2048):
    v, u = np.mgrid[0:n, 0:n].astype(np.float32)/(n-1); x, z = GX0+u*(GX1-GX0), GZ1-v*(GZ1-GZ0); a, b, c, f = smooth(n, 60), smooth(n, 14), smooth(n, 4), smooth(n, 1.1)
    col = np.array([.90, .925, .965], np.float32)*(1+.010*a+.010*b+.016*f)[..., None]
    k = paths_(x, z, .30*a+.20*b+.08*c); mud = np.array([.40, .325, .25], np.float32)*(1+.09*b+.08*c+.10*f)[..., None]; slush = np.array([.70, .69, .69], np.float32)*(1+.04*c+.05*f)[..., None]
    col = mix(col, slush, k*.85); col = mix(col, mud, step((k-.52+.20*b+.14*c+.05*f)/.34)*step(k*5-.6)*.92)      # packed snow at the edges, bare earth where most feet go
    ash = step((1.25+.12*b-np.hypot(x-FIRE[0], z-FIRE[1]))/.6)*.45; save_tex('pass_ground', mix(col, np.array([.23, .20, .18], np.float32)*(1+.1*f)[..., None], ash))
def ground():
    root = empty('snow'); d = .55; nx, nz = int((GX1-GX0)/d), int((GZ1-GZ0)/d); X, Z = np.meshgrid(np.linspace(GX0, GX1, nx+1), np.linspace(GZ0, GZ1, nz+1)); n_ = rough(X*3.1, Z*3.1)*.5+rough(X*1.3+40, Z*1.3)*.5; up = step((X-160)/5)
    low = .16*np.clip((X-158.5)/9, -1, 1)+.045*n_-.07*step((2.6-np.abs(Z-way(X)))/1.6)+.02      # by the towers the snow ends in ragged edges, and the earth of the road shows
    deep = .035+.022*np.clip(n_, -1.5, 1.5)-.028*paths_(X, Z)+np.clip(outside(X, Z)/4, 0, 1)*.10; H = low*(1-up)+deep*up; H = np.where(H > .2, .2+(H-.2)*.4, H)
    edge = np.minimum(np.minimum(X-GX0, GX1-X), np.minimum(Z-GZ0, GZ1-Z)); H = H-.5*step(1-edge/2.5); Y = np.maximum(height(X, Z), 0)+H
    bm = bmesh.new(); g = [[bm.verts.new((X[j, i]-X0, -(Z[j, i]-MZ), float(Y[j, i]))) for i in range(nx+1)] for j in range(nz+1)]; uv_ = bm.loops.layers.uv.new('UVMap'); G_ = height(X, Z)
    for j in range(nz):
        for i in range(nx):
            if X[j, i] < 166 and H[j:j+2, i:i+2].max() < -.02 or outside(X[j, i], Z[j, i]) > 9: continue
            f = bm.faces.new((g[j+1][i], g[j+1][i+1], g[j][i+1], g[j][i])); f.smooth = True
            for l in f.loops: l[uv_].uv = ((l.vert.co.x+X0-GX0)/(GX1-GX0), (l.vert.co.y+GZ1-MZ)/(GZ1-GZ0))
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); part('Drifts', [obj('d', bm, GROUND, 180)], root); return root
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
def log_seat():
    root = empty('log_seat'); g = log((-.98, 0, .235), (.98, 0, .235), .235, LOGD, 16); r = random.Random(2)
    g += [bx((0, .02, .462), (1.80, .27, .02), ENDS, .006)]+[x for s in (1, -1) for x in log((s*.62, -.30, .07), (s*.62, .30, .07), .085, LOG, 8)]+log((.45, .17, .26), (.62, .36, .40), .05, LOGD, 8); part('SeatLog', g, root); return root
def rail_fence():                                          # 2 m from x = 0 to x = 2, and a post to end it
    root = empty('rail_fence'); post_ = lambda x: log((x, 0, -.05), (x, 0, 1.02), .085, LOGD, 9)+[snowy(T3((x, 0, 1.02)), .22, .22, .08, 3, .01)]
    g = post_(0)+log((-.06, .02, .42), (2.06, -.02, .46), .055, LOG, 8)+log((-.06, -.02, .82), (2.06, .02, .79), .055, LOG, 8)+[snowy(T3((1.0, 0, .862)), 1.70, .10, .045, 6, .015)]; part('RailWood', g, root)
    end = empty('rail_post'); part('RailEnd', post_(0), end); return root, end

mountain_tex(); ground_tex(); MOUNT = tex_mat('Mountain', 'mountain.jpg', .95); GROUND = tex_mat('PassGround', 'pass_ground.jpg', .88); TRODDEN = mat('Trodden', (.40, .37, .36), 0, .95)
ROOTS = [mountain(), ground(), stage(), cabin(), *fire_pit(), sign_(), log_seat(), *rail_fence()]
bpy.context.view_layer.update(); ALL = [o for r in ROOTS for o in (r, *r.children_recursive)]
for o in [o for o in S.objects if o not in ALL]: bpy.data.objects.remove(o)
for i in {n.image for q in ALL if q.data for m in q.data.materials for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image}:
    if i.size[0] > 512 and i.name.split('.')[0] not in ('pass_ground', 'mountain'): i.scale(512, 512); i.pack()
print('tris', {o.name: sum(len(p.vertices)-2 for p in o.data.polygons) for o in ALL if o.data})
for o in S.objects: o.select_set(True)
f_ = OUT+r'\assets\models\pass_kit.glb'; bpy.ops.export_scene.gltf(filepath=f_, use_selection=True, export_format='GLB', export_animations=False, export_image_format='JPEG', export_image_quality=82); print('GLB', os.path.getsize(f_)//1024, 'KB')
# ---- pictures: everything where the games put it
w = lambda x, z, y=0: Vector((x-X0, -(z-MZ), y)); PY = CLIMB[2]; R = {r.name: r for r in ROOTS}
def copy_(k, x, z, rot):
    n = empty(k+'_c', None, w(x, z, PY)); n.rotation_euler.z = radians(rot)
    for c in R[k].children: q = c.copy(); S.collection.objects.link(q); q.parent = n
R['house_brass'].location = w(*CABIN, PY); R['fire_pit'].location = R['camp_flame'].location = w(*FIRE, PY); R['brass_sign'].location = w(*SIGN_AT[:2], PY); R['brass_sign'].rotation_euler.z = radians(SIGN_AT[2]); R['snow_stage'].location = (0, 0, -60)
for x, z, t in SEAT_LOGS: copy_('log_seat', x, z, t)
for k in range(4): copy_('rail_fence', RAILS[0]+2*k, RAILS[2], 0); copy_('rail_fence', RAILS[1]-2*k-2, RAILS[2], 0)
for k in ('log_seat', 'rail_fence', 'rail_post'): R[k].location = (0, 0, -60)
l = bpy.data.lights.new('F', 'POINT'); l.energy = 160; l.color = (1, .55, .22); lo = bpy.data.objects.new('F', l); lo.location = w(*FIRE, PY+.9); S.collection.objects.link(lo)
S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True; b_ = S.world.node_tree.nodes['Background'].inputs; b_[0].default_value = (.74, .62, .60, 1); b_[1].default_value = .8
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); return o
l = bpy.data.lights.new('Sun', 'SUN'); l.energy = 3; l.angle = .06; l.color = (1, .84, .66); aim(bpy.data.objects.new('Sun', l), (-9, -5, 6), (0, 0, 0))
S.render.engine = 'CYCLES'; S.view_settings.view_transform = 'AgX'; S.render.resolution_x, S.render.resolution_y = 1100, 620; S.cycles.samples = 24; S.cycles.use_denoising = True
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'
for n, loc, tgt, lens in (('road', w(158, 69.3, 3.4), w(186, 64, 3), 22), ('home', w(186.0, 62, 5.6), w(187.8, 47, 3.7), 24), ('fire', w(181.5, 54.5, 4.6), w(187.5, 46.5, 3.5), 26), ('over', w(165, 84, 24), w(187, 58, 2), 26)):
    c_ = bpy.data.cameras.new(n); c_.lens = lens; c_.clip_end = 500; S.camera = aim(bpy.data.objects.new(n, c_), loc, tgt); S.render.filepath = os.path.join(os.environ.get('NC_OUT', OUT+r'\renders'), 'pass_%s.png' % n); bpy.ops.render.render(write_still=True)
print('ALLDONE'); sys.stdout.flush(); os._exit(0)
