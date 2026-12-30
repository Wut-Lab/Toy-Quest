# Cog Soldier: a soldier put together from cogs and sprockets. An open cog is its head, on it a tall hat like the nutcrackers', and its sword is a big sewing needle.
# blender -b --factory-startup --python cog_soldier.py            -> test pictures cog_soldier_0..3.png
# add "-- final" to also write assets\models\cog_soldier.glb
# Parts the games move: SoldierLeg_L, _R (stride), SoldierArm_L, _R (_R holds the needle), SoldierHead, SoldierKey (turns), SoldierGear1, 2, 3 (turn in its chest)
exec(open(r'C:\BlenderAndAI\tools\build_scripts\swan.py').read().split('\ndef make_swan(')[0])
CRED = mat('SoldierRed', (.50, .022, .020), .15, .28, 0, .7); BLACK = mat('SoldierBlack', (.012, .012, .016), 0, .30, 0, .6)
def upright(obs, c, M=None): return [xform(q, T3(c) @ TO['X'] @ (M or Matrix())) for q in obs]      # a wheel facing forward
def sideways(obs, c): return [xform(q, T3(c) @ R3(pi/2, 4, 'X')) for q in obs]
def flat_(obs, c): return [xform(q, T3(c)) for q in obs]
def ringcog(*a):                                          # only the toothed ring, without its spokes
    o, *rest = cog(*a); [bpy.data.objects.remove(q) for q in rest]; return [o]
