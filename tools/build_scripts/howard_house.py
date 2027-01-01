# Howard's house, as gray as he is, with the brass goggles from his hat for an attic window, and the stone owl that stands out front.
# blender -b --factory-startup --python howard_house.py -- kit          -> assets\models\howard_house.glb (house_howard, owl_statue) and the pictures howard_house_*.png (his room inside: homes.py, "howard")
# It stands on the plot across from the players' own house and is as big as that one (player_house.py, whose helpers it borrows), so they share their sizes in layout.py.
# town_kit.py puts both pieces into home_kit.glb, so run that afterwards.
BS = r'C:\BlenderAndAI\tools\build_scripts'+'\\'; own = open(BS+'player_house.py', encoding='utf8').read()
exec(own.split("\nroot = empty('house_player')")[0])
# (the front lies in the shade of a pink evening sky: a true gray turns lavender there, so these lean towards yellow)
STONE = mat('HowardTrim', (.36, .325, .26), 0, .9); STONE2 = mat('HowardTrimDark', (.19, .175, .145), 0, .9); WALL = mat('HowardWall', (.30, .27, .215), 0, .8); WALL3 = mat('HowardWallLight', (.68, .615, .49), 0, .8); WALL2 = mat('HowardGable', (.29, .262, .21), 0, .8); OWL_ = mat('OwlStone', (.74, .67, .53), 0, .9); OWL2 = mat('OwlStoneDark', (.44, .40, .315), 0, .9)
ROOF = mat('HowardRoof', (.125, .118, .105), 0, .75); ROOF2 = mat('HowardRoofLight', (.20, .188, .165), 0, .75); TEAL = mat('HowardTeal', (.03, .24, .25), 0, .5); LENS = mat('HowardLens', (.05, .42, .40), 0, .25, .5, 1)
keep = DARK, GREY, CREAM; DARK, GREY, CREAM = ROOF, ROOF2, STONE; slope = []; slope_roof(slope); DARK, GREY, CREAM = keep      # the same shingles in his colors

root = empty('house_howard'); g = slope+[box((0, 0, Z0/2), (2*W+.14, 2*D+.14, Z0), STONE2, .014)]
for k in range(8): g.append(box((0, 0, Z0+H*(k+.5)/8), (2*W, 2*D, H/8), (WALL, WALL3)[k % 2], .011, 'X'))      # gray and light gray boards in turn
for k in range(round(W*math.tan(ANG)/.112)):
    z0 = Z0+H+k*.112; z1 = min(z0+.112, RIDGE-.004); a, b_ = [(RIDGE-z)/math.tan(ANG) for z in (z0, z1)]; g.append(prism([(-a, z0), (a, z0), (b_, z1), (-b_, z1)], -D, D, WALL2, .009))
for x in (1, -1):
    for y in (1, -1): g += [box((x*W, y*D, Z0+H/2), (.085, .085, H), STONE2, .010, 'Z'), box((x*W, y*D, Z0+.03), (.115, .115, .06), STONE, .010), box((x*W, y*D, Z0+H-.02), (.110, .110, .035), STONE, .008)]
