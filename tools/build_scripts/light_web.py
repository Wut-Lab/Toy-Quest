# Packs the web page's models more tightly: directions take 4 bytes instead of 12, texture places 4 instead of 8.
# Corners are rounded to 1/16000 of a part's size, which nobody can see but which downloads smaller, and texture places go where there is no texture.
# A picture's name ends in a mark made from its bytes, so the page can tell that two models carry the same one (shareTextures).
# patch_web.py runs it on every model in the web folder; a packed file is left alone.
import glob, hashlib, json, os, struct
import numpy as np
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}

def light(path):
    raw = open(path, 'rb').read(); n = struct.unpack('<I', raw[12:16])[0]; J = json.loads(raw[20:20+n]); BIN = raw[28+n:]
    if 'KHR_mesh_quantization' in J.get('extensionsUsed', []): return
    if any('sparse' in a or 'bufferView' not in a for a in J['accessors']) or any('byteStride' in v and v['byteStride'] % 4 for v in J['bufferViews']): raise ValueError('cannot pack '+path)
    pictured = [any('exture' in k for k in json.dumps(m).split('"')) for m in J.get('materials', [])]
    for m in J['meshes']:
        for p in m['primitives']:
            if 'material' in p and not pictured[p['material']]:
                for k in [k for k in p['attributes'] if k.startswith('TEXCOORD')]: del p['attributes'][k]
    live = sorted({a for m in J['meshes'] for p in m['primitives'] for a in (*p['attributes'].values(), *([p['indices']] if 'indices' in p else []), *(a for q in p.get('targets', []) for a in q.values()))}
                  | {s['inverseBindMatrices'] for s in J.get('skins', []) if 'inverseBindMatrices' in s} | {s[k] for A in J.get('animations', []) for s in A['samplers'] for k in ('input', 'output')})
    to = {a: i for i, a in enumerate(live)}; J['accessors'] = [J['accessors'][a] for a in live]
    for m in J['meshes']:
        for p in m['primitives']:
            p['attributes'] = {k: to[a] for k, a in p['attributes'].items()}
            if 'indices' in p: p['indices'] = to[p['indices']]
            if 'targets' in p: p['targets'] = [{k: to[a] for k, a in q.items()} for q in p['targets']]
    for s in J.get('skins', []):
        if 'inverseBindMatrices' in s: s['inverseBindMatrices'] = to[s['inverseBindMatrices']]
    for A in J.get('animations', []):
        for s in A['samplers']: s['input'] = to[s['input']]; s['output'] = to[s['output']]
    use = {}
    for m in J['meshes']:
        for p in m['primitives']:
            for k, a in p['attributes'].items(): use.setdefault(a, set()).add(k)
    out = bytearray(); views = []
    def view(b, old, **more):
        while len(out) % 4: out.append(0)
        views.append({'buffer': 0, 'byteOffset': len(out), 'byteLength': len(b), **({'target': old['target']} if 'target' in old else {}), **more}); out.extend(b); return len(views)-1
    for i, a in enumerate(J['accessors']):
        v = J['bufferViews'][a['bufferView']]; t = np.dtype(CT[a['componentType']]); c = NC[a['type']]; size = t.itemsize*c; step = v.get('byteStride', size); off = v.get('byteOffset', 0)+a.get('byteOffset', 0)
        x = np.lib.stride_tricks.as_strided(np.frombuffer(BIN, np.uint8, offset=off), (a['count'], size), (step, 1)).copy().view(t).reshape(-1, c) if a['count'] else np.zeros((0, c), t)
        a.pop('byteOffset', None); kind = use.get(i, set())
        if kind == {'NORMAL'} and t == np.float32:
            q = np.zeros((len(x), 4), np.int8); q[:, :3] = np.clip(np.round(x*127), -127, 127); a.update(componentType=5120, normalized=True, bufferView=view(q.tobytes(), v, byteStride=4))
        elif kind and all(k.startswith('TEXCOORD') for k in kind) and t == np.float32 and len(x) and np.abs(x).max() <= 1:
            a.update(componentType=5122, normalized=True, bufferView=view(np.round(x*32767).astype(np.int16).tobytes(), v)); a.pop('min', None); a.pop('max', None)
        elif kind == {'POSITION'} and t == np.float32 and len(x):
            grid = 2.0**(np.ceil(np.log2(max(float(np.ptp(x, axis=0).max()), 1e-6)))-14); x = (np.round(x/grid)*grid).astype(np.float32); a.update(bufferView=view(x.tobytes(), v), min=x.min(0).tolist(), max=x.max(0).tolist())
        else: a['bufferView'] = view(x.tobytes(), v)
    for im in J.get('images', []):
        v = J['bufferViews'][im['bufferView']]; o = v.get('byteOffset', 0); b = BIN[o:o+v['byteLength']]; im['name'] = im.get('name', '')+'#'+hashlib.md5(b).hexdigest()[:10]; im['bufferView'] = view(b, {})
    for k in ('extensionsUsed', 'extensionsRequired'): J[k] = sorted({*J.get(k, []), 'KHR_mesh_quantization'})
    while len(out) % 4: out.append(0)
    J['bufferViews'] = views; J['buffers'] = [{'byteLength': len(out)}]; js = json.dumps(J, separators=(',', ':')).encode(); js += b' '*(-len(js) % 4)
    open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28+len(js)+len(out)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(out), b'BIN\0') + out)

def light_all(folder):
    for f in glob.glob(os.path.join(folder, '*.glb')): light(f)
