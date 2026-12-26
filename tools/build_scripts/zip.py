import zipfile, os
v = os.environ['ZV']; z = v+r'\nutcracker_toy_rpg_v2.zip'; o = zipfile.ZipFile(z); keep = {n.replace('\\','/'): n for n in o.namelist()}
g = v+r'\godot'; files = {}
for r, ds, fs in os.walk(g):
    if '.godot' in ds: ds.remove('.godot')
    for f in fs: p = os.path.join(r, f); files['nutcracker_toy_rpg/'+os.path.relpath(p, g).replace('\\','/')] = p
extra = [n for n in keep if n not in files and not n.endswith('/')]; print('in zip only:', extra)
with zipfile.ZipFile(z+'.new', 'w', zipfile.ZIP_DEFLATED) as n:
    for a, p in files.items(): n.write(p, a)
    for a in extra: n.writestr(a, o.read(keep[a]))
o.close(); os.replace(z+'.new', z); c = zipfile.ZipFile(z); print('test', c.testzip(), 'entries', len(c.namelist()), 'differ', [a for a, p in files.items() if c.read(a) != open(p, 'rb').read()])
