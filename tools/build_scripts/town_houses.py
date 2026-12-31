# More buildings for the town square, dressed like the village: the post office, a three-story tower (their rooms: town_rooms.py), a clock tower, a clock bridge, the shop,
# four double houses and a tall narrow one, a market hall, a clock repair shop with a steeple, the toy repair shop with its clipped bushes, and at the foot of the mountains a castle tower with a sentry's nook and the barrier between two of them.
# blender -b --factory-startup --python town_houses.py -- kit post|tower|clock|bridge|shop|castle|bar|pair1|pair2|pair3|pair4|tall|numbers|market|mender|repair|hedge          -> assets\models\post_office.glb, tower.glb, clock_tower.glb or clock_bridge.glb and their pictures (post_office_*.png ...)
# Built at toy size like the houses in world.py (front faces -Y), then enlarged. Doors are parts of their own, hinged at their own origin.
import sys, os
if 'kit' not in sys.argv: sys.argv.append('kit')
exec(open(r'C:\BlenderAndAI\tools\build_scripts\station.py', encoding='utf8').read().split('\n# ------------------------------------------------ the train.')[0])
FILES = {'post': 'post_office', 'tower': 'tower', 'clock': 'clock_tower', 'bridge': 'clock_bridge', 'shop': 'shop', 'castle': 'castle_tower', 'bar': 'pass_bar', 'pair1': 'pair_house_1', 'pair2': 'pair_house_2', 'pair3': 'pair_house_3', 'pair4': 'pair_house_4', 'tall': 'tall_house', 'numbers': 'house_numbers', 'market': 'market', 'mender': 'clock_shop', 'repair': 'repair_shop', 'hedge': 'clipped_bush'}; WHO = next((k for k in FILES if k in sys.argv), 'post'); FILE = FILES[WHO]; Z0 = .05; g = []
PAPERW = mat('PaperWhite', (.92, .89, .80), 0, .7)

# ------------------------------------------------ what they are made of
def slope(top, a, L, w0, w1, M=Matrix(), sh=(RED, RED2, RED), under=RED2, rim=GOLD):      # shingled roof facing -Y: top = (y, z) of its upper edge, a = steepness, w0 and w1 = width above and below
    d = Vector((0, -cos(a), -sin(a))); n = Vector((0, -sin(a), cos(a))); Q = M @ T3((0, top[0], top[1])) @ Matrix((n.cross(-d), n, -d)).transposed().to_4x4(); wide = lambda z: w0+(w1-w0)*min(1, max(0, -z/L))
    o = [prism([(-w1/2, -L), (w1/2, -L), (max(w0, .004)/2, 0), (-max(w0, .004)/2, 0)], 0, .030, under, 0)]; coarse(True); rows = max(2, round(L/.105))
    for r in range(rows):
        z = -L+.012+r*(L-.09)/max(1, rows-1); wd = wide(z+.05)-.03; n_ = max(1, round(wd/.135)-(r % 2 if w0 == w1 else 0)); w = wd/max(n_+(r % 2 if w0 == w1 else 0), 1); hw = w/2-.003; tp = min(.165, max(.03, -z-.052))
        pts = [(hw*cos(pi+pi*k/8), .0465*sin(pi+pi*k/8)) for k in range(9)]+[(hw, tp), (-hw, tp)]
        for c in range(n_): o.append(xform(prism([(x, q+.045) for x, q in pts], 0, .020, sh[(c*2+r) % len(sh)], .004, 'Z'), T3(((c-(n_-1)/2)*w, .036, z)) @ R3(.09, 4, 'X')))
    coarse(False); return put(o+[box((0, .012, -L-.004), (w1+.02, .052, .022), rim, .006)], Q)
def line(a, b, r, m):                                      # round trim between two points
    a, b = Vector(a), Vector(b); return xform(rod((0, 0, 0), r, (b-a).length, m, seg=16), T3((a+b)/2) @ (b-a).to_track_quat('Z', 'Y').to_matrix().to_4x4())
def gable(hw, y0, y1, eave, a, over, M=Matrix(), wall=CREAM, trim=CREAM, sh=(RED, RED2, RED)):      # roof with its ridge along Y, over a wall that ends in a point
    top = eave+hw*math.tan(a); o = []; k = 0; L = (hw+over)/cos(a); l = y1-y0+.20
    while eave+k*.112 < top-.02: z0 = eave+k*.112; z1 = min(z0+.112, top-.004); p, q = [(top-z)/math.tan(a) for z in (z0, z1)]; o.append(prism([(-p, z0), (p, z0), (q, z1), (-q, z1)], y0, y1, wall, .009)); k += 1
    for s in (1, -1):
        S_ = T3((0, (y0+y1)/2, 0)) @ RZ(s*pi/2); o += slope((0, top+.012), a, L, l, l, S_, sh); n = Vector((0, -sin(a), cos(a))); d = Vector((0, -cos(a), -sin(a)))
        for e in (1, -1): o.append(xform(box((0, 0, 0), (.034, .078, L+.02), trim, .010, 'Z'), S_ @ T3(Vector((e*(l/2+.004), 0, top+.012))+n*.010+d*L/2) @ Matrix((n.cross(-d), n, -d)).transposed().to_4x4()))
    o += [rod((0, (y0+y1)/2, top+.050), .036, l+.05, trim, 'Y', .008, 24)]+[sphere((0, y, top+.050), .044, GOLD, 1, 12) for y in (y0-.145, y1+.145)]
    return put(o, M)
def walls(x0, x1, y0, y1, z0, z1, m, n=6): return [box(((x0+x1)/2, (y0+y1)/2, z0+(z1-z0)*(k+.5)/n), (x1-x0, y1-y0, (z1-z0)/n), m, .011, 'X') for k in range(n)]
def posts(x0, x1, y0, y1, z0, z1, m, r=.040): return [q for x in (x0, x1) for y in (y0, y1) for q in (rod((x, y, (z0+z1)/2), r, z1-z0, m, seg=24), rod((x, y, z0+.03), r+.010, .06, GOLD, seg=20), rod((x, y, z1-.03), r+.010, .04, GOLD, seg=20))]
def belt(x0, x1, y0, y1, z, m=CREAM, h=.06): return [box(((x0+x1)/2, (y0+y1)/2, z+q), (x1-x0+e, y1-y0+e, t), w, .004, 'X') for q, e, t, w in ((0, .030, h, m), (h/2+.005, .036, .012, GOLD), (-h/2-.005, .036, .012, GOLD))]
def star(r, y0, y1, m, n=5, q=.45): return prism([((r if k % 2 == 0 else r*q)*sin(pi*k/n), (r if k % 2 == 0 else r*q)*cos(pi*k/n)) for k in range(2*n)], y0, y1, m, .003)
def heart(r, y0, y1, m): return prism([(r*sin(a)**3, r*(13*cos(a)-5*cos(2*a)-2*cos(3*a)-cos(4*a))/16) for a in [2*pi*j/24 for j in range(24)]], y0, y1, m, .003)
def lamp_(x, y, z): return [box((x, y+.035, z+.075), (.016, .08, .016), GOLD, .003), rod((x, y, z), .026, .075, GLOW, seg=16)]+[xform(lathe('cap', [(1e-4, 0), (.038, 0), (.024, .022), (.008, .040), (1e-4, .042)], INKY, 14), T3((x, y, z+.038))), rod((x, y, z-.043), .032, .012, INKY, seg=16)]
def deck(b, w, z, m): return xform(prism([(-b, b), (b, b), (b-w, b-w), (-b+w, b-w)], -.024, .024, m, .003), T3((0, 0, z)) @ R3(pi/2, 4, 'X'))      # one mitred board of the walk
INKY = mat('LampBlack', (.02, .022, .028), 0, .4)
def clock_face(Y):                                         # on a wall at y = Y: gold hoops (their flat backs stay behind the face), Roman numerals, ten past ten
    f = [disc(.315, Y-.034, Y+.01, RED, .008, 40), ring(.312, .017, Y-.030, GOLD, 40), disc(.270, Y-.047, Y-.02, PAPERW, .006, 40), ring(.262, .006, Y-.042, GOLD, 40)]
    for k in range(12):
        c, u = cos(k*pi/6), sin(k*pi/6)
        f.append(xform(text('XII I II III IV V VI VII VIII IX X XI'.split()[k], .056, BLUE, .010), T3((.211*u, Y-.052, .211*c))))
    hand = lambda l, w_, t, y: xform(prism([(-w_*.6, -.045), (w_*.6, -.045), (w_, l*.62), (0, l), (-w_, l*.62)], y-.008, y, RED2, .002), R3(t*2*pi, 4, 'Y'))
    f += [hand(.105, .017, (10+1/6)/12, Y-.056), hand(.165, .013, 1/6, Y-.066), disc(.022, Y-.086, Y-.040, GOLD, .005, 20)]
    return f
def gear(r, y0, y1, m, n=12, hub=RED):                      # a cog wheel facing -Y, with teeth, a hub and holes
    p = [(rr*cos(2*pi*(k+q)/n), rr*sin(2*pi*(k+q)/n)) for k in range(n) for q, rr in ((-.30, r*.84), (-.17, r), (.17, r), (.30, r*.84))]
    return [prism(p, y0, y1, m, .002), disc(r*.30, y0-.006, y1+.006, hub, .002, 20)]+[xform(disc(r*.13, y0-.002, y1+.002, HOLE, 0, 12), T3((r*.56*cos(pi*k/3), 0, r*.56*sin(pi*k/3)))) for k in range(6)]
def parcel(x, y, z, w, d, h, m, tie=RED, a=0): return put([box((0, 0, h/2), (w, d, h), m, .006), box((0, 0, h/2), (.014, d+.006, h+.006), tie, .002), box((0, 0, h/2), (w+.006, .014, h+.006), tie, .002)]+[xform(sphere((0, 0, 0), .016, tie, .5, 8), T3((s*.017, 0, h+.008))) for s in (1, -1)], T3((x, y, z)) @ RZ(a))
def dove(s=1, m=None):                                     # folded paper, looking along -X
    m = m or PAPERW; o = [prism([(-.10, .01), (-.05, .045), (.03, .02), (.11, .055), (.09, .0), (.0, -.035), (-.05, -.01)], -.008, .008, m, .001)]
    for e in (1, -1): o.append(xform(prism([(-.045, .0), (.035, .0), (.075, .125), (.01, .10)], -.003, .003, m, 0), T3((0, e*.006, .010)) @ R3(-e*.75, 4, 'X')))
    return put(o, Matrix.Scale(s, 4))

root = empty('house_'+WHO); BS_ = r'C:\BlenderAndAI\tools\build_scripts'+'\\'
# ================================================ the post office: a tall hall with an envelope for a face, a wing on either side, and doves in the roof
if WHO == 'post':
    HX, F0, B0, E = .44, -.60, .59, .96; A = radians(47); WX, WF, WB, WE = .90, -.36, .42, .74; WA = radians(41)
    g += [box((0, (F0+B0)/2, Z0/2), (2*HX+.14, B0-F0+.14, Z0), GREY, .014), box((0, (WF+WB)/2, Z0/2-.002), (2*WX+.14, WB-WF+.14, Z0), GREY, .014)]
    g += walls(-WX, WX, WF, WB, Z0, WE, BLUE)+posts(-WX, WX, WF, WB, Z0, WE, RED)+walls(-HX, HX, F0, B0, Z0, E, BLUE, 8)+posts(-HX, HX, F0, B0, Z0, E, RED)
    for s in (1, -1): g += gable((WB-WF)/2, 0, WX-HX+.10, WE, WA, .10, T3((s*(HX-.10), (WF+WB)/2, 0)) @ RZ(-s*pi/2))
    g += gable(HX, F0, B0, E, A, .12); TOP = E+HX*math.tan(A)
    # its face: a letter, sealed with a heart like the one on Post's hat
    LW, LH, LZ = .56, .36, .945; Y = F0-.004
    g += [box((0, Y-.012, LZ), (LW+.05, .030, LH+.05), GOLD, .008), box((0, Y-.022, LZ), (LW, .030, LH), PAPERW, .006)]
    P_ = lambda x, z: (x, Y-.040, LZ+z); g += [line(P_(s*LW/2*.96, -LH/2*.94), P_(s*.05, .0), .0045, OAK) for s in (1, -1)]
    g += [prism([(-LW/2*.97, LZ+LH/2*.96), (LW/2*.97, LZ+LH/2*.96), (.03, LZ-.045), (-.03, LZ-.045)], Y-.056, Y-.034, CREAM, .005), xform(disc(.060, Y-.074, Y-.052, RED, .006, 24), T3((0, 0, LZ-.02))), xform(heart(.036, Y-.084, Y-.070, GOLD), T3((0, 0, LZ-.02)))]
    g += [box((0, Y-.018, .672), (.70, .034, .100), RED, .010), box((0, Y-.020, .727), (.74, .044, .014), GOLD, .003), box((0, Y-.020, .617), (.74, .044, .014), GOLD, .003), xform(text('Post Office', .092, PAPERW, .010), T3((0, Y-.040, .672)))]
    g += door('PostDoor', root, .27, .49, Z0, F0, RED)+[box((0, F0-.13, .020), (.42, .17, .040), GREY, .012), box((0, F0-.23, .010), (.52, .10, .020), GREY, .008)]
    for s in (1, -1): g += lamp_(s*.225, F0-.075, .47)
    g += [box((-.315, F0-.010, .33), (.150, .024, .075), GOLD, .006), box((-.315, F0-.020, .33), (.115, .018, .022), HOLE, .002), xform(text('Letters', .050, PAPERW, .012), T3((-.315, F0-.012, .400))), xform(box((0, 0, 0), (.085, .006, .055), PAPERW, .001), T3((-.315, F0-.045, .338)) @ R3(1.2, 4, 'X'))]
    # a brass post horn on the other side of the door
    hc = Vector((.315, F0-.030, .345)); g += [tube([hc+Vector((.055*cos(t), -.006*t/6, .055*sin(t))) for t in [2*pi*k/20 for k in range(21)]], lambda t: .0095, GOLD, 10), tube([hc+Vector((.050, -.008, -.02)), hc+Vector((.02, -.012, -.075)), hc+Vector((-.045, -.014, -.095))], lambda t: .009+.004*t, GOLD, 10), xform(lathe('bell', [(.012, 0), (.018, .03), (.042, .060), (.036, .060), (.010, .02)], GOLD, 20), T3(hc+Vector((-.040, -.014, -.094))) @ R3(-pi/2-.25, 4, 'Y')), sphere(hc+Vector((0, -.006, .070)), .020, RED, 1, 10)]
    # left wing: a window with flowers; right wing: the parcel counter under a striped awning
    g += put(window(.20, .22, CREAM, RED), T3((-.665, WF, .40))); PX = .665
    g += [box((PX, WF-.010, .435), (.33, .040, .27), PINE, .008), box((PX, WF-.026, .435), (.28, .018, .22), HOLE, .002), box((PX, WF-.030, .515), (.27, .010, .04), GLOW, .002), box((PX, WF-.075, .305), (.36, .16, .026), OAK, .006)]+[box((PX+s*.13, WF-.055, .265), (.026, .09, .06), WALNUT, .005) for s in (1, -1)]
    for k in range(7): g.append(xform(box((0, 0, 0), (.054, .170, .012), RED if k % 2 == 0 else PAPERW, .003), T3((PX+(k-3)*.054, WF-.105, .612)) @ R3(.50, 4, 'X'))); g.append(xform(disc(.027, -.006, .006, RED if k % 2 == 0 else PAPERW, .002, 14), T3((PX+(k-3)*.054, WF-.182, .562))))
    KR = wood('Kraft', (.66, .44, .22), .35)
    g += parcel(PX+.07, WF-.085, .318, .12, .09, .075, KR, RED, .1)+parcel(PX-.08, WF-.08, .318, .09, .08, .055, GREEN, YEL, -.15)
    g += parcel(PX+.05, WF-.21, 0, .20, .16, .14, KR, BLUE, .12)+parcel(PX+.04, WF-.21, .14, .14, .12, .09, YEL, RED, -.2)+parcel(PX-.15, WF-.20, 0, .13, .13, .10, RED, YEL, .3)
    for s in (1, -1): g += put(window(.18, .22, CREAM), T3((s*WX, (WF+WB)/2, .38)) @ RZ(s*pi/2))+put(porthole(.060), T3((s*WX, (WF+WB)/2, .80)) @ RZ(s*pi/2))+put(window(.17, .21, CREAM), T3((s*.665, WB, .38)) @ RZ(pi))
    g += put(window(.20, .24, CREAM), T3((0, B0, .40)) @ RZ(pi))+put(porthole(.085), T3((0, B0, 1.02)) @ RZ(pi))
    # the dovecote: letters that fly live up here
    CY, CZ, c = -.05, TOP+.02, .125; g += [box((0, CY, CZ-.03), (2*c+.06, 2*c+.06, .10), GOLD, .008)]+walls(-c, c, CY-c, CY+c, CZ, CZ+.24, CREAM, 3)+posts(-c, c, CY-c, CY+c, CZ, CZ+.24, BLUE, .018)
    for q in range(4): g += put([disc(.052, -c-.014, -c+.01, BLUE, .004, 24), disc(.038, -c-.018, -c, HOLE, .002, 20), rod((0, -c-.045, -.068), .008, .09, OAK, 'Y', .002, 10)], T3((0, CY, CZ+.13)) @ RZ(q*pi/2))+slope((0, CZ+.24+.155), radians(43), .215, 0, .36, T3((0, CY, 0)) @ RZ(q*pi/2))
    for x, y in ((1, 1), (1, -1), (-1, 1), (-1, -1)): g.append(line((x*.165, CY+y*.165, CZ+.260), (0, CY, CZ+.425), .012, CREAM))
    g += put(dove(.62), T3((.02, CY-c-.060, CZ+.085)) @ RZ(.4))+put(dove(.62), T3((c+.060, CY+.01, CZ+.085)) @ RZ(1.9))
    g += [rod((0, CY, CZ+.50), .009, .16, GOLD, seg=12), sphere((0, CY, CZ+.435), .026, GOLD, 1, 12), box((0, CY, CZ+.52), (.18, .008, .008), GOLD, .001), box((0, CY, CZ+.52), (.008, .18, .008), GOLD, .001)]+put(dove(1.25), T3((0, CY, CZ+.62)))
    part('PostBody', g, root); SHOTS = (('front', (-6.5, -20.5, 6), (0, 0, 4.9)), ('side', (15, -13, 8), (0, 0, 4.7)), ('back', (-12, 17, 8), (0, 0, 4.7)))

