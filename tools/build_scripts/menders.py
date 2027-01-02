# The two who work at the toy repair shop in Minute City, in red and white, with the shop's symbol painted on their white hats.
#   thimble: she stands behind the desk: a white pleated apron over a red dress, dark hair in a bun with two needles in it, a tape measure round her neck (face and skirt: viola.py)
#   bodkin: he mends: a white coat with red cuffs, a walnut beard, and a red apron with a screwdriver and a ruler in its pocket (apron: gregg.py)
#   bertram: their old teacher, who sits at the station until you have been to the city: dark walnut, gray hair and beard, all in white with a plain red cross on his hat, a brown apron and a stethoscope
# blender -b --factory-startup --python menders.py -- thimble|bodkin|bertram            -> assets\models\<name>.glb; set NC_OUT to a folder for pictures
import sys, os
BS = r'C:\BlenderAndAI\tools\build_scripts'+'\\'; WHO = next(k for k in ('thimble', 'bodkin', 'bertram') if k in sys.argv); NAME = WHO.capitalize(); read = lambda f: open(BS+f, encoding='utf8').read()
def painted(P_, tree_, r, zc, a0=0, lift=.0004, step=.00022):       # the symbol on a round hat: every piece is bent round the front, measured against the hat itself
    o = []; PAINTS = {'ink': INK_, 'white': WHITE_, 'red': RED_}
    for k, p, l in repair_symbol():
        bm = bmesh.new(); bm.faces.new([bm.verts.new((x*r, 0, z*r)) for x, z in p]); bmesh.ops.triangulate(bm, faces=bm.faces[:])
        for _ in range(3):
            long_ = [e for e in bm.edges if e.calc_length() > r*.14]
            if long_: bmesh.ops.subdivide_edges(bm, edges=long_, cuts=1)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        for v in bm.verts:
            a = v.co.x/HAT_R; z = zc+v.co.z; d = Vector((sin(a), -cos(a), 0)); hit = tree_.ray_cast(Vector((0, HAT_Y, z))+d*.1, -d); v.co = Vector((0, HAT_Y, z))+d*((.1-hit[3] if hit[0] else HAT_R)+lift+step*l)
        bm.normal_update()
        for f in bm.faces:
            c = f.calc_center_median(); f.normal.dot(Vector((c.x, c.y-HAT_Y, 0))) < 0 and f.normal_flip()
        o.append(obj('paint', bm, PAINTS[k], 60))
    return o
