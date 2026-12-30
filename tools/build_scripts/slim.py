# Makes a light copy of a .glb for the games: joins small parts that move together and trims detail nobody can see.
# Names, bones, animations, materials and textures stay exactly as they are; the full-detail file is not touched.
#   blender --background --factory-startup --python slim.py -- in.glb out.glb share [merge] [only=Mat1,Mat2] [skip=Mat3] [small=picture:pixels]
# share = part of the triangles to keep. merge = join parts (figures only). only/skip = materials to trim / leave alone.
import bpy, json, struct, sys, os
import numpy as np
from mathutils.kdtree import KDTree
a = sys.argv[sys.argv.index('--')+1:]
SRC, OUT, SHARE = a[0], a[1], float(a[2]); MERGE = 'merge' in a
opt = lambda k: next((x[len(k)+1:].split(',') for x in a if x.startswith(k+'=')), None)
ONLY, SKIP = opt('only'), tuple(opt('skip') or ['NC2_Teeth', 'NC2_Gum', 'GAME_NC2_Teeth'])          # the teeth sit so close to the gums that trimming breaks them up
SMALL = {k: int(v) for k, v in (x.split(':') for x in opt('small') or [])}
KEEP = {'NC2_Hand_R', 'NC2_Birdhouse', 'NC2_HandTinsel', 'NC2_HandOrnaments'}          # parts the games look up by name
raw = open(SRC, 'rb').read(); n = struct.unpack('<I', raw[12:16])[0]; J = json.loads(raw[20:20+n]); BIN = raw[28+n:]
CT = {5120:np.int8, 5121:np.uint8, 5122:np.int16, 5123:np.uint16, 5125:np.uint32, 5126:np.float32}; NC = {'SCALAR':1, 'VEC2':2, 'VEC3':3, 'VEC4':4, 'MAT4':16}
def acc(i):
    A = J['accessors'][i]; v = J['bufferViews'][A['bufferView']]; t = np.dtype(CT[A['componentType']]); c = NC[A['type']]; off = v.get('byteOffset', 0)+A.get('byteOffset', 0); st = v.get('byteStride') or t.itemsize*c
    if st == t.itemsize*c: return np.frombuffer(BIN, t, A['count']*c, off).reshape(-1, c).copy()
    return np.stack([np.frombuffer(BIN, t, c, off+k*st) for k in range(A['count'])])
def local(nd):
    if 'matrix' in nd: return np.array(nd['matrix'], float).reshape(4, 4).T
    x, y, z, w = nd.get('rotation', [0, 0, 0, 1]); M = np.eye(4)
    M[:3, :3] = np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]]) * np.array(nd.get('scale', [1, 1, 1]))
    M[:3, 3] = nd.get('translation', [0, 0, 0]); return M
# ---- the same paint or the same shape stored more than once becomes one (Blender's exports carry a copy for every import)
plainname = lambda s: s.rsplit('.', 1)[0] if s[-4:-3] == '.' and s[-3:].isdigit() else s
def firsts(items, key):
    seen = {}; return [seen.setdefault(key(x), i) for i, x in enumerate(items)]
one = firsts(J.get('materials', []), lambda m: json.dumps({**m, 'name': plainname(m['name'])}, sort_keys=True))
for m in J['meshes']:
    for p in m['primitives']:
        if 'material' in p: p['material'] = one[p['material']]
one = firsts(J['meshes'], lambda m: tuple((p.get('material', -1), acc(p['indices']).tobytes() if 'indices' in p else b'', *(k.encode()+acc(v).tobytes() for k, v in sorted(p['attributes'].items()))) for p in m['primitives']))
for x in J['nodes']:
    if 'mesh' in x: x['mesh'] = one[x['mesh']]
N = J['nodes']; par = {c: i for i, x in enumerate(N) for c in x.get('children', [])}
def world(i): return (world(par[i]) if i in par else np.eye(4)) @ local(N[i])
W = [world(i) for i in range(len(N))]
keep = set(range(len(N)))
if MERGE:
    keep = {x for s in J.get('skins', []) for x in s['joints']} | {c['target']['node'] for A in J.get('animations', []) for c in A['channels']} | {i for i, x in enumerate(N) if x.get('name') in KEEP or i not in par or 'skin' in x}
    for i in list(keep):
        while i in par: i = par[i]; keep.add(i)