# ================================================ the tower: three stories, each a little narrower than the one below, with a walk round the top
if WHO == 'tower':
    (R1, T1), (R2, T2), (R3_, T3_) = (.62, .84), (.54, 1.58), (.46, 2.28)
    g += [box((0, 0, Z0/2), (2*R1+.18, 2*R1+.18, Z0), GREY, .016)]
    g += walls(-R1, R1, -R1, R1, Z0, T1, GREEN, 7)+posts(-R1, R1, -R1, R1, Z0, T1, CREAM, .046)+belt(-R1, R1, -R1, R1, Z0+.055)
    g += walls(-R2, R2, -R2, R2, T1, T2, CREAM, 7)+posts(-R2, R2, -R2, R2, T1+.06, T2-.035, RED, .042)+belt(-R2, R2, -R2, R2, T1+.20, RED, .04)
    g += walls(-R3_, R3_, -R3_, R3_, T2, T3_, BLUE, 6)+posts(-R3_, R3_, -R3_, R3_, T2+.03, T3_, CREAM, .038)+belt(-R3_, R3_, -R3_, R3_, T3_-.045)
    for q in range(4):
        Q = RZ(q*pi/2); a = radians(40); w = R1+.13; L = (w-R2+.01)/cos(a); g += slope((-R2+.01, T1-.02+(w-R2+.01)*math.tan(a)), a, L, 2*R2, 2*w, Q)      # the skirt over the ground floor
        g.append(xform(line((-w-.012, -w-.012, T1+.030), (-R2, -R2, T1+.040+(w-R2)*math.tan(a)), .030, CREAM), Q))
        # the walk: joists, a deck and a rail with gold knobs
        b = R2+.155; g += put([deck(b-.079*k, .076, T2, m_) for k, m_ in enumerate((OAK, PINE, OAK))], Q); g += put([box((x, -R2-.065, T2-.055), (.040, .15, .050), WALNUT, .006) for x in (-.42, -.14, .14, .42)]+[xform(box((0, 0, 0), (.034, .15, .030), WALNUT, .005), T3((x, -R2-.055, T2-.115)) @ R3(-.8, 4, 'X')) for x in (-.42, -.14, .14, .42)], Q)
        g += put([rod((x, -b+.03, T2+.125), .0115, .18, CREAM, seg=10, b=.002) for x in [(k-5)*.11 for k in range(11)]]+[box((0, -b+.03, T2+.220), (2*b-.05, .038, .024), RED, .006, 'X'), box((0, -b+.03, T2+.050), (2*b-.05, .026, .018), RED, .004, 'X')], Q)
        g += put([rod((-b+.03, -b+.03, T2+.135), .026, .24, RED, seg=16), sphere((-b+.03, -b+.03, T2+.280), .036, GOLD, 1, 12)], Q)
        # the roof: flared at the foot, steep above
        lo, hi = radians(33), radians(63); r0, r1 = .64, .40; z1 = T3_-.015+(r0-r1)*math.tan(lo); z2 = z1+r1*math.tan(hi)
        g += slope((-r1, z1), lo, (r0-r1)/cos(lo), 2*r1, 2*r0, Q)+slope((0, z2), hi, r1/cos(hi), 0, 2*r1, Q, rim=RED2)
        g += [xform(line((-r0-.010, -r0-.010, T3_+.026), (-r1-.014, -r1-.014, z1+.044), .028, CREAM), Q), xform(line((-r1-.014, -r1-.014, z1+.044), (0, 0, z2+.075), .028, CREAM), Q), xform(sphere((-r0-.012, -r0-.012, T3_+.008), .032, GOLD, 1, 12), Q)]
        if q: g += put(window(.19, .24, RED), Q @ T3((-.27, -R1, .42)))+put(window(.19, .24, RED), Q @ T3((.27, -R1, .42)))
        if q: g += put(window(.19, .25, GREEN), Q @ T3((-.22, -R2, 1.27)))+put(window(.19, .25, GREEN), Q @ T3((.22, -R2, 1.27)))+put(window(.42, .26, CREAM), Q @ T3((0, -R3_, 1.93)))
    g += [sphere((0, 0, z2+.085), .062, GOLD, 1, 14), rod((0, 0, z2+.22), .011, .32, GOLD, seg=12), sphere((0, 0, z2+.385), .020, GOLD, 1, 10), prism([(0, z2+.36), (.30, z2+.315), (.20, z2+.275), (.30, z2+.225), (0, z2+.20)], -.006, .006, BLUE, .002), xform(star(.036, -.012, .012, YEL), T3((.085, 0, z2+.28)))]
    # front: a door under its own little roof, a gold star between two windows, and a door out to the walk
    g += door('TowerDoor', root, .28, .52, Z0, -R1, RED)+[box((0, -R1-.15, .020), (.50, .20, .040), GREY, .012), box((0, -R1-.27, .010), (.60, .12, .020), GREY, .008)]
    g += gable(.20, -R1-.20, -R1-.05, .655, radians(38), .055, Matrix(), YEL, CREAM, (BLUE, BLUE))+[rod((s*.205, -R1-.20, .345), .021, .62, CREAM, seg=16) for s in (1, -1)]+[sphere((s*.205, -R1-.20, .640), .030, GOLD, 1, 10) for s in (1, -1)]
    for s in (1, -1): g += put(window(.135, .22, RED), T3((s*.430, -R1, .42)))+lamp_(s*.205, -R1-.285, .50)
    for s in (1, -1): g += put(window(.15, .25, GREEN, None), T3((s*.32, -R2, 1.27)))
    g += [xform(o, T3((0, 0, 1.30))) for o in (disc(.150, -R2-.022, -R2+.01, BLUE, .006, 32), ring(.150, .012, -R2-.020, GOLD, 32), star(.140, -R2-.040, -R2-.018, GOLD, 8, .42), star(.085, -R2-.054, -R2-.036, RED, 4, .38), disc(.022, -R2-.066, -R2-.050, GOLD, .004, 16))]
    g += door('TowerWalkDoor', root, .24, .46, T2+.03, -R3_, RED)
    for s in (1, -1): g += put(window(.13, .24, None), T3((s*.30, -R3_, 1.93)))
    part('TowerBody', g, root); SHOTS = (('front', (-8.5, -25, 6.5), (0, 0, 8.0)), ('side', (18, -18, 14), (0, 0, 8.2)), ('top', (-8, -13, 17), (0, 0, 11)))

