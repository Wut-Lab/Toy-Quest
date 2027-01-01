// ---- doors: the action key opens one and he walks through (same as doors.gd). The station's two doors, on the square and on
// ---- the platform, lead into its waiting room and out again, and the log house on the square, the players' own house and the three
// ---- homes on the village's east road have rooms of their own, and so do the post office and the tower on the town square. The tower's floors are
// ---- joined by stairs, which work like a door without a leaf. Every other house is locked. All rooms stand far away in the same world.
const STEEP = .94;                                        // metres the stairs climb for every metre forward
const DOOR_REACH = 1.4, DOOR_OPEN = 1.5, DOOR_PACE = 1.5;     // how near the doorstep, radians it swings, m/s while guided through
let doorTo = null, doorDist = Infinity, doorRun = false, indoors = false;
const doorSpot = (d, x, z) => { const c = Math.cos(d.rot), s = Math.sin(d.rot); return new THREE.Vector3(d.x + x*c + z*s, d.climb ? d.climb*Math.max(0, -z) : d.top ? d.top*Math.max(0, Math.min(1, (d.front + .2 - z)/.4)) : 0, d.z - x*s + z*c); };
const locked = d => !d.in && !d.out;
// the furnished rooms: each wall is a part of its own, hidden while the camera is behind it
const roomAt = x => VIL.rooms.find(q => Math.abs(x - q.x) < 50); let here;                      // here = the one you are in
function placeInside(gltf, inRoom){
  const waitRoom = inRoom.node = gltf.scene, inSides = []; waitRoom.position.set(inRoom.x, 0, inRoom.z); waitRoom.visible = inRoom === here; scene.add(waitRoom); const get = n => waitRoom.getObjectByName(n);
  for (const o of waitRoom.children){ const solid = /TicketOffice|Luggage|CoffeeTable|Furniture/.test(o.name); o.traverse(m => { if (m.isMesh){ m.castShadow = solid; m.receiveShadow = true; } }); }      // the room itself would keep the light out
  const Z = inRoom.hz, X = inRoom.hx, q = Math.SQRT1_2;      // [part, the way it lies, how far off it is]; an eight-sided room has walls in its corners as well
  inSides.push([get('WallFront'), 0, 0, 1, Z], [get('FrontWay'), 0, 0, 1, Z], [get('WallBack'), 0, 0, -1, Z], [get('BackWay'), 0, 0, -1, Z], [get('WallRight'), 1, 0, 0, X], [get('WallLeft'), -1, 0, 0, X], [get('LeftWay'), -1, 0, 0, X], [get('RightWay'), 1, 0, 0, X], [get('Ceiling'), 0, 1, 0, inRoom.tall],
    [get('WallFrontRight'), q, 0, q, X], [get('WallFrontLeft'), -q, 0, q, X], [get('WallBackRight'), q, 0, -q, X], [get('WallBackLeft'), -q, 0, -q, X]); inRoom.sides = inSides.filter(s => s[0]);
  const door = (n, goes) => { const [x, z, rot] = {Front: [0, 1, Math.PI], Back: [0, -1, 0], Left: [-1, 0, Math.PI/2], Right: [1, 0, -Math.PI/2]}[n]; DOORS.push({leaf: get(n + 'Door'), x: inRoom.x + x*inRoom.hx, z: inRoom.z + z*inRoom.hz, rot, wall: .12, stand: .95, front: 0, top: 0, hw: 0, ...goes}); };
  for (const n in inRoom.ways) door(n, {out: inRoom.ways[n], to: VIL.rooms.find(q => Object.values(q.leads ?? {}).includes(inRoom.home))?.home}); for (const n in inRoom.leads ?? {}) door(n, {in: inRoom.leads[n]});      // leads = on into another room (to = the one you come back to)
  for (const s of inRoom.stairs ?? []) DOORS.push({x: inRoom.x + s.at[0], z: inRoom.z + s.at[1], rot: s.rot*Math.PI/180, wall: 0, stand: .55, front: 0, top: 0, hw: 0, climb: STEEP*s.up, off: s.off, in: s.in, out: s.out, to: s.to});
}
// the players' own house and the homes on the village's east road (homes.py) are fetched once the game has started, so that the start doesn't wait for them
const HOMES = {Ours: {url: LOCAL ? 'ours_inside.glb' : '/_blob/@ours@'}, Pip: {url: LOCAL ? 'pip_inside.glb' : '/_blob/@pip@'}, Maple: {url: LOCAL ? 'maple_inside.glb' : '/_blob/@maple@'}, Figgy: {url: LOCAL ? 'figgy_inside.glb' : '/_blob/@figgy@'},
  PostOffice: {url: LOCAL ? 'post_inside.glb' : '/_blob/@postin@'}, Tower: {url: LOCAL ? 'tower1_inside.glb' : '/_blob/@tower1@'}, Library: {url: LOCAL ? 'tower2_inside.glb' : '/_blob/@tower2@'}, Lookout: {url: LOCAL ? 'tower3_inside.glb' : '/_blob/@tower3@'}, Shop: {url: LOCAL ? 'shop_inside.glb' : '/_blob/@shopin@'}, ClockShop: {url: LOCAL ? 'clockshop_inside.glb' : '/_blob/@clockin@'}};