def owner(i):
    while i not in keep: i = par[i]
    return i
# ---- collect: one part per (owner node, material, attribute set)
parts = {}; shared = {}
for i, x in enumerate(N):
    if 'mesh' not in x: continue
    o = owner(i)
    if not MERGE:                                     # nodes that share a mesh keep sharing it
        if x['mesh'] in shared: continue
        shared[x['mesh']] = i
    M = np.linalg.inv(W[o]) @ W[i]; R = np.linalg.inv(M[:3, :3]).T; flip = np.linalg.det(M[:3, :3]) < 0
    for p in J['meshes'][x['mesh']]['primitives']:
        assert p.get('mode', 4) == 4 and 'targets' not in p
        at = {k: acc(v) for k, v in p['attributes'].items()}; at['POSITION'] = at['POSITION'] @ M[:3, :3].T + M[:3, 3]; nn = at['NORMAL'] @ R.T; at['NORMAL'] = nn/np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
        ix = (acc(p['indices']).ravel() if 'indices' in p else np.arange(len(at['POSITION']))).astype(np.int64).reshape(-1, 3)
        if flip: ix = ix[:, ::-1]
        key = (o, p.get('material', -1), tuple(sorted(at))); q = parts.setdefault(key, {'at': {k: [] for k in at}, 'ix': [], 'n': 0})
        for k in at: q['at'][k].append(at[k])
        q['ix'].append(ix+q['n']); q['n'] += len(at['POSITION'])