g += [box((0, 0, Z0+H), (2*W+.030, 2*D+.030, .045), STONE, .008, 'X'), box((0, 0, Z0+.03), (2*W+.030, 2*D+.030, .06), STONE2, .008, 'X')]
g += [box((.27, .16, RIDGE-.10), (.15, .15, .42), STONE, .010, 'Z'), box((.27, .16, RIDGE+.105), (.195, .195, .040), STONE2, .010), rod((.27, .16, RIDGE+.150), .048, .07, ROOF, seg=24), rod((.27, .16, RIDGE+.187), .036, .006, HOLE, seg=20)]      # chimney
# the goggles in the gable, and below them a small brass beak: seen from the road, the house looks back at you
for s in (1, -1): g += [xform(disc(.118, -D-.040, -D+.004, WALNUT, .006, 32), T3((s*.150, 0, 1.150))), xform(ring(.100, .030, -D-.046, GOLD), T3((s*.150, 0, 1.150))), xform(disc(.090, -D-.058, -D-.030, LENS, .003, 28), T3((s*.150, 0, 1.150)))]
g += [box((0, -D-.040, 1.165), (.085, .026, .026), GOLD, .006)]+[box((s*.315, -D-.024, 1.150), (.10, .030, .048), WALNUT, .005) for s in (1, -1)]
g += [xform(prism([(-.040, .045), (.040, .045), (0, -.055)], -D-.060, -D-.010, GOLD, .008), T3((0, 0, 1.050)))]
# front: a teal door with a lantern on either side, a window next to each
g += door('HowardDoor', root, .25, .49, Z0, -D, TEAL); g.append(box((0, -D-.12, .020), (.36, .15, .040), STONE2, .012))
for s in (1, -1):
    g += [box((s*.190, -D-.025, .470), (.018, .060, .018), GOLD, .003), box((s*.190, -D-.055, .420), (.045, .045, .070), GLOW, .004), box((s*.190, -D-.055, .461), (.060, .060, .014), ROOF, .004), box((s*.190, -D-.055, .380), (.056, .056, .012), ROOF, .003)]
    g += put(window(.17, .22, TEAL), T3((s*.405, -D, .36)) @ Matrix.Diagonal((.80, 1, 1, 1)))
    g += put(window(.15, .17), T3((s*.34, -D, .80)))+put(window(.22, .22, TEAL), T3((s*W, 0, .36)) @ RZ(s*pi/2))+put(window(.15, .17), T3((s*W, 0, .80)) @ RZ(s*pi/2))+put(window(.17, .20, TEAL), T3((s*.30, D, .36)) @ RZ(pi))
star8 = lambda r, y0, y1, m, q=.38: prism([((r if k % 4 == 0 else r*.66 if k % 2 == 0 else r*q)*sin(pi*k/8), (r if k % 4 == 0 else r*.66 if k % 2 == 0 else r*q)*cos(pi*k/8)) for k in range(16)], y0, y1, m, .002)
# a lookout over the door, with a telescope turned to the mountain and a big compass on its railing
BY = -D-.20; BX = .245; BZ = .632                          # front edge, half width and floor of the lookout
g += put(window(.16, .24), T3((0, -D, .790)))+[box((0, (BY-D)/2, BZ-.012), (2*BX, .20, .024), WALNUT, .005, 'X'), box((0, BY+.008, BZ-.022), (2*BX+.02, .022, .044), TEAL, .005, 'X')]
for s in (1, -1):
    g += [box((s*(BX-.008), (BY-D)/2, BZ-.022), (.022, .20, .044), TEAL, .005), box((s*(BX-.012), BY+.012, BZ+.075), (.026, .026, .17), STONE, .004, 'Z'), sphere((s*(BX-.012), BY+.012, BZ+.178), .021, GOLD, 1, 12), box((s*(BX-.012), (BY-D)/2, BZ+.140), (.020, .19, .018), TEAL, .004)]
    g += [box((s*(BX-.012), BY+.012+.045*k, BZ+.066), (.012, .012, .135), CREAM, .002) for k in (1, 2, 3)]+[box((s*x, BY+.012, BZ+.066), (.012, .012, .135), CREAM, .002) for x in (.125, .160, .195)]
    g.append(xform(prism([(0, .135), (-.155, .135), (-.155, .115), (-.085, .085), (-.040, .040), (-.022, 0), (0, 0)], -.014, .014, TEAL, .004), T3((s*.222, -D, BZ-.158)) @ RZ(pi/2)))
