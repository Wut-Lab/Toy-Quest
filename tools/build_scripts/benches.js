// ---- benches: the action key sits him down; again, jump or walking off gets him up (same as benches.gd). Room for two on each.
const SEATS = VIL.benches.flatMap(([x, z, rot]) => [-.45, .45].map(side => ({x, z, rot: rot*Math.PI/180, side}))), SEAT_REACH = 1.2, SEAT_FRONT = .72;
let seatTo = null, seatRun = false, seatDist = 0;
const seatSpot = (s, y, out) => { const c = Math.cos(s.rot), n = Math.sin(s.rot); return new THREE.Vector3(s.x + s.side*c + out*n, y, s.z - s.side*n + out*c); };
function findSeat(){
  seatTo = null; if (seatRun || doorRun || player.seat || !player.onFloor) return;
  let best = seatDist = SEAT_REACH; const p = player.root.position;
  for (const s of SEATS){ const q = seatSpot(s, 0, .5), d = Math.hypot(q.x-p.x, q.z-p.z); if (d < best && Math.abs(p.y) < .6 && !chars.some(c => c.seat === s)){ best = seatDist = d; seatTo = s; } }
}
function useSeat(){
  if (seatRun) return true; if (doorRun || G_.inBattle) return false;
  if (player.seat){ getUp(); return true; }
  if (!seatTo) return false; sitDown(seatTo); return true;
}
function seatMove(me, to, h, sit, time){ const p = me.root.position, a = p.clone(), h0 = me.heading, s0 = me.sit; return run(time, k => { const e = ease(k); p.lerpVectors(a, to, e); me.heading = turnTo(h0, h, Math.min(1, e*1.6)); me.sit = s0 + (sit-s0)*e; }); }
async function sitDown(s){
  const me = player, front = seatSpot(s, 0, SEAT_FRONT); seatRun = true; seatTo = null; me.seat = s; Object.assign(me, {guided: 'walk', vy: 0, windup: -1, airT: -1, kx: 0, kz: 0});
  await seatMove(me, front, s.rot, 0, Math.max(.35, me.root.position.distanceTo(front)/1.3)); me.guided = 'stand';
  await seatMove(me, seatSpot(s, -.05, .07), s.rot, 1, .45); cam.peek = 2.45; seatRun = false;      // the camera comes round to see his face
}
async function getUp(){ const me = player; seatRun = true; await seatMove(me, seatSpot(me.seat, 0, SEAT_FRONT), me.heading, 0, .4); hopOff(me); seatRun = false; }
function hopOff(me){ if (!me.seat) return; me.root.position.copy(seatSpot(me.seat, 0, SEAT_FRONT)); Object.assign(me, {seat: null, sit: 0, guided: null, vy: 0, onFloor: true}); }
// how a game begins: you as one of them (the red one) in front of their house, the other two on the bench under the apple tree, where they always are
function seatAt(me, s){ Object.assign(me, {seat: s, guided: 'stand', sit: 1, heading: s.rot, vy: 0, kx: 0, kz: 0}); me.root.position.copy(seatSpot(s, -.05, .07)); me.model.rotation.y = s.rot; }
function atStart(who = 1){
  const {at, face, bench} = VIL.start, me = chars[who]; chars.forEach(hopOff); let side = 0;
  Object.assign(me, {heading: face*Math.PI/180, vy: 0, kx: 0, kz: 0, onFloor: true}); me.root.position.set(at[0], 0, at[1]); me.model.rotation.y = me.heading;
  for (const c of chars) if (c !== me) seatAt(c, SEATS[bench*2 + side++]);
  active = who; player = me; cam.yaw = 0; cam.peek = null; cam.y = null; cam.now = undefined;
}
// Another costume: he takes your place and you take his, seats included. Not in the middle of a jump.
function become(who){
  const me = player, he = chars[who]; if (G_.inBattle || doorRun || seatRun || !he || he === me || !me.onFloor && !me.seat) return;
  const was = [me, he].map(c => ({p: c.root.position.clone(), h: c.heading, s: c.seat}));
  [he, me].forEach((c, i) => { const to = was[i]; hopOff(c); if (to.s) seatAt(c, to.s); else { c.root.position.copy(to.p); Object.assign(c, {heading: to.h, vy: 0, kx: 0, kz: 0, onFloor: true}); c.model.rotation.y = to.h; } });
  active = who; player = he; cam.yaw = 0; cam.peek = he.seat ? 2.45 : null; updateWho();
}
// the world's edge: the village square, and the lane along the path
function keepIn(x, z, r){
  const inRoom = roomAt(x); if (inRoom) return [Math.max(inRoom.x-inRoom.hx+r, Math.min(inRoom.x+inRoom.hx-r, x)), Math.max(inRoom.z-inRoom.hz+r, Math.min(inRoom.z+inRoom.hz-r, z))];
  const [ex, ez] = VIL.east, l = HALF - r, a = [Math.max(-l, Math.min(l, x)), Math.max(-l, Math.min(l, z))], b = [Math.max(0, Math.min(ex-r, x)), Math.max(-ez+r, Math.min(ez-r, z))];
  return Math.hypot(a[0]-x, a[1]-z) <= Math.hypot(b[0]-x, b[1]-z) ? a : b;
}