# ================================================ the clock tower: slimmer and taller than the tower, a bay window, four clock faces, a bell over its pit and a grand front door
if WHO == 'clock':
    (R1, T1), (RB, TB), (R2, T2), (R3_, T3_), (R4, T4) = (.47, .93), (.415, 1.66), (.36, 2.44), (.46, 3.20), (.33, 3.66)      # hall, second floor, shaft, clock, bell
    g += [box((0, 0, Z0/2), (2*R1+.18, 2*R1+.18, Z0), GREY, .016)]
    g += walls(-R1, R1, -R1, R1, Z0, T1, BLUE, 8)+posts(-R1, R1, -R1, R1, Z0, T1, CREAM, .042)+belt(-R1, R1, -R1, R1, Z0+.055)
    g += walls(-RB, RB, -RB, RB, T1, TB, YEL, 7)+posts(-RB, RB, -RB, RB, T1+.06, TB, CREAM, .040)+belt(-RB, RB, -RB, RB, T1+.215, CREAM, .04)
    g += [box((0, 0, TB+.012), (2*RB+.15, 2*RB+.15, .050), CREAM, .010), box((0, 0, TB-.022), (2*RB+.10, 2*RB+.10, .022), GOLD, .006), box((0, 0, TB+.045), (2*RB+.05, 2*RB+.05, .022), RED, .006)]
    g += walls(-R2, R2, -R2, R2, TB, T2, CREAM, 7)+posts(-R2, R2, -R2, R2, TB+.05, T2-.02, RED, .038)
    PIT, PZ = .215, T3_-2*(T3_-T2)/7; g += walls(-R3_, R3_, -R3_, R3_, T2, PZ, GREEN, 5)      # the top two boards stand round the bell's pit
    def frame(o_, i_, z0, z1, m, b=.006): return [box((0, s*(o_+i_)/2, (z0+z1)/2), (2*o_, o_-i_, z1-z0), m, b, 'X') for s in (1, -1)]+[box((s*(o_+i_)/2, 0, (z0+z1)/2), (o_-i_, 2*i_, z1-z0), m, b, 'Y') for s in (1, -1)]      # a square with a square hole
    g += [o for k in (0, 1) for o in frame(R3_, PIT, PZ+k*(T3_-PZ)/2, PZ+(k+1)*(T3_-PZ)/2, GREEN, .011)]+posts(-R3_, R3_, -R3_, R3_, T2, T3_, CREAM, .040)+belt(-R3_, R3_, -R3_, R3_, T2+.01, RED, .05)
    g += frame(R3_+.08, PIT, T3_-.013, T3_+.037, CREAM, .010)+frame(R3_+.055, PIT, T3_-.033, T3_-.011, GOLD)+frame(R3_+.03, PIT, T3_+.034, T3_+.056, RED)
    g += frame(PIT+.006, PIT-.012, PZ, T3_+.050, WALNUT, .003)+frame(PIT+.030, PIT-.016, T3_+.050, T3_+.074, GOLD)+[box((0, 0, PZ+.004), (2*PIT, 2*PIT, .008), HOLE, 0)]      # its lining, rim and dark floor
    g += posts(-R4, R4, -R4, R4, T3_+.05, T4, CREAM, .034)+[box((0, 0, T4), (2*R4+.12, 2*R4+.12, .05), CREAM, .008)]
    for q in range(4):
        Q = RZ(q*pi/2); a = radians(40); w = R1+.13; g += slope((-RB+.01, T1-.02+(w-RB+.01)*math.tan(a)), a, (w-RB+.01)/cos(a), 2*RB, 2*w, Q)      # the skirt over the hall
        g.append(xform(line((-w-.012, -w-.012, T1+.030), (-RB, -RB, T1+.040+(w-RB)*math.tan(a)), .028, CREAM), Q))
        g += put([xform(box((0, 0, 0), (.044, .20, .036), WALNUT, .006), T3((x, -R2-.045, T2-.085)) @ R3(-.85, 4, 'X')) for x in (-.24, 0, .24)], Q)      # braces under the clock
        g += put(window(.17, .27, GREEN), Q @ T3((0, -R2, (TB+T2)/2+.02)))
        if q > 1: g += put(window(.17, .26, RED), Q @ T3((-.20, -R1, .45)))+put(window(.17, .26, RED), Q @ T3((.20, -R1, .45)))
        g += put(clock_face(-R3_), Q @ T3((0, 0, (T2+T3_)/2+.005)))+put([xform(star(.036, -R3_-.022, -R3_, GOLD), T3((x, 0, z))) for x in (-.335, .335) for z in (T2+.115, T3_-.10)], Q)
        # the bell's rail and the roof over it
        g += put([rod((x, -R4, T3_+.10), .010, .09, RED, seg=10, b=.002) for x in (-.21, -.105, 0, .105, .21)]+[box((0, -R4, T3_+.150), (2*R4, .030, .020), GOLD, .005, 'X')], Q)
        lo, hi = radians(33), radians(63); r0, r1 = .50, .32; z1 = T4+.005+(r0-r1)*math.tan(lo); z2 = z1+r1*math.tan(hi)
        g += slope((-r1, z1), lo, (r0-r1)/cos(lo), 2*r1, 2*r0, Q)+slope((0, z2), hi, r1/cos(hi), 0, 2*r1, Q, rim=RED2)
        g += [xform(line((-r0-.010, -r0-.010, T4+.046), (-r1-.014, -r1-.014, z1+.044), .025, CREAM), Q), xform(line((-r1-.014, -r1-.014, z1+.044), (0, 0, z2+.075), .025, CREAM), Q), xform(sphere((-r0-.012, -r0-.012, T4+.028), .030, GOLD, 1, 12), Q)]
    B = T3_+.150; g += [xform(lathe('bell', [(.150, 0), (.158, .012), (.128, .045), (.100, .100), (.090, .145), (.055, .178), (1e-4, .186), (1e-4, .150), (.080, .100), (.125, .020), (.150, 0)], GOLD, 28), T3((0, 0, B))), sphere((0, 0, B+.012), .034, OAK, 1, 12), box((0, 0, B+.212), (2*R4, .050, .044), WALNUT, .008), *[box((s*R4, 0, B+.212), (.044, 2*R4, .044), WALNUT, .008, 'Y') for s in (1, -1)], rod((0, 0, B+.185), .016, .04, GOLD, seg=12)]
    g += [sphere((0, 0, z2+.085), .056, GOLD, 1, 14), rod((0, 0, z2+.17), .011, .16, GOLD, seg=12), xform(star(.105, -.014, .014, GOLD), T3((0, 0, z2+.31))), xform(star(.055, -.022, .022, RED), T3((0, 0, z2+.31)))]
    # the bay window on the side by the road: three sides of an octagon whose middle (0, BC) is inside the wall, under a little roof; one window above it
    Q, AP, BC, t8 = RZ(pi/2), .41, -(R1-.28), math.tan(pi/8); M8 = lambda k: Q @ T3((0, BC, 0)) @ RZ(k*pi/4)
    def oct_(ap, z0, z1, m, b=.005): return xform(prism([(ap/cos(pi/8)*cos(pi/8+k*pi/4), ap/cos(pi/8)*sin(pi/8+k*pi/4)) for k in range(8)], -z1, -z0, m, b), Q @ T3((0, BC, 0)) @ R3(-pi/2, 4, 'X'))
    g += [oct_(AP-.075, .150, .185, WALNUT), oct_(AP-.040, .180, .215, OAK), oct_(AP, .210, .745, BLUE), oct_(AP+.018, .205, .235, CREAM), oct_(AP+.026, .300, .322, CREAM), oct_(AP+.020, .322, .330, GOLD, .002), oct_(AP+.018, .690, .735, CREAM), oct_(AP+.026, .683, .691, GOLD, .002)]
    a = radians(34); z1 = .748; TOPB = z1+.19*math.tan(a)
    for k in (-1, 0, 1):
        g += put(window(.24 if k == 0 else .115, .29, None), M8(k) @ T3((0 if k == 0 else -k*.078, -AP, .505)))
        w1 = 2*.47*t8; cut = .3*w1 if k else 0; g += slope((-.28, TOPB), a, .19/cos(a), 2*.28*t8-cut, w1-cut, M8(k) @ T3((-k*cut/2, 0, 0)))      # the sides end inside the wall
    for s in (1, -1):
        c8 = lambda ap, z: (s*ap*t8, -ap, z); g += [xform(line(c8(AP+.004, .325), c8(AP+.004, .69), .017, CREAM), M8(0)), xform(line(c8(.478, z1+.030), c8(.28, TOPB+.050), .017, CREAM), M8(0)), xform(sphere(c8(.480, z1+.020), .021, GOLD, 1, 10), M8(0))]
    g += put(window(.21, .30, RED), Q @ T3((0, -RB, 1.40)))
    # the front door: white columns, an arch of twelve blocks like the hours, a small clock in a sun on top, lamps, two steps
    F = -R1; AZ = .42; g += door('ClockDoor', root, .28, .52, Z0, F, RED, True)+[box((0, F-.15, .020), (.74, .20, .040), GREY, .012), box((0, F-.27, .010), (.86, .12, .020), GREY, .008)]
    g += [prism([(rr*cos(t), AZ+rr*sin(t)) for rr, t in ((.186, a0), (.276, a0), (.276, (a0+a1)/2), (.276, a1), (.186, a1), (.186, (a0+a1)/2))], F-.085, F+.01, (CREAM, YEL)[k % 2], .006) for k in range(12) for a0, a1 in ((pi*k/12+.012, pi*(k+1)/12-.012),)]
    g += [tube([(.284*cos(pi*k/24), F-.070, AZ+.284*sin(pi*k/24)) for k in range(25)], lambda t: .013, GOLD, 10)]
    for s in (1, -1):
        X = s*.231; h0, h1 = .110, AZ-.040; g += [box((X, F-.050, .075), (.105, .115, .070), CREAM, .008), box((X, F-.050, .113), (.115, .125, .012), GOLD, .004), rod((X, F-.050, (h0+h1)/2), .038, h1-h0, PAPERW, seg=24), box((X, F-.050, AZ-.024), (.115, .125, .032), GOLD, .008)]
        g += [box((s*.375, F-.022, .455), (.030, .05, .05), GOLD, .005)]+lamp_(s*.375, F-.085, .385)
    tiny = lambda l, w_, t, y: xform(prism([(-w_, -.008), (w_, -.008), (0, l)], y-.003, y, RED2, 0), R3(t*2*pi, 4, 'Y'))
    g += [xform(o, T3((0, 0, AZ+.300))) for o in [xform(prism([(-.014, .078), (.014, .078), (0, .122)], F-.105, F-.085, GOLD, .002), R3(k*pi/6, 4, 'Y')) for k in range(12)]
        +[disc(.086, F-.112, F-.05, GOLD, .006, 40), ring(.080, .009, F-.112, GOLD, 40), disc(.074, F-.120, F-.09, PAPERW, .003, 40), tiny(.032, .0065, (10+1/6)/12, F-.124), tiny(.050, .005, 1/6, F-.128), disc(.008, F-.134, F-.110, GOLD, .002, 16)]
        +[xform(box((0, F-.121, .061), (.007 if k % 3 else .010, .006, .012 if k % 3 else .018), BLUE, 0), R3(k*pi/6, 4, 'Y')) for k in range(12)]]
    part('ClockBody', g, root); SHOTS = (('front', (-9.5, -31, 8), (0, 0, 11.2)), ('side', (24, -19, 12), (0, 0, 11.2)), ('door', (-1.2, -7.6, 2.4), (0, -2.3, 2.0)), ('bay', (12, -5, 5.5), (2, 0, 4.4)), ('top', (-4.2, -6.5, 20.2), (0, 0, 16.7)))

