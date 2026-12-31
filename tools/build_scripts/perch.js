// ---- Stamp, Post's friend: a Paper Dove that sits on his box on the platform (same as perch.gd). He looks about, watches whoever comes near, ruffles his wings now and then and flutters up when Post speaks.
// Talk to him and he makes a proud noise: for that he is one of the little ones (minis), standing where the box stands.
let perched = null;
function placePerch(){
  const at = VIL.perch.at, m = cloneSkinned(MODELS.dove.scene), g = new THREE.Group(), v = (x, y) => new THREE.Vector3(x, y, 0).normalize(); g.add(m); g.position.set(at[0], at[1], at[2]); g.rotation.y = at[3]*Math.PI/180; scene.add(g);
  m.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; });
  const wings = [['DoveWing_L', 1], ['DoveWing_R', -1]].map(([n, s]) => [m.getObjectByName(n), ...[[.3, -.95], [.7, .71], [.95, -.3]].map(([x, y]) => new THREE.Quaternion().setFromUnitVectors(v(.91*s, .41), v(x*s, y)))]);      // folded, spread, beaten down
  const head = m.getObjectByName('DoveHead'); head.rotation.order = 'YXZ'; perched = {def: {name: VIL.perch.name, line: VIL.perch.name + ': ' + VIL.perch.line}, root: g, voice: 'coo', talkLeft: 0, wait: 0, proud: 0, puff: 0, bird: m, body: m.getObjectByName('DoveBody'), talk(){ this.proud = 1.3; }, setNear(){}, step(){}, animate(){}, g, wings, head, tail: m.getObjectByName('DoveTail'), y: VIL.perch.up, flutter: 0, open: 0, t: 0, next: 1, ruffle: 5, yaw: 0, tilt: 0, spoke: false};
}
function watchPerch(dt){
  const d = perched; if (!d) return; const far = d.g.position.distanceTo(camera.position); d.talkLeft = Math.max(0, d.talkLeft - dt); if (far > 30) return;
  d.proud = Math.max(0, d.proud - dt); d.puff = d.proud > 0 ? Math.min(1, d.puff + dt*5) : Math.max(0, d.puff - dt*5);
  d.t += dt; const speaks = somebody('Post')?.talkLeft > 0; if (speaks && !d.spoke) d.flutter = 1.1; d.spoke = speaks;
  if ((d.ruffle -= dt) < 0){ d.ruffle = rnd(6, 13); d.flutter = Math.max(d.flutter, .35); }
  if ((d.next -= dt) < 0){                                // birds move their heads in quick little turns, and hold still in between
    d.next = rnd(.7, 2.4); d.yaw = rnd(-1.1, 1.1); d.tilt = rnd(-.22, .22); const to = d.g.worldToLocal(player.root.position.clone());
    if (Math.hypot(to.x, to.z) < 4){ d.next = .35; d.yaw = Math.max(-1.3, Math.min(1.3, Math.atan2(to.x, to.z))); }
  }
  const k = Math.min(1, dt*14); d.head.rotation.y += (d.yaw - d.head.rotation.y)*k; d.head.rotation.z += (d.tilt - d.head.rotation.z)*k; d.head.rotation.x = -.45*d.puff;
  d.flutter = Math.max(0, d.flutter - dt); d.open = d.flutter > 0 ? Math.min(1, d.open + dt*6) : Math.max(0, d.open - dt*6);
  const beat = .5 - .5*Math.cos(d.t*Math.PI*12), s = .55 + .45*d.open;
  for (const [w, folded, up, down] of d.wings){ w.quaternion.copy(folded).slerp(up.clone().slerp(down, beat), d.open); w.scale.set(s, s, 1); }
  d.tail.scale.x = .62 + .38*Math.max(d.open, d.puff); d.tail.rotation.x = .35*d.puff; d.body.scale.setScalar(1 + d.puff*(.16 + .03*Math.sin(d.t*30))); d.bird.position.y = d.y + .07*d.open + .006*Math.sin(d.t*2.2);
}
