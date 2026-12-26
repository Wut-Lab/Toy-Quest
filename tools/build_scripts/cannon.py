# Tin Cannon: a painted tin pop-gun cannon on two spoked wooden wheels, with a cork in its muzzle and a pull cord at the back.
# blender -b --factory-startup --python cannon.py          -> cannon_only.blend and test pictures cannon_0..2.png
# add "-- final" to also write assets\models\tin_cannon.glb
# Parts the games move: CannonWheels (roll), CannonCord (is tugged), CannonCork (flies out)
import sys, os
SP = r'C:\BlenderAndAI\tools\build_scripts'; HERE = SP
exec(open(SP+r'\rats.py').read().split('# ------------------------------------------------ 1. CANDY CANE')[0].replace("os.path.dirname(os.path.abspath(__file__))", "SP"))
s_ = open(SP+r'\fairy.py').read()
final = 'final' in sys.argv

TIN = mat('TinPaint', (.16, .30, .46), .35, .26, 0, .6)            # blue-grey enamel, like the tin scrap's colour
BAND = mat('TinRed', (.62, .035, .03), .15, .26, 0, .6); STAR = mat('TinCream', (.90, .80, .56), 0, .35, 0, .3)
BORE = mat('TinDark', (.03, .035, .045), .3, .6); CORK = mat('Cork', (.46, .25, .10), 0, .9); TWINE = mat('Twine', (.80, .68, .46), 0, .85)
AX = .205; TILT = radians(14)                        # height of the axle; how far the barrel points up
PIV = Vector((0, 0, .300)); B = T3(PIV) @ R3(-TILT, 4, 'Y') @ TO['X']      # barrel space: Z = along the barrel, from its pivot

def star(z, a, r, R, size):                          # a flat star lying on the barrel
    pts = [(size*(1 if k % 2 == 0 else .42)*cos(pi/2+pi*k/5), size*(1 if k % 2 == 0 else .42)*sin(pi/2+pi*k/5)) for k in range(10)]
    rows = []
    for h in (-.004, .0022):
        row = []
        for u, v in pts:
            b = a+u/R; row.append(((R+h)*cos(b), (R+h)*sin(b), z+v))
        rows.append(row)
    return obj('star', rings(rows), STAR, 30)

