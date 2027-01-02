# Dill, the farmer of Lantern Village: a denizen in denim dungarees over a purple shirt, green wellies, a straw hat, hair the colour of straw, and a stalk of wheat in the corner of his mouth.
# blender -b --factory-startup --python dill.py            -> assets\models\dill.glb; set NC_OUT to a folder for pictures
BS = r'C:\BlenderAndAI\tools\build_scripts'+'\\'; read = lambda f: open(BS+f, encoding='utf8').read()
_g = read('gregg.py'); exec(_g[_g.index('import sys'):_g.index('# ---- off with the badge')])
_v = read('viola.py'); exec(_v[_v.index('def tube('):_v.index('new = []')])
_b = read('brass.py'); exec(_b[_b.index('def paint('):_b.index("for n, c in (('NC2_JacketRed'")].replace("'Brass_'", "'Dill_'"))
DENIM, SEAM, STRAW, STRAWD, BAND = mat('Denim', (.045, .105, .235), 0, .75), mat('DenimSeam', (.72, .48, .18), 0, .7), mat('HatStraw', (.80, .58, .22), 0, .8), mat('HatStrawDark', (.58, .38, .12), 0, .85), mat('HatBand', (.045, .22, .075), 0, .6)
paint('NC2_JacketRed', (.190, .050, .265), 0, .62); paint('NC2_RedLacquer', (.190, .050, .265), 0, .6); paint('NC2_BootBrown', (.040, .20, .065), 0, .38)
for n, c in (('NC2_Silk', (.56, .33, .10)), ('NC2_MustachePaint', (.50, .28, .08))): paint(n, c)
for part_ in ('Hips', 'Leg_L', 'Leg_R'):                   # trousers
    for s in P[part_].material_slots:
        if s.material.name.split('_', 1)[1] in ('JacketRed', 'RedLacquer', 'Cream'): s.material = DENIM
def cut(part, gone):                                       # off with the tall hat and the gold
    o = P[part]; W = o.matrix_world; names = [m.name for m in o.data.materials]; bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if gone(names[f.material_index], W @ f.calc_center_median())], context='FACES'); bm.to_mesh(o.data); bm.free()
cut('Head', lambda n, p: n in ('NC2_HatBlack', 'NC2_VisorGloss', 'NC2_Plume') or n.startswith('NC2_Gold') and p.z > .131)
cut('Spine', lambda n, p: n.startswith('NC2_Gold'))
cut('Spine', lambda n, p: n in ('NC2_BandBrown', 'NC2_Leather', 'NC2_GoldBraid') and p.y < -.012 and p.z > .060)      # the braid across the coat's front
for k in ('Hips',):                                       # the coat's skirt becomes the top of the trousers
    o = P[k]; W = o.matrix_world; me = o.data; me.materials.append(DENIM); i = len(me.materials)-1
    for f in me.polygons:
        if (W @ f.center).z < .0625 and me.materials[f.material_index].name.endswith('JacketRed'): f.material_index = i
# ---- the straw hat: a low crown and a wide brim that dips in front and behind, rings of plait, a green band
H_ = T3((0, -.0015, .1345)) @ R3(radians(-7), 4, 'X') @ R3(radians(4), 4, 'Y')
def brimmed(prof, m, seg=44):                              # turned, then the brim bent down in front and behind and up at the sides
    o = lathe('hat', prof, m, seg)
    for v in o.data.vertices: r = v.co.xy.length; v.co.z += max(0, r-.040)*(.34*(v.co.x/max(r, 1e-6))**2-.22)
    return o