if WHO == 'thimble':
    src = read('viola.py').split('# ---- her hair')[0]
    for a, b in (("(.008, .165, .185)", "(.56, .022, .022)"), ("(.36, .075, .016)", "(.050, .022, .012)"), ("(.17, .035, .010)", "(.035, .016, .010)"), ("(.10, .27, .07)", "(.16, .075, .025)")): assert a in src, a; src = src.replace(a, b)
    exec(src); exec(read('repair_kit.py')); INK_, WHITE_, RED_ = mat('MenderInk', (.02, .022, .028), 0, .6), mat('MenderWhite', (.90, .89, .85), 0, .55), mat('MenderRed', (.60, .018, .018), 0, .45); STEEL_ = mat('MenderSteel', (.62, .63, .66), .9, .3); TAPE = mat('MenderTape', (.88, .66, .16), 0, .6)
    v_ = read('viola.py'); hair = v_.split('# ---- her hair')[1].split('\n', 1)[1].split('    way = smooth(')[0]; exec(hair)      # the smooth hair with its parting, but no braids
    BUN = Vector((0, .0290, .1270)); new.append(egg(BUN, (.0150, .0120, .0140), HAIR))
    for k in range(3): new.append(tube([BUN+Vector(((.0136-.0036*k)*cos(b), .0030+.0042*k, (.0128-.0036*k)*sin(b))) for b in [2*pi*q/16 for q in range(17)]], .0030, HAIR, 8))
    new.append(tube([BUN+Vector((.0142*cos(b), -.0050, .0134*sin(b))) for b in [2*pi*q/16 for q in range(17)]], .0022, RED_, 8))
    for s in (1, -1): a_, b_ = BUN+Vector((s*-.0165, .004, -.0110)), BUN+Vector((s*.0185, .004, .0165)); new += [tube([a_, b_], [.0004, .0010], STEEL_, 8), egg(b_, (.0022, .0022, .0022), RED_), egg((s*.0345, -.0130, .1010), (.0021, .0021, .0021), GOLD)]
    # her cap: tall in front, white, with a red band
    HAT_R, HAT_Y, Z_ = .0262, -.0045, .1470; shell = lathe('cap', [(.0001, -.002), (.0244, -.002), (.0262, .0290), (.0245, .0322), (.0001, .0328)], WHITE_, 48); hat = [shell]+[lathe('band', [(.0246, -.0024), (.0262, -.0022), (.0265, .0026), (.0249, .0030)], RED_, 48), lathe('top', [(.0258, .0278), (.0271, .0280), (.0270, .0300), (.0256, .0302)], RED_, 48)]
    for o in hat: xform(o, T3((0, HAT_Y, Z_)))
    ht = BVHTree.FromPolygons([v.co.copy() for v in shell.data.vertices], [list(f.vertices) for f in shell.data.polygons]); onto('Head', new+hat+painted(P, ht, .0112, Z_+.0158))
    # a red pleated skirt with a white hem; a white apron over it
    exec(v_.split('# ---- a pleated skirt')[1].split('\n', 1)[1].split('# ---- lace')[0].replace("onto('Hips', skirt)", "").replace("GOLD, 32))", "WHITE_, 32))"))
    g_ = read('gregg.py').split('# ---- the apron')[1].split('\n', 1)[1].split('# ---- saved')[0]; onto('Hips', skirt); g_ = g_.split('\nspine = ')[0]; exec(g_.replace("(.215, .095, .035), 0, .62", "(.90, .89, .85), 0, .6").replace("(.62, .42, .20), 0, .7", "(.60, .018, .018), 0, .5").replace("(.10, .040, .015), 0, .6", "(.60, .018, .018), 0, .5"))
    def low_(zs, half, gap, cols=20):                      # an apron that lies on the skirt
        G = [[max(out_(half(z)*(2*c/cols-1)+e, z) for e in (-.10, -.05, 0, .05, .10)) for c in range(cols+1)] for z in zs]
        return lambda i, c, o: Vector((sin(half(zs[i])*(2*c/cols-1))*(G[i][c]+gap+o), AX-cos(half(zs[i])*(2*c/cols-1))*(G[i][c]+gap+o), zs[i]))
    zs = [.0580-.0185*i/7 for i in range(8)]; ap = low_(zs, lambda z: .80, .0008); onto('Hips', [cloth(ap, 8, 20, TH, LEA), stitch(ap, 8, 20)]+[cord([Vector((sin(a)*(out_(a, .0565)+.0022), AX-cos(a)*(out_(a, .0565)+.0022), .0565)) for a in [2*pi*k/40 for k in range(41)]], .0016, STRAP)])
    bib = sheet(zb, hb, .0044)
    # the tape measure round her neck
    onto('Spine', [cloth(bib, 10, 16, TH, LEA), stitch(bib, 10, 16)]+[tube(smooth([(s*.0095, -.0300, .0660+(.005 if s > 0 else 0)), (s*.0115, -.0310, .0780), (s*.0160, -.0225, .0915), (s*.0175, .0020, .0955), (s*.0100, .0160, .0950), (0, .0185, .0945)], 6), .0021, TAPE, 8, .45) for s in (1, -1)])