def bev(bm, w, seg=2): bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_face_angle(0) > .5], offset=w, segments=seg, affect='EDGES', profile=.5); return bm      # lighter edges than the shared one
def make_cannon():
    root = empty('TinCannon')
    # ---- barrel: turned tin, flared at the mouth
    tin = lathe('barrel', [(1e-4, -.176), (.040, -.174), (.066, -.160), (.079, -.138), (.082, -.115), (.080, -.02), (.071, .10), (.063, .215), (.066, .238), (.080, .262), (.0855, .278), (.0855, .290), (.080, .296), (.058, .296), (.054, .290), (.054, .235), (1e-4, .234)], TIN, 40, angle=50)
    inside = lathe('bore', [(.0535, .2935), (.0535, .236), (1e-4, .236)], BORE, 24); inside.data.flip_normals()
    b = [tin, inside]
    for z, r in ((-.112, .083), (.030, .078), (.205, .066)):                         # red bands, a brass ring on either side
        b.append(lathe('band', [(r-.012, z-.017), (r+.0022, z-.017), (r+.0012, z+.017), (r-.012, z+.017)], BAND, 32))
        for s in (-1, 1): b.append(lathe('ring', [(r-.010, z+s*.020-.0045), (r+.0052, z+s*.020-.0015), (r+.0052, z+s*.020+.0015), (r-.010, z+s*.020+.0045)], GOLD, 32, angle=60))
    b.append(lathe('lip', [(.076, .268), (.0885, .270), (.0915, .279), (.0885, .288), (.076, .290)], GOLD, 32, angle=60))
    b += [star(-.041, a, 0, .0800, .030) for a in (0, pi/2, pi, -pi/2)]              # a = 0 is down, pi is up once the barrel lies flat
    b += [lathe('neck', [(1e-4, -.166), (.018, -.170), (.015, -.186), (.022, -.192), (.022, -.198), (1e-4, -.200)], GOLD, 28, angle=50), xform(lathe('knob', ball(.026, 0, 10), GOLD, 20, angle=180), T3((0, 0, -.214)))]
    for o in b: xform(o, B)
    b.append(rod(PIV, .020, .236, GOLD, 'Y'))                                        # what it hangs on
    # ---- wooden carriage: two cheeks and a tail that rests on the ground
    for s in (-1, 1):
        y = s*.096; b.append(prism([(.105, .175), (.105, .255), (.050, .300), (.020, .318), (-.030, .318), (-.070, .285), (-.300, .075), (-.352, .018), (-.352, .004), (-.292, .004), (-.075, .165)], y-.011, y+.011, RED, .005))
        b.append(xform(lathe('cap', [(1e-4, 0), (.030, 0), (.030, .004), (.022, .009), (1e-4, .010)], GOLD, 28), T3((0, y+s*.010, .300)) @ R3(-s*pi/2, 4, 'X')))
    b += [box((-.318, 0, .024), (.050, .196, .034), RED, .006), box((-.190, 0, .128), (.034, .190, .026), RED, .005), box((.080, 0, .198), (.040, .190, .040), RED, .006), rod((0, 0, AX), .016, .300, PINE, 'Y')]
    part('CannonBody', b, root)
    # ---- wheels: pine rims and spokes, red hubs
    w = []; R = AX
    for s in (-1, 1):
        y = s*.140; M = T3((0, y, AX)) @ TO['Y']; prof = [(R-.036, -.016), (R-.004, -.016), (R, -.012), (R, .012), (R-.004, .016), (R-.036, .016), (R-.036, -.016)]
        bm = bmesh.new(); n = 40; vs = [[bm.verts.new((r*cos(2*pi*k/n), r*sin(2*pi*k/n), z)) for k in range(n)] for r, z in prof[:-1]]
        for p, q in zip(vs, vs[1:]+vs[:1]):
            for k in range(n): bm.faces.new((p[k], p[(k+1) % n], q[(k+1) % n], q[k]))
        w.append(xform(uv(obj('rim', bm, PINE, 40), 'X'), M))
        for k in range(8):
            a = 2*pi*k/8; w.append(xform(uv(lathe('spoke', [(.0095, .030), (.0125, .070), (.0085, .110), (.0110, R-.030)], PINE, 8, angle=70), 'Z', True), M @ R3(a, 4, 'Z') @ R3(pi/2, 4, 'Y')))
        w.append(xform(uv(lathe('hub', [(1e-4, -.027), (.034, -.027), (.041, -.020), (.041, .020), (.034, .027), (1e-4, .027)], RED, 28), 'X'), M))
        w.append(xform(lathe('nut', ball(.016, 0, 10, .7), GOLD, 20, angle=180), T3((0, y+s*.028, AX)) @ TO['Y']))
    part('CannonWheels', w, root, (0, 0, AX))
    # ---- pull cord: tied round the neck of the knob, with a wooden bead to hold
    K = B @ Vector((0, 0, -.183)); E = Vector((-.385, 0, .118)); d = [tube([K+Vector((.021*sin(a)*sin(TILT), .021*cos(a), .021*sin(a))) for a in [2*pi*k/20 for k in range(21)]], lambda t: .0062, TWINE, 8)]
    P = [K+Vector((-.004, 0, -.022))]; C1 = P[0]+Vector((-.045, 0, .004)); C2 = E+Vector((.012, 0, .085))
    for k in range(1, 15): t = k/14; P.append(P[0]*(1-t)**3+C1*3*t*(1-t)**2+C2*3*t*t*(1-t)+E*t**3)
    d += [tube(P, lambda t: .0060, TWINE, 8), xform(uv(lathe('bead', ball(.030, 0, 10, .92), YEL, 20, angle=180), 'Z', True), T3(E+Vector((0, 0, -.020)))), xform(lathe('knot', ball(.010, 0, 8), TWINE, 12, angle=180), T3(E+Vector((0, 0, -.050))))]
    part('CannonCord', d, root, K)
    # ---- the cork
    c0 = B @ Vector((0, 0, .300)); q = xform(uv(lathe('cork', [(1e-4, -.044), (.050, -.044), (.0535, -.004), (.0565, .030), (.053, .036), (1e-4, .037)], CORK, 28), 'Z', True), B @ T3((0, 0, .300)))
    part('CannonCork', [q], root, c0)
    face_front(root); return root

cannon = make_cannon(); bpy.context.view_layer.update()
ch = cannon.children_recursive; P = [o.matrix_world @ v.co for o in ch for v in o.data.vertices]
print('SIZE', [(round(min(p[i] for p in P), 3), round(max(p[i] for p in P), 3)) for i in range(3)], 'tris', sum(len(p.vertices)-2 for o in ch for p in o.data.polygons), [(o.name, tuple(round(x, 3) for x in o.location)) for o in ch])
if final:
    for o in S.objects: o.select_set(o == cannon or o in ch)
    f = OUT+r'\assets\models\tin_cannon.glb'; bpy.ops.export_scene.gltf(filepath=f, use_selection=True, export_format='GLB', export_animations=False, export_image_format='JPEG', export_image_quality=70); print('GLB', os.path.getsize(f)//1024, 'KB')
v = s_[s_.index('# ---- test views'):s_.index("for s_, n_ in ((1, 'L')")]; exec(v)
S.cycles.samples = 48; c.lens = 92; S.render.resolution_x = 900
cannon.rotation_euler.z = radians(40); bpy.ops.wm.save_as_mainfile(filepath=HERE+r'\cannon_only.blend')
for i, a in enumerate((40, -80, 150)):
    if 'only' in sys.argv and sys.argv[-1] != str(i): continue
    cannon.rotation_euler.z = radians(a); S.render.filepath = HERE+rf'\cannon_{i}.png'; bpy.ops.render.render(write_still=True)
print('ALLDONE')