keys = list(parts); P = []
for k in keys: q = parts[k]; P.append(({m: np.concatenate(v) for m, v in q['at'].items()}, np.concatenate(q['ix'])))
mat = lambda k: J['materials'][k[1]]['name'] if k[1] >= 0 else ''
trim = [i for i, k in enumerate(keys) if not mat(k).startswith(SKIP) and (ONLY is None or mat(k) in ONLY) and not N[k[0]].get('name', '').endswith('Door')]      # doors are looked at from close by
before = sum(len(ix) for _, ix in P)
# ---- trim them all together, in their rest pose, so that detail goes where it is worth the most
if SHARE < 1 and trim:
    V, F, G, uv0, uv1, rawof = [], [], [], [], [], []; base = 0
    for g in trim:
        at, ix = P[g]; p = at['POSITION'] @ W[keys[g][0]][:3, :3].T + W[keys[g][0]][:3, 3]
        u, inv = np.unique(np.round(p*2e5).astype(np.int64), axis=0, return_inverse=True); inv = inv.ravel(); co = np.zeros((len(u), 3)); co[inv] = p; f = inv[ix]
        ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); f, ix = f[ok], ix[ok]
        V.append(co); F.append(f+base); G.append(np.full(len(f), g)); base += len(co); rawof.append(inv)
        z = np.zeros((len(p), 2), np.float32); uv0.append(at.get('TEXCOORD_0', z)[ix].reshape(-1, 2)); uv1.append(at.get('TEXCOORD_1', z)[ix].reshape(-1, 2))
    V, F, G = np.concatenate(V), np.concatenate(F), np.concatenate(G)
    size = np.ptp(V, axis=0).max(); V = V/size
    me = bpy.data.meshes.new('m'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 3, dtype=np.int32))
    me.update(calc_edges=True)
    ga = me.attributes.new('grp', 'INT', 'FACE'); ga.data.foreach_set('value', G.astype(np.int32)); me.attributes.new('material_index', 'INT', 'FACE') if 'material_index' not in me.attributes else None
    for nm, d in (('A', uv0), ('B', uv1)): me.uv_layers.new(name=nm).uv.foreach_set('vector', np.concatenate(d).astype(np.float32).ravel())
    ob = bpy.data.objects.new('m', me); bpy.context.scene.collection.objects.link(ob)
    md = ob.modifiers.new('d', 'DECIMATE'); md.ratio = SHARE; md.use_collapse_triangulate = True
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); ev.calc_loop_triangles()
    nv, nf = len(ev.vertices), len(ev.polygons); co = np.zeros(nv*3, np.float32); ev.vertices.foreach_get('co', co); co = co.reshape(-1, 3)*size
    vi = np.zeros(len(ev.loops), np.int32); ev.loops.foreach_get('vertex_index', vi); assert len(vi) == nf*3, 'not triangles'; vi = vi.reshape(-1, 3)
    grp = np.zeros(nf, np.int32); ev.attributes['grp'].data.foreach_get('value', grp); U = {}
    for nm in 'AB': u = np.zeros(nf*6, np.float32); ev.uv_layers[nm].uv.foreach_get('vector', u); U[nm] = u.reshape(-1, 3, 2)
    for n_, g in enumerate(trim):
        at, _ = P[g]; Wo = W[keys[g][0]]; sel = grp == g; f = vi[sel]
        if not len(f): f = np.zeros((0, 3), int)
        iw = np.linalg.inv(Wo); q = co @ iw[:3, :3].T + iw[:3, 3]; pos = q[f]                                                 # (faces, 3, 3)
        fn = np.cross(pos[:, 1]-pos[:, 0], pos[:, 2]-pos[:, 0]); L = np.linalg.norm(fn, axis=1, keepdims=True); good = L[:, 0] > 1e-14; f, pos, fn = f[good], pos[good], fn[good]/L[good]
        # normals (and bone weights) come from the nearest vertex of the full model: sharp edges stay sharp, round parts stay round
        inv = rawof[n_]; m = inv.max()+1; order = np.argsort(inv, kind='stable'); start = np.searchsorted(inv[order], np.arange(m+1)); first = order[start[:-1]]; ap = at['POSITION'][first]; kd = KDTree(m)
        for i in range(m): kd.insert(ap[i], i)
        kd.balance(); near = {int(v): kd.find(q[v])[1] for v in np.unique(f)}; NO = at['NORMAL']; src = np.zeros((len(f), 3), np.int64)
        for i in range(len(f)):
            for c in range(3):
                w = near[int(f[i, c])]; r = order[start[w]:start[w+1]]; src[i, c] = r[np.argmax(NO[r] @ fn[i])] if len(r) > 1 else r[0]
        no = NO[src]; wide = np.linalg.norm(pos-np.roll(pos, 1, 1), axis=2).max(1) > .06*size; bad = np.einsum('fck,fk->fc', no, fn) < np.where(wide, .97, .6)[:, None]; no[bad] = np.repeat(fn[:, None], 3, 1)[bad]                 # nothing fits: use the face's own
        new = {}
        for k in at: new[k] = {'POSITION': pos, 'NORMAL': no, 'TEXCOORD_0': U['A'][sel][good], 'TEXCOORD_1': U['B'][sel][good]}.get(k, at[k][src]).reshape(-1, at[k].shape[1]).astype(at[k].dtype if at[k].dtype != np.float64 else np.float32)
        P[g] = (new, np.arange(len(f)*3).reshape(-1, 3))
# ---- write
out = bytearray(); views = []; accs = []
def view(b, target=None):
    while len(out) % 4: out.append(0)
    v = {'buffer': 0, 'byteOffset': len(out), 'byteLength': len(b)}
    if target: v['target'] = target
    out.extend(b); views.append(v); return len(views)-1
def add(x, typ, src=None, target=None, mm=False):
    ct = next(k for k, v in CT.items() if v == x.dtype.type); A = {'bufferView': view(x.tobytes(), target), 'componentType': ct, 'count': len(x), 'type': typ}
    if src and src.get('normalized'): A['normalized'] = True
    if mm: A['min'] = x.min(0).tolist(); A['max'] = x.max(0).tolist()
    accs.append(A); return len(accs)-1
