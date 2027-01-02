// ---- The couples on the benches of Lantern Village, Violet and Forest and the old couple, Heather and Sage (same as sweethearts.gd): they talk to each other as soon as you come near, once per visit,
// and whenever you talk to one of them. Dill the farmer and Wheat the yeti ("plain") do the same, without the hearts. Little hearts rise between them now and then. Who they are and what they say: "sweets" in the map (layout.py).
const COUPLES = VIL.sweets.map(w => ({w, chat: null, turn: 0, rest: 0, next: 1, met: false, near: false, heartIn: 1, hearts: [], pair: null}));
let heartLook = null;
const pairOf = c => c.pair ??= c.w.who.map(n => somebody(n)), coupleOf = who => COUPLES.find(c => c.w.who.includes(who?.def?.name));
function sweetTells(who){                                 // false when it is somebody else
  const c = coupleOf(who); if (!c) return false;
  if (c.chat) sweetGoOn(c); else { sweetBegin(c, !c.met); c.met = true; }
  return true;
}
function sweetBegin(c, hello){
  const all = c.w.more && G_.heard.includes(c.w.more_at) ? c.w.more : c.w.chats;      // somebody else has moved in
  if (hello || c.all !== all){ c.all = all; c.next = 1; c.chat = all[0]; } else { c.chat = all[c.next]; c.next = 1 + c.next % (all.length - 1); }
  c.turn = -1; sweetGoOn(c);
}
function sweetGoOn(c){
  if (c.turn >= 0) pairOf(c)[c.chat[c.turn][0]].talkLeft = 0;
  if (++c.turn >= c.chat.length){ c.chat = null; return; }
  const [i, text] = c.chat[c.turn]; personSays(pairOf(c)[i], c.w.who[i] + ': ' + text, clamp(text.length*.05, 2.2, 7)); c.rest = .35;
}
const watchSweets = dt => COUPLES.forEach(c => watchCouple(c, dt));
function watchCouple(c, dt){
  const two = pairOf(c); if (!two[0] || !two[1]){ c.pair = null; return; } const a = two[0].root.position, b = two[1].root.position, x = (a.x + b.x)/2, z = (a.z + b.z)/2, p = player.root.position, d = Math.hypot(p.x - x, p.z - z);
  if (d > c.w.far){ c.near = false; if (c.chat){ c.turn = c.chat.length - 1; sweetGoOn(c); } } else if (d < c.w.near && !c.near){ c.near = true; if (!c.chat) sweetBegin(c); }
  if (c.chat && two[c.chat[c.turn][0]].talkLeft <= 0 && (c.rest -= dt) <= 0) sweetGoOn(c);
  if (!c.w.plain && (c.heartIn -= dt) <= 0 && d < 22){ c.heartIn = c.chat ? rnd(1.2, 2) : rnd(3.5, 6); floatHeart(c, x, a.y, z); }
  c.hearts = c.hearts.filter(h => {
    const t = h.age += dt, u = Math.sin(Math.min(1, t/2.6)*Math.PI/2); h.s.position.set(h.x + h.side*u, h.y + .75*u, h.z + h.side*u); h.s.material.opacity = .95*Math.min(1, t/.35, Math.max(0, (2.6 - t)/.9));
    if (t < 2.6) return true; scene.remove(h.s); h.s.material.dispose(); return false;
  });
}
function floatHeart(c, x, y, z){
  const s = new THREE.Sprite(new THREE.SpriteMaterial({map: heartLook ??= drawHeart(), transparent: true, depthWrite: false, opacity: 0, fog: false})); s.scale.setScalar(rnd(.154, .230)); scene.add(s);
  c.hearts.push({s, age: 0, side: rnd(-.16, .16), x: x + rnd(-.12, .12), y: y + 1.45, z: z + rnd(-.12, .12)});
}
function drawHeart(){                                     // a red heart with a darker rim, like one cut out of painted wood
  const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'), im = g.createImageData(64, 64);
  for (let y = 0; y < 64; y++) for (let x = 0; x < 64; x++){
    const u = (x - 31.5)/25, v = (34 - y)/25, k = (u*u + v*v - .72)**3 - 1.15*u*u*v*v*v, i = (y*64 + x)*4;      // below 0 = inside
    im.data.set(k < -.05 ? [230, 33, 51] : [140, 8, 23], i); im.data[i+3] = 255*Math.max(0, Math.min(1, .5 - k*14));
  }
  g.putImageData(im, 0, 0); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
