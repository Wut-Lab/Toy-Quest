import sys, os
SP = r'C:\BlenderAndAI\tools\build_scripts'; HERE = r'C:\BlenderAndAI\tools\build_scripts'
exec(open(SP+r'\rats.py').read().split('# ------------------------------------------------ 1. CANDY CANE')[0].replace("os.path.dirname(os.path.abspath(__file__))", "SP"))
s_ = open(SP+r'\fairy.py').read(); exec(s_[s_.index('def spline('):s_.index('def make_fairy(')])
game = 'game' in sys.argv; final = 'final' in sys.argv; TAG = 'game' if game else 'full'
def glass(name, col, a=.42, tr=.80, rough=.04):      # game copy: see-through colour; Blender copy: real bending glass
    m = mat('Glass_'+name, col, 0, rough, 0, 1); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs
    if game: b['Alpha'].default_value = a; m.use_backface_culling = True
    else: b['Transmission Weight'].default_value = tr; b['IOR'].default_value = 1.22
    return m
AQUA = glass('Aqua', (.36, .93, .96)); COBALT = glass('Cobalt', (.05, .20, .85), .80, .35); ROSE = glass('Rose', (.98, .25, .55), .80, .35); VIOLET = glass('Violet', (.50, .26, .92), .72, .45)
AMBER = glass('Amber', (1, .43, .03), .90, .30); MILK = mat('Glass_Milk', (.96, .97, 1), 0, .08, 0, 1); INK = mat('EyeInk', (.012, .010, .014), 0, .12, 0, 1); GLINT = mat('EyeGlint', (.95, .95, .95), 0, .2)
SWB = mat('Glass_SwirlBlue', (.03, .16, .80), 0, .1, 0, 1); SWR = mat('Glass_SwirlRose', (.95, .16, .45), 0, .1, 0, 1); MOUTH = mat('Glass_Mouth', (.55, .03, .07), 0, .2)

if game:                                             # the game room is pale, so its copy is richer and only the body is see-through
    for m, col, a in ((AQUA, (.015, .40, .50), .60), (COBALT, (.008, .06, .62), 1), (ROSE, (.80, .03, .22), 1), (VIOLET, (.20, .05, .66), 1), (AMBER, (.90, .22, .004), 1), (SWB, (.006, .05, .60), 1), (SWR, (.85, .03, .22), 1)):
        i = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs; i['Base Color'].default_value = (*col, 1); i['Alpha'].default_value = a
def V(x, z, y=0): return Vector((x, y, z))
def blob(c, r, m, M=None, n=14, seg=28):
    o = xform(lathe('blob', ball(1, 0, n), m, seg, angle=180), Matrix.Diagonal((*r, 1)))
    if M: xform(o, M)
    return xform(o, T3(c))
def frame(Q, i):                                     # steady side / up directions along a path in the XZ plane
    t = (Q[min(i+1, len(Q)-1)]-Q[max(i-1, 0)]).normalized(); s = Vector((0, 1, 0)); return t, s, t.cross(s)
def swirl(Q, rad, k, turns, ph, w, m, i0, i1):       # ribbon of colour twisting inside the glass
    P = []
    for j in range(97):
        x = i0+(i1-i0)*j/96; i = min(len(Q)-2, int(x)); p = Q[i].lerp(Q[i+1], x-i); t, s, u = frame(Q, i); a = ph+2*pi*turns*j/96; r = rad(x/(len(Q)-1))*k; P.append(p+s*r*cos(a)+u*r*sin(a))
    return tube(P, lambda t: w*max(.05, sin(pi*t))**.6, m, 8)

