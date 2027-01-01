// ---- the road that leads north from the roadblock on the Mountain Pass, to the yetis' hollow and the next village (same as north_road.gd; places and words are in layout.py). Snow and boulders
// ---- lie across it until the rat soldiers' captain is beaten, whether the Mini-Zeppelin is built or not: then Rook and Bastion have dug it out, and the board on their roadblock says so.
const NORTH = VIL.north, northShut = [], northOpen = [], northBox = loose(...NORTH.solid); let northShown = null, globeModel = null;
function placeNorth(kit){
  const piece = (n, x, z, turn, y, s = 1) => { const o = kit.getObjectByName(n).clone(true); o.position.set(x, y, z); o.rotation.y = turn*Math.PI/180; o.scale.setScalar(s); o.traverse(q => { if (q.isMesh) q.castShadow = q.receiveShadow = true; }); scene.add(o); return o; };
  const [x, z, turn, y] = NORTH.sign; northShut.push(piece('slide', NORTH.slide[0], NORTH.slide[1], 0, NORTH.slide[2]), piece('road_sign_shut', x, z, turn, y), ...NORTH.rocks.map(([x, z, t, s, y]) => piece('rock_snow', x, z, t, y, s)));
  northOpen.push(piece('road_sign_open', x, z, turn, y)); globeModel = kit.getObjectByName('DenLoot0').clone(true); globeModel.visible = true;
}
function watchNorth(){
  if (!northShut.length) return; const open = G_.heard.includes(NORTH.need), p = player.root.position;
  if (open !== northShown){ northShown = open; for (const o of northShut) o.visible = !open; for (const o of northOpen) o.visible = open; solidIf(northBox, !open); }      // (it closes again when another game is loaded)
  if (open && !G_.inBattle && !G_.heard.includes(NORTH.id) && Math.hypot(p.x - NORTH.near[0], p.z - NORTH.near[1]) < NORTH.near[2]){ G_.heard.push(NORTH.id); saveGame(); Snd.play('item'); toast(NORTH.toast, 5); }      // the first time you come by
}
// ---- the Snow Globe in battle: held out in front and shaken until a blizzard blows in the faces of the other side (BLIZZARD, same as battle.gd)
const snowing = () => B.foes.some(f => f.snow > 0); let flakes = null;
async function shakeGlobe(n){
  say(`You shake the ${n} as hard as you can!`); const g = globeModel.clone(true), x = B.me.at.x + .62, y = 1.2, z = B.me.at.z + .25; g.scale.setScalar(1.7); g.position.set(x, y, z); scene.add(g); Snd.play('wind');
  await run(.64, k => { const s = Math.sin(k*Math.PI*8); g.position.y = y + .16*s; g.rotation.z = .3*s; });
  G_.consumables[n]--; for (const f of B.foes) f.snow = CONSUMABLES[n].storm; blizzard(true); say('A blizzard! They can hardly see a thing.');
  for (const f of standing(B.foes)){ popText(f.at.x, f.top, f.at.z, 'Brrr!', '#bfe6ff'); fillCard(f); }
  await wait(.4); await run(.25, k => g.scale.setScalar(1.7 - 1.6*k)); scene.remove(g); await wait(.65);
}
function blizzard(on){                                        // snow that blows across their half of the battle screen
  if (flakes){ scene.remove(flakes); flakes.geometry.dispose(); flakes.material.dispose(); flakes = null; } if (!on) return;
  const n = 320, p = new Float32Array(n*3); for (let i = 0; i < n; i++) p.set([rnd(-2.6, 2.6), rnd(0, 3), rnd(-1.9, 1.9)], i*3);
  flakes = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(p, 3)), new THREE.PointsMaterial({color:0xf3f7ff, size:.1, transparent:true, opacity:.95, map:flakeDot(), alphaTest:.2}));
  const m = B.foes.reduce((s, f) => s.add(f.at), new THREE.Vector3()).divideScalar(B.foes.length); flakes.position.set(m.x, STAGE.y, m.z); flakes.frustumCulled = false; scene.add(flakes);
}
function flakeDot(){ const c = document.createElement('canvas'); c.width = c.height = 16; const g = c.getContext('2d'); g.fillStyle = '#fff'; g.beginPath(); g.arc(8, 8, 7, 0, 7); g.fill(); return new THREE.CanvasTexture(c); }
function blow(dt){
  if (!flakes) return; const a = flakes.geometry.attributes.position, v = a.array;
  for (let i = 0; i < v.length; i += 3){ const s = 3.4 + (i % 7)*.35; v[i] += s*dt; v[i+1] -= (.9 + (i % 5)*.2)*dt; if (v[i] > 2.6) v[i] -= 5.2; if (v[i+1] < 0) v[i+1] += 3; }
  a.needsUpdate = true;
}
