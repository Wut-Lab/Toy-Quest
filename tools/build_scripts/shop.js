// ---- the market stall. Three random things from its stock lie on the counter, just for show: they change whenever you come
// back from the path or from indoors. Next to it E opens the shop, with a tab for each kind of goods ----
const STALL = {x:2.55, z:6.1, hx:.5, hz:1.2, top:.8, slots:[-.8, 0, .8]}, STALL_FAR = 45, SHOP_TABS = ['Weapons', 'XP Orbs'];
// the station's shop: keepsakes, for the nutcrackers only. They wear one at a time; "up" adds to their stats
const KEEPSAKES = {'Old Ribbon':{price:20, up:{hp:6}, note:'+6 Health'}, 'Worn Key':{price:20, up:{spd:3}, note:'+3 Speed'}, 'Lucky Button':{price:20, up:{luck:3}, note:'+3 Luck'},
  'Music Box':{price:35, toyHeal:.05, note:'heals your toys 5% each round'}, 'Name Tag':{price:30, toyXp:1.25, note:'your toys earn 25% more XP'}};
const worn = () => KEEPSAKES[G_.worn] || {};
function meStats(){ const s = statsOf('nutcracker', G_.level), up = worn().up; for (const k in up) s[k] += up[k]; return s; }      // yours, with the keepsake he wears
function wear(name){ G_.worn = G_.worn === name ? '' : name; G_.hp = Math.min(G_.hp, fullHp()); showItems(); saveGame(); }
let atStall = false, stallFar = false, shopTab = 0, shown = [null, null, null];      // shown: an item's name, 'orb' or nothing
const orbsLeft = () => VIL.orbs.length - G_.orbsTaken.length;
const stallAt = p => Math.abs(p.x-VIL.stall2.x) < Math.abs(p.x-STALL.x) ? VIL.stall2 : STALL;      // the station has a stall too, which sells keepsakes
const stallDist = p => { const s = stallAt(p); return Math.hypot(Math.max(Math.abs(p.x-s.x)-s.hx, 0), Math.max(Math.abs(p.z-s.z)-s.hz, 0)); };
function restock(anew){                                  // fill the counter: all three anew, or only the places whose goods are sold out
  let n = 0; shown = shown.map(k => anew || (k === 'orb' ? ++n > orbsLeft() : !pickups.some(p => p.name === k)) ? null : k);
  const fresh = [...pickups.map(p => p.name), ...(orbsLeft() > 0 ? ['orb'] : [])].filter(k => !shown.includes(k));
  shown.forEach((k, i) => {
    if (k) return;
    if (fresh.length) shown[i] = fresh.splice(Math.floor(Math.random()*fresh.length), 1)[0];
    else if (shown.filter(s => s === 'orb').length < orbsLeft()) shown[i] = 'orb';      // few kinds left: show more than one orb
  });
  for (const o of orbs){ scene.remove(o.g, o.spot); o.spot.material.dispose(); } orbs = [];
  for (const p of pickups) p.wrap.visible = p.shown = false;
  shown.forEach((k, i) => {
    const z = STALL.z + STALL.slots[i], it = pickups.find(p => p.name === k);
    if (it){ it.wrap.position.set(STALL.x, STALL.top, z); it.wrap.visible = it.shown = true; }
    else if (k){ const o = makeOrb(STALL.x, STALL.top, z); o.spot.scale.setScalar(.35); orbs.push(o); }
  });
}
function watchStall(){
  if (G_.inBattle) return; const far = player.root.position.x > STALL_FAR;
  if (far && !stallFar) restock(true); stallFar = far;
}
function useShop(){ if (!atStall) return false; toggleShop(); return true; }
function buyItem(name){
  const it = pickups.find(p => p.name === name); if (!it || !pay(WEAPONS[name].price)) return;
  pickups = pickups.filter(o => o !== it); scene.remove(it.wrap); it.wrap.remove(it.model);
  items.push(it); showItems(); saveGame(); restock(false); showShop(); toast(it.name + ' added to your bag');
}
function buyKeepsake(name){
  if (G_.keepsakes.includes(name) || !pay(KEEPSAKES[name].price)) return;
  G_.keepsakes.push(name); showItems(); saveGame(); showShop(); toast(name + ' added to your bag');
}
function buyOrb(){
  const i = VIL.orbs.findIndex((_, k) => !G_.orbsTaken.includes(k)); if (i < 0 || !pay(ORB_PRICE)) return;
  G_.orbsTaken.push(i); addXP(ORB_XP); restock(false); showShop();      // addXP also saves
}
function showShop(){
  const station = stallAt(player.root.position) !== STALL; $('shop').querySelector('h2').textContent = station ? 'Station Shop' : 'Market Stall';
  $('shopTabs').style.display = station ? 'none' : ''; $('shopTabs').replaceChildren(...SHOP_TABS.map((t, i) => {
    const b = mk('button', '', t); b.setAttribute('aria-pressed', i === shopTab);
    b.addEventListener('click', e => { shopTab = i; showShop(); refocus(e, '#shopTabs button', i); }); return b;
  }));
  const row = (name, note, label, on, fn, i = 0) => {
    const li = mk('li'), d = mk('div', 'st'), b = mk('button', '', label); d.append(mk('b', '', name), mk('div', 'nums', note));
    b.disabled = !on; b.setAttribute('aria-label', `${label}: ${name}`); b.addEventListener('click', e => { fn(); refocus(e, '#wares button', i); }); li.append(d, b); return li;
  };
  const offer = (name, note, amount, fn, i) => row(name, note, `${G_.gold >= amount ? 'Buy: ' : ''}${amount} gold`, G_.gold >= amount, fn, i);
  if (station){
    $('wares').replaceChildren(...Object.entries(KEEPSAKES).map(([n, k], i) => G_.keepsakes.includes(n) ? row(n, k.note, 'In your bag', false) : offer(n, k.note, k.price, () => buyKeepsake(n), i)));
    $('shopScrap').textContent = `Your gold: ${G_.gold}. Your nutcrackers can wear one keepsake at a time.`; return;
  }
  if (!shopTab) $('wares').replaceChildren(...Object.keys(WEAPONS).map((n, i) => { return pickups.some(p => p.name === n) ? offer(n, WEAPONS[n].note, WEAPONS[n].price, () => buyItem(n), i) : row(n, WEAPONS[n].note, 'In your bag', false); }));
  else { const n = orbsLeft(), note = `Gives ${ORB_XP} XP, ${n} left`; $('wares').replaceChildren(n ? offer('XP Orb', note, ORB_PRICE, buyOrb) : row('XP Orb', note, 'Sold out', false)); }
  $('shopScrap').textContent = `Your gold: ${G_.gold}. Beat opponents on the path to earn more.`;
}
function toggleShop(open = !$('shop').classList.contains('show')){
  if (open){ toggleMenu(false); toggleInv(false); toggleBox(false); toggleBench(false); showShop(); }
  $('shop').classList.toggle('show', open);
}
$('shopX').addEventListener('click', e => { toggleShop(false); if (e.detail) cv.focus({preventScroll:true}); });