def rim(R, r, th, m): return hoop([(r, -th/2), (R, -th/2), (R, th/2), (r, th/2)], m, 40)
def make_soldier():
    root = empty('CogSoldier')
    # ---- body: a red cog for a coat, with an opening where three smaller ones turn, on a stack of flat ones
    b = upright(ringcog(.098, 14, .052, CRED, .066, .012), (0, 0, .272))+upright([lathe('back', [(1e-4, -.020), (.070, -.020), (.070, -.012), (1e-4, -.012)], DARK, 32)], (0, 0, .272))
    b += upright([rim(.074, .063, .060, BRASS)], (0, 0, .272))
    b += flat_(cog(.060, 11, .016, BRASS), (0, 0, .176))+flat_(cog(.046, 9, .016, COPPER), (0, 0, .160))+[rod((0, 0, .168), .020, .060, STEEL)]
    b += [rod((0, 0, .325), .0085, .230, STEEL, 'Y', .002, 16), rod((0, 0, .372), .013, .040, STEEL)]+flat_(cog(.030, 8, .010, BRASS), (0, 0, .366))
    for s in (1, -1): b += flat_(cog(.041, 9, .012, BRASS), (0, s*.112, .345))+[xform(lathe('knob', ball(.018, 0, 10, .7), CRED, 20, angle=180), T3((0, s*.112, .352)))]      # shoulder cogs
    part('SoldierBody', b, root, (0, 0, .17))
    for n, y, z, r_, teeth, m in ((1, -.014, -.014, .036, 12, BRASS), (2, .029, .021, .022, 8, STEEL), (3, -.026, .036, .017, 7, COPPER)):
        M = T3((.004+.003*n, y, .272+z)) @ TO['X']; part('SoldierGear%d' % n, [xform(q, M) for q in cog(r_, teeth, .010, m)]+[xform(lathe('hub', [(1e-4, .005), (r_*.42, .005), (r_*.36, .010), (1e-4, .011)], DARK if n == 1 else BRASS, 16), M)]+[xform(lathe('rivet', ball(r_*.11, .005, 6, .6), DARK, 8, angle=180), M @ T3((r_*.62*cos(a), r_*.62*sin(a), 0))) for a in (i*pi/2 for i in range(4))], root, M.translation)
    # ---- legs: rods with a cog for a knee, on sprocket shoes
    for s, n in ((1, 'L'), (-1, 'R')):
        y = s*.036; g = [rod((0, y, .118), .0095, .080, STEEL, 'Z', .002, 14), rod((0, y, .055), .0115, .060, STEEL, 'Z', .002, 14)]+sideways(cog(.025, 9, .018, BRASS), (0, y, .092))+sideways([lathe('pin', ball(.010, 0, 8, 1.2), CRED, 14, angle=180)], (0, y, .092))
        g += flat_(cog(.036, 9, .018, BLACK), (.012, y, .010))+flat_(cog(.026, 8, .014, BRASS), (.004, y, .025)); part('SoldierLeg_'+n, g, root, (0, y, .158))
    # ---- arms
    def arm(s, E, H):
        SH = Vector((0, s*.112, .328)); E, H = Vector(E), Vector(H); q = [tube([SH, E], lambda t: .0095, STEEL, 12), tube([E, H], lambda t: .0105, STEEL, 12)]
        q += sideways(cog(.021, 8, .018, COPPER), E)+[xform(o, T3(H)) for o in cog(.022, 8, .022, BRASS)]+[xform(lathe('hand', ball(.017, 0, 10), CRED, 18, angle=180), T3(H))]; return q, SH
    a, p = arm(1, (-.014, .134, .262), (.030, .132, .204)); part('SoldierArm_L', a, root, p)
    H = Vector((.082, -.128, .236)); a, p = arm(-1, (-.006, -.136, .258), H)
    a += [tube([H+Vector((0, 0, z)) for z in (-.050, -.02, .10, .20, .270, .300)], lambda t: .0062*(1 if t < .62 else max(.06, 1-(t-.62)/.38)), STEEL, 12)]                      # the needle, its thread's eye for a pommel
    a += [tube([H+Vector((0, .0105*sin(t), -.072+.024*cos(t))) for t in [2*pi*k/20 for k in range(21)]], lambda t: .0042, STEEL, 8)]+[xform(o, T3(H+Vector((0, 0, .030)))) for o in cog(.030, 10, .009, BRASS)]
    a += [tube(curve([H+Vector(v) for v in ((0, .004, -.076), (.012, .020, -.090), (.004, .034, -.118), (.018, .030, -.146), (.006, .046, -.168))], 20), lambda t: .0030, CRED, 6)]      # and a bit of red thread
    part('SoldierArm_R', a, root, p)
    # ---- head: an open cog, nothing in it; on top the hat
    HZ = .448; h = upright(ringcog(.070, 12, .036, BRASS, .040, .01), (0, 0, HZ))+upright([rim(.045, .036, .044, COPPER)], (0, 0, HZ))
    h += [xform(q, T3((-.003, 0, 0)) @ R3(-.06, 4, 'Y')) for q in [*flat_(cog(.064, 16, .010, BLACK), (0, 0, .512)), lathe('shako', [(1e-4, .515), (.047, .515), (.050, .600), (.054, .628), (1e-4, .632)], BLACK, 36), lathe('band', [(.047, .517), (.0505, .519), (.0510, .533), (.048, .535)], BRASS, 36), lathe('band2', [(.0525, .610), (.0565, .613), (.0580, .627), (.054, .633), (1e-4, .634)], BRASS, 36),
        *upright(cog(.024, 9, .008, BRASS), (.052, 0, .572)), *upright([lathe('gem', ball(.0105, 0, 8, .7), CRED, 16, angle=180)], (.057, 0, .572))]]
    PQ = curve([V(.030, .628), V(.034, .668), V(.022, .708), V(-.008, .728)], 20); h.append(tube(PQ, lambda t: .0165*max(.10, sin(pi*(.14+.80*t))**.8), CRED, 12)); part('SoldierHead', h, root, (0, 0, .385))
    # ---- the key in its back
    K = T3((-.030, 0, .272)) @ R3(-pi/2, 4, 'Y') @ R3(pi/2, 4, 'Z') @ Matrix.Scale(.62, 4); k = [lathe('shaft', [(1e-4, -.02), (.0085, -.02), (.0085, .075), (1e-4, .076)], BRASS, 16)]
    for s in (1, -1): k.append(tube([Vector((0, s*.046+.034*cos(a), .088+.029*sin(a))) for a in [2*pi*j/28 for j in range(29)]], lambda t: .0092, BRASS, 10))
    part('SoldierKey', [xform(o, K) for o in k], root, K.translation); face_front(root); return root
toy, NAME = make_soldier(), 'cog_soldier'
exec(open(SP+r'\toy_views.py').read())
