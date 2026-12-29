// ---- the village: built from the same map and the same pieces as the Godot version (village.gd) ----
const clock = {value:0};
// the road is slightly rounded: 2 cm above the ground at its edges, 5 cm in the middle
function roadY(x, z){
  for (const d of DOORS) if (d.top){                       // doorsteps, with a short slope up to them
    const dx = x-d.x, dz = z-d.z, c = Math.cos(d.rot), s = Math.sin(d.rot), lz = dx*s + dz*c; if (Math.abs(dx*c - dz*s) < d.hw && lz > d.wall - .5 && lz < d.front + .2) return d.top*Math.min(1, (d.front + .2 - lz)/.4);
  }
  const o = Math.min(Math.abs(x), Math.abs(z)); return o < VIL.road && Math.max(Math.abs(x), Math.abs(z)) < VIL.end ? .05 - .03*(o/VIL.road)**2 : 0; }
const isFree = (x, z, gap) => BOXES.every(b => Math.abs(x-b.x) > b.hx+gap || Math.abs(z-b.z) > b.hz+gap);
// low evening sun from the same side as in Godot; its shadows follow the player in whole metres so they don't crawl
function aimSun(p){
  if (!Title.on && p.x > INDOORS){ sun.target.position.copy(p); sun.position.set(p.x+2.1, p.y+8.66, p.z+4.53); return; }
  const x = Math.round(p.x), z = Math.round(p.z); sun.target.position.set(x, 0, z); sun.position.set(x-30, 18, z+19.4); }
{ // evening sky: warm at the horizon, blue above
  const c = document.createElement('canvas'); c.width = 4; c.height = 512; const g = c.getContext('2d'), gr = g.createLinearGradient(0, 0, 0, 512);
  for (const [o, col] of [[0,'#33457f'],[.25,'#4d568c'],[.40,'#83698a'],[.47,'#b98880'],[.5,'#c99a84'],[.52,'#a98a78'],[1,'#4a4a44']]) gr.addColorStop(o, col);
  g.fillStyle = gr; g.fillRect(0, 0, 4, 512); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.mapping = THREE.EquirectangularReflectionMapping; scene.background = t;
}
scene.fog = new THREE.FogExp2(srgb(.74, .58, .51), .0085);
renderer.domElement.style.background = '#1c2618';            // soft leaf edges let a little of the page through: keep that dark
const grass = [];                                         // batches that are only drawn close by
function buildVillage(gltf){
  const kit = gltf.scene, M = new THREE.Matrix4(), T = new THREE.Matrix4(), up = new THREE.Vector3(0, 1, 0), seen = new Set(); kit.updateMatrixWorld(true);
  const finish = m => { if (seen.has(m)) return; seen.add(m); for (const t of [m.map, m.normalMap]) if (t) t.anisotropy = 8; if (m.alphaTest > 0){ m.alphaToCoverage = true; m.side = THREE.DoubleSide; m.roughness = 1; m.envMapIntensity = 0; } if (m.transparent && /dirt/i.test(m.name)){ m.depthWrite = false; m.polygonOffset = true; m.polygonOffsetFactor = m.polygonOffsetUnits = -2; } };
  const ground = kit.getObjectByName('ground'); scene.add(ground);
  ground.traverse(o => { if (o.isMesh){ o.receiveShadow = true; finish(o.material); if (/dirt/i.test(o.material.name)) o.renderOrder = 1; } });
  for (const [kind, places] of Object.entries(VIL.put)){
    const isGrass = kind.startsWith('grass'), size = isGrass ? 11 : 24, cells = {};
    for (const p of places) (cells[Math.floor(p[0]/size)+','+Math.floor(p[1]/size)] ??= []).push(p);
    const leaves = kit.getObjectByName(kind).children.filter(o => /Door$/.test(o.name)), leaf = leaves[0], isLeaf = o => { for (; o; o = o.parent) if (leaves.includes(o)) return true; return false; };
    for (const d of DOORS) if (d.house === kind){           // the doors swing, so they are not part of the batches; one at the back is turned round, so that it is like any other
      const g = new THREE.Group(); g.position.set(d.x, 0, d.z); g.rotation.y = d.rot; const name = d.leaf; d.leaf = (name ? leaves.find(o => o.name === name) : leaf).clone(true); if (d.behind){ d.leaf.position.x *= -1; d.leaf.position.z *= -1; d.leaf.rotation.set(0, 0, 0); } d.leaf.position.x -= d.side || 0; /* one of two doors: this group stands in front of it, not in the middle of the house */ d.leaf.traverse(o => { if (o.isMesh){ o.castShadow = o.receiveShadow = true; finish(o.material); } }); g.add(d.leaf); scene.add(g);
    }
    kit.getObjectByName(kind).traverse(o => {
      if (!o.isMesh || leaf && isLeaf(o)) return; finish(o.material); const glow = /Flame|Glass/.test(o.name + o.parent.name);
      for (const list of Object.values(cells)){
        const im = new THREE.InstancedMesh(o.geometry, o.material, list.length);
        list.forEach(([x, z, rot, s, sx], i) => im.setMatrixAt(i, M.compose(new THREE.Vector3(x, 0, z), new THREE.Quaternion().setFromAxisAngle(up, rot*Math.PI/180), new THREE.Vector3(s*sx, s, s)).multiply(T.copy(o.matrixWorld))));
        im.castShadow = !isGrass && !glow; im.receiveShadow = !glow; im.computeBoundingSphere(); scene.add(im); if (isGrass) grass.push(im);
      }
    });
  }
  const halo = new THREE.SpriteMaterial({map: glowTexture([[0,'rgba(255,214,140,.75)'],[.25,'rgba(255,180,90,.28)'],[1,'rgba(255,150,60,0)']]), depthWrite: false, blending: THREE.AdditiveBlending, fog: false});
  for (const l of VIL.lamps){
    const p = new THREE.PointLight(srgb(1, .84, .62), 26, 14, 1.8); p.position.fromArray(l); const h = new THREE.Sprite(halo); h.position.copy(p.position); h.scale.setScalar(1.7); scene.add(p, h);
  }
}
// only draw what matters: grass close by, folk that are in view, and shadows of the near ones
const view = new THREE.Frustum(), viewM = new THREE.Matrix4(), big = new THREE.Vector3(), ball = new THREE.Sphere(new THREE.Vector3(), 2.4);
function detail(o, near){                                 // far away: no shadow, and the tiniest parts are left out
  if (o.near_ === near) return; o.near_ = near;
  o.root.traverse(m => { if (!m.isMesh) return;
    if (m.size_ === undefined){ m.geometry.boundingSphere ?? m.geometry.computeBoundingSphere(); m.getWorldScale(big); m.size_ = m.geometry.boundingSphere.radius*big.x; }
    m.castShadow = near && m.size_ > .06; m.layers.set(near || m.size_ > .045 ? 0 : 1); });
}
function cull(){
  for (const g of grass) g.visible = g.boundingSphere.center.distanceTo(camera.position) < g.boundingSphere.radius + (coarse ? 14 : 26);
  if (B) return;
  camera.updateMatrixWorld(); view.setFromProjectionMatrix(viewM.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse));
  for (const o of [...chars, ...minis, ...wilds.flatMap(w => [w, ...w.followers])]){
    const d = ball.center.copy(o.root.position).distanceTo(camera.position), near = d < 13; o.root.visible = d < (coarse ? 30 : 50) && view.intersectsSphere(ball);
    detail(o, near);
  }
}

