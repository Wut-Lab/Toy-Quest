# Brass, who mends clocks up in the mountains: a denizen in brass-coloured clothes, of darker wood, with brown hair, a bowler hat with a brown band and a green apron (Gregg's cut).
# blender -b --factory-startup --python brass.py            -> assets\models\brass.glb; set NC_OUT to a folder for pictures
_g = open(r'C:\BlenderAndAI\tools\build_scripts\gregg.py', encoding='utf8').read(); piece = lambda a, b: _g[_g.index(a):_g.index(b)]
exec(piece('import sys', '# ---- off with the badge'))
def paint(name, col, metal=None, rough=None):
    m = bpy.data.materials.get(name)
    if m:
        b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*col, 1)
        if metal is not None: b.inputs['Metallic'].default_value = metal
        if rough is not None: b.inputs['Roughness'].default_value = rough
        if 'Silk' in name or 'Mustache' in name:                              # white hair shines white: brown hair doesn't
            for k in ('Emission Strength', 'Sheen Weight', 'Coat Weight', 'Subsurface Weight', 'Specular IOR Level'): b.inputs[k].default_value = .15 if 'Specular' in k else 0
            b.inputs['Roughness'].default_value = .62
        m.name = 'Brass_'+name.split('_')[-1]
for n, c in (('NC2_JacketRed', (.62, .345, .070)), ('NC2_RedLacquer', (.50, .270, .050))): paint(n, c, .75, .30)
for n in ('NC2_GoldBraid', 'NC2_GoldGloss', 'NC2_Gold'): paint(n, (.20, .095, .030), .3, .42)               # dark trimmings, or they would vanish on his coat
for n, c in (('GAME_NC2_Face', (.255, .118, .052)), ('GAME_NC2_Lid', (.215, .096, .042)), ('GAME_NC2_Nose', (.285, .125, .056)), ('GAME_NC2_Wood', (.255, .118, .052)), ('NC2_Silk', (.105, .046, .020)), ('NC2_MustachePaint', (.095, .040, .017))): paint(n, c)
# ---- off with the tall hat, on with the bowler
h = P['Head']; W = h.matrix_world; bm = bmesh.new(); bm.from_mesh(h.data); names = [m.name for m in h.data.materials]
gone = [f for f in bm.faces if names[f.material_index] in ('NC2_HatBlack', 'NC2_VisorGloss', 'NC2_Plume') or names[f.material_index] in ('Brass_GoldGloss', 'Brass_GoldBraid', 'Brass_Gold') and (W @ f.calc_center_median()).z > .131]
bmesh.ops.delete(bm, geom=gone, context='FACES'); bm.to_mesh(h.data); bm.free()
FELT, BAND = mat('BrassFelt', (.56, .315, .066), .55, .42), mat('BrassBand', (.085, .036, .015), 0, .6); at_ = T3((0, -.0045, .1335)) @ R3(-.05, 4, 'X')
def turn(name, prof, m): o = lathe(name, prof, m, 40); o.data.transform(at_); return o
dome = [(.0352*cos(a)**.62 if a < pi/2 else 1e-5, .0075+.0330*sin(a)) for a in [pi/2*k/12 for k in range(13)]]
hat = [turn('crown', [(.0340, -.0010), (.0352, .0010)]+dome, FELT), turn('band', [(.0350, .0012), (.0362, .0016), (.0362, .0092), (.0350, .0096)], BAND),
       turn('brim', [(.0330, .0000), (.0395, -.0003), (.0432, .0012), (.0452, .0044), (.0458, .0060), (.0450, .0066), (.0440, .0056), (.0420, .0030), (.0395, .0016), (.0345, .0018)], FELT)]
onto('Head', hat)
_a = piece('# ---- the apron', '# ---- saved').replace("(.215, .095, .035), 0, .62", "(.030, .190, .070), 0, .70").replace("(.62, .42, .20)", "(.66, .56, .30)").replace("(.10, .040, .015)", "(.018, .105, .040)").replace('ApronLeather', 'BrassApron').replace('ApronSeam', 'BrassSeam').replace('ApronStrap', 'BrassStrap'); exec(_a)
exec(_g[_g.index('# ---- saved'):].replace('Gregg_', 'Brass_').replace('gregg', 'brass').replace('GREGG', 'BRASS'))
