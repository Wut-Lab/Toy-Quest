# Two more buildings for the village, dressed like the others: the post office and a three-story tower (their rooms: town_rooms.py).
# blender -b --factory-startup --python town_houses.py -- kit post|tower          -> assets\models\post_office.glb or tower.glb and the pictures post_office_*.png / tower_*.png
# Built at toy size like the houses in world.py (front faces -Y), then enlarged. Doors are parts of their own, hinged at their own origin.
import sys, os
if 'kit' not in sys.argv: sys.argv.append('kit')
exec(open(r'C:\BlenderAndAI\tools\build_scripts\station.py', encoding='utf8').read().split('\n# ------------------------------------------------ the train.')[0])
WHO = 'tower' if 'tower' in sys.argv else 'post'; FILE = {'post': 'post_office', 'tower': 'tower'}[WHO]; Z0 = .05; g = []
PAPERW = mat('PaperWhite', (.92, .89, .80), 0, .7)

# ------------------------------------------------ what both are made of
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
def parcel(x, y, z, w, d, h, m, tie=RED, a=0): return put([box((0, 0, h/2), (w, d, h), m, .006), box((0, 0, h/2), (.014, d+.006, h+.006), tie, .002), box((0, 0, h/2), (w+.006, .014, h+.006), tie, .002)]+[xform(sphere((0, 0, 0), .016, tie, .5, 8), T3((s*.017, 0, h+.008))) for s in (1, -1)], T3((x, y, z)) @ RZ(a))
def dove(s=1, m=None):                                     # folded paper, looking along -X
    m = m or PAPERW; o = [prism([(-.10, .01), (-.05, .045), (.03, .02), (.11, .055), (.09, .0), (.0, -.035), (-.05, -.01)], -.008, .008, m, .001)]
    for e in (1, -1): o.append(xform(prism([(-.045, .0), (.035, .0), (.075, .125), (.01, .10)], -.003, .003, m, 0), T3((0, e*.006, .010)) @ R3(-e*.75, 4, 'X')))
    return put(o, Matrix.Scale(s, 4))

root = empty('house_'+WHO)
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

# ------------------------------------------------ enlarged, saved, and looked at with somebody beside it
for o in root.children_recursive: o.location *= K*UP; o.data.transform(Matrix.Scale(K*UP, 4))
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
guest(r'slim\nutcracker_mini_%s.glb' % ('blue' if WHO == 'post' else 'red'), T3((-1.75, -4.9, 0) if WHO == 'post' else (-2.6, -5.2, 0)) @ RZ(-.3) @ Matrix.Scale(7.6, 4)); S.frame_set(1)
S.world = bpy.data.worlds.new('W'); S.world.use_nodes = True; b_ = S.world.node_tree.nodes['Background'].inputs; b_[0].default_value = (.50, .58, .72, 1); b_[1].default_value = .7
def aim(o, loc, tgt): o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); return o
l = bpy.data.lights.new('Sun', 'SUN'); l.energy = 3; l.angle = .06; l.color = (1, .84, .66); aim(bpy.data.objects.new('Sun', l), (-9, -13, 11), (0, 0, 0)); bpy.ops.mesh.primitive_plane_add(size=160); bpy.context.object.data.materials.append(mat('Lawn', (.16, .30, .10), 0, .9))
S.render.engine = 'CYCLES'; S.view_settings.view_transform = 'AgX'; S.render.resolution_x, S.render.resolution_y = (1000, 800) if WHO == 'post' else (800, 1000); S.cycles.samples = 32; S.cycles.use_denoising = True
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = d.type != 'CPU'
S.cycles.device = 'GPU'
for n, loc, tgt in SHOTS:
    c_ = bpy.data.cameras.new(n); c_.lens = 42; S.camera = aim(bpy.data.objects.new(n, c_), loc, tgt); S.render.filepath = os.path.join(os.environ.get('NC_OUT', OUT+r'\renders'), FILE+'_%s.png' % n); bpy.ops.render.render(write_still=True)
print('ALLDONE'); sys.stdout.flush(); os._exit(0)
