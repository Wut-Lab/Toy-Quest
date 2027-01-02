// ---- the market in Minute City: birdseed, a crate that is opened on the spot, and today's bundle of one material (VIL.counters = Barley's counter, and Wick's in Lantern Village; same as game_state.gd and shop.gd)
const MARKET = VIL.counters[0], counterAt = () => { const s = stallAt(player.root.position); return VIL.counters.includes(s) ? s : null; }, CRATE = {price:10, pieces:[4, 7], lucky:.1, jackpot:12}, BUNDLE = {pieces:[8, 12], each:1.5};      // lucky = the chance that a crate holds as much as jackpot says, each = gold for one piece
const battleGoods = () => Object.keys(CONSUMABLES).filter(n => !forTheRoad(n));
function bundle(){                                            // {material, n, price}: the date decides, well shaken, so that it is the same wherever you play
  const draw = (mix, of) => { let x = (today() + mix) >>> 0; for (let i = 0; i < 2; i++) x = Math.imul(x ^ x >>> 16, 0x45d9f3b) >>> 0; return ((x ^ x >>> 16) >>> 0) % of; }, n = BUNDLE.pieces[0] + draw(70000, BUNDLE.pieces[1] - BUNDLE.pieces[0] + 1);
  return {material: Object.keys(MATERIALS)[draw(0, Object.keys(MATERIALS).length)], n, price: Math.round(n*BUNDLE.each)};
}
const bundleSold = () => G_.bundleDay === today();
function layOut(){                                            // on the counter lies today's bundle, until you have bought it
  const node = VIL.rooms.find(q => q.home === 'Market').node, b = bundle(); if (!node) return;
  for (const m in MATERIALS) node.getObjectByName('Bundle' + MATERIALS[m].name).visible = m === b.material && !bundleSold();
}
const keeperSays = (c, text, time = 3.5) => personSays(minis.find(m => m.def.name === c.keeper), c.keeper + ': ' + text, time), barley = text => keeperSays(MARKET, text);
function buyCrate(){
  if (!pay(CRATE.price)) return; const got = {}, n = Math.random() < CRATE.lucky ? CRATE.jackpot : CRATE.pieces[0] + Math.floor(Math.random()*(CRATE.pieces[1] - CRATE.pieces[0] + 1));
  for (let i = 0; i < n; i++){ const m = anyOf(Object.keys(MATERIALS)); got[m] = (got[m] || 0) + 1; }
  addScrap(got); saveGame(); Snd.play('item'); showItems(); showShop(); barley(MARKET['Mystery Crate']); toast(`${n === CRATE.jackpot ? 'Lucky! ' : ''}In the crate: ${scrapText(got)}.`, 5);
}
function buyBundle(){
  const b = bundle(); if (bundleSold() || !pay(b.price)) return; G_.bundleDay = today(); const got = {[b.material]: b.n};
  addScrap(got); saveGame(); Snd.play('buy'); showItems(); showShop(); layOut(); barley(MARKET.Bundle); toast(`You got ${scrapText(got)}.`, 3);
}
function counterGoods(c, row, offer, supply){                 // what this keeper sells: things to use up, and at the market also the crate and the bundle; row, offer and supply as in showShop
  if (!c.daily) return c.sells.map(supply);
  const b = bundle(), m = MATERIALS[b.material].name, note = `${b.n} pieces of ${m.toLowerCase()}\nToday only`;
  return [...c.sells.map(supply),
    offer('Mystery Crate', `${CRATE.pieces[0]} to ${CRATE.pieces[1]} pieces of mixed scrap, or ${CRATE.jackpot} if you are lucky`, CRATE.price, buyCrate, 1),
    bundleSold() ? row(m + ' Bundle', note, 'Sold out', false) : offer(m + ' Bundle', note, b.price, buyBundle, 2)];
}
// Birdseed: scattered from the Bag, and for a while Uncommon and Rare toys are more likely. New toys come to every road at once, but not to the one you are on, where you would see them change: there, one more comes along, out of your sight
const SEED_TICKETS = {Common:6, Uncommon:6, Rare:4}, SEED_GAP = 14, seedMinutes = () => Math.ceil(G_.seed/60);      // tickets in the draw meanwhile; metres from you at which that one turns up
let seedExtra = false;                                   // it has been added to that road since the road was last filled
const roadAt = (x, z) => { let best = -1, near = 6; PATHS.forEach((p, i) => { for (const q of p.way){ const d = Math.hypot(q[0] - x, q[1] - z); if (d < near){ near = d; best = i; } } }); return best; };      // the road you are on, -1 = none
const seedGuest = path => { const on = G_.seed > 0 && G_.seedRoad === path; if (G_.seedRoad === path) seedExtra = on; return +on; };
function scatter(n){
  G_.consumables[n]--; G_.seed += CONSUMABLES[n].seed; Snd.play('item');
  const at = player.root.position, road = roadAt(at.x, at.z), more = road >= 0 && !(G_.seedRoad === road && seedExtra); if (road >= 0) G_.seedRoad = road;
  PATHS.forEach((_, i) => { if (!been[i > 4 ? 4 : i]) stockPath(i); });
  if (more && been[road > 4 && road < 8 ? 4 : road]){ spawnWild(rollWild(road), undefined, undefined, road, SEED_GAP); seedExtra = true; } saveGame();
  showItems(); toast(`You scatter the birdseed. For ${seedMinutes()} minutes, Uncommon and Rare toys are more likely on every road${road >= 0 ? ', and one more toy comes to this one' : ''}!`, 5);
}
function watchSeed(dt){ if (G_.seed > 0 && !G_.inBattle && !(G_.seed = Math.max(0, G_.seed - dt))){ G_.seedRoad = -1; toast('The birdseed is all gone.', 3); } }
// Pepper Spray: for a while wild toys walk away from you, and bumping into one starts nothing. Toy owners don't mind the smell (same as wild_toy.gd)
const FLEE = 4.5, FLEE_SPEED = 1.3, sprayMinutes = () => Math.ceil(G_.spray/60), forTheRoad = n => !!(CONSUMABLES[n].seed || CONSUMABLES[n].spray);
function spray(n){ G_.consumables[n]--; G_.spray += CONSUMABLES[n].spray; saveGame(); Snd.play('item'); showItems(); toast(`Achoo! For ${sprayMinutes()} minutes, wild toys walk away from you.`, 5); }
let sniff = null, sniffX = 0, sniffZ = 0;                 // where you were, and which way you are heading (metres in a second)
function watchSpray(dt){
  const p = player.root.position; if (G_.spray > 0){ const near = sniff && dt > 0 && Math.hypot(p.x - sniff[0], p.z - sniff[1]) < 2; sniffX = near ? (p.x - sniff[0])/dt : 0; sniffZ = near ? (p.z - sniff[1])/dt : 0; sniff = [p.x, p.z]; }
  if (G_.spray > 0 && !G_.inBattle && !(G_.spray = Math.max(0, G_.spray - dt))) toast('The pepper has blown away.', 3);
}
function wayOut(w, q){                                        // of all the steps it could take, the one that gets it farthest away from you and from where you are heading, so it steps out of your way
  const p = w.root.position, most = Math.max(2.6, w.off(p.x, p.z)), vx = sniffX*1.2, vz = sniffZ*1.2, l = vx*vx + vz*vz;
  const gap = (x, z) => { const t = l ? clamp(((x - q.x)*vx + (z - q.z)*vz)/l, 0, 1) : 0; return Math.hypot(x - q.x - vx*t, z - q.z - vz*t); }; let best = gap(p.x, p.z) - .2; w.tx = p.x; w.tz = p.z;
  for (let i = 0; i < 16; i++){
    const a = Math.PI*i/8, x = p.x + Math.sin(a)*1.2, z = p.z + Math.cos(a)*1.2, far = gap(x, z);
    if (far > best && forToys(x, z) && w.off(x, z) <= most && w.clear(x, z)){ best = far; w.tx = x; w.tz = z; }
  }
}