# ================================================ the clock bridge: clockwork. Cogs in the railings, twelve numbered lamp posts, twelve blocks round the arch for the train, and a
# clock over the road. It runs along X; its shape comes from layout.py (the cobbles are laid by the games, the lamps are the village's own)
if WHO == 'bridge':
    import json
    B_ = json.load(open(OUT+r'\assets\village.json'))['bridge']; U = 1/(K*UP); PR = [((x-B_['x'])*U, y*U) for x, y in B_['prof']]; HX, HW = B_['half']*U, B_['hw']*U; D = max(z for x, z in PR); W0, W1 = HW, HW+.065
    def hz(x):
        i = min(len(PR)-2, max(0, int((x-PR[0][0])/(PR[1][0]-PR[0][0])))); (a, p), (b, q) = PR[i:i+2]; return p+(q-p)*(x-a)/(b-a)
    def strip(x0, x1, lo, hi, y0, y1, m, b=.003):          # a band that follows the road, lo to hi above it
        xs = [x0]+[x for x, z in PR if x0+.01 < x < x1-.01]+[x1]; return prism([(x, hz(x)+lo) for x in xs]+[(x, hz(x)+hi) for x in xs[::-1]], y0, y1, m, b)
    AX, AZ, AH = .54, .48, .45; bow = lambda e, u, t: ((AX+e)*cos(t), AZ+(AH+u)*sin(t))      # the opening for the train
    g.append(prism([(x, z-.004) for x, z in PR]+[(HX, -.01), (AX, -.01)]+[bow(0, 0, pi*k/24) for k in range(25)]+[(-AX, -.01), (-HX, -.01)], -W1, W1, GREY, 0))
    for s in (1, -1):
        Y = -W1; M = Matrix() if s == 1 else RZ(pi)
        for r_ in range(8):                                # toy blocks
            for c in range(-13, 14):
                x = c*.28+(.14 if r_ % 2 else 0); z0, z1 = r_*.12, r_*.12+.12
                if min(hz(max(-HX, x-.14)), hz(min(HX, x+.14))) < z1+.01 or abs(x) > HX-.14 or abs(x)-.14 < AX+.10 and (z0 < AZ or ((abs(x)-.14)/(AX+.10))**2+((z0-AZ)/(AH+.05))**2 < 1): continue
                g += put([box((x, Y-.006, (z0+z1)/2), (.272, .024, .112), (CREAM, GREY, BLUE)[(c*2+r_) % 3], .008)], M)
        for k in range(12):                                # twelve blocks round the opening, like the tower's door
            t0, t1 = pi*k/12+.012, pi*(k+1)/12-.012; tm = (t0+t1)/2; g += put([prism([bow(0, 0, t0), bow(.10, .046, t0), bow(.10, .046, tm), bow(.10, .046, t1), bow(0, 0, t1), bow(0, 0, tm)], Y-.040, Y+.01, (CREAM, YEL)[k % 2], .005)], M)
        g += put([box((q*(AX+.05), Y-.015, AZ/2), (.10, .05, AZ), CREAM, .008) for q in (1, -1)]+[box((q*(AX+.05), Y-.020, AZ-.012), (.13, .07, .03), GOLD, .006) for q in (1, -1)], M)
        for x, z, r1, m in ((-1.02, .36, .20, GOLD), (-1.355, .235, .15, RED), (1.02, .36, .20, GOLD), (1.355, .235, .15, RED)): g += put(gear(r1, Y-.050, Y-.012, m, 14, BLUE if m is GOLD else GOLD), M @ T3((x, 0, z)))
        g += put([strip(-HX, HX, -.005, .030, -W1-.012, -W0, CREAM), strip(-HX, HX, -.030, -.005, -W1-.020, -W1+.01, GOLD, .002)], M)      # the kerb of the road
        n = 10; st = 2*HX/n
        for k in range(n+1):                               # posts: every other one carries a lamp and its hour
            x = -HX+k*st; z = hz(x); lamp = k % 2 == 0; w = .100 if lamp else .070; x = max(-HX+w/2, min(HX-w/2, x)); g += put([box((x, -(W0+W1)/2, z+.105), (w, .075, .212), CREAM if lamp else RED, .006), box((x, -(W0+W1)/2, z+.205), (w+.022, .097, .016), GOLD, .004)], M)
            if lamp: g += put([box((x, -(W0+W1)/2, z+.236), (.084, .070, .048), RED, .006), box((x, -(W0+W1)/2, z+.262), (.092, .078, .012), GOLD, .004), rod((x, -(W0+W1)/2, z+.274), .044, .016, CREAM, seg=24), rod((x, -(W0+W1)/2, z+.286), .0395, .012, GOLD, seg=24)]+[box((x, -W0+.008, z+.125), (.082, .010, .070), BLUE, .003)]+[xform(text('I II III IV V VI VII VIII IX X XI XII'.split()[5-k//2+(6 if s == 1 else 0)], .050, PAPERW, .006), T3((x, -W0+.0150, z+.125)) @ RZ(pi))], M)
            else: g += put([sphere((x, -(W0+W1)/2, z+.240), .032, GOLD, 1, 12)], M)
        for k in range(n):                                 # between them: a rail, bars and a cog
            x0, x1 = -HX+k*st+.045, -HX+(k+1)*st-.045; xm = (x0+x1)/2; g += put([strip(x0, x1, .165, .190, -(W0+W1)/2-.020, -(W0+W1)/2+.020, RED)], M)
            g += put(gear(.070, -(W0+W1)/2-.012, -(W0+W1)/2+.012, GOLD, 12), M @ T3((xm, 0, hz(xm)+.097)))
            for q in (-.26, -.18, -.10, .10, .18, .26): x = xm+q; g += put([rod((x, -(W0+W1)/2, hz(x)+.097), .0095, .150, CREAM, seg=10, b=.002)], M)
    # over the road, in the middle: two pillars, an arch of twelve blocks, and a clock house with a face on either side
    Q = RZ(pi/2); PY, Z1, R0, RO = W1+.035, D+.72, .400, .520
    for s in (1, -1):
        g += [box((0, s*PY, D-.10), (.22, .15, .34), CREAM, .010), box((0, s*PY, D+.075), (.20, .16, .030), GOLD, .006), box((0, s*PY, D+.045), (.23, .18, .03), CREAM, .006), rod((0, s*PY, (D+.09+Z1)/2), .058, Z1-D-.09, PAPERW, seg=24), box((0, s*PY, Z1-.015), (.17, .15, .040), GOLD, .008)]
    ar = []
    for k in range(12):
        t0, t1 = pi*k/12+.012, pi*(k+1)/12-.012; tm = (t0+t1)/2; ar.append(prism([(r_*cos(t), Z1+r_*sin(t)) for r_, t in ((R0, t0), (RO, t0), (RO, tm), (RO, t1), (R0, t1), (R0, tm))], -.055, .055, (CREAM, YEL)[k % 2], .006))
    ar += [tube([((RO+.008)*cos(pi*k/24), y, Z1+(RO+.008)*sin(pi*k/24)) for k in range(25)], lambda t: .014, GOLD, 10) for y in (-.05, .05)]
    for q in (1, -1): ar += put(gear(.15, -.030, .030, GOLD, 14), T3((q*.40, 0, Z1+.50)))+put(gear(.095, -.026, .026, RED, 11, GOLD), T3((q*.605, 0, Z1+.375)))      # the works, on either shoulder
    CZ, h_ = Z1+.74, .27; ar += walls(-h_, h_, -.12, .12, CZ-h_-.03, CZ+h_, GREEN, 5)+posts(-h_, h_, -.12, .12, CZ-h_-.03, CZ+h_, CREAM, .026)+[box((0, 0, CZ-h_-.045), (2*h_+.12, .34, .035), RED, .006), box((0, 0, CZ-h_-.068), (2*h_+.09, .31, .018), GOLD, .004)]
    face = put(clock_face(0), Matrix.Scale(.78, 4)); ar += put(face, T3((0, -.12, CZ))); face = put(clock_face(0), Matrix.Scale(.78, 4)); ar += put(face, RZ(pi) @ T3((0, -.12, CZ)))
    ar += gable(h_, -.12, .12, CZ+h_, radians(42), .09, Matrix(), GREEN)
    top = CZ+h_+h_*math.tan(radians(42)); ar += [rod((0, 0, top+.13), .010, .14, GOLD, seg=12), xform(star(.085, -.012, .012, GOLD), T3((0, 0, top+.26))), xform(star(.045, -.019, .019, RED), T3((0, 0, top+.26)))]
    g += put(ar, Q)
    part('BridgeBody', g, root); SHOTS = (('side', (-16, -30, 15), (0, 0, 4.6)), ('front', (-15.5, 0, 6.3), (0, 0, 8.4)), ('deck', (-9, .7, 7.0), (0, -.8, 6.4)), ('arch', (-8, -12, 8), (0, 0, 9)))

# ================================================ the shop: dark green and gold below, with two show windows and a striped awning; cream above, under a steep roof with a gold crest
if WHO == 'shop':
    HX, F0, B0, E1, E2 = .58, -.50, .50, .80, 1.24; Y = F0
    g += [box((0, 0, Z0/2), (2*HX+.16, B0-F0+.16, Z0), GREY, .014)]+walls(-HX, HX, F0, B0, Z0, E1, GREEN, 6)+walls(-HX+.03, HX-.03, F0+.03, B0-.03, E1, E2, CREAM, 4)
    g += posts(-HX, HX, F0, B0, Z0, E1, CREAM)+posts(-HX+.03, HX-.03, F0+.03, B0-.03, E1+.03, E2, GREEN, .034)+belt(-HX, HX, F0, B0, E1, CREAM, .05)+belt(-HX+.03, HX-.03, F0+.03, B0-.03, E2, CREAM, .05)
    # the steep roof, flat on top, with a rail of gold points round it
    a = radians(62); IN = .26; L = IN/cos(a)
    for q in range(4):
        hw, dp = (HX, -F0) if q % 2 == 0 else (-F0, HX); Q = RZ(q*pi/2); wx, wy = hw+.07, dp+.07; g += slope((-wy+IN, E2+.03+IN*math.tan(a)), a, L, 2*(wx-IN), 2*wx, Q); g.append(xform(line((-wx, -wy, E2+.045), (-wx+IN, -wy+IN, E2+.045+IN*math.tan(a)), .022, CREAM), Q))
    RT = E2+.03+IN*math.tan(a); tx, ty = HX+.07-IN, -F0+.07-IN; g += [box((0, 0, RT), (2*tx+.05, 2*ty+.05, .05), CREAM, .010), box((0, 0, RT+.03), (2*tx+.02, 2*ty+.02, .014), GOLD, .003)]
    for k in range(9): g += [q_ for s in (1, -1) for q_ in (rod((-tx+2*tx*k/8, s*ty, RT+.075), .007, .09, GOLD, seg=8, b=0), sphere((-tx+2*tx*k/8, s*ty, RT+.13), .017, GOLD, 1.3, 8))]
    for k in range(1, 7): g += [q_ for s in (1, -1) for q_ in (rod((s*tx, -ty+2*ty*k/7, RT+.075), .007, .09, GOLD, seg=8, b=0), sphere((s*tx, -ty+2*ty*k/7, RT+.13), .017, GOLD, 1.3, 8))]
    # on the roof: a present as big as a wardrobe
    g += parcel(0, 0, RT+.03, .30, .30, .26, BLUE, YEL)+[xform(tube([(s*.14*sin(pi*k/12)*(1+.25*cos(pi*k/12)), 0, .10*sin(pi*k/6+.35)*(k/12)**.6+.02) for k in range(13)], lambda t: .015, YEL, 10), T3((0, 0, RT+.30))) for s in (1, -1)]
    # a round window in a gable of its own, looking out of the roof
    g += [box((0, Y+.07, E2+.24), (.31, .26, .34), CREAM, .010)]+put(gable(.155, -.13, .10, 0, radians(38), .05), T3((0, Y+.07, E2+.40)))+put(porthole(.085), T3((0, Y-.06, E2+.27)))
    for x in (-.36, 0, .36): g += put(window(.17, .22, CREAM, GREEN if x else RED), T3((x, Y+.03, 1.04)))
    # the name, on a long board over the whole front
    g += [box((0, Y-.022, .735), (2*HX-.02, .040, .120), RED, .010)]+[box((0, Y-.024, z), (2*HX+.02, .052, .014), GOLD, .003) for z in (.798, .672)]+[xform(text('Keepsakes', .115, PAPERW, .012), T3((0, Y-.047, .735)))]+[xform(star(.034, Y-.056, Y-.040, GOLD), T3((s*.42, 0, .735))) for s in (1, -1)]
    # the door between the show windows
    g += door('ShopDoor', root, .27, .49, Z0, Y, RED, True)+[box((0, Y-.13, .020), (.42, .17, .040), GREY, .012), box((0, Y-.23, .010), (.52, .10, .020), GREY, .008)]
    for s in (1, -1): g += lamp_(s*.185, Y-.075, .52)
    # the show windows: a lit box with things for sale on two shelves
    for s in (1, -1):
        X, W_, D_ = s*.385, .31, .13; g += [box((X, Y-D_/2, .115), (W_, D_, .13), CREAM, .008), box((X, Y-D_-.004, .115), (W_-.06, .010, .070), RED, .004), box((X, Y-.004, .37), (W_-.02, .014, .38), GLOW, 0), box((X, Y-D_/2, .185), (W_+.02, D_+.02, .018), GOLD, .004), box((X, Y-D_/2, .570), (W_+.02, D_+.02, .030), CREAM, .006), box((X, Y-.042, .385), (W_-.03, .066, .012), OAK, .002)]
        g += [box((X+u*(W_/2-.011), Y-D_+.012, .38), (.022, .022, .37), GOLD, .003) for u in (1, -1)]+[box((X, Y-D_+.012, .385), (W_, .012, .010), GOLD, .001), box((X, Y-D_+.012, .38), (.010, .012, .37), GOLD, .001)]
        z0, z1, y_ = .194, .391, Y-.055
        if s < 0:                                          # left: a drum, a hat, a wooden ball and a bell
            g += [rod((X-.08, y_, z0+.045), .042, .085, RED, seg=20), rod((X-.08, y_, z0+.006), .046, .012, GOLD, seg=20), rod((X-.08, y_, z0+.088), .046, .012, GOLD, seg=20), sphere((X+.075, y_-.01, z0+.045), .045, BLUE, 1, 16), xform(disc(.024, -.050, -.03, YEL, .002, 16), T3((X+.075, y_-.005, z0+.045)))]
            g += [rod((X+.075, Y-.045, z1+.045), .030, .080, INKY, seg=18), rod((X+.075, Y-.045, z1+.006), .046, .010, INKY, seg=18), rod((X+.075, Y-.045, z1+.020), .032, .014, RED, seg=18)]+[xform(lathe('bell', [(1e-4, .085), (.018, .080), (.026, .045), (.044, .010), (.044, 0), (1e-4, .004)], GOLD, 18), T3((X-.075, Y-.045, z1)))]
        else:                                              # right: presents, a top and a small bear of a star
            g += parcel(X-.075, y_, z0, .10, .08, .075, YEL, RED, .15)+parcel(X-.070, y_, z0+.075, .065, .055, .045, BLUE, YEL, -.2)+[xform(lathe('top', [(1e-4, 0), (.014, .02), (.050, .055), (.046, .070), (.012, .082), (.008, .115), (1e-4, .115)], RED, 20), T3((X+.075, y_-.005, z0))), rod((X+.075, y_-.005, z0+.060), .051, .010, YEL, seg=20)]
            g += parcel(X+.075, Y-.045, z1, .075, .060, .060, RED, PAPERW, .1)+[xform(star(.055, -.010, .010, GOLD), T3((X-.075, Y-.045, z1+.050)))]
        for k in range(7): x = X+(k-3)*.050; m = RED if k % 2 == 0 else PAPERW; g += [xform(box((0, 0, 0), (.050, .200, .012), m, .003), T3((x, Y-.110, .625)) @ R3(.42, 4, 'X')), xform(disc(.025, -.006, .006, m, .002, 14), T3((x, Y-.200, .578)))]
    # sides and back
    for s in (1, -1):
        for y in (-.22, .22): g += put(window(.18, .24, CREAM), T3((s*HX, y, .42)) @ RZ(s*pi/2))+put(window(.15, .20, GREEN), T3((s*(HX-.03), y, 1.04)) @ RZ(s*pi/2))
    for x in (-.30, .30): g += put(window(.18, .24, CREAM), T3((x, B0, .42)) @ RZ(pi))+put(window(.15, .20, GREEN), T3((x, B0-.03, 1.04)) @ RZ(pi))
    part('ShopBody', g, root); SHOTS = (('front', (-6.0, -20.5, 6), (0, 0, 5.0)), ('side', (15, -13, 9), (0, 0, 4.9)), ('door', (-1.0, -8.6, 2.6), (0, -2.4, 2.1)))

# ================================================ the castle tower: courses of wooden blocks, battlements, a turret with a flag, a long banner, and at the bottom a nook where a sentry stands
if WHO == 'castle':
    STONE1, STONE2, STONE3 = wood('BlockPale', (.74, .67, .55), .3), wood('BlockGrey', (.50, .49, .47), .3), wood('BlockWarm', (.62, .50, .37), .3); random.seed(5)
    def wedge(r0, r1, t0, t1, z0, z1, m): n = 3; return xform(prism([(r1*cos(t0+(t1-t0)*k/n), r1*sin(t0+(t1-t0)*k/n)) for k in range(n+1)]+[(r0*cos(t1-(t1-t0)*k/n), r0*sin(t1-(t1-t0)*k/n)) for k in range(n+1)], -z1, -z0, m, .007), R3(-pi/2, 4, 'X'))      # a block of a round wall
    def drum(R, z0, z1, rows, n, ms, skip=0, below=0):     # skip = half the angle left open in front, up to the height below
        o = []; h = (z1-z0)/rows; st = 2*pi/n
        for j in range(rows):
            za, zb = z0+j*h, z0+(j+1)*h; o_ = zb <= below+1e-6
            for k in range(n):
                a_ = st*(k+(j % 2)/2); b__ = a_+st; f = 1.5*pi; spans = [(a_, b__)]
                if o_: spans = [s for a0, b0 in spans for s in ((a0, min(b0, f-skip)), (max(a0, f+skip), b0)) if s[1]-s[0] > .05] if a_ < f+skip and b__ > f-skip else spans
                m = random.choice(ms); o += [wedge(R-.16, R+random.uniform(-.004, .006), a0+.006/R, b0-.006/R, za+.004, zb-.004, m) for a0, b0 in spans]
        return o
    hoop = lambda R, z, h, m: rod((0, 0, z), R, h, m, seg=48, b=.006); R, T = .54, 1.72; MS = (STONE1, STONE1, STONE2, STONE3)
    g += [hoop(R+.10, Z0/2, Z0, GREY)]+drum(R, Z0, T, 12, 12, MS, .42, Z0+(T-Z0)*4/12)+[rod((0, 0, (T+.66)/2), R-.10, T-.66, HOLE, seg=24, b=0)]+[wedge(R-.20, R-.12, 1.5*pi+.42+(2*pi-.84)*k/10, 1.5*pi+.42+(2*pi-.84)*(k+1)/10, Z0, .70, HOLE) for k in range(10)]
    # the nook: walls of planks, a floor, a lantern overhead
    g += [box((0, .02, .34), (.62, .03, .60), OAK, 0), box((0, -.25, Z0+.004), (.44, .52, .016), RED, .002), box((0, -.25, .645), (.50, .50, .02), WALNUT, 0)]+[box((s*.225, -.22, .34), (.02, .50, .60), OAK, 0) for s in (1, -1)]+[box((x, .0, .34), (.085, .014, .58), PINE, .003) for x in (-.18, -.09, 0, .09, .18)]
    g += [rod((0, -.24, .60), .006, .10, GOLD, seg=8), rod((0, -.24, .530), .030, .060, GLOW, seg=14), rod((0, -.24, .564), .038, .014, INKY, seg=14), rod((0, -.24, .496), .036, .012, INKY, seg=14)]
    # the arch in front of it, in cream and gold
    w_, W_, AZ, TZ_ = .180, .285, .40, .69; FY = -R-.045; ar = [(-W_, Z0), (-w_, Z0), (-w_, AZ)]+[(w_*cos(pi-pi*k/16), AZ+w_*sin(pi-pi*k/16)) for k in range(1, 16)]+[(w_, AZ), (w_, Z0), (W_, Z0), (W_, TZ_), (-W_, TZ_)]
    g += [prism(ar, FY, FY+.17, CREAM, .006)]+[xform(prism([(r_*cos(t), r_*sin(t)) for r_, t in ((w_+.004, t0), (w_+.060, t0), (w_+.060, t1), (w_+.004, t1))], FY-.018, FY+.01, RED if k % 2 == 0 else YEL, .003), T3((0, 0, AZ))) for k in range(9) for t0, t1 in [(pi*k/9+.02, pi*(k+1)/9-.02)]]
    g += [box((0, FY+.07, TZ_+.015), (2*W_+.06, .25, .045), RED, .008), box((0, FY+.07, TZ_+.043), (2*W_+.08, .27, .014), GOLD, .003)]+[q_ for s in (1, -1) for q_ in (box((s*(W_+w_)/2, FY-.008, Z0+.03), (W_-w_+.02, .05, .06), GOLD, .004), box((s*(W_+w_)/2, FY-.008, AZ-.01), (W_-w_+.02, .05, .03), GOLD, .004))]
    # a long banner over the arch, checkered in red and blue, with a clock at its top and three points at the bottom
    BW, BT, BB, by = .165, 1.510, .815, -R-.030; nc, nr = 4, 15; cw, ch = 2*BW/nc, (BT-BB)/nr
    g += [box((-BW+cw*(c+.5), by, BT-ch*(k+.5)), (cw+.0005, .014, ch+.0005), RED if (c+k) % 2 else BLUE, 0) for c in range(nc) for k in range(nr)]
    g += [prism([(-BW+cw*c, BB+.0005), (-BW+cw*(c+1), BB+.0005), (-BW+cw*(c+.5), BB-.055)], by-.007, by+.007, RED if (c+nr) % 2 else BLUE, 0) for c in range(nc)]+[sphere((-BW+cw*(c+.5), by, BB-.058), .009, GOLD, 1, 8) for c in range(nc)]
    g += [box((s*(BW+.004), by-.001, (BT+BB)/2), (.012, .020, BT-BB+.004), GOLD, .002) for s in (1, -1)]+[rod((0, by-.004, BT+.008), .014, 2*BW+.09, GOLD, 'X', .002, 14)]+[sphere((s*(BW+.050), by-.004, BT+.008), .022, GOLD, 1, 12) for s in (1, -1)]+[box((s*BW*.8, -R-.005, BT+.008), (.016, .06, .016), GOLD, 0) for s in (1, -1)]
    g += put(clock_face(0), T3((0, by-.006, BT-.165)) @ Matrix.Diagonal((.44, .62, .44, 1)))
    # narrow lit windows, one above the other on every side
    slit = lambda M: put([xform(arch(.115, .27, -.022, .05, CREAM, .006), T3((0, 0, -.135))), xform(arch(.062, .20, -.030, .0, GLOW, 0), T3((0, 0, -.105))), box((0, -.034, 0), (.062, .010, .010), PINE, 0)], M)
    for q in range(1, 4): g += slit(RZ(q*pi/2) @ T3((0, -R, 1.38)))+slit(RZ(q*pi/2) @ T3((0, -R, .62)))
    # battlements on a ring of brackets
    P_ = R+.09; g += [hoop(R+.014, T-.17, .030, RED)]+[xform(box((0, -R-.035, T-.045), (.055, .11, .10), CREAM, .008), RZ(2*pi*k/16)) for k in range(16)]+[hoop(P_, T+.035, .070, CREAM), hoop(P_+.012, T+.075, .016, GOLD)]+drum(P_, T+.08, T+.20, 1, 16, (STONE1, STONE3))
    for k in range(8): t = 2*pi*(k+.5)/8; g += [wedge(P_-.13, P_, t-.21, t+.21, T+.20, T+.36, STONE1 if k % 2 else STONE3), wedge(P_-.145, P_+.015, t-.23, t+.23, T+.36, T+.385, RED)]
    # the turret and its pointed roof
    r_, V = .33, T+.72; g += drum(r_, T+.06, V, 5, 8, MS)+[rod((0, 0, (T+V)/2), r_-.10, V-T, HOLE, seg=16, b=0), hoop(r_+.03, V+.01, .035, CREAM), hoop(r_+.036, V-.012, .014, GOLD)]
    for q in range(4): g += slit(RZ(q*pi/2) @ T3((0, -r_, T+.50)))
    n = 10; a = radians(56); rr_ = r_+.10; q_w = 2*rr_*math.tan(pi/n)
    for k in range(n): g += slope((-.004, V+.02+rr_*math.tan(a)), a, rr_/cos(a), 0, q_w, RZ(2*pi*k/n))
    TP = V+.02+rr_*math.tan(a); g += [rod((0, 0, TP+.13), .011, .34, GOLD, seg=12), sphere((0, 0, TP+.01), .036, GOLD, 1, 14), sphere((0, 0, TP+.31), .024, GOLD, 1, 12), prism([(.010, TP+.28), (.28, TP+.21), (.010, TP+.13)], -.006, .006, BLUE, .002), xform(star(.028, -.012, .012, GOLD), T3((.075, 0, TP+.205)))]
    part('CastleBody', g, root); SHOTS = (('front', (-8.0, -27, 7), (0, 0, 8.0)), ('nook', (-1.8, -9.5, 2.4), (0, -2, 2.2)), ('top', (-9, -15, 17), (0, 0, 11)))

# ================================================ the barrier between the towers: striped, with a sign and two lanterns
if WHO == 'bar':
    B = .62
    for s in (1, -1): g += [box((s*B, 0, .03), (.15, .15, .06), GREY, .010), box((s*B, 0, .24), (.085, .085, .42), RED, .010), box((s*B, 0, .30), (.095, .095, .020), GOLD, .003), box((s*B, 0, .455), (.12, .12, .024), CREAM, .006)]+[rod((s*B, 0, .515), .030, .085, GLOW, seg=16), rod((s*B, 0, .470), .038, .012, INKY, seg=16), xform(lathe('cap', [(1e-4, 0), (.044, 0), (.026, .024), (.009, .042), (1e-4, .044)], INKY, 16), T3((s*B, 0, .558))), sphere((s*B, 0, .606), .010, GOLD, 1, 8)]
    part('BarBody', g, root); g = []                       # the pole with its sign swings open, round the post on its left (errand.gd, errand.js)
    n = 10; g += [rod((-B+.05+(2*B-.10)*(k+.5)/n, 0, .27), .027, (2*B-.10)/n, RED if k % 2 else PAPERW, 'X', .001, 20) for k in range(n)]
    g += [line((s*.20, -.03, .27), (s*.20, -.03, .20), .005, GOLD) for s in (1, -1)]+[box((0, -.035, .155), (.62, .026, .125), GREEN, .008), box((0, -.036, .221), (.65, .034, .012), GOLD, .003), box((0, -.036, .089), (.65, .034, .012), GOLD, .003), xform(text('Mountain Pass', .078, PAPERW, .010), T3((0, -.052, .155)))]
    part('BarDoor', g, root, (-B, 0, 0)); SHOTS = (('front', (-3, -10, 3), (0, 0, 1.2)),)

# ================================================ the double houses of the second square: two homes under one roof, each with its own door, number and paint
if WHO.startswith('pair'):
    NR = int(WHO[-1]); HW, F0, B0 = .76, -.48, .48; Y = F0; GREEN2 = wood('GreenDeep', (.055, .29, .125), .30); BLUE2 = wood('BlueDeep', (.075, .21, .47), .30)
    REDS, GREENS, BLUES = (RED, RED2, RED), (GREEN, GREEN2, GREEN), (BLUE, BLUE2, BLUE); ACROSS = RZ(pi/2)
    LEFT, RIGHT = {1: (BLUE, YEL), 2: (RED, GREEN), 3: (YEL, RED), 4: (GREEN, BLUE)}[NR]; E1, E2 = {1: (.76, 1.26), 2: (.78, 1.30), 3: (.76, 1.20), 4: (.76, 1.24)}[NR]; EL = 1.46 if NR == 3 else E2      # house 3: its left half is taller
    XD = {1: (-.21, .21), 2: (-.55, .55), 3: (-.55, .21), 4: (-.55, .55)}[NR]; XW = {1: (-.57, .57), 2: (-.20, .20), 3: (-.19, .57), 4: (-.20, .20)}[NR]                      # the doors and the windows beside them
    g += [box((0, 0, Z0/2), (2*HW+.16, B0-F0+.16, Z0), GREY, .014)]
    for s, m, top in ((-1, LEFT, EL), (1, RIGHT, E2)):
        a_, b_ = (-HW, 0) if s < 0 else (0, HW); up = CREAM if NR != 3 or s > 0 else BLUE
        g += walls(a_, b_, F0, B0, Z0, E1, m, 6)+walls(a_, b_, F0, B0, E1, top, up, 5 if top < 1.4 else 6)+belt(a_, b_, F0, B0, E1, CREAM if up != CREAM else RED if NR != 2 else BLUE, .05)
        for x in ((a_, b_) if s < 0 else (b_,)):                                                 # corner posts, and one between the two homes
            for y in (F0, B0): z1 = max(top, EL if x == 0 else 0); g += [rod((x, y, (Z0+z1)/2), .040, z1-Z0, CREAM, seg=24)]+[rod((x, y, z), .050, .05, GOLD, seg=20) for z in (Z0+.03, z1-.03)]
        # its door, with a number over it, a step and a lamp
        x = XD[s > 0]; nm = 'Pair%d%sDoor' % (NR, 'Left' if s < 0 else 'Right'); g += put(door(nm, root, .26, .49, Z0, Y, {1: RED, 2: BLUE, 3: GREEN, 4: YEL}[NR] if s < 0 else {1: GREEN, 2: YEL, 3: BLUE, 4: RED}[NR], True), T3((x, 0, 0)))
        bpy.data.objects[nm].location.x += x; g += [box((x, Y-.13, .020), (.40, .17, .040), GREY, .012), box((x, Y-.23, .010), (.48, .10, .020), GREY, .008)]
        g += put([disc(.047, -.022, .01, GOLD, .003, 24), disc(.040, -.030, .0, PAPERW, .003, 24)], T3((x, Y-.262, .600)))      # (the figure on it is a piece of its own, so that a house can stand in the town more than once: see 'numbers')
        if NR != 1: g += lamp_(x+(.205 if NR in (2, 4) and s < 0 or NR == 3 else -.205), Y-.075, .50)
        g += put(window(.19, .26, None, {1: RED, 2: YEL, 3: BLUE, 4: RED}[NR]), T3((XW[s > 0], Y, .43)))
        # sides and back
        for y in (-.23, .23): g += put(window(.15, .24, CREAM), T3((s*HW, y, .43)) @ RZ(s*pi/2))+put(window(.15, .22, LEFT if s < 0 else RIGHT), T3((s*HW, y, (E1+E2)/2+.01)) @ RZ(s*pi/2))
        g += put(window(.18, .24, CREAM), T3((s*.38, B0, .43)) @ RZ(pi))+put(window(.18, .22, GREEN), T3((s*.38, B0, (E1+E2)/2+.01)) @ RZ(pi))
    def hood(x, w, z=.735, L=.27, a=radians(30)):                                                # a little roof over a door
        return put(slope((Y+.01, z), a, L, w, w, sh={1: REDS, 2: BLUES, 3: GREENS, 4: REDS}[NR], under=RED2), T3((x, 0, 0)))
    def dormer(x, y, z, sh, m, r=.075):                                                          # a round window in a gable of its own, looking out of the roof
        return put([box((0, .13, 0), (.27, .34, .30), m, .010)]+put(gable(.135, -.06, .30, 0, radians(40), .045, sh=sh, wall=m), T3((0, .0, .15)))+put(porthole(r), T3((0, -.045, .03))), T3((x, y, z)))
    if NR == 1:                                                                                   # twins: two gables side by side, one porch for both doors
        for s, m in ((-1, YEL), (1, BLUE)):
            g += gable(.38, F0, B0, E2, radians(50), .055, T3((s*.38, 0, 0)), m, sh=REDS)+put(porthole(.075), T3((s*.38, F0, E2+.15)))+put(window(.22, .26, GREEN if s < 0 else RED), T3((s*.38, F0, 1.03)))
        g += [box((0, Y-.130, E2+.010), (.125, .075, .115), CREAM, .010), box((0, Y-.130, E2-.055), (.140, .085, .018), GOLD, .004)]      # a plain block where the two roofs meet
        g += hood(0, .86)+[q for x in (-.40, 0, .40) for q in (rod((x, Y-.215, .32), .022, .58, CREAM, seg=20), rod((x, Y-.215, .05), .032, .05, GOLD, seg=20), rod((x, Y-.215, .585), .030, .03, GOLD, seg=20))]
        g += [box((0, Y-.215, .610), (.86, .045, .035), CREAM, .006)]+lamp_(0, Y-.10, .50)
    if NR == 2:                                                                                   # one broad roof with two dormers, a balcony for both and a chimney with a gold top
        g += gable(.48, -HW, HW, E2, radians(44), .075, ACROSS, YEL, sh=BLUES)+dormer(-.38, -.35, E2+.235, BLUES, RED)+dormer(.38, -.35, E2+.235, BLUES, GREEN)
        g += hood(-.55, .40, .76)+hood(.55, .40, .76)+[q for s in (1, -1) for q in put(window(.17, .26, RED if s < 0 else GREEN), T3((s*.55, F0, 1.06)))+put(window(.17, .26), T3((s*.17, F0, 1.06)))]
        g += [box((0, Y-.07, .835), (.66, .17, .035), CREAM, .006), box((0, Y-.07, .812), (.62, .15, .014), GOLD, .003), box((0, Y-.140, 1.000), (.66, .024, .022), RED, .006)]+[q for s in (1, -1) for q in (box((s*.318, Y-.07, 1.000), (.024, .16, .022), RED, .006), rod((s*.318, Y-.140, .925), .020, .17, RED, seg=16), sphere((s*.318, Y-.140, 1.030), .026, GOLD, 1, 12))]
        g += [rod(((k-4)*.064, Y-.140, .92), .008, .15, CREAM, seg=10, b=0) for k in range(9)]+[xform(box((0, 0, 0), (.032, .13, .034), WALNUT, .005), T3((x, Y-.055, .770)) @ R3(-.7, 4, 'X')) for x in (-.27, 0, .27)]
        T_ = E2+.48*math.tan(radians(44)); g += walls(-.075, .075, .02, .17, T_-.20, T_+.17, CREAM, 4)+[box((0, .095, T_+.185), (.20, .20, .035), RED, .008), box((0, .095, T_+.165), (.18, .18, .012), GOLD, .003)]
    if NR == 3:                                                                                   # a tall half with a gable and a star, a low half with a dormer
        g += gable(.38, F0, B0, EL, radians(52), .055, T3((-.38, 0, 0)), YEL, sh=GREENS)+put([disc(.105, -.024, .01, BLUE, .005, 32), ring(.103, .010, -.022, GOLD, 32), xform(star(.080, -.036, -.018, GOLD), Matrix())], T3((-.38, F0, EL+.17)))
        g += gable(.48, -HW, .0, E2, radians(42), .075, ACROSS, CREAM, sh=GREENS)+dormer(.40, -.35, E2+.225, GREENS, RED)
        g += put(window(.15, .30, YEL), T3((-.38, F0, 1.12)))+[q for x in (.21, .57) for q in put(window(.17, .22, None, GREEN), T3((x, F0, 1.00)))]+hood(-.55, .38)+hood(.21, .38)
        T_ = EL+.38*math.tan(radians(52)); g += [rod((-.38, 0, T_+.16), .010, .26, GOLD, seg=10, b=0), sphere((-.38, 0, T_+.30), .020, GOLD, 1, 10), prism([(-.37, T_+.17), (-.37, T_+.27), (-.17, T_+.27), (-.215, T_+.22), (-.17, T_+.17)], -.004, .004, RED, .001)]      # a flag
    if NR == 4:                                                                                  # a broad roof with one big gable in the middle, and a round window in it
        g += gable(.48, -HW, HW, E2, radians(42), .075, ACROSS, CREAM, sh=REDS)+put(walls(-.32, .32, -.075, .10, E1+.03, E2, YEL, 5)+gable(.32, -.075, .42, E2, radians(46), .050, sh=REDS, wall=YEL), T3((0, Y, 0)))
        g += [box((0, Y-.110, E2-.004), (.665, .110, .080), CREAM, .008), box((0, Y-.110, E2-.050), (.68, .12, .014), GOLD, .003)]      # over the edge of the roof behind it
        g += [box((0, Y-.040, E1+.020), (.70, .12, .035), CREAM, .006), box((0, Y-.040, E1-.004), (.66, .10, .014), GOLD, .003)]+put(porthole(.070), T3((0, Y-.075, E2+.115)))
        g += [q for x in (-.155, .155) for q in put(window(.17, .26, None, GREEN if x < 0 else BLUE), T3((x, Y-.075, 1.045)))]+[q for s in (1, -1) for q in put(window(.17, .26, BLUE if s < 0 else GREEN), T3((s*.555, Y, 1.02)))]
        g += hood(-.55, .38)+hood(.55, .38)
    part('PairBody%d' % NR, g, root); SHOTS = (('front', (-7.5, -21, 6.5), (0, 0, 4.4)), ('back', (13, 17, 9), (0, 0, 4.2)))

# ================================================ the tall house in the middle of the second square: three narrow stories, a bay with a balcony on top, a steep roof and a dove that shows the wind
if WHO == 'tall':
    GREEN2 = wood('GreenDeep', (.055, .29, .125), .30); GREENS = (GREEN, GREEN2, GREEN); HW, F0, B0 = .56, -.40, .40; Y = F0; E1, E2, E3 = .76, 1.24, 1.70
    g += [box((0, 0, Z0/2), (2*HW+.16, B0-F0+.16, Z0), GREY, .014)]+walls(-HW, HW, F0, B0, Z0, E1, RED, 6)+walls(-HW, HW, F0, B0, E1, E2, CREAM, 5)+walls(-HW, HW, F0, B0, E2, E3, BLUE, 5)
    g += posts(-HW, HW, F0, B0, Z0, E3, CREAM)+belt(-HW, HW, F0, B0, E1, YEL, .05)+belt(-HW, HW, F0, B0, E2, RED, .05)
    a = radians(60); IN = .25; L = IN/cos(a); up = IN*math.tan(a)                                 # the roof: steep on all four sides, flat on top
    for q in range(4):
        hw, dp = (HW, -F0) if q % 2 == 0 else (-F0, HW); Q = RZ(q*pi/2); wx, wy = hw+.07, dp+.07; g += slope((-wy+IN, E3+.03+up), a, L, 2*(wx-IN), 2*wx, Q, GREENS); g.append(xform(line((-wx, -wy, E3+.045), (-wx+IN, -wy+IN, E3+.045+up), .022, CREAM), Q))
    RT = E3+.03+up; tx, ty = HW+.07-IN, -F0+.07-IN; g += [box((0, 0, RT), (2*tx+.05, 2*ty+.05, .05), CREAM, .010), box((0, 0, RT+.03), (2*tx+.02, 2*ty+.02, .014), GOLD, .003)]+[q for x in (-tx, tx) for y in (-ty, ty) for q in (rod((x, y, RT+.065), .012, .07, CREAM, seg=12), sphere((x, y, RT+.115), .026, GOLD, 1, 12))]
    g += [rod((0, 0, RT+.16), .011, .28, GOLD, seg=12, b=0), sphere((0, 0, RT+.07), .032, GOLD, 1, 12)]+[box((0, 0, RT+.20), (.24, .012, .012), GOLD, .002), box((0, 0, RT+.20), (.012, .24, .012), GOLD, .002)]+put(dove(1.15, GOLD), T3((0, 0, RT+.31)))
    for q in (0, 2): g += put([box((0, .13, 0), (.27, .30, .30), YEL, .010)]+put(gable(.135, -.06, .26, 0, radians(42), .045, sh=GREENS, wall=YEL), T3((0, 0, .15)))+put(porthole(.075), T3((0, -.045, .03))), RZ(q*pi/2) @ T3((0, F0-.030, E3+.20)))      # a dormer, front and back
    # the bay, two stories high, with a balcony on top of it
    X, D_ = -.24, .13; g += [q for z0, z1, m in ((Z0, E1, GREEN), (E1, E2, YEL)) for q in walls(X-.20, X+.20, Y-D_, Y+.02, z0, z1, m, 5)]+[rod((X+s*.20, Y-D_, (Z0+E2)/2), .026, E2-Z0, CREAM, seg=16) for s in (1, -1)]
    g += [box((X, Y-D_/2, z), (.45, D_+.06, .035), CREAM, .006) for z in (E1, E2+.012)]+[box((X, Y-D_/2, E2-.012), (.43, D_+.04, .014), GOLD, .003)]
    for z, h in ((.43, .30), (1.00, .27)): g += [q for s in (1, -1) for q in put(window(.13, h, None, RED if z < .5 else None), T3((X+s*.092, Y-D_, z)))]
    g += [box((X, Y-D_-.015, E2+.185), (.45, .022, .022), RED, .006)]+[box((X+s*.215, Y-D_/2-.005, E2+.185), (.022, D_, .022), RED, .006) for s in (1, -1)]+[q for s in (1, -1) for q in (rod((X+s*.215, Y-D_-.015, E2+.11), .018, .17, RED, seg=14), sphere((X+s*.215, Y-D_-.015, E2+.215), .024, GOLD, 1, 12))]+[rod((X+(k-3)*.060, Y-D_-.015, E2+.105), .008, .15, CREAM, seg=10, b=0) for k in range(7)]
    # the door with its little roof, step, lamp and number
    x = .25; g += put(door('TallDoor', root, .27, .50, Z0, Y, YEL, True), T3((x, 0, 0))); bpy.data.objects['TallDoor'].location.x += x; g += [box((x, Y-.13, .020), (.42, .17, .040), GREY, .012), box((x, Y-.23, .010), (.50, .10, .020), GREY, .008)]
    g += put(slope((Y+.01, .745), radians(30), .27, .42, .42, sh=GREENS, under=RED2), T3((x, 0, 0)))+lamp_(x+.21, Y-.075, .50)+put([disc(.047, -.022, .01, GOLD, .003, 24), disc(.040, -.030, .0, PAPERW, .003, 24)], T3((x, Y-.262, .600)))
    g += put(window(.19, .26, GREEN), T3((.27, Y, 1.00)))+[q for x_, m in ((-.24, YEL), (.27, YEL)) for q in put(window(.18, .25, m), T3((x_, Y, 1.47+.02*(x_ < 0))))]
    for s in (1, -1):
        for z, m in ((.43, CREAM), (1.00, GREEN), (1.47, YEL)): g += [q for y in (-.18, .18) for q in put(window(.13, .24, m), T3((s*HW, y, z)) @ RZ(s*pi/2))]+put(window(.17, .24, m), T3((s*.27, B0, z)) @ RZ(pi))
    part('TallBody', g, root); SHOTS = (('front', (-7.5, -23, 7.0), (0, 0, 5.6)), ('back', (13, 19, 10), (0, 0, 5.6)))

# ================================================ the market hall: stalls full of fruit and vegetables under striped awnings, a skylight story on top and an apple that shows the wind
if WHO == 'market':
    GREEN2 = wood('GreenDeep', (.055, .29, .125), .30); GREENS = (GREEN, GREEN2, GREEN); HX, F0, B0, E1 = .86, -.44, .46, .86; Y = F0
    APPLE, LEAFY, ORANGE, PLUM, EARTH, CRUST, CHEESE = [mat('Mk'+n, c, 0, r) for n, c, r in (('Apple', (.55, .035, .025), .35), ('Leaf', (.16, .36, .07), .6), ('Orange', (.80, .27, .02), .5), ('Plum', (.16, .04, .20), .4), ('Potato', (.42, .27, .12), .8), ('Crust', (.52, .25, .07), .7), ('Cheese', (.85, .58, .14), .5))]
    g += [box((0, 0, Z0/2), (2*HX+.16, B0-F0+.16, Z0), GREY, .014)]+walls(-HX, HX, F0, B0, Z0, E1, YEL, 6)+posts(-HX, HX, F0, B0, Z0, E1, CREAM)+belt(-HX, HX, F0, B0, E1, CREAM, .05)
    # a low roof all round, and out of its middle a story of windows with a roof of its own
    a = radians(38); IN = .30; L = IN/cos(a)
    for q in range(4):
        hw, dp = (HX, (B0-F0)/2) if q % 2 == 0 else ((B0-F0)/2, HX); Q = T3((0, (F0+B0)/2, 0)) @ RZ(q*pi/2); wx, wy = hw+.08, dp+.08; g += slope((-wy+IN, E1+.03+IN*math.tan(a)), a, L, 2*(wx-IN), 2*wx, Q, GREENS); g.append(xform(line((-wx, -wy, E1+.045), (-wx+IN, -wy+IN, E1+.045+IN*math.tan(a)), .022, CREAM), Q))
    C_ = (F0+B0)/2; RT = E1+.03+IN*math.tan(a); tx, ty = HX+.08-IN, (B0-F0)/2+.08-IN; E2 = RT+.24
    g += walls(-tx, tx, C_-ty, C_+ty, RT-.06, E2, CREAM, 4)+belt(-tx, tx, C_-ty, C_+ty, RT+.012, RED, .030)+[rod((x, y, (RT+E2)/2), .028, E2-RT+.04, CREAM, seg=16) for x in (-tx, tx) for y in (C_-ty, C_+ty)]
    for s in (1, -1): g += [q_ for x in (-.45, -.15, .15, .45) for q_ in put(window(.17, .13), T3((0, C_, 0)) @ RZ(0 if s > 0 else pi) @ T3((x, -ty, RT+.135)))]
    g += put(gable(ty, -tx, tx, E2, radians(40), .075, ACROSS_ := RZ(pi/2), CREAM, sh=GREENS), T3((0, C_, 0)))
    TP = E2+ty*math.tan(radians(40))+.06; g += [box((0, C_, TP+.03), (.17, .17, .14), CREAM, .010), box((0, C_, TP+.105), (.20, .20, .016), GOLD, .003), rod((0, C_, TP+.17), .010, .13, GOLD, seg=12)]+[xform(lathe('apple', [(1e-4, .012), (.03, 0), (.062, .030), (.072, .070), (.055, .108), (.022, .112), (1e-4, .095)], RED, 24), T3((0, C_, TP+.215))), rod((0, C_, TP+.340), .006, .05, OAK, seg=8), xform(prism([(0, 0), (.035, .022), (.075, .012), (.04, -.012)], -.004, .004, GREEN, .001), T3((0, C_, TP+.345)))]
    # the name, on a gable of its own over the door
    g += put(gable(.36, -.16, .12, .985, radians(40), .055, sh=GREENS, wall=RED), T3((0, Y, 0)))+[box((0, Y-.022, .90), (.74, .30, .17), RED, .010), box((0, Y-.024, .982), (.78, .33, .016), GOLD, .003), box((0, Y-.024, .815), (.78, .33, .016), GOLD, .003)]+put([xform(text('Market', .145, PAPERW, .012), T3((0, -.177, .897)))]+put(porthole(.060), T3((0, -.166, 1.09))), T3((0, Y, 0)))
    # the door, and lamps beside it
    g += door('MarketDoor', root, .28, .51, Z0, Y, GREEN, True)+[box((0, Y-.13, .020), (.44, .17, .040), GREY, .012), box((0, Y-.23, .010), (.54, .10, .020), GREY, .008)]
    for s in (1, -1): g += lamp_(s*.195, Y-.075, .52)
    # what lies in the boxes
    def heap(x, y, z, w, d, r, m, squash=1, jit=0): return [sphere((x+(i-(n-1)/2)*2.05*r+(j % 2)*r*.5, y+(j-(k-1)/2)*1.9*r, z+r*.7+(r*1.1 if q else 0)), r, m, squash, 9) for n, k in ((max(1, int(w/(2.05*r))), max(1, int(d/(1.9*r)))),) for q in (0, 1) for i in range(n-q) for j in range(k-q)]
    def crate(x, y, z, w, d, what): return put([box((0, 0, .008), (w, d, .016), OAK, .002)]+[box((0, s*d/2, .030), (w, .010, .050), PINE, .002) for s in (1, -1)]+[box((s*w/2, 0, .030), (.010, d, .050), PINE, .002) for s in (1, -1)]+what, T3((x, y, z)) @ R3(.30, 4, 'X'))
    cabbage = lambda x, y, z, r: [sphere((x, y, z+r*.8), r, LEAFY, .9, 12)]+[xform(disc(r*.80, -.004, .004, LEAFY, .001, 10), T3((x+r*.72*cos(b), y+r*.72*sin(b), z+r*.75)) @ RZ(b+pi/2) @ R3(-.35, 4, 'X')) for b in (.3, 1.6, 2.9, 4.2, 5.4)]
    carrot = lambda x, y, z, b: [xform(lathe('carrot', [(1e-4, 0), (.010, .030), (.017, .080), (.012, .092), (1e-4, .094)], ORANGE, 10), T3((x, y, z)) @ RZ(b) @ R3(pi/2, 4, 'X'))]+[xform(rod((0, 0, 0), .005, .05, LEAFY, seg=6), T3((x, y, z)) @ RZ(b+q) @ R3(pi/2, 4, 'X') @ T3((0, 0, .115))) for q in (-.2, .2)]
    pumpkin = lambda x, y, z, r: [xform(sphere((0, 0, 0), r*.62, ORANGE, 1.25, 12), T3((x+r*.45*cos(k*pi/3), y+r*.45*sin(k*pi/3), z+r*.72))) for k in range(6)]+[rod((x, y, z+r*1.5), r*.13, r*.35, LEAFY, seg=8)]
    loaf = lambda x, y, z, l, b=0: [xform(sphere((0, 0, 0), .034, CRUST, 1, 12), T3((x, y, z+.026)) @ RZ(b) @ Matrix.Diagonal((l/.068, 1, .85, 1)))]+[xform(box((0, 0, 0), (.006, .040, .004), CHEESE, 0), T3((x, y, z+.0535-3*abs(q)*.034)) @ RZ(b) @ T3((q, 0, 0)) @ RZ(.5)) for q in (-l*.20, 0, l*.20)]
    for s in (1, -1):                                      # a stall on either side of the door
        X, W_ = s*.545, .58; T_ = .205; yb = Y-.15
        g += [box((X, yb, T_), (W_, .27, .022), OAK, .005), box((X, yb-.005, T_/2+.01), (W_-.05, .22, T_-.02), RED if s < 0 else GREEN, .006)]+[box((X+(k-2)*.108, yb-.118, T_/2+.01), (.085, .012, T_-.06), CREAM, .003) for k in range(5)]
        for x in (X-W_/2+.02, X+W_/2-.02): g += [rod((x, Y-.330, .30), .017, .59, CREAM, seg=16), rod((x, Y-.330, .025), .024, .05, GOLD, seg=16), sphere((x, Y-.330, .60), .022, GOLD, 1, 10)]
        n = 9; w = (W_+.06)/n; aw = math.atan2(.17, .36)
        for k in range(n): m = (RED if s < 0 else GREEN) if k % 2 == 0 else PAPERW; x = X-(W_+.06)/2+w*(k+.5); g += [xform(box((0, 0, 0), (w, .40, .012), m, .003), T3((x, Y-.18, .665)) @ R3(aw, 4, 'X')), xform(disc(w/2, -.006, .006, m, .002, 14), T3((x, Y-.366, .578)))]
        # on the wall behind: shelves, and hooks with something hanging from them
        g += [box((X, Y-.012, .44), (W_-.06, .020, .27), CREAM, .004), box((X, Y-.045, .355), (W_-.08, .070, .012), OAK, .002)]
        if s < 0:
            g += crate(X-.19, yb, T_+.045, .17, .20, heap(0, 0, .012, .16, .19, .019, APPLE))+crate(X, yb, T_+.045, .17, .20, heap(0, 0, .012, .16, .19, .021, ORANGE))+crate(X+.19, yb, T_+.045, .17, .20, heap(0, 0, .012, .16, .19, .017, PLUM))
            g += [xform(lathe('jar', [(1e-4, 0), (.024, 0), (.027, .010), (.027, .050), (.018, .062), (1e-4, .062)], m, 14), T3((X-.20+.10*k, Y-.045, .361))) for k, m in enumerate((APPLE, CHEESE, PLUM, LEAFY, ORANGE))]+[rod((X-.20+.10*k, Y-.045, .430), .021, .014, GOLD, seg=14) for k in range(5)]
            g += [xform(sphere((0, 0, 0), .020, m, 1.1, 10), T3((X-.21+.030*k+.0, Y-.050, .535-.018*(k % 2)))) for k, m in enumerate((EARTH, CREAM)*7)]+[box((X, Y-.045, .562), (.50, .010, .008), OAK, .001)]
            g += pumpkin(X-.36, Y-.42, 0, .075)+pumpkin(X-.20, Y-.43, 0, .055)
        else:
            g += crate(X-.19, yb, T_+.045, .17, .20, cabbage(-.040, .04, .014, .040)+cabbage(.040, .035, .014, .040)+cabbage(-.036, -.045, .014, .038)+cabbage(.042, -.045, .014, .036))+crate(X, yb, T_+.045, .17, .20, [q_ for k in range(6) for q_ in carrot(-.062+.025*k, .035, .030+.012*(k % 2), .06*(k-2.5))])
            g += [box((X+.19, yb, T_+.018), (.18, .22, .014), PINE, .003)]+loaf(X+.15, yb-.05, T_+.025, .11, 1.4)+loaf(X+.21, yb-.05, T_+.025, .11, 1.7)+loaf(X+.18, yb+.055, T_+.025, .13)
            g += [xform(lathe('cheese', [(1e-4, 0), (.050, 0), (.055, .008), (.055, .034), (.050, .042), (1e-4, .042)], CHEESE, 20), T3((X-.17, Y-.050, .361)))]+loaf(X-.03, Y-.045, .361, .12)+loaf(X+.10, Y-.045, .361, .10)+[xform(lathe('jug', [(1e-4, 0), (.022, 0), (.032, .025), (.020, .055), (.024, .070), (1e-4, .066)], BLUE, 14), T3((X+.21, Y-.045, .361)))]
            for k in range(5): x = X-.21+.105*k; g += [rod((x, Y-.050, .545), .003, .03, OAK, seg=6)]+[xform(sphere((0, 0, 0), .010, (APPLE, LEAFY)[k % 2], 2.2, 8), T3((x+.013*cos(b), Y-.050+.013*sin(b), .515))) for b in (0, 2.1, 4.2)]
            g += [xform(lathe('sack', [(1e-4, 0), (.050, 0), (.062, .035), (.056, .095), (.062, .110), (1e-4, .098)], KR, 14), T3((X+.21, Y-.42, 0))) for KR in (mat('MkSack', (.46, .33, .18), 0, .9),)]+put(heap(0, 0, 0, .09, .09, .017, EARTH), T3((X+.21, Y-.42, .092)))+[xform(lathe('bin', [(1e-4, 0), (.052, 0), (.064, .10), (1e-4, .10)], OAK, 16), T3((X+.05, Y-.425, 0)))]+[xform(lathe('hoop', [(r_, z-.005), (r_+.005, z), (r_, z+.005)], GOLD, 16), T3((X+.05, Y-.425, 0))) for r_, z in ((.055, .022), (.063, .080))]+put(heap(0, 0, 0, .10, .10, .019, APPLE), T3((X+.05, Y-.425, .095)))
    for s in (1, -1): g += [q_ for y in (-.18, .20) for q_ in put(window(.18, .26, RED), T3((s*HX, y, .47)) @ RZ(s*pi/2))]
    for x in (-.55, 0, .55): g += put(window(.20, .26, GREEN), T3((x, B0, .47)) @ RZ(pi))
    part('MarketBody', g, root); SHOTS = (('front', (-8.0, -21, 6.0), (0, 0, 3.7)), ('stall', (4.8, -9.5, 2.9), (1.6, -2.4, 1.7)), ('back', (13, 18, 11), (0, 0, 3.7)))

# ================================================ the clock repair shop: a steeple with a clock on each side, a cuckoo clock beside the door, clocks in the window, and a second door at the back
if WHO == 'mender':
    BLUE2 = wood('BlueDeep', (.075, .21, .47), .30); BLUES = (BLUE, BLUE2, BLUE); HX, F0, B0, E1 = .64, -.46, .46, .88; Y = F0; A_ = radians(42); O = Matrix.Identity(4)
    g += [box((0, 0, Z0/2), (2*HX+.16, B0-F0+.16, Z0), GREY, .014)]+walls(-HX, HX, F0, B0, Z0, E1, CREAM, 6)+posts(-HX, HX, F0, B0, Z0, E1, RED)+belt(-HX, HX, F0, B0, E1, RED, .05)+gable(HX, F0, B0, E1, A_, .075, wall=CREAM, sh=BLUES)
    # the steeple, over the front: straddles the roof, clocks on four sides, an open belfry with cogs, and a pointed roof
    SW, SY = .235, F0+.215; T1 = E1+.05; T2 = 1.88; T3_ = 2.10
    g += walls(-SW, SW, SY-SW, SY+SW, T1, T2, RED, 8)+[rod((x, y, (T1+T2)/2), .030, T2-T1, CREAM, seg=18) for x in (-SW, SW) for y in (SY-SW, SY+SW)]+belt(-SW, SW, SY-SW, SY+SW, 1.40, CREAM, .040)+belt(-SW, SW, SY-SW, SY+SW, T2, CREAM, .045)
    for q in range(4): g += put(clock_face(0), T3((0, SY, 1.640)) @ RZ(q*pi/2) @ T3((0, -SW, 0)) @ Matrix.Diagonal((.66, .72, .66, 1)))
    g += put(porthole(.085), T3((0, SY-SW, 1.17)))
    g += [box((x, y, (T2+T3_)/2+.02), (.050, .050, T3_-T2), CREAM, .006) for x in (-SW+.03, SW-.03) for y in (SY-SW+.03, SY+SW-.03)]+[box((0, SY, T3_+.02), (2*SW+.06, 2*SW+.06, .040), CREAM, .006), box((0, SY, T3_+.045), (2*SW+.09, 2*SW+.09, .014), GOLD, .003)]
    g += put(gear(.115, -.018, .018, YEL, 12), T3((-.035, SY, T2+.115)))+put(gear(.070, -.018, .018, GREEN, 9), T3((.130, SY, T2+.155)))+[rod((0, SY, T2+.02), .012, .02, GOLD)]
    a = radians(70); wd = SW+.055; H_ = wd*math.tan(a)
    for q in range(4): Q = T3((0, SY, 0)) @ RZ(q*pi/2); g += slope((-.006, T3_+.05+H_), a, wd/cos(a), 0, 2*wd, Q, BLUES); g.append(xform(line((-wd, -wd, T3_+.060), (0, 0, T3_+.060+H_), .015, CREAM), Q))
    TP = T3_+.05+H_; g += [rod((0, SY, TP+.09), .010, .22, GOLD, seg=12), sphere((0, SY, TP+.015), .032, GOLD, 1, 14)]+put(gear(.070, -.010, .010, GOLD, 10, GOLD), T3((0, SY, TP+.235)))
    # the name on a long board
    g += [box((0, Y-.022, .790), (2*HX-.02, .040, .125), GREEN, .010)]+[box((0, Y-.024, z), (2*HX+.02, .052, .014), GOLD, .003) for z in (.856, .724)]+[xform(text('Clock Repair', .112, PAPERW, .012), T3((0, Y-.047, .790)))]
    # the door in the middle, with a little roof
    g += door('RepairsDoor', root, .27, .50, Z0, Y, RED, True)+[box((0, Y-.13, .020), (.42, .17, .040), GREY, .012), box((0, Y-.23, .010), (.52, .10, .020), GREY, .008)]+lamp_(-.195, Y-.075, .52)
    # to the right of it a cuckoo clock as big as a cupboard
    X = .405; g += put([box((0, -.055, 0), (.23, .11, .24), OAK, .006), prism([(-.115, .118), (.115, .118), (0, .222)], -.110, 0, OAK, .003)]+[xform(box((0, 0, 0), (.200, .165, .018), GREEN, .003), T3((s*.074, -.070, .176)) @ R3(s*.735, 4, 'Y')) for s in (1, -1)]
        +[disc(.080, -.120, -.10, GOLD, .003, 28), disc(.070, -.126, -.10, PAPERW, .002, 28)]+[xform(box((0, -.128, .057), (.006, .004, .014), BLUE, 0), R3(k*pi/6, 4, 'Y')) for k in range(12)]+[xform(prism([(-w, -.012), (w, -.012), (0, l)], -.134, -.128, RED2, 0), R3(b, 4, 'Y')) for w, l, b in ((.007, .038, (10+1/6)*pi/6), (.005, .058, pi/3))]+[disc(.009, -.138, -.12, GOLD, .001, 12)]
        +[box((0, -.112, .136), (.060, .012, .062), HOLE, .002)]+[xform(box((s*.018, 0, 0), (.036, .006, .062), RED, .002), T3((s*.030, -.116, .136)) @ RZ(-s*1.1)) for s in (1, -1)]+[box((0, -.125, .106), (.075, .050, .008), OAK, .002)]
        +[xform(sphere((0, 0, 0), .020, YEL, 1.15, 12), T3((0, -.140, .134))), sphere((0, -.150, .160), .015, YEL, 1, 12), xform(lathe('beak', [(.005, 0), (1e-4, .016)], RED, 8), T3((0, -.163, .159)) @ R3(pi/2, 4, 'X')), box((0, -.112, .137), (.012, .040, .012), GOLD, .001)]
        +[xform(sphere((0, 0, 0), .024, GREEN, 1, 10), T3((s*.105, -.112, .105)) @ Matrix.Diagonal((1.3, .5, .6, 1))) for s in (1, -1)]+[box((0, -.06, -.125), (.255, .135, .014), GREEN, .003)]
        +[q_ for s, l in ((-1, .165), (1, .105)) for q_ in (rod((s*.050, -.06, -.13-l/2), .0035, l, GOLD, seg=6, b=0), xform(lathe('cone', [(1e-4, 0), (.012, .008), (.021, .035), (.018, .055), (.008, .072), (1e-4, .074)], OAK, 12), T3((s*.050, -.06, -.13-l-.070))))]
        +[rod((0, -.045, -.20), .0035, .14, GOLD, seg=6, b=0), disc(.027, -.052, -.036, GOLD, .002, 18) and xform(disc(.027, -.052, -.036, GOLD, .002, 18), T3((0, 0, -.28)))], T3((X, Y, .46)))
    # to the left a show window: a lit box with clocks on two shelves
    X, W_, D_ = -.415, .33, .13; g += [box((X, Y-D_/2, .115), (W_, D_, .13), RED, .008), box((X, Y-D_-.004, .115), (W_-.06, .010, .070), CREAM, .004), box((X, Y-.004, .37), (W_-.02, .014, .38), GLOW, 0), box((X, Y-D_/2, .185), (W_+.02, D_+.02, .018), GOLD, .004), box((X, Y-D_/2, .570), (W_+.02, D_+.02, .030), RED, .006), box((X, Y-.042, .385), (W_-.03, .066, .012), OAK, .002)]
    g += [box((X+u*(W_/2-.011), Y-D_+.012, .38), (.022, .022, .37), GOLD, .003) for u in (1, -1)]+[box((X, Y-D_+.012, .385), (W_, .012, .010), GOLD, .001), box((X, Y-D_+.012, .38), (.010, .012, .37), GOLD, .001)]
    dial = lambda r, y: [disc(r, y-.006, y+.004, GOLD, .001, 20), disc(r*.84, y-.009, y, PAPERW, .001, 20), *(xform(box((0, y-.011, l/2-.002), (.005, .003, l), INKY, 0), R3(k*2*pi, 4, 'Y')) for k, l in (((10+1/6)/12, r*.46), (1/6, r*.64)))]      # ten past ten
    g += put([box((0, 0, .055), (.075, .045, .11), BLUE, .004), prism([(-.046, .108), (.046, .108), (0, .150)], -.026, .026, RED, .002)]+put(dial(.030, -.025), T3((0, 0, .068))), T3((X-.085, Y-.055, .194)))+put([rod((s*.018, 0, .008), .005, .016, GOLD, seg=8) for s in (1, -1)]+[disc(.042, -.020, .020, GREEN, .004, 24)]+put(dial(.036, -.022), O)[:0]+put(dial(.036, -.022), T3((0, 0, 0)))+[sphere((s*.022, 0, .046), .014, GOLD, .8, 10) for s in (1, -1)], T3((X+.075, Y-.055, .240)))
    g += put([prism([(-.060, 0), (.060, 0), (.045, .02), (.036, .065), (0, .098), (-.036, .065), (-.045, .02)], -.022, .022, OAK, .003)]+put(dial(.028, -.024), T3((0, 0, .052))), T3((X-.080, Y-.045, .392)))+put([box((0, 0, .008), (.085, .045, .016), GOLD, .002), box((0, 0, .055), (.060, .036, .080), RED, .003), box((0, 0, .100), (.075, .044, .012), GOLD, .002), sphere((0, 0, .118), .013, GOLD, 1, 10)]+put(dial(.024, -.020), T3((0, 0, .058))), T3((X+.075, Y-.045, .392)))
    # sides, and the back with its own door
    for s in (1, -1): g += [q_ for y in (-.20, .20) for q_ in put(window(.19, .27, BLUE), T3((s*HX, y, .47)) @ RZ(s*pi/2))]
    BK = RZ(pi); g += put(door('RepairsRearDoor', root, .27, .50, Z0, Y, GREEN, True)+[box((0, Y-.13, .020), (.42, .17, .040), GREY, .012), box((0, Y-.23, .010), (.52, .10, .020), GREY, .008)]+lamp_(.195, Y-.075, .52)+[q_ for x in (-.40, .40) for q_ in put(window(.19, .27, BLUE), T3((x, Y, .47)))]+put(porthole(.10), T3((0, Y, 1.10)))+slope((Y+.01, .745), radians(30), .22, .42, .42, sh=BLUES, under=RED2), BK)
    d_ = bpy.data.objects['RepairsRearDoor']; d_.location = BK @ d_.location; d_.rotation_euler.z = pi
    part('RepairsBody', g, root); SHOTS = (('front', (-8.5, -29, 8.0), (0, 0, 7.0)), ('door', (.6, -9.0, 2.7), (.1, -2.3, 2.3)), ('back', (11, 24, 11), (0, 0, 6.6)))

# ================================================ the toy repair shop: white walls, a wide pointed roof of green and brown shingles with a gable in the middle, the sign that hangs from it, and a red door that is nearly all window
if WHO == 'repair':
    exec(open(BS_+'repair_kit.py', encoding='utf8').read()); WHITE = wood('ShopWhite', (.93, .91, .86), .10); SHM = (GREEN, WALNUT, PINEG2, UMBER2, LEAF, WALNUT, PINEG); HX, F0, B0, E1 = .90, -.58, .58, .76; Y = F0
    g += [box((0, 0, Z0/2), (2*HX+.14, B0-F0+.10, Z0), GREY, .014)]+walls(-HX, HX, F0, B0, Z0, E1, WHITE, 6)+posts(-HX, HX, F0, B0, Z0, E1, OAK)+belt(-HX, HX, F0, B0, .155, GREEN, .05)
    # the roof: four sides that meet in one point, with a rounded tile along every edge and a golden ball on top
    OV, RH = .085, .88; bx_, by_ = HX+OV, B0+OV; ZE = E1-.005; TP = ZE+RH
    for q, run, half in ((0, by_, bx_), (1, bx_, by_), (2, by_, bx_), (3, bx_, by_)): a = math.atan2(RH, run); g += slope((0, TP), a, (RH*RH+run*run)**.5, 0, 2*half, RZ(q*pi/2), SHM, UMBER, OAK)
    g += [line((x*bx_, y*by_, ZE+.050), (0, 0, TP+.072), .027, WALNUT) for x in (1, -1) for y in (1, -1)]+[xform(lathe('cap', [(1e-4, -.03), (.075, -.03), (.060, .02), (.022, .05), (.012, .12), (1e-4, .12)], WALNUT, 24), T3((0, 0, TP+.05))), sphere((0, 0, TP+.19), .036, GOLD, 1, 14)]
    # the gable in the middle, on two posts: a small porch over the step, with the sign hanging in it
    GW, GE, GA, GY = .36, .79, radians(47), F0-.10; GT = GE+GW*math.tan(GA); g += gable(GW, GY, F0+.42, GE, GA, .055, wall=WHITE, trim=OAK, sh=SHM)+[box((0, GY+.05, GE-.02), (2*GW+.05, .14, .045), OAK, .008, 'X')]
    g += [q for s in (1, -1) for q in (rod((s*(GW-.01), GY+.05, (Z0*.6+GE-.03)/2), .024, GE-.03-Z0*.6, OAK, seg=18), rod((s*(GW-.01), GY+.05, .055), .036, .05, GREEN, seg=18), rod((s*(GW-.01), GY+.05, GE-.075), .034, .03, GREEN, seg=18))]
    # the sign: a round white board in a green ring, on two chains from a beam that sticks out of the gable
    SR, SZ, SY = .190, .865, GY-.125; BZ = SZ+SR+.055; open_ = lambda o: (lambda b: (b.from_mesh(o.data), bmesh.ops.delete(b, geom=[f for f in b.faces if len(f.verts) > 4], context='FACES'), b.to_mesh(o.data), b.free()))(bmesh.new()) and o; hoop = open_(ring(SR-.022, .005, -.021, GOLD, 90)); hoop2 = open_(ring(SR-.022, .005, -.021, GOLD, 90)); SPAINT = {'ink': INKY, 'white': PAPERW, 'red': RED}
    g += [box((0, SY+.07, BZ), (.030, .26, .030), OAK, .005, 'Y'), box((0, SY, BZ), (.27, .030, .030), OAK, .005, 'X')]+[sphere((s*.137, SY, BZ), .020, GOLD, 1, 10) for s in (1, -1)]
    g += [xform(open_(lathe('link', [(.0085+.0030*cos(b), .0030*sin(b)) for b in [2*pi*k/4 for k in range(5)]], GOLD, 18)), T3((s*.105, SY, BZ-.022-.0155*k)) @ RZ(k*pi/2) @ R3(pi/2, 4, 'X')) for s in (1, -1) for k in range(4)]
    g += [xform(o, T3((0, SY, SZ))) for o in [disc(SR, -.016, .016, GREEN, .005, 90), disc(SR-.022, -.021, .021, PAPERW, .002, 90), hoop]+symbol_on(SR-.032, -.021, SPAINT, .003)]
    g += put([hoop2]+symbol_on(SR-.032, -.021, SPAINT, .003), T3((0, SY, SZ)) @ RZ(pi))      # the same on its back
    # the door: square, red, and glass from top to bottom, with a light above it
    DW, DH = .29, .53; g += [box((s*(DW/2+.020), Y-.012, Z0+DH/2), (.040, .070, DH+.01), WHITE, .006, 'Z') for s in (1, -1)]+[box((0, Y-.014, Z0+DH+.022), (DW+.10, .078, .044), WHITE, .007, 'X'), box((0, Y-.016, Z0+DH+.050), (DW+.12, .086, .014), GOLD, .003), box((0, Y-.016, Z0+DH/2), (DW, .033, DH), HOLE, 0)]
    part('RepairShopDoor', glass_leaf(DW, DH, Z0, Y, RED, GLOW), root, (-DW/2, Y-.045, Z0)); g += [box((0, F0-.13, .020), (2*GW+.06, .19, .040), GREY, .012), box((0, F0-.255, .010), (.54, .09, .020), GREY, .008)]
    for s in (1, -1): g += lamp_(s*.215, Y-.03, .47)
    # broad windows with green shutters; on the board over each of them what goes on inside
    for s, words in ((-1, 'Toy Repair'), (1, 'All Toys Mended')): g += put(window(.26, .27, GREEN, WALNUT), T3((s*.635, Y, .43)))+[box((s*.635, Y-.018, .668), (.46, .032, .088), GREEN, .008), box((s*.635, Y-.020, .716), (.48, .042, .012), GOLD, .002), box((s*.635, Y-.020, .620), (.48, .042, .012), GOLD, .002), xform(text(words, .068 if s < 0 else .046, PAPERW, .010), T3((s*.635, Y-.036, .668)))]
    for s in (1, -1): g += [q for y in (-.24, .24) for q in put(window(.19, .27, GREEN), T3((s*HX, y, .44)) @ RZ(s*pi/2))]
    g += put([q for x in (-.45, .45) for q in window(.19, .27, GREEN)[:0]+put(window(.19, .27, GREEN), T3((x, F0, .44)))], RZ(pi))
    # a chimney at the back
    g += [box((.46, .27, 1.30), (.13, .13, .46), WHITE, .008), box((.46, .27, 1.535), (.165, .165, .030), OAK, .006), rod((.46, .27, 1.575), .036, .06, RED, seg=16)]
    part('RepairBody', g, root); SHOTS = (('front', (-7.0, -22, 5.4), (0, 0, 3.6)), ('door', (.9, -9.5, 2.6), (0, -2.9, 3.0)), ('back', (10, 19, 9), (0, 0, 3.8)))

# ================================================ a small bush, clipped into a ball that is a little flat: a dense coat of short twigs, as a gardener's shears leave it (a real plant, so in the natural look)
if WHO == 'hedge':
    root.name = 'bush_box'; random.seed(12); SQ_ = lambda d: d*(1/max(abs(d.x)**3.2+abs(d.y)**3.2+abs(d.z)**3.2, 1e-9)**(1/3.2)); C_ = Vector((0, 0, .47)); SZ_ = Vector((.44, .44, .42))
    on_ = lambda d, k=1: C_+Vector([p*q*k for p, q in zip(SQ_(d), SZ_)]); L = []; CORE = mat('ClippedCore', (.050, .095, .028), 0, .95); n = 0
    while n < 1150:
        d = rvec()
        if d.z < -.72: continue
        n += 1; p = on_(d, random.uniform(.90, .97)); t = rvec(); t = (t-d*t.dot(d)).normalized(); z = (t+d*random.uniform(.10, .45)+Vector((0, 0, .25))).normalized(); s = random.uniform(.17, .22); L.append((p-z*s*.5, z, (d+rvec()*.30).normalized(), s, (d+Vector((0, 0, .25))).normalized()))
    core = raw('core', [on_(Vector((cos(2*pi*k/14)*sin(pi*(j+.5)/9), sin(2*pi*k/14)*sin(pi*(j+.5)/9), cos(pi*(j+.5)/9))), .90) for j in range(9) for k in range(14)], [(j*14+k, (j+1)*14+k, (j+1)*14+(k+1) % 14, j*14+(k+1) % 14) for j in range(8) for k in range(14)]+[tuple(range(14)), tuple(range(8*14+13, 8*14-1, -1))], [(0, 0)]*126, CORE)
    part('ClippedMesh', put([core, cards(L, TW_BERRY, .10, .06, .80)]+[limb(bend((.03*s, .02*s, 0), (.05*s, 0, .25), .02, .05, 4), lambda t: .028, BARK_A, 6, 1, .6) for s in (1, -1)], qt), root); SHOTS = (('look', (-1.6, -3.4, 1.7), (0, 0, .5)),)

# ================================================ the figures on the number plates of the double houses and the tall one: placed like the house itself, moved sideways to the door
if WHO == 'numbers':
    for n in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18): e_ = empty('number_%d' % n); e_.parent = root; part('Figure%d' % n, put([xform(text(str(n), .062 if n < 10 else .052, BLUE, .010), T3((0, -.034, 0)))], T3((0, -.742, .600))), e_)
    SHOTS = ()

# ------------------------------------------------ enlarged, saved, and looked at with somebody beside it
for o in root.children_recursive: o.location *= K*UP; o.data and o.data.transform(Matrix.Scale(K*UP, 4))
bpy.context.view_layer.update(); ALL = [root]+list(root.children_recursive)
for o in [o for o in S.objects if o not in ALL]: bpy.data.objects.remove(o)
P = [o.matrix_world @ v.co for o in ALL if o.data for v in o.data.vertices]; print('SIZE', [(round(min(p[i] for p in P), 2), round(max(p[i] for p in P), 2)) for i in range(3)], 'tris', {o.name: sum(len(p.vertices)-2 for p in o.data.polygons) for o in ALL if o.data})
for i in {q.image for o in ALL if o.data for m in o.data.materials for q in m.node_tree.nodes if q.type == 'TEX_IMAGE'}: i.scale(256, 256); i.pack()
for o in S.objects: o.select_set(True)
f_ = OUT+r'\assets\models'+'\\'+FILE+'.glb'; bpy.ops.export_scene.gltf(filepath=f_, use_selection=True, export_format='GLB', export_animations=False, export_image_format='JPEG', export_image_quality=70); print('GLB', os.path.getsize(f_)//1024, 'KB')
def guest(file, M):                                        # only for the pictures
    before = set(S.objects); bpy.ops.import_scene.gltf(filepath=OUT+r'\assets\models'+'\\'+file); new = [o for o in S.objects if o not in before]
    for o in [o for o in new if o.parent is None]: o.matrix_world = M @ o.matrix_world
    return new
guest(r'slim\nutcracker_mini_%s.glb' % {'post': 'blue', 'tower': 'red', 'clock': 'green', 'bridge': 'red', 'shop': 'red', 'castle': 'blue', 'bar': 'green'}.get(WHO, 'red'), T3({'post': (-1.75, -4.9, 0), 'tower': (-2.6, -5.2, 0), 'clock': (-2.3, -4.6, 0), 'bridge': (-1.0, 0, 4.98), 'shop': (-1.9, -4.7, 0), 'castle': (0, -2.05, .22), 'bar': (-1.2, -1.8, 0)}.get(WHO, (-2.9, -4.6, 0))) @ RZ(-.3) @ Matrix.Scale(7.6, 4)); S.frame_set(1)
S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True; b_ = S.world.node_tree.nodes['Background'].inputs; b_[0].default_value = (.50, .58, .72, 1); b_[1].default_value = .7
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); return o
l = bpy.data.lights.new('Sun', 'SUN'); l.energy = 3; l.angle = .06; l.color = (1, .84, .66); aim(bpy.data.objects.new('Sun', l), (-9, -13, 11), (0, 0, 0)); bpy.ops.mesh.primitive_plane_add(size=160); bpy.context.object.data.materials.append(mat('Lawn', (.16, .30, .10), 0, .9))
S.render.engine = 'CYCLES'; S.view_settings.view_transform = 'AgX'; S.render.resolution_x, S.render.resolution_y = (1000, 800) if WHO in ('post', 'shop', 'bar', 'repair') or WHO.startswith('pair') or WHO in ('tall', 'market') else (800, 1000); S.cycles.samples = 32; S.cycles.use_denoising = True; S.cycles.transparent_max_bounces = 40
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'
for n, loc, tgt in SHOTS:
    c_ = bpy.data.cameras.new(n); c_.lens = 42; S.camera = aim(bpy.data.objects.new(n, c_), loc, tgt); S.render.filepath = os.path.join(os.environ.get('NC_OUT', OUT+r'\renders'), FILE+'_%s.png' % n); bpy.ops.render.render(write_still=True)
print('ALLDONE'); sys.stdout.flush(); os._exit(0)