else:
    g_ = read('gregg.py'); exec(g_.split('import sys, os, random')[1].split('# ---- frizzy hair')[0].replace('nutcracker_mini_green', 'nutcracker_mini_red').replace("SP = r", "import random; SP = r", 1)); exec(read('repair_kit.py'))
    INK_, WHITE_, RED_ = mat('MenderInk', (.02, .022, .028), 0, .6), mat('MenderWhite', (.90, .89, .85), 0, .55), mat('MenderRed', (.60, .018, .018), 0, .45); STEEL_ = mat('MenderSteel', (.62, .63, .66), .9, .3); GOLD = mat('MenderGold', (.86, .55, .13), .9, .3)
    exec(read('viola.py').split('def paint(')[1].split('def onto')[0].join(('def paint(', ''))); v_ = read('viola.py'); exec('def tube('+v_.split('def tube(')[1].split('new = []')[0])
    print('PAINTS', sorted({m.name for o in P.values() for m in o.data.materials}))
    OLD_ = WHO == 'bertram'; BROWN_ = (.19, .080, .030); DARK_ = (.27, .19, .15)
    for n_, c_, r_ in (('NC2_JacketRed', (.88, .87, .83), .5), ('NC2_RedLacquer', (.60, .018, .018), .35), ('NC2_HatBlack', (.90, .89, .85), .5), ('NC2_VisorGloss', (.60, .018, .018), .3), ('NC2_Silk', (.16, .062, .024), .6), ('NC2_MustachePaint', (.12, .045, .018), .5)) if not OLD_ else (('NC2_JacketRed', (.90, .89, .85), .5), ('NC2_RedLacquer', (.84, .83, .79), .35), ('NC2_HatBlack', (.90, .89, .85), .5), ('NC2_VisorGloss', (.60, .018, .018), .3), ('NC2_Silk', (.40, .40, .41), .6), ('NC2_MustachePaint', (.46, .46, .47), .5)): n_ in bpy.data.materials and paint(n_, c_, r_)
    if OLD_:                                               # the same painted wood, several shades darker
        for m in bpy.data.materials:
            if m.name in ('GAME_NC2_Face', 'GAME_NC2_Lid', 'GAME_NC2_Nose', 'GAME_NC2_Wood'):
                t_, b = m.node_tree, next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); i = b.inputs['Base Color']
                if i.links:
                    src_ = i.links[0].from_socket; x = t_.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs['Factor'].default_value = 1; a_, b_ = [q for q in x.inputs if q.type == 'RGBA']
                    t_.links.new(src_, a_); b_.default_value = (*DARK_, 1); t_.links.new(next(q for q in x.outputs if q.type == 'RGBA'), i)
                else: i.default_value = (*[q*d for q, d in zip(i.default_value, DARK_)], 1)
                print('SKIN', m.name, bool(i.links))
    h = P['Head']; vs = [h.matrix_world @ v.co for v in h.data.vertices]; hats = [[tuple(f.vertices)] for f in h.data.polygons if h.data.materials[f.material_index].name == 'NC2_HatBlack']; hv = {i for q in hats for i in q[0]}; Zs = [vs[i].z for i in hv]; HAT_Y = (max(vs[i].y for i in hv)+min(vs[i].y for i in hv))/2; HAT_R = (max(vs[i].x for i in hv)-min(vs[i].x for i in hv))/2; print('HAT', min(Zs), max(Zs), HAT_Y, HAT_R)
    ht = BVHTree.FromPolygons(vs, [list(f.vertices) for f in h.data.polygons]); lo = max(vs[i].z for f in h.data.polygons if h.data.materials[f.material_index].name == 'NC2_VisorGloss' for i in f.vertices); 
    if OLD_:                                               # only the cross, a big one
        q_ = lambda a, b, c, d: [(a, c), (b, c), (b, d), (a, d)]; repair_symbol = lambda: [('red', p, 1) for p in (q_(-.86, -.29, -.29, .29), q_(-.29, .29, -.86, .86), q_(.29, .86, -.29, .29))]
    onto('Head', painted(P, ht, .0175, (max(Zs)+lo)/2, 0, .0005))
    a_ = g_.split('# ---- the apron')[1].split('\n', 1)[1].split('# ---- saved')[0].replace("(.215, .095, .035), 0, .62", "(.60, .018, .018), 0, .55").replace("(.62, .42, .20), 0, .7", "(.90, .89, .85), 0, .6").replace("(.10, .040, .015), 0, .6", "(.90, .89, .85), 0, .6")
    if OLD_: a_ = g_.split('# ---- the apron')[1].split('\n', 1)[1].split('# ---- saved')[0]      # brown leather, like Gregg's
    exec(a_)
    # what sticks out of his pocket: a screwdriver and a ruler; the old man has a roll of bandage there, and a stethoscope round his neck
    top_ = lambda c, z: skirt(3, 7+c, TH+.0016)+Vector((0, 0, z))
    if OLD_:
        up_ = lambda a, z, o=.0042: Vector((sin(a)*(out_(a, z)+o), AX-cos(a)*(out_(a, z)+o), z)); RUB_ = mat('MenderRubber', (.050, .16, .20), 0, .45)
        onto('Hips', [tube([top_(4, -.004), top_(4, .0070)], .0042, WHITE_, 14), tube([top_(4, .0068), top_(4, .0073)], .0016, RED_, 10)])
        hang_ = [smooth([Vector((s*.0150, .0120, .0955)), Vector((s*.0215, -.0040, .0935)), up_(s*.62, .0870, .0060), up_(s*.40, .0790, .0064), up_(s*.13, .0715, .0066), up_(.0, .0675, .0068)], 8) for s in (1, -1)]
        tail_ = smooth([up_(0, .0675, .0068), up_(.10, .0630, .0068), up_(.24, .0610, .0066), up_(.36, .0640, .0066)], 8); disc_ = up_(.40, .0665, .0070); d_ = Vector((sin(.4), -cos(.4), 0))
        onto('Spine', [tube(q, .0017, RUB_, 8) for q in hang_]+[tube(tail_, .0017, RUB_, 8), tube([disc_-d_*.0012, disc_+d_*.0016], [.0058, .0052], STEEL_, 18), tube([disc_+d_*.0014, disc_+d_*.0021], .0036, WHITE_, 16)])
    else: onto('Hips', [tube([top_(3, -.004), top_(3, .004)], .0008, STEEL_, 8), tube([top_(3, .003), top_(3, .0105)], [.0019, .0022], GOLD, 10), tube([top_(7, -.004), top_(7, .0095)], .0022, GOLD, 4, .4)])
# ---- saved with the denizens' own clips
exec(read('gregg.py').split("# ---- saved with the denizens' own clips")[1].replace("'Gregg_", "'"+NAME+"_").replace(r'\gregg.glb', '\\\\'+WHO+'.glb').replace("'GREGG tris'", "'MENDER tris'").replace(r'\\gregg_', '\\\\'+WHO+'_'))
