import json,struct,sys
for f in sys.argv[1:]:
    d=open(f,'rb').read(); n=struct.unpack('<I',d[12:16])[0]; j=json.loads(d[20:20+n]); N=j['nodes']
    par={c:i for i,x in enumerate(N) for c in x.get('children',[])}
    print('==',f,len(N),[a['name'] for a in j.get('animations',[])], 'roots',[N[i]['name'] for i in j['scenes'][0]['nodes']])
    for i,x in enumerate(N):
        ext=''
        if 'mesh' in x:
            p=j['meshes'][x['mesh']]['primitives'];a=[j['accessors'][q['attributes']['POSITION']] for q in p]
            ext=[[round(min(q['min'][k] for q in a),3) for k in range(3)],[round(max(q['max'][k] for q in a),3) for k in range(3)]]
        print(i,x['name'],'<',N[par[i]]['name'] if i in par else '-',[round(v,3) for v in x.get('translation',[])],[round(v,3) for v in x.get('rotation',[])],[round(v,3) for v in x.get('scale',[])],ext)