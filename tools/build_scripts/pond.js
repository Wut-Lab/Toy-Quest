// ---- the pond north of the village (same as pond.gd; places and words are in layout.py): a toy boat that is stuck in the reeds, stepping stones to it, and what happens when you miss
// ---- one. There is no wall round the water: whoever falls in is set down again where he last stood dry. How far the favour is = which ids are in G_.heard.
const POND = VIL.pond, BOAT = {push: true, x: POND.boat[0], y: 0, z: POND.boat[1]}, SAIL = .75, UNDER = .6, pondHeard = k => G_.heard.includes(POND.ids[k]);
let boatObj = null, pondWater = null, pondRings = null, sailed = -1, dryAt = null, dryWho = null, wetWho = null, wetLeft = 0;      // sailed = metres since it was pushed; -1 = not on its way
const pondKeep = k => { if (!pondHeard(k)) G_.heard.push(POND.ids[k]); saveGame(); };
function pondWet(x, z){                                   // how deep in the pond a place is: below 1 = in the water (the same sum as in pond_shape.py)
  const u = (x - POND.at[0])/POND.r[0], v = (z - POND.at[1])/POND.r[1], a = Math.atan2(v, u); return Math.hypot(u, v)/POND.wave.reduce((s, w) => s + w[0]*Math.sin(w[1]*a + w[2]), 1);
}
const PLANTS = {reeds: [.3, .55, 1], lily: [0, .5, 1]}, pondBeds = []; let waterLevel = 2, waterMesh = null, plainWater = null;      // share of the plants that is drawn with the water on low, medium and high (Options); pondBeds = their batches: [batch, kind, how many always stay]
try { const n = localStorage.getItem('nutcracker-water'); if (['0', '1', '2'].includes(n)) waterLevel = +n; } catch {}
function pondBed(im, kind, list){                         // the village tells us about each batch it makes
  if (kind === 'pond_water') waterMesh = im; else if (PLANTS[kind]) pondBeds.push([im, kind, kind === 'reeds' ? list.filter(q => VIL.put.reeds.indexOf(q) < POND.keep).length : 0, list.length]);      // those that hold the boat and hide the gap come first
}
function chooseWater(n, keep = true){                     // for slower computers: plain water without any shine, still water and fewer plants, or all of it
  waterLevel = n; if (keep) try { localStorage.setItem('nutcracker-water', n); } catch {}
  if (waterMesh){ plainWater ??= new THREE.MeshLambertMaterial({color: pondWater.color.clone().multiplyScalar(2.8)}); waterMesh.material = n ? pondWater : plainWater; }
  for (const [im, kind, stay, all] of pondBeds) im.count = Math.max(stay, Math.ceil(all*PLANTS[kind][n]));
}
function placePond(kit){
  boatObj = kit.getObjectByName('toy_boat').clone(true); boatObj.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; }); boatObj.rotation.order = 'YXZ'; scene.add(boatObj);
  kit.getObjectByName('pond_water').traverse(o => { if (o.isMesh) pondWater = o.material; }); if (pondWater){ pondWater.roughness = .24; pondWater.normalScale.multiplyScalar(.6); }      // or the low sun makes big white patches on it
  chooseWater(waterLevel, false); pondRings = new THREE.Group(); const g = new THREE.TorusGeometry(.66, .04, 6, 28).rotateX(Math.PI/2), m = new THREE.MeshBasicMaterial({color: srgb(.86, .94, .95), transparent: true, opacity: .65});
  for (let i = 0; i < 3; i++) pondRings.add(new THREE.Mesh(g, m)); pondRings.visible = false; scene.add(pondRings);
}
const boatNear = p => !pondHeard('free') && Math.hypot(p.x - BOAT.x, p.z - BOAT.z) < POND.reach;
function pushBoat(){ pondKeep('free'); sailed = 0; chestTo = null; Snd.play('item'); toast(POND.pushed, 3); }
function pondTells(who){                                  // false when it is somebody else
  if (who.def?.name !== POND.who) return false;
  if (pondHeard('done')) story(POND.who, pondHeard('secret') ? POND.knows : POND.after);
  else if (pondHeard('free')) story(POND.who, POND.back, boatThanks, 'Thank you!');
  else if (pondHeard('asked')) story(POND.who, POND.wait);
  else { pondKeep('asked'); story(POND.who, POND.ask, null, "I'll try!"); }
  return true;
}
function boatThanks(){
  if (pondHeard('done')) return; const fits = holds(POND.item) < HOLD, gold = POND.gold + (fits ? 0 : POND.more);      // no room for the kit: a little more gold instead
  if (fits) G_.consumables[POND.item] = holds(POND.item) + 1; G_.gold += gold; pondKeep('done'); showItems(); showXP(false); Snd.play('gold'); toast((fits ? POND.gave : POND.gave_gold).replace('%d', gold), 4);
}
function watchPond(dt, t){
  if (!boatObj) return; const p = player.root.position, c = POND.cove; moveBoat(dt, t); swim(dt);
  if (waterLevel === 2 && pondWater?.normalMap) pondWater.normalMap.offset.set(t*.012 % 1, t*.007 % 1);
  if (!pondHeard('secret') && !G_.inBattle && p.x > c[0] && p.x < c[1] && p.z > c[2] && p.z < -51){ pondKeep('secret'); Snd.play('upgrade'); toast(POND.found, 4.5); }
}
function moveBoat(dt, t){                                 // in the reeds, on its way along "way", or back at the dock
  let [x, z, rot] = POND.boat; rot *= Math.PI/180;
  if (!pondHeard('free')) sailed = -1;
  else {
    if (sailed >= 0) sailed += SAIL*dt; let left = sailed >= 0 ? sailed : Infinity;
    for (let i = 0; i + 1 < POND.way.length && left > 0 || !i; i++){ const [ax, az] = POND.way[i], [bx, bz] = POND.way[i+1], d = Math.hypot(bx-ax, bz-az), k = Math.min(1, left/d); x = ax + (bx-ax)*k; z = az + (bz-az)*k; rot = Math.atan2(az-bz, bx-ax); left -= d; }
    if (left > 0) sailed = -1;                            // she is there
  }
  boatObj.position.set(x, .02 + .012*Math.sin(t*1.7), z); boatObj.rotation.set(.05*Math.sin(t*1.3), turnTo(boatObj.rotation.y, rot, Math.min(1, dt*2)), .03*Math.sin(t*1.9));
}
function swim(dt){
  if (wetWho){
    wetLeft -= dt; const k = 1 - wetLeft/UNDER; pondRings.children.forEach((r, i) => r.scale.setScalar(Math.max(.01, (k - .22*i)*1.5))); if (wetLeft > 0) return;
    pondRings.visible = false; wetWho.root.position.copy(dryAt); Object.assign(wetWho, {guided: null, vy: 0, windup: -1, airT: -1, kx: 0, kz: 0, onFloor: true}); wetWho.root.visible = true; wetWho = null; return;
  }
  const me = player, p = me.root.position; if (me !== dryWho){ dryWho = me; dryAt = null; }
  if (Math.abs(p.x) > 16 || p.z > -30 || p.z < -60 || me.guided || G_.inBattle || Title.on) return; const deep = pondWet(p.x, p.z);
  if (deep < .97 && p.y < POND.dry){
    dryAt ??= new THREE.Vector3(3.6, 0, -32.6);           // (a saved game that ends in the water)
    wetWho = me; wetLeft = UNDER; Object.assign(me, {guided: 'stand', vy: 0, windup: -1, airT: -1, kx: 0, kz: 0}); me.root.visible = false; pondRings.position.set(p.x, .06, p.z); pondRings.visible = true; Snd.play('splash');
  } else if (me.onFloor && (deep > 1.02 || p.y > POND.dry + .08)){ const s = VIL.put.step_stone.find(q => Math.hypot(p.x - q[0], p.z - q[1]) < .75); dryAt = s ? new THREE.Vector3(s[0], p.y, s[1]) : p.clone(); }      // the middle of the stone, not its edge
}
