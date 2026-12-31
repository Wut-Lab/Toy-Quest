// ---- the short cut between Minute City and the village's south road (same as shortcut.gd; places and words are in layout.py). A fir lies across it, behind a barrier, until you
// ---- come round the bend from the city for the first time; by then the two at the toy repair shop there have sawn it into logs. Open = its id is in G_.heard.
const CUT = VIL.short, cutShut = [], cutClear = [], cutBoxes = [CUT.solid, CUT.wall].map(b => loose(...b, 3)), logBox = loose(...CUT.logbox); let cutShown = null;
function placeShortcut(kit){
  const piece = (n, [x, z, rot]) => { const o = kit.getObjectByName(n).clone(true); o.position.set(x, 0, z); o.rotation.y = rot*Math.PI/180; o.traverse(q => { if (q.isMesh) q.castShadow = q.receiveShadow = true; }); scene.add(o); return o; };
  piece('fir_stump', CUT.stump); cutShut.push(piece('road_closed', CUT.bar)); cutClear.push(piece('fir_logs', CUT.logs));
  const fir = kit.getObjectByName('tree_fir').clone(true), flat = new THREE.Group(), lying = new THREE.Group(); fir.position.set(0, 0, 0); fir.rotation.set(0, 0, -Math.PI/2 - .05); fir.scale.setScalar(CUT.tree[2]);      // the village's own tree, laid down: its lower branches are pressed flat, its tip points past the barrier
  fir.traverse(q => { if (q.isMesh) q.castShadow = q.receiveShadow = true; }); flat.scale.y = .78; flat.add(fir); lying.add(flat); lying.position.set(CUT.tree[0], .55, CUT.tree[1]); lying.rotation.y = .24; scene.add(lying); cutShut.push(lying);
}
function watchShortcut(){
  if (!cutShut.length) return; let open = G_.heard.includes(CUT.id); const p = player.root.position;
  if (!open && !G_.inBattle && p.x > CUT.reg[0] && p.x < CUT.opens[0] && p.z > CUT.reg[2] + 10 && p.z < CUT.opens[1]){ open = true; G_.heard.push(CUT.id); saveGame(); Snd.play('item'); toast(CUT.toast, 4); }
  if (open === cutShown) return; cutShown = open;       // (it closes again when another game is loaded)
  for (const o of cutShut) o.visible = !open; for (const o of cutClear) o.visible = open; for (const b of cutBoxes) solidIf(b, !open); solidIf(logBox, open);
}