g.append(box((0, BY+.012, BZ+.140), (2*BX-.02, .022, .018), TEAL, .004, 'X')); CY = BY-.004; CZ = BZ+.066
g += [xform(disc(.100, CY-.018, CY+.010, TEAL, .005, 32), T3((0, 0, CZ))), xform(ring(.100, .014, CY-.016, GOLD), T3((0, 0, CZ))), xform(star8(.086, CY-.034, CY-.014, CREAM), T3((0, 0, CZ))), sphere((0, CY-.036, CZ), .014, GOLD, 1, 12)]
TM = T3((.085, -D-.115, .872)) @ Vector((-.80, -.38, .40)).to_track_quat('Z', 'Y').to_matrix().to_4x4()
g += [xform(rod((0, 0, z), r, l, m, seg=20), TM) for z, r, l, m in ((-.125, .020, .10, GOLD), (-.178, .026, .016, WALNUT), (-.030, .027, .13, TEAL), (.085, .034, .13, GOLD), (.155, .041, .022, GOLD), (.030, .037, .014, GOLD), (-.088, .030, .012, GOLD))]+[xform(rod((0, 0, .1665), .033, .002, LENS, seg=20), TM)]
for a in (.4, 2.5, 4.6):                                    # its three legs
    f = Vector((.085+.050*cos(a), -D-.115+.050*sin(a), BZ)); t = Vector((.085, -D-.115, .855)); g.append(xform(rod((0, 0, 0), .0075, (t-f).length, WALNUT, seg=8), Matrix.Translation((f+t)/2) @ (t-f).to_track_quat('Z', 'Y').to_matrix().to_4x4()))
# his luggage beside the door, ready since the day before yesterday: trunk, suitcase, hat box and a roll of maps
LX, LY = .405, -D-.085
g += [box((LX, LY, .055), (.210, .115, .100), TEAL, .008, 'X'), box((LX, LY, .083), (.216, .121, .008), GOLD, .002)]+[box((LX+x, LY, .055), (.018, .123, .108), WALNUT, .003) for x in (-.062, .062)]+[box((LX, LY-.060, .078), (.022, .010, .026), GOLD, .003)]
g += put([box((0, 0, .030), (.155, .090, .060), WALNUT, .007, 'X'), box((0, 0, .030), (.158, .093, .006), CREAM, .001), box((0, -.046, .046), (.042, .010, .008), GOLD, .002)]+[box((x, y, .030), (.020, .018, .063), GOLD, .003) for x in (-.070, .070) for y in (-.037, .037)], T3((LX-.012, LY+.004, .106)) @ RZ(.16))
g += [rod((LX-.030, LY+.004, .194), .040, .056, CREAM, seg=24), rod((LX-.030, LY+.004, .220), .044, .014, TEAL, seg=24), rod((LX-.030, LY+.004, .190), .0412, .010, TEAL, seg=24)]
g += [xform(rod((0, 0, .11), .017, .22, CREAM, seg=14), T3((LX+.132, LY+.010, 0)) @ R3(.16, 4, 'X')), xform(rod((0, 0, .214), .020, .018, GOLD, seg=14), T3((LX+.132, LY+.010, 0)) @ R3(.16, 4, 'X')), xform(rod((0, 0, .012), .020, .018, GOLD, seg=14), T3((LX+.132, LY+.010, 0)) @ R3(.16, 4, 'X'))]
# an arrow on the roof that turns to wherever the next town is
vz = RIDGE+.05; vy = -D+.14; g += [rod((0, vy, vz+.13), .010, .26, GOLD, seg=10), sphere((0, vy, vz+.09), .030, GOLD, 1, 12), sphere((0, vy, vz+.27), .018, GOLD, 1, 10)]
g += put([box((0, 0, 0), (.34, .012, .014), GOLD, .003), prism([(.16, -.040), (.25, 0), (.16, .040)], -.008, .008, GOLD, .002), prism([(-.17, 0), (-.25, .048), (-.20, .0), (-.25, -.048)], -.008, .008, TEAL, .002)], T3((0, vy, vz+.20)) @ RZ(.55))
part('HowardBody', g, root)
for o in root.children_recursive: o.location *= K*UP; o.data.transform(Matrix.Scale(K*UP, 4))

