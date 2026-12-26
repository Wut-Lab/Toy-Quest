// ---- lighter to draw (nothing here changes how things move). Every figure becomes one piece per kind of paint instead of dozens; a simpler copy stands in
// for it far away and for its shadow; scenery far off gets a simpler shape too. Phones (coarse) also get plainer paint and fewer lamps ----
const shadeMat = new THREE.MeshBasicMaterial({visible: false, side: THREE.DoubleSide});      // only the shadow is drawn from pieces with this paint
{ const sm = renderer.shadowMap, draw = sm.render; sm.render = (...a) => { shadeMat.visible = true; draw.apply(sm, a); shadeMat.visible = false; }; }
// the same shape with fewer faces: corners that lie in the same little box become one
function coarser(geo, cell, tag, keep){                    // keep: corners that stay as they are
  const at = geo.attributes, P = at.position, N = at.normal, U = at.uv, I = geo.index, n = P.count, cells = new Map(), cid = new Int32Array(n), sum = [], corners = new Map(), src = [], ix = [], had = new Set();
  geo.computeBoundingBox(); const o = geo.boundingBox.min;
  for (let i = 0; i < n; i++){
    const x = P.getX(i), y = P.getY(i), z = P.getZ(i), k = keep && keep[i] ? -1-i : Math.floor((x-o.x)/cell + .5) + 4096*(Math.floor((y-o.y)/cell + .5) + 4096*Math.floor((z-o.z)/cell + .5));
    let c = cells.get(k); if (c === undefined){ c = cells.size; cells.set(k, c); sum.push([0, 0, 0, 0]); } const s = sum[c]; s[0] += x; s[1] += y; s[2] += z; s[3]++; cid[i] = c;
  }
  const corner = i => {
    const uv = U && !tag ? ((Math.round(U.getX(i)*4) & 15) << 4 | Math.round(U.getY(i)*4) & 15) : 0;
    const k = ((cid[i]*32 + (Math.round(N.getX(i)) + 1)*9 + (Math.round(N.getY(i)) + 1)*3 + Math.round(N.getZ(i)) + 1)*256 + (tag ? tag[i] & 255 : uv)); let v = corners.get(k); if (v === undefined){ v = src.length; corners.set(k, v); src.push(i); } return v;
  };
  for (let i = 0, m = I ? I.count : n; i < m; i += 3){
    const a = I ? I.getX(i) : i, b = I ? I.getX(i+1) : i+1, c = I ? I.getX(i+2) : i+2; if (cid[a] === cid[b] || cid[b] === cid[c] || cid[a] === cid[c]) continue;
    const t = [cid[a], cid[b], cid[c]].sort((p, q) => p-q), k = (t[0]*131072 + t[1])*131072 + t[2]; if (had.has(k)) continue; had.add(k); ix.push(corner(a), corner(b), corner(c));
  }
  const g = new THREE.BufferGeometry();
  for (const k in at){ const A = at[k], s = A.itemSize, out = new A.array.constructor(src.length*s), B = new THREE.BufferAttribute(out, s, A.normalized); src.forEach((i, j) => { for (let q = 0; q < s; q++) B.setComponent(j, q, A.getComponent(i, q)); }); g.setAttribute(k, B); }
  src.forEach((i, j) => { const s = sum[cid[i]]; g.attributes.position.setXYZ(j, s[0]/s[3], s[1]/s[3], s[2]/s[3]); });
  g.setIndex(ix); g.boundingSphere = geo.boundingSphere; return g;
}
// foliage cards: every other one, a bit bigger
function thinner(geo){
  const I = geo.index, P = geo.attributes.position; if (!I) return geo; const boss = new Int32Array(P.count).map((_, i) => i), root = i => { while (boss[i] !== i) i = boss[i] = boss[boss[i]]; return i; };
  for (let i = 0; i < I.count; i += 3){ const a = root(I.getX(i)); boss[root(I.getX(i+1))] = a; boss[root(I.getX(i+2))] = a; }
  const mid = new Map(); for (let i = 0; i < P.count; i++){ const r = root(i), m = mid.get(r) || mid.set(r, [0, 0, 0, 0, mid.size]).get(r); m[0] += P.getX(i); m[1] += P.getY(i); m[2] += P.getZ(i); m[3]++; }
  if (mid.size < 40) return geo;
  const g = new THREE.BufferGeometry(), pos = new Float32Array(P.count*3), ix = []; for (const k in geo.attributes) g.setAttribute(k, geo.attributes[k]);
  for (let i = 0; i < P.count; i++){ const m = mid.get(root(i)); [P.getX(i), P.getY(i), P.getZ(i)].forEach((v, q) => { const c = m[q]/m[3]; pos[i*3+q] = c + (v-c)*1.36; }); }
  for (let i = 0; i < I.count; i += 3) if (mid.get(root(I.getX(i)))[4] % 2 === 0) ix.push(I.getX(i), I.getX(i+1), I.getX(i+2));
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setIndex(ix); g.boundingSphere = geo.boundingSphere; return g;
}
// plainer paint for phones: no second coat of lacquer, and only metal mirrors its surroundings
const plainOf = new Map();
function plain(m){
  if (!coarse || !m.isMeshStandardMaterial) return m; if (plainOf.has(m)) return plainOf.get(m);
  const metal = m.metalness > .35, p = metal ? new THREE.MeshStandardMaterial({metalness: m.metalness, roughness: m.roughness}) : new THREE.MeshLambertMaterial();
  for (const k of ['name', 'map', 'alphaMap', 'alphaTest', 'transparent', 'opacity', 'side', 'vertexColors', 'emissiveMap', 'emissiveIntensity', 'depthWrite']) p[k] = m[k];
  p.color.copy(m.color); p.emissive.copy(m.emissive); if (!metal) p.color.multiplyScalar(PLAIN_LIFT); if (m.normalMap && /turf|cobble|stone/i.test(m.name)){ p.normalMap = m.normalMap; p.normalScale.copy(m.normalScale); }
  plainOf.set(m, p); return p;
}
const PLAIN_LIFT = 1.8;                                  // makes up for the light the plain paint doesn't get from its surroundings
function plainAll(root){ if (coarse) root.traverse(o => { if (o.isMesh) o.material = plain(o.material); }); }
// paint for a fused figure: colour, roughness, metal and glow come with every corner
const figurePaint = new THREE.MeshStandardMaterial({vertexColors: true, roughness: 1, metalness: 1, side: THREE.DoubleSide});
figurePaint.onBeforeCompile = s => {
  s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 aRough; attribute vec3 aGlow; varying vec2 vRough; varying vec3 vGlow;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvRough = aRough; vGlow = aGlow;');
  s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vRough; varying vec3 vGlow;').replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vRough.x;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vRough.y;').replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance += vGlow;');
};
const FACE = /Eye|Iris|Pupil|Teeth|Gum|Face|Lid|Mustache|Nose|Brow|Blush|Glint|Goggle|GoldWire|Beak|Mask|Emblem|Hat|Visor|GoldGloss|Quill|Paper/i;      // thin layers lie on top of each other here: never simplify them
const LOOSE = ['NC2_Birdhouse', 'NC2_HandTinsel', 'NC2_HandOrnaments'];      // these come and go in his hand
function fuse(gltf, moving = []){                         // moving: names of parts that the code turns
  const top = gltf.scene; top.updateMatrixWorld(true); const live = new Set(moving), piles = new Map(), bones = [], inverses = [], boneAt = new Map(), gone = [], v = new THREE.Vector3(), nm = new THREE.Matrix3(), box = new THREE.Box3();
  for (const a of gltf.animations) for (const t of a.tracks) live.add(THREE.PropertyBinding.parseTrackName(t.name).nodeName);
  const bone = (b, inv) => { const k = b.uuid + (inv ? 's' : ''); if (!boneAt.has(k)){ boneAt.set(k, bones.length); bones.push(b); inverses.push(inv ? inv.clone() : b.matrixWorld.clone().invert()); } return boneAt.get(k); };
  let tag = 0;
  top.traverse(o => {
    if (!o.isMesh) return; for (let p = o; p; p = p.parent) if (LOOSE.includes(p.name)) return;
    let b = o; while (b !== top && !live.has(b.name) && !live.has(b.uuid)) b = b.parent;
    const m = o.material, own = !(m.map || m.normalMap || m.transparent || m.alphaTest), key = own ? 'own' : m.uuid; if (!piles.has(key)) piles.set(key, {own, m, list: []}); piles.get(key).list.push({o, b, tag: tag++}); gone.push(o);
  });
  const whole = [];
  for (const {own, m, list} of piles.values()){
    let n = 0, k = 0; for (const {o} of list){ n += o.geometry.attributes.position.count; k += o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count; }
    const pos = new Float32Array(n*3), nor = new Float32Array(n*3), uv = own ? null : new Float32Array(n*2), col = own ? new Float32Array(n*3) : null, rough = own ? new Float32Array(n*2) : null, glow = own ? new Float32Array(n*3) : null, si = new Uint16Array(n*4), sw = new Float32Array(n*4), tags = new Uint8Array(n), keep = new Uint8Array(n), ix = new Uint32Array(k); let at = 0, it = 0;
    for (const {o, b, tag} of list){
      const g = o.geometry, A = g.attributes, c = A.position.count, M = o.material; if (FACE.test(M.name)) keep.fill(1, at, at + c); const sk = o.isSkinnedMesh && o.skeleton, map = sk && sk.bones.map((q, i) => bone(q, sk.boneInverses[i])), one = sk ? 0 : bone(b); if (!sk) nm.getNormalMatrix(o.matrixWorld);
      const soft = own && M.sheen && M.color.r < .6 && Math.max(M.color.r, M.color.g, M.color.b) - Math.min(M.color.r, M.color.g, M.color.b) < .06 ? .16 : 0;      // the shimmer of grey hair
      const flip = !sk && o.matrixWorld.determinant() < 0, cc = own ? (M.clearcoat || 0)*.6 : 0, r = own ? M.roughness + ((M.clearcoatRoughness || 0) - M.roughness)*cc : 0;
      for (let i = 0; i < c; i++){
        const j = at + i; v.fromBufferAttribute(A.position, i); if (!sk) v.applyMatrix4(o.matrixWorld); v.toArray(pos, j*3); box.expandByPoint(v); v.fromBufferAttribute(A.normal, i); if (!sk) v.applyMatrix3(nm).normalize(); v.toArray(nor, j*3); tags[j] = tag;
        if (sk) for (let q = 0; q < 4; q++){ si[j*4+q] = map[A.skinIndex.getComponent(i, q)]; sw[j*4+q] = A.skinWeight.getComponent(i, q); } else { si[j*4] = one; sw[j*4] = 1; }
        if (own){ const V = M.vertexColors && A.color; col[j*3] = M.color.r*(V ? V.getX(i) : 1) + soft; col[j*3+1] = M.color.g*(V ? V.getY(i) : 1) + soft; col[j*3+2] = M.color.b*(V ? V.getZ(i) : 1) + soft; rough[j*2] = r; rough[j*2+1] = M.metalness; const e = M.emissiveIntensity; glow[j*3] = M.emissive.r*e; glow[j*3+1] = M.emissive.g*e; glow[j*3+2] = M.emissive.b*e; }
        else if (A.uv){ uv[j*2] = A.uv.getX(i); uv[j*2+1] = A.uv.getY(i); }
      }
      const I = g.index, q = I ? I.count : c; for (let i = 0; i < q; i += 3){ const a = I ? I.getX(i) : i, b_ = I ? I.getX(i+1) : i+1, c_ = I ? I.getX(i+2) : i+2; ix[it++] = at + a; ix[it++] = at + (flip ? c_ : b_); ix[it++] = at + (flip ? b_ : c_); } at += c;
    }
    const g = new THREE.BufferGeometry(), set = (a, d, s) => d && g.setAttribute(a, new THREE.BufferAttribute(d, s)); set('position', pos, 3); set('normal', nor, 3); set('uv', uv, 2); set('color', col, 3); set('aRough', rough, 2); set('aGlow', glow, 3); set('skinIndex', si, 4); set('skinWeight', sw, 4); g.setIndex(new THREE.BufferAttribute(ix, 1)); whole.push({g, tags, keep, m: own ? figurePaint : plain(m)});
  }
  for (const o of gone){ if (o.children.length || live.has(o.name) || moving.includes(o.name)){ const e = new THREE.Object3D(); e.name = o.name; e.position.copy(o.position); e.quaternion.copy(o.quaternion); e.scale.copy(o.scale); for (const c of [...o.children]) e.add(c); o.parent.add(e); const i = bones.indexOf(o); if (i >= 0) bones[i] = e; } o.removeFromParent(); }
  const skeleton = new THREE.Skeleton(bones, inverses), tall = box.getSize(v).y, ball = box.getBoundingSphere(new THREE.Sphere()), add = (g, m) => { const s = new THREE.SkinnedMesh(g, m); s.bind(skeleton, new THREE.Matrix4()); s.frustumCulled = false; s.boundingSphere = ball.clone(); top.add(s); return s; };
  const shade = [];
  for (const {g, tags, keep, m} of whole){
    g.boundingSphere = ball; const fine = g, far = coarser(g, tall/75, tags, keep), dark = coarser(g, tall/32); fine.far = far; fine.fine = far.fine = fine; far.far = far; add(fine, m).name = 'Fused';
    const s = new THREE.BufferGeometry(); for (const k of ['position', 'skinIndex', 'skinWeight']) s.setAttribute(k, dark.attributes[k]); s.setIndex(dark.index); shade.push(s);
  }
  for (const s of shade){ const o = add(s, shadeMat); o.name = 'Shade'; }
  return gltf;
}
const farOff = [];                                       // scenery that has simpler shapes for far away: [close up, far, very far]
function simplerFar(im, kind, scale){
  const g = im.geometry, n = (g.index ? g.index.count : g.attributes.position.count)/3; if (n < 150) return;
  if (!g.steps){
    const leaves = im.material.alphaTest > 0, plant = /^(tree|bush)/.test(kind), fir = kind === 'tree_fir', c = d => coarser(g, d/scale), far = leaves ? thinner(g) : c(plant ? .13 : .05);
    g.steps = [coarse && fir && !leaves ? c(.06) : g, far, coarse && fir ? (leaves ? thinner(far) : c(.3)) : far];
  }
  im.steps = g.steps; im.geometry = im.steps[0]; farOff.push(im);
}
const trifles = [];                                       // phones: tiny parts of the scenery that are only drawn close by: [batch, how close]
function trifle(im){ if (!coarse) return; const n = im.material.name, d = /GoldDark/.test(n) ? 9 : /Gold|Stamen|Petal|Berry(?!.*Leaves)|Wax|BlackGrip|Hole/.test(n) && !/Leaves/.test(n) ? 28 : 0; if (d) trifles.push([im, d]); }
function farShapes(){
  for (const [im, d] of trifles) im.visible = im.boundingSphere.center.distanceTo(camera.position) - im.boundingSphere.radius < d;
  for (const im of farOff){ const s = im.boundingSphere, d = s.center.distanceTo(camera.position) - s.radius, k = d < (coarse ? 6 : 14) ? 0 : d < 24 ? 1 : 2; if (im.step !== k){ im.step = k; im.geometry = im.steps[k]; } }
}
// scenery shadows: per kind of piece one simple shape for all its solid parts, and one per kind of leaves. parts: [mesh in the kit, ...]
const leafShade = new Map();
{ const sm = renderer.shadowMap, draw = sm.render; sm.render = (...a) => { for (const m of leafShade.values()) m.visible = true; draw.apply(sm, a); for (const m of leafShade.values()) m.visible = false; }; }
function shadowsOf(parts, kind){
  const out = [], pos = [], ix = [], v = new THREE.Vector3(), tiny = /Gold|Stamen|Petal|Berry(?!.*Leaves)|Flame|Glass|Wax|Hole|Passenger|Ivory|Kerb/i;
  for (const o of parts){
    const m = o.material, leaves = m.alphaTest > 0, size = o.matrixWorld.getMaxScaleOnAxis(), g = o.geometry; if (!leaves && tiny.test(m.name)) continue;
    const f = g.steps ? g.steps[2] : g;
    if (leaves){ if (!leafShade.has(m)) leafShade.set(m, new THREE.MeshBasicMaterial({map: m.map, alphaTest: m.alphaTest, side: THREE.DoubleSide, visible: false})); const q = f.clone().applyMatrix4(o.matrixWorld); q.deleteAttribute('normal'); out.push([q, leafShade.get(m)]); continue; }
    const P = f.attributes.position, at = pos.length/3; for (let i = 0; i < P.count; i++){ v.fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld); pos.push(v.x, v.y, v.z); }
    const I = f.index; for (let i = 0, n = I ? I.count : P.count; i < n; i++) ix.push(at + (I ? I.getX(i) : i));
  }
  if (ix.length){ const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(ix); out.push([g, shadeMat]); }
  return out;
}