def make_goose():
    root = empty('GlassGoose')
    # ---- body: blown glass with ribbons twisting inside
    BQ = curve([V(.142, .232), V(.06, .215), V(-.045, .213), V(-.130, .245), V(-.205, .312)], 48)
    BR = spline([(0, .001), (.025, .034), (.07, .058), (.18, .092), (.36, .110), (.55, .100), (.74, .062), (.90, .026), (.97, .013), (1, .001)])
    b = [tube(BQ, BR, AQUA, 40)]
    for k, m in enumerate((SWB, MILK, SWR, MILK)): b.append(swirl(BQ, BR, .66, 1.35, pi/2*k, .0105 if k % 2 == 0 else .0050, m, 4, 45))
    random.seed(8)
    for k in range(16):                              # gold leaf and bubbles caught in the glass
        i = random.randint(8, 34); a = random.random()*6.28; r = BR(i/48)*random.uniform(.2, .85); t, s, u = frame(BQ, i); b.append(blob(BQ[i]+s*r*cos(a)+u*r*sin(a), (.0042,)*3 if k % 2 else (.006, .005, .002), MILK if k % 2 else GOLD, None, 6, 8))
    for s, ang, m, L in ((0, .95, VIOLET, .066), (1, .62, ROSE, .058), (-1, .62, COBALT, .058)):     # drops for a tail
        d = Vector((-cos(ang), s*.42, sin(ang))).normalized(); p = V(-.182, .292); b.append(xform(lathe('drop', [(1e-4, -.004), (.007, 0), (.0135, L*.55), (.0165, L*.80), (.0115, L*.96), (1e-4, L)], m, 20, angle=180), T3(p) @ along(d)))
    part('GooseBody', b, root, (0, 0, .215))
    # ---- feet
    for s, n in ((1, 'L'), (-1, 'R')):
        y = s*.052; g = [tube([V(.004, .145, y*.9), V(.002, .080, y), V(.004, .018, y)], lambda t: .0105, AMBER, 14), blob((.004, y, .080), (.0145, .0145, .0145), AMBER)]
        out = [(-.026, -.010), (-.030, 0), (-.026, .010), (.018, .018), (.070, .050), (.080, .044), (.066, .024), (.092, .006), (.092, -.006), (.066, -.024), (.080, -.044), (.070, -.050), (.018, -.018)]
        w = prism([(x, z) for x, z in out], -.0055, .0055, AMBER, .004); xform(w, T3((.004, y, .0058)) @ R3(s*.16, 4, 'Z') @ R3(pi/2, 4, 'X')); g.append(w)
        part('GooseFoot_'+n, g, root, (0, y, .13))
    # ---- neck and head
    NQ = curve([V(.068, .255), V(.112, .325), V(.112, .400), V(.092, .468), V(.112, .530), V(.140, .555)], 48); NR = spline([(0, .062), (.15, .056), (.35, .040), (.6, .031), (.85, .032), (1, .030)])
    h = [tube(NQ, NR, AQUA, 32), swirl(NQ, NR, .52, 2.2, 0, .0080, SWB, 5, 46), swirl(NQ, NR, .52, 2.2, pi, .0080, SWR, 5, 46)]
    HC = V(.142, .560); h.append(blob(HC, (.056, .046, .045), AQUA, R3(.10, 4, 'Y'), 18, 36)); h.append(blob(HC-Vector((.008, 0, .002)), (.026, .024, .024), MILK, None, 10, 20))
    for up, tilt in ((1, -.10), (-1, .42)):          # beak wide open in a honk
        q = []
        for k in range(17):
            t = k/16; L = .088 if up > 0 else .072; w = .027*(1-.42*t)*(1 if t < .82 else max(.06, cos((t-.82)/.18*pi/2))**.7); hh = (.021*(1-.72*t) if up > 0 else .011*(1-.5*t))*(1 if t < .85 else max(.1, cos((t-.85)/.15*pi/2))**.7)
            q.append([Vector((L*t, w*cos(a), up*max(0, up*sin(a))*hh+ (up*min(0, up*sin(a)))*.0035)) for a in [2*pi*j/24 for j in range(24)]])
        h.append(xform(obj('beak', rings(q), AMBER, 60), T3(HC+Vector((.044, 0, .004 if up > 0 else -.012))) @ R3(tilt, 4, 'Y')))
    h.append(blob(HC+Vector((.050, 0, -.006)), (.014, .017, .012), MOUTH)); h.append(blob(HC+Vector((.078, 0, -.018)), (.026, .0095, .0045), SWR, R3(.30, 4, 'Y')))
    for s in (1, -1):
        d = Vector((.62, s*.72, .30)).normalized(); p = HC+Vector((d.x*.056, d.y*.046, d.z*.045)); up_ = along(d)
        h += [xform(lathe('eye', ball(.0155, 0, 12, .55), MILK, 24, angle=180), T3(p) @ up_), xform(lathe('pupil', ball(.0105, 0, 12, .50), INK, 24, angle=180), T3(p+d*.0055+Vector((.0025, 0, -.001))) @ up_), blob(p+d*.0115+Vector((.002, s*-.002, .0045)), (.0028,)*3, GLINT, None, 6, 10)]
        o_ = p+d*.0065                               # cross little eyebrows
        h.append(tube(curve([o_+Vector((-.0145, -s*.0035, .0195)), o_+Vector((0, -s*.003, .0165)), o_+Vector((.0145, -s*.011, .0085))], 12), lambda t: .0048*max(.35, sin(pi*(.12+.76*t))), COBALT if not game else SWB, 10))
    for k, (dx, m, L) in enumerate(((-.012, VIOLET, .050), (-.026, ROSE, .046), (.001, COBALT, .042))):   # curled crest
        o_ = HC+Vector((dx, 0, .040)); P = [o_, o_+Vector((-.010, 0, L*.55)), o_+Vector((-.030, 0, L*.95)), o_+Vector((-.046, 0, L*.72)), o_+Vector((-.036, 0, L*.50))]; h.append(tube(curve(P, 24), lambda t: .0070*(1-.55*t), m, 12))
    # ---- jester's collar with bells
    CP = NQ[13]; ct = frame(NQ, 13)[0]; CM = T3(CP) @ along(ct); r0 = NR(13/48)
    c = [lathe('ring', [(r0-.004, -.006), (r0+.006, -.006), (r0+.009, 0), (r0+.006, .006), (r0-.004, .006)], GOLD, 40)]
    for k in range(8):
        a0 = 2*pi*k/8; half = pi/8*1.02; rs = []
        for j in range(15):
            t = j/14; r = r0+.004+.046*t; z = .001-.034*t**1.6+.006*sin(pi*t); w = half*(1-t)**.75*(r0+.02)/r if t < 1 else .01
            rs.append([Vector((r*cos(a0+w*u), r*sin(a0+w*u), z+.0022)) for u in (-1, -.5, 0, .5, 1)]+[Vector((r*cos(a0+w*u), r*sin(a0+w*u), z-.0022)) for u in (1, .5, 0, -.5, -1)])
        c.append(obj('point', rings(rs), ROSE if k % 2 else COBALT, 50)); tip = Vector(((r0+.052)*cos(a0), (r0+.052)*sin(a0), -.038)); c.append(blob(tip, (.0088,)*3, GOLD, None, 10, 16)); c.append(xform(lathe('slot', [(.0084, -.0012), (.0096, 0), (.0084, .0012)], GOLDD, 16), T3(tip)))
    for o in c: xform(o, CM)
    part('GooseNeck', h+c, root, (.085, 0, .265))
    # ---- wings: fanned drops of coloured glass
    for s, n in ((1, 'L'), (-1, 'R')):
        hg = Vector((.040, s*.092, .262)); w = []
        for k, (ang, L, m) in enumerate(((.98, .150, VIOLET), (.62, .172, COBALT), (.28, .160, ROSE), (-.05, .132, AMBER))):
            FR = lambda t: max(1e-4, .029*(.42+.58*sin(pi/2*min(1, t/.70)))*max(0, 1-max(0, (t-.70)/.30)**2.2)**.5); f = lathe('feather', [(1e-4, 0)]+[(FR(t), L*t) for t in [.02+.68*k/12 for k in range(13)]+[.70+.30*sin(pi/2*k/10) for k in range(1, 11)]], m, 24, angle=180); f.data.transform(Matrix.Diagonal((1, .30, 1, 1)))
            d = Vector((-cos(ang), s*(.34+.10*k/3), sin(ang))).normalized(); z_ = d; y_ = (Vector((0, s, 0))-z_*(z_.y*s)).normalized(); x_ = y_.cross(z_)
            M = Matrix((x_, y_, z_)).transposed().to_4x4(); w.append(xform(f, T3(hg+y_*(.0035*(k-1.5))) @ M))
            w.append(tube([hg+y_*(.0035*(k-1.5)+.30*FR(t))+d*L*t for t in [.16+.06*j for j in range(10)]], lambda t: .0021, MILK, 8))
        w.append(blob(hg+Vector((.004, s*.006, 0)), (.021, .015, .021), GOLD)); part('GooseWing_'+n, w, root, hg)
    face_front(root); return root

goose = make_goose(); bpy.context.view_layer.update()
ch = goose.children_recursive; P = [o.matrix_world @ v.co for o in ch for v in o.data.vertices]
print('SIZE', [(round(min(p[i] for p in P), 3), round(max(p[i] for p in P), 3)) for i in range(3)], 'tris', sum(len(p.vertices)-2 for o in ch for p in o.data.polygons), [o.name for o in ch])
if final and game:
    for o in S.objects: o.select_set(o == goose or o in ch)
    bpy.ops.export_scene.gltf(filepath=OUT+r'\assets\models\glass_goose.glb', use_selection=True, export_format='GLB', export_animations=False, export_image_format='JPEG')
if not game: bpy.ops.wm.save_as_mainfile(filepath=HERE+r'\goose_only.blend')
v = s_[s_.index('# ---- test views'):s_.index("for s_, n_ in ((1, 'L')")]; exec(v)
S.cycles.samples = 48; c.lens = 108
for i, a in enumerate((30, -60) if not game else (30, 150)):
    goose.rotation_euler.z = radians(a); S.render.filepath = HERE+rf'\goose_{TAG}_{i}.png'; bpy.ops.render.render(write_still=True)
print('ALLDONE')
