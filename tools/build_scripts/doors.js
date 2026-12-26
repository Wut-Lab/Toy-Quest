// ---- doors: the action key opens one and he walks through (same as doors.gd). The station's two doors, on the square and on
// ---- the platform, lead into its waiting room and out again, and the log house on the square has a room of its own; for now every other house leads to the test room, the old
// ---- glowing grid room, whose own door leads back. All rooms stand far away in the same world.
const DOOR_REACH = 1.4, DOOR_OPEN = 1.5, DOOR_PACE = 1.5;     // how near the doorstep, radians it swings, m/s while guided through
let doorTo = null, doorDist = Infinity, doorRun = false, indoors = false, exitDoor = null;
const doorSpot = (d, x, z) => { const c = Math.cos(d.rot), s = Math.sin(d.rot); return new THREE.Vector3(d.x + x*c + z*s, d.top ? d.top*Math.max(0, Math.min(1, (d.front + .2 - z)/.4)) : 0, d.z - x*s + z*c); };
const roomG = new THREE.Group(); roomG.visible = false; scene.add(roomG);                    // only drawn while you are in it
{ // the room: walls are one-sided, so the camera can look in from outside
  const mat = gridMat({}), H = ROOM.half;
  for (const [w, h, x, y, z, rx, ry] of [[H*2,H*2,0,0,0,-Math.PI/2,0], [H*2,H*2,0,4.5,0,Math.PI/2,0], [H*2,4.5,0,2.25,-H,0,0], [H*2,4.5,0,2.25,H,0,Math.PI], [H*2,4.5,-H,2.25,0,0,Math.PI/2], [H*2,4.5,H,2.25,0,0,-Math.PI/2]]){
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat); m.position.set(ROOM.x + x, y, z); m.rotation.set(rx, ry, 0); m.receiveShadow = y === 0; roomG.add(m);
  }
  const boxMat = gridMat({base:[.6,.64,.7], line:[.4,.9,1], cell:.25, sub:1, width:.03, energy:1.6, minor:0});
  for (const [x, z, hx, hz, top] of [[-1.3,2.4,.8,.8,.5], [1.5,3,1.2,.8,.8]]){ // the two boxes to jump on
    const m = new THREE.Mesh(new THREE.BoxGeometry(hx*2, top, hz*2), boxMat); m.position.set(ROOM.x + x, top/2, z); m.castShadow = m.receiveShadow = true; roomG.add(m);
    BOXES.push({x: ROOM.x + x, z, hx, hz, top, mesh: m, home: m.position.clone()});
  }
}
function placeExit(gltf){
  exitDoor = gltf.scene; exitDoor.position.set(ROOM.x, 0, -ROOM.half); exitDoor.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; }); exitDoor.visible = false; scene.add(exitDoor);
  DOORS.push({leaf: exitDoor.getObjectByName('ExitDoor'), x: ROOM.x, z: -ROOM.half, rot: 0, wall: .225, stand: .9, front: 0, top: 0, hw: 0, exit: true});
}
// the furnished rooms: each wall is a part of its own, hidden while the camera is behind it
const roomAt = x => VIL.rooms.find(q => Math.abs(x - q.x) < 50); let here;                      // here = the one you are in
function placeInside(gltf, inRoom){
  const waitRoom = inRoom.node = gltf.scene, inSides = inRoom.sides = []; waitRoom.position.set(inRoom.x, 0, inRoom.z); waitRoom.visible = false; scene.add(waitRoom); const get = n => waitRoom.getObjectByName(n);
  for (const o of waitRoom.children){ const solid = /TicketOffice|Luggage|CoffeeTable|Furniture/.test(o.name); o.traverse(m => { if (m.isMesh){ m.castShadow = solid; m.receiveShadow = true; } }); }      // the room itself would keep the light out
  inSides.push([get('WallFront'), 'z', 1, inRoom.hz], [get('FrontWay'), 'z', 1, inRoom.hz], [get('WallBack'), 'z', -1, inRoom.hz], [get('BackWay'), 'z', -1, inRoom.hz], [get('WallRight'), 'x', 1, inRoom.hx], [get('WallLeft'), 'x', -1, inRoom.hx], [get('Ceiling'), 'y', 1, inRoom.tall]); inRoom.sides = inSides.filter(s => s[0]);
  for (const n in inRoom.ways) DOORS.push({leaf: get(n + 'Door'), x: inRoom.x, z: inRoom.z + (n === 'Front' ? inRoom.hz : -inRoom.hz), rot: n === 'Front' ? Math.PI : 0, wall: .12, stand: .95, front: 0, top: 0, hw: 0, out: inRoom.ways[n]});
}
// light and sky follow whoever you are controlling
const hemi = scene.children.find(o => o.isHemisphereLight), OUTDOORS = {sky: scene.background, fog: scene.fog.density, env: scene.environmentIntensity, sun: sun.color.clone(), sunI: sun.intensity, up: hemi.color.clone(), down: hemi.groundColor.clone(), hemiI: hemi.intensity};
function surroundings(){
  const now = player.root.position.x > ROOM.x/2, w = roomAt(player.root.position.x);
  if (now !== indoors || w !== here){
    indoors = now; here = w; roomG.visible = exitDoor.visible = now && !w; for (const q of VIL.rooms) q.node.visible = q === w; const o = OUTDOORS;
    scene.background = now ? srgb(.8,.83,.86) : o.sky; scene.fog.density = now ? 0 : o.fog; scene.environmentIntensity = now ? .55 : o.env;
    sun.color.copy(now ? srgb(.96,.98,1) : o.sun); sun.intensity = now ? 2 : o.sunI; hemi.color.copy(now ? srgb(.92,.96,1) : o.up); hemi.groundColor.copy(now ? srgb(.7,.74,.8) : o.down); hemi.intensity = now ? 1.1 : o.hemiI;
    if (w){ scene.background = srgb(.2,.13,.09); scene.environmentIntensity = .35; sun.color.copy(srgb(1,.86,.68)); sun.intensity = 1.2; hemi.color.copy(srgb(1,.88,.72)); hemi.groundColor.copy(srgb(.62,.48,.36)); hemi.intensity = 1; }
  }
  if (w) for (const [o, axis, s, far] of w.sides) o.visible = (camera.position[axis] - w.node.position[axis])*s < far;      // never look at the back of a wall
  else if (now) exitDoor.visible = camera.position.z > -ROOM.half;                                 // don't look at its back when the camera is behind that wall
}
function findDoor(){
  doorTo = null; doorDist = DOOR_REACH; if (doorRun || !player.onFloor) return;
  const p = player.root.position;
  for (const d of DOORS){ const s = doorSpot(d, 0, d.stand), far = Math.hypot(s.x-p.x, s.z-p.z); if (far < doorDist && Math.abs(s.y-p.y) < .6){ doorDist = far; doorTo = d; } }
}
const doorHead = {root: {position: new THREE.Vector3()}};
function useDoor(){ if (!doorTo || doorRun || G_.inBattle) return false; goThrough(doorTo); return true; }
const turnTo = (a, b, k) => a + Math.atan2(Math.sin(b-a), Math.cos(b-a))*k;
const swingDoor = (d, to, time) => { const from = d.leaf.rotation.y; return run(time, k => { d.leaf.rotation.y = from + (-to-from)*(1 - (1-k)**3); }); };
function guide(me, d, x, z){                              // walk him to a spot given from the door's own view, eyes on the door
  const p = me.root.position, dx = p.x-d.x, dz = p.z-d.z, c = Math.cos(d.rot), s = Math.sin(d.rot), ax = dx*c - dz*s, az = dx*s + dz*c, h0 = me.heading, e = doorSpot(d, 0, d.wall - .3), h1 = Math.atan2(e.x-p.x, e.z-p.z);
  me.guided = 'walk';
  return run(Math.max(.15, Math.hypot(x-ax, z-az)/DOOR_PACE), k => { p.copy(doorSpot(d, ax + (x-ax)*k, az + (z-az)*k)); me.heading = turnTo(h0, h1, Math.min(1, k*2)); }).then(() => { me.guided = 'stand'; });
}
function clearSpot(me, at, sx, sz){                       // not on top of somebody
  for (let i = 0; i < 3; i++) if ([...chars, ...minis].some(o => o !== me && Math.hypot(o.root.position.x-at.x, o.root.position.z-at.z) < .8)){ at.x += sx*.9; at.z += sz*.9; }
  return at;
}
async function goThrough(d){
  const me = player, p = me.root.position; doorRun = true; doorTo = null;
  Object.assign(me, {guided: 'stand', vy: 0, windup: -1, airT: -1, kx: 0, kz: 0});
  const hinge = doorSpot(d, -.65, d.wall);
  if (Math.hypot(p.x-hinge.x, p.z-hinge.z) < 1.65) await guide(me, d, .45, d.wall + 1.35);     // out of the way of the swinging door
  const e = doorSpot(d, 0, d.wall); me.heading = Math.atan2(e.x-p.x, e.z-p.z);
  await swingDoor(d, DOOR_OPEN, .55);
  const walk = guide(me, d, 0, d.wall - .1); await wait(.55); await Promise.all([walk, fade(1)]);
  d.leaf.rotation.y = 0;
  const out = d.exit ? me.cameBy || DOORS[0] : d.in || d.out ? DOORS.find(o => o.in === d.out && o.out === d.in) : null;      // the door he comes out of; a furnished room: from the house's door to its own, and back
  if (out){
    out.leaf.rotation.y = -DOOR_OPEN;
    p.copy(clearSpot(me, doorSpot(out, .2, out.wall + 1.5), Math.sin(out.rot), Math.cos(out.rot))); me.heading = out.rot;
  } else { me.cameBy = d; p.copy(clearSpot(me, new THREE.Vector3(ROOM.x, 0, 0), 1, 0)); me.heading = Math.PI; }        // looking at the way out
  me.guided = null; me.onFloor = true; me.model.rotation.y = me.heading; cam.yaw = 0; cam.peek = null; cam.y = null; cam.now = undefined;
  await wait(.1); await fade(0); if (out) swingDoor(out, 0, .5);
  doorRun = false;
}