for im in J.get('images', []):
    v = J['bufferViews'][im['bufferView']]; o = v.get('byteOffset', 0); b = BIN[o:o+v['byteLength']]
    if im['name'] in SMALL and im['mimeType'] == 'image/jpeg':      # a picture nobody sees up close
        f_ = os.path.join(bpy.app.tempdir, im['name']+'.jpg'); open(f_, 'wb').write(b); q = bpy.data.images.load(f_); w, h = q.size; q.scale(SMALL[im['name']], h*SMALL[im['name']]//w); q.save(filepath=f_, quality=85); b = open(f_, 'rb').read()
    im['bufferView'] = view(b)
old = {}
def carry(i):
    if i not in old: x = acc(i); old[i] = add(x, J['accessors'][i]['type'], J['accessors'][i], mm=len(x) and x.shape[1] == 1)
    return old[i]
norm = {k: J['accessors'][v] for m in J['meshes'] for p in m['primitives'] for k, v in p['attributes'].items()}
pr = {}; after = 0
for (o, m, _), (at, ix) in zip(keys, P):
    if not len(ix): continue
    names = sorted(at); at = {k: (v.astype(np.float32) if v.dtype == np.float64 else v) for k, v in at.items()}
    rec = np.concatenate([np.round(at[k]*{'NORMAL': 400, 'POSITION': 1e6}.get(k, 20000)).astype(np.int64) if at[k].dtype == np.float32 else at[k].astype(np.int64) for k in names], 1)
    _, first, inv = np.unique(rec, axis=0, return_index=True, return_inverse=True); ix = inv.ravel()[ix]
    seq = np.full(len(first), -1, np.int64); ur, ui = np.unique(ix.ravel(), return_index=True); by = ur[np.argsort(ui)]; seq[by] = np.arange(len(by)); ix = seq[ix]; first = first[by]; after += len(ix)      # vertices in the order they are used: quicker to draw
    p = {'attributes': {k: add(at[k][first], {2:'VEC2', 3:'VEC3', 4:'VEC4'}[at[k].shape[1]], norm[k], 34962, k == 'POSITION') for k in names}, 'indices': add(ix.ravel().astype(np.uint16 if len(first) < 65535 else np.uint32).reshape(-1, 1), 'SCALAR', None, 34963)}
    if m >= 0: p['material'] = m
    pr.setdefault(o, []).append(p)
meshes = []; where = {}; oldmesh = {i: x.get('mesh') for i, x in enumerate(N)}
for o, l in pr.items(): where[o] = len(meshes); meshes.append({'name': J['meshes'][oldmesh[o]]['name'] if oldmesh[o] is not None else N[o].get('name', 'part')+'_Parts', 'primitives': l})
ids = {o: k for k, o in enumerate(sorted(keep))}; nodes = []
for o in sorted(keep):
    x = dict(N[o]); x.pop('mesh', None); ch = [ids[c] for c in x.pop('children', []) if c in keep]
    if ch: x['children'] = ch
    src = o if MERGE or oldmesh[o] is None else shared[oldmesh[o]]
    if src in where: x['mesh'] = where[src]
    nodes.append(x)
# a bone with parts on it gets them as a child, like before
if MERGE:
    bones = {x for s in J.get('skins', []) for x in s['joints']}
    for o in sorted(bones):
        x = nodes[ids[o]]
        if 'mesh' in x: nodes.append({'name': N[o]['name']+'_Parts', 'mesh': x.pop('mesh')}); x.setdefault('children', []).append(len(nodes)-1)
for s in J.get('skins', []):
    s['joints'] = [ids[x] for x in s['joints']]
    if 'skeleton' in s: s['skeleton'] = ids[s['skeleton']]
    if 'inverseBindMatrices' in s: s['inverseBindMatrices'] = carry(s['inverseBindMatrices'])
for A in J.get('animations', []):
    for c in A['channels']: c['target']['node'] = ids[c['target']['node']]
    for s in A['samplers']: s['input'] = carry(s['input']); s['output'] = carry(s['output'])
for s in J['scenes']: s['nodes'] = [ids[x] for x in s['nodes'] if x in ids]
J.update(nodes=nodes, meshes=meshes, accessors=accs, bufferViews=views)
while len(out) % 4: out.append(0)
J['buffers'] = [{'byteLength': len(out)}]; js = json.dumps(J, separators=(',', ':')).encode(); js += b' '*(-len(js) % 4)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28+len(js)+len(out)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(out), b'BIN\0') + out)
print('SLIM', os.path.basename(OUT), 'tris', before, '->', after, 'pieces', sum(len(J_['primitives']) for J_ in meshes), 'bytes', len(raw), '->', os.path.getsize(OUT))