hat = [brimmed([(.0352, -.0012), (.0400, .0000), (.0510, .0002), (.0620, .0002), (.0634, .0009), (.0620, .0019), (.0510, .0020), (.0395, .0022), (.0372, .0036), (.0362, .0190), (.0318, .0262), (.0180, .0285), (.0001, .0278)], STRAW)]
hat += [brimmed([(r-.0004, .0018), (r, .0027), (r+.0004, .0018)], STRAWD) for r in (.0430, .0480, .0530, .0580)]+[lathe('plait', [(.0364-.0003*k, .0125+.0032*k), (.0372-.0003*k, .0131+.0032*k), (.0363-.0003*k, .0137+.0032*k)], STRAWD, 40) for k in range(2)]
hat.append(lathe('band', [(.0372, .0030), (.0385, .0034), (.0379, .0106), (.0364, .0110)], BAND, 40))
onto('Head', [xform(o, H_) for o in hat])
# ---- the stalk in the corner of his mouth, an ear of wheat at its end
stalk = [(.0070, -.0262, .0905), (.0125, -.0350, .0918), (.0185, -.0440, .0905), (.0235, -.0520, .0875)]; w_ = smooth([Vector(p) for p in stalk], 5)
ear = [tube(w_, [.00060]*len(w_), STRAW, 6)]; d = (w_[-1]-w_[-2]).normalized(); sd = d.cross(Vector((0, 0, 1))).normalized()
for k in range(6):
    for s in (1, -1): ear.append(egg(tuple(w_[-1]+d*.0021*k+sd*s*.0011), (.0011, .0016, .0010), STRAW, None, 6, 8))
onto('Head', ear)
# ---- the bib of his dungarees (Gregg's apron tools): it lies on the chest, with a pocket, two brass buttons and straps over the shoulders
exec(_g[_g.index('def tree('):_g.index('zb = [.0885')].replace('    return obj(\'cloth\', bm, m, 40)', "    return obj('cloth', bm, m, 40)"))
BRASS_ = mat('DenimButton', (.80, .52, .14), .6, .32)
zb = [.0845-.0300*i/8 for i in range(9)]; hb = lambda z: .56+.50*min(1, max(0, (.0845-z)/.028))**2; bib = sheet(zb, hb, .0024); TH = .0013
def stitch(at, rows, cols): ln = [at(i, 1, TH+.0001) for i in range(rows)]+[at(rows-1, c, TH+.0001) for c in range(2, cols)]+[at(i, cols-1, TH+.0001) for i in range(rows-1, -1, -1)]+[at(0, c, TH+.0001) for c in range(cols-2, 0, -1)]; return cord(ln, .00036, SEAM, 4)
pock = lambda i, c, o: bib(3+i, 4+c, TH+.0002+o); spine = [cloth(bib, 9, 16, TH, DENIM), stitch(bib, 9, 16), cloth(pock, 4, 8, .0010, DENIM), cord([pock(i, 0, .0011) for i in range(4)]+[pock(3, c, .0011) for c in range(1, 9)]+[pock(i, 8, .0011) for i in range(2, -1, -1)]+[pock(0, c, .0011) for c in range(7, -1, -1)], .00036, SEAM, 4)]
def band(pts, half, m):                                    # a flat strap along these points: [point, sideways]
    R = [[p-s*half-n*.0004, p+s*half-n*.0004, p+s*half+n*.0010, p-s*half+n*.0010] for p, s, n in pts]; return obj('strap', rings(R), m, 40)
BK = tree(('Spine',))
def over(x0, x1, n=16):                                    # from the bib over the shoulder and down the back, lying on the shirt: rays from outside towards the middle of the chest
    out = []; C = lambda t: Vector((x0+(x1-x0)*t, .0, .0720))
    for i in range(n+1):
        t = i/n; a = radians(40+(218-40)*t); d = Vector((0, -cos(a), sin(a))); h = BK.ray_cast(C(t)+d*.15, -d); p = h[0] if h[0] else C(t)+d*.02; out.append((p+d*.0036, d))
    for _ in range(2): out = [out[0]]+[((a[0]+b[0]*2+c[0])/4, b[1]) for a, b, c in zip(out, out[1:], out[2:])]+[out[-1]]
    return [(p, Vector((1, 0, 0)), d) for p, d in out]
for s in (1, -1): spine.append(band(over(s*.0150, s*.0200), .0030, DENIM)); b = bib(1, 8+s*6, TH+.0006); spine.append(egg(tuple(b), (.0021, .0012, .0021), BRASS_, None, 8, 12))
onto('Spine', spine)
ring_ = lambda a, z=.0560: Vector((sin(a)*(out_(a, z)+.0022), AX-cos(a)*(out_(a, z)+.0022), z)); onto('Hips', [cord([ring_(2*pi*k/40) for k in range(41)], .0015, DENIM)])
_s = _g[_g.index('# ---- saved'):].replace('Gregg_', 'Dill_').replace('gregg', 'dill').replace('GREGG', 'DILL')
exec(_s)