# ---- the owl, in game metres: carved from stone, on a round foot, with goggles of its own
STONE, STONE2 = OWL_, OWL2; owl = empty('owl_statue'); OF = .78                        # how high its foot is
g = [xform(lathe('foot', [(1e-4, 0), (.40, 0), (.40, .09), (.33, .13), (.28, .16), (.25, OF-.12), (.33, OF-.06), (.36, OF), (1e-4, OF)], STONE2, 28), Matrix())]
q = [xform(lathe('body', [(1e-4, 0), (.20, 0), (.275, .10), (.315, .28), (.300, .46), (.245, .60), (.225, .66), (1e-4, .66)], STONE, 28), T3((0, 0, 0)) @ Matrix.Diagonal((1, .86, 1, 1)))]
q += [xform(lathe('head', [(1e-4, 0), (.215, .01), (.275, .10), (.280, .20), (.235, .31), (.13, .375), (1e-4, .39)], STONE, 28), T3((0, -.01, .60)) @ Matrix.Diagonal((1, .88, 1, 1)))]
for s in (1, -1):
    q += [xform(lathe('ear', [(1e-4, 0), (.075, 0), (.055, .09), (1e-4, .22)], STONE, 12), T3((s*.165, -.03, .86)) @ R3(s*.42, 4, 'Y'))]
    q += [xform(disc(.118, -.05, .02, STONE2, .010, 24), T3((s*.112, -.215, .775)) @ RZ(s*.28)), xform(ring(.096, .030, -.055, GOLD), T3((s*.112, -.215, .775)) @ RZ(s*.28)), xform(disc(.080, -.060, -.030, LENS, .004, 22), T3((s*.112, -.215, .775)) @ RZ(s*.28))]
    # a wing laid against its side, with three long feathers showing below
    q += [xform(sphere((0, 0, 0), 1, STONE2, 1, 20), T3((s*.272, .01, .36)) @ R3(s*-.10, 4, 'Y') @ Matrix.Diagonal((.062, .165, .235, 1)))]+[xform(sphere((0, 0, 0), 1, STONE2, 1, 12), T3((s*.262, .05+.075*k, .20-.03*k)) @ Matrix.Diagonal((.045, .050, .16, 1))) for k in range(-1, 2)]
    q += [xform(sphere((0, 0, 0), .048, STONE2, .8, 10), T3((s*.10+t*.052, -.245, .030))) for t in (-1, 0, 1)]
q += [xform(lathe('beak', [(1e-4, 0), (.042, .03), (.030, .10), (1e-4, .13)], GOLD, 10), T3((0, -.262, .645)) @ R3(-.18, 4, 'X'))]
for r in range(4):                                         # feathers on its chest, row under row
    for k in range(4-r % 2): x = (k-(3-r % 2)/2)*.095; z = .50-.095*r; q.append(xform(arch(.085, .085, -.012, .012, STONE2, .006, 8), T3((x, -.262*math.sqrt(max(.2, 1-(x/.34)**2))+.012*(r == 0), z)) @ RZ(x*1.1) @ R3(pi, 4, 'Y')))
g += [xform(o, T3((0, 0, OF))) for o in q]; part('OwlStone', g, owl)
bpy.context.view_layer.update(); ALL = [root, owl]+list(root.children_recursive)+list(owl.children_recursive)
for o in [o for o in S.objects if o not in ALL]: bpy.data.objects.remove(o)
for n_, r_ in (('house', root), ('owl', owl)): P = [o.matrix_world @ v.co for o in r_.children_recursive for v in o.data.vertices]; print('SIZE', n_, [(round(min(p[i] for p in P), 2), round(max(p[i] for p in P), 2)) for i in range(3)], 'tris', sum(len(p.vertices)-2 for o in r_.children_recursive for p in o.data.polygons))
rest = own.split('\nfor i in {q.image')[1].replace('home_kit.glb', 'howard_house.glb').replace('player_house_%s', 'howard_house_%s')
rest = rest.replace("S.world = bpy.data.worlds.new('W')", "owl.location = (2.5, -5.0, 0); S.world = bpy.data.worlds.new('W')", 1).replace("for n, loc in (", "for n, loc in (('owl', (3.6, -8.4, 1.7)), ").replace("(0, 0, 3.7)); S.render", "(2.5, -5.0, .8) if n == 'owl' else (0, 0, 3.7)); S.render")
exec('for i in {q.image'+rest)
