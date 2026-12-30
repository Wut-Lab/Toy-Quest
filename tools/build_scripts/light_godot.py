# Makes the models of the Godot game share their pictures. Many rooms and toys carry a copy of the same wood; here each picture is kept once, in the
# folder "pictures", and packed on the graphics card (a quarter of the memory, and quicker to draw). Menu icons stay as they are.
# Run it whenever a new or changed .glb was put into the game, then import with Godot. What is already right is left alone.
import glob, hashlib, json, os, re, struct
GAME = r'C:\BlenderAndAI\game_versions\v2\godot'; PICS = os.path.join(GAME, 'pictures'); os.makedirs(PICS, exist_ok=True)
plain = lambda s: re.sub(r'[^A-Za-z0-9_]', '_', re.sub(r'\.\d{3}$', '', s))
used, shared = set(), 0
for f in glob.glob(os.path.join(GAME, '**', '*.glb'), recursive=True):
    raw = open(f, 'rb').read(); n = struct.unpack('<I', raw[12:16])[0]; J = json.loads(raw[20:20+n]); BIN = raw[28+n:]; V = J.get('bufferViews', []); gone = set()
    for im in J.get('images', []):
        if 'bufferView' in im:
            v = V[im['bufferView']]; o = v.get('byteOffset', 0); b = BIN[o:o+v['byteLength']]; gone.add(im.pop('bufferView')); kind = '.png' if im.pop('mimeType') == 'image/png' else '.jpg'
            name = plain(im.get('name', 'picture'))+'_'+hashlib.md5(b).hexdigest()[:6]+kind; at = os.path.join(PICS, name); im['name'] = name[:-4]
            if not os.path.exists(at): open(at, 'wb').write(b)
            im['uri'] = os.path.relpath(at, os.path.dirname(f)).replace(os.sep, '/')
        used.add(os.path.basename(im['uri']))
    if not gone: continue
    out = bytearray(); new = []; to = {}
    for i, v in enumerate(V):
        if i in gone: continue
        while len(out) % 4: out.append(0)
        o = v.get('byteOffset', 0); to[i] = len(new); new.append({**v, 'byteOffset': len(out)}); out += BIN[o:o+v['byteLength']]
    for a in J['accessors']: a['bufferView'] = to[a['bufferView']]
    while len(out) % 4: out.append(0)
    J['bufferViews'] = new; J['buffers'] = [{'byteLength': len(out)}]; js = json.dumps(J, separators=(',', ':')).encode(); js += b' '*(-len(js) % 4); shared += 1
    open(f, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28+len(js)+len(out))+struct.pack('<I4s', len(js), b'JSON')+js+struct.pack('<I4s', len(out), b'BIN\0')+out)
    for q in glob.glob(f[:-4]+'_*.*'):      # the copies Godot had unpacked from this model
        if re.search(r'\.(jpg|png)(\.import)?$', q): os.remove(q)
for q in os.listdir(PICS):                  # pictures no model uses any more
    if re.sub(r'\.import$', '', q) not in used: os.remove(os.path.join(PICS, q))
HEAD = '[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[deps]\n\nsource_file="res://pictures/%s"\n\n[params]\n\n'
fresh = 0
for q in sorted(used):
    p = os.path.join(PICS, q+'.import'); want = {'compress/mode': '2', 'compress/high_quality': 'true', 'compress/normal_map': '1' if re.search(r'_n_[0-9a-f]{6}\.', q) else '0', 'mipmaps/generate': 'true', 'detect_3d/compress_to': '0'}
    t = open(p, encoding='utf8').read() if os.path.exists(p) else HEAD % q; new = t
    for k, v in want.items(): new = re.sub(r'(?m)^'+k+r'=.*$', k+'='+v, new) if re.search(r'(?m)^'+k+'=', new) else new.rstrip('\n')+'\n'+k+'='+v+'\n'
    if new != t: open(p, 'w', encoding='utf8', newline='\n').write(new); fresh += 1
print(shared, 'models changed,', len(used), 'pictures,', fresh, 'with new settings')