const homeOf = k => HOMES[k].got ??= homeLoader.loadAsync(HOMES[k].url).then(g => { plainAll(g.scene); placeInside(g, VIL.rooms.find(q => q.home === k)); }, e => { HOMES[k].got = null; throw e; });
let homeLoader;
async function fetchHomes(){                             // phones only fetch the rooms behind the doors nearby: that saves data and memory
  if (!coarse){ for (const k in HOMES) await homeOf(k).catch(() => {}); return; }
  for (;; await new Promise(r => setTimeout(r, 1000))){ const p = player.root.position; for (const d of [...DOORS]){ const k = d.to ?? d.in; if (HOMES[k] && !HOMES[k].got && Math.hypot(d.x-p.x, d.z-p.z) < 25) await homeOf(k).catch(() => {}); } }
}
// light and sky follow whoever you are controlling
const hemi = scene.children.find(o => o.isHemisphereLight), OUTDOORS = {sky: scene.background, fog: scene.fog.density, env: scene.environmentIntensity, sun: sun.color.clone(), sunI: sun.intensity, up: hemi.color.clone(), down: hemi.groundColor.clone(), hemiI: hemi.intensity};
function surroundings(){
  const x = Title.on ? 0 : player.root.position.x, now = x > INDOORS, w = roomAt(x);      // the title screen shows the village
  if (now !== indoors || w !== here){
    indoors = now; here = w; for (const q of VIL.rooms) if (q.node) q.node.visible = q === w; const o = OUTDOORS;
    scene.background = now ? srgb(.2,.13,.09) : o.sky; scene.fog.density = now ? 0 : o.fog; scene.environmentIntensity = now ? .35 : o.env;
    sun.color.copy(now ? srgb(1,.86,.68) : o.sun); sun.intensity = now ? 1.2 : o.sunI; hemi.color.copy(now ? srgb(1,.88,.72) : o.up); hemi.groundColor.copy(now ? srgb(.62,.48,.36) : o.down); hemi.intensity = now ? 1 : o.hemiI;
  }
  if (w?.node){ const c = camera.position, n = w.node.position; for (const [o, x, y, z, far] of w.sides) o.visible = (c.x-n.x)*x + (c.y-n.y)*y + (c.z-n.z)*z < far; }      // never look at the back of a wall
}
function findDoor(){
  doorTo = null; doorDist = Infinity; let best = DOOR_REACH; if (doorRun || !player.onFloor || hutTalks()) return;
  const p = player.root.position;
  for (const d of DOORS){ const s = doorSpot(d, 0, d.stand), far = Math.hypot(s.x-p.x, s.z-p.z); if (far < best && Math.abs(s.y-p.y) < .6){ best = far; doorTo = d; } }
  if (doorTo && !locked(doorTo)) doorDist = best;
}
const doorHead = {root: {position: new THREE.Vector3()}};
function useDoor(){ if (!doorTo || doorRun || G_.inBattle) return false; locked(doorTo) ? rattle(doorTo) : goThrough(doorTo); return true; }
const doorWords = d => d.climb ? d.climb > 0 ? 'Go upstairs' : 'Go downstairs' : locked(d) ? 'Locked' : 'Open door';
function rattle(d){ Snd.play('bonk'); run(.24, k => { d.leaf.rotation.y = -.05*(1 - .3*k)*Math.max(0, Math.sin(k*4*Math.PI)); }); }      // he tries the handle, and it won't open
const turnTo = (a, b, k) => a + Math.atan2(Math.sin(b-a), Math.cos(b-a))*k;
const swingDoor = (d, to, time) => { const from = d.leaf.rotation.y; return run(time, k => { d.leaf.rotation.y = from + (-to-from)*(1 - (1-k)**3); }); };
function guide(me, d, x, z){                              // walk him to a spot given from the door's own view, eyes on the door
  const p = me.root.position, dx = p.x-d.x, dz = p.z-d.z, c = Math.cos(d.rot), s = Math.sin(d.rot), ax = dx*c - dz*s, az = dx*s + dz*c, h0 = me.heading, e = doorSpot(d, 0, Math.min(z, d.wall) - .3), h1 = Math.atan2(e.x-p.x, e.z-p.z);
  me.guided = 'walk';
  return run(Math.max(.15, Math.hypot(x-ax, z-az)/DOOR_PACE), k => { p.copy(doorSpot(d, ax + (x-ax)*k, az + (z-az)*k)); me.heading = turnTo(h0, h1, Math.min(1, k*2)); }).then(() => { me.guided = 'stand'; });
}
function clearSpot(me, at, sx, sz){                       // not on top of somebody
  for (let i = 0; i < 3; i++) if ([...chars, ...minis].some(o => o !== me && Math.hypot(o.root.position.x-at.x, o.root.position.z-at.z) < .8)){ at.x += sx*.9; at.z += sz*.9; }
  return at;
}
async function goThrough(d){
  const me = player, p = me.root.position; doorRun = true; doorTo = null;
  const room = d.to ?? d.in, stairs = !!d.climb;
  if (HOMES[room]) try { await homeOf(room); } catch { doorRun = false; return; }      // no way in without the room; the next try asks for it again
  Object.assign(me, {guided: 'stand', vy: 0, windup: -1, airT: -1, kx: 0, kz: 0});
  const hinge = doorSpot(d, -.65, d.wall);
  if (!stairs && Math.hypot(p.x-hinge.x, p.z-hinge.z) < 1.65) await guide(me, d, .45, d.wall + 1.35);     // out of the way of the swinging door
  const e = doorSpot(d, 0, d.wall); me.heading = Math.atan2(e.x-p.x, e.z-p.z);
  if (!stairs) await swingDoor(d, DOOR_OPEN, .55);
  const walk = guide(me, d, 0, stairs ? -1.2 : d.wall - .1); await wait(stairs ? .75 : .55); await Promise.all([walk, fade(1)]);
  if (!stairs) d.leaf.rotation.y = 0;
  const out = DOORS.find(o => o.in === d.out && o.out === d.in);      // the door he comes out of: from the house's door to the room's own, and back
  if (!stairs) out.leaf.rotation.y = -DOOR_OPEN;
  p.copy(clearSpot(me, stairs ? doorSpot(out, 0, out.off) : doorSpot(out, .2, out.wall + 1.5), Math.sin(out.rot), Math.cos(out.rot))); me.heading = out.rot;
  me.guided = null; me.onFloor = true; me.model.rotation.y = me.heading; cam.yaw = 0; cam.peek = null; cam.y = null; cam.now = undefined;
  await wait(.1); await fade(0); if (!stairs) swingDoor(out, 0, .5);
  doorRun = false;
}
