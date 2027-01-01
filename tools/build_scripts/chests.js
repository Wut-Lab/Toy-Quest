// ---- treasure chests: the action key opens one; what is in it rises out and goes into the bag, and it stays open for good (same as chests.gd).
// The one at the great clock ("wind") is different: it holds a surprise (drawPrize), and winding up the clock fills it again, once a day
const CHEST_REACH = 1.45, CHEST_OPEN = -1.9, roomOfChest = c => VIL.rooms.find(q => q.home === c.home).node; let chestTo = null;
const chestPart = (c, n) => roomOfChest(c)?.getObjectByName(c.id + n);
const lootOf = c => [...c.holds, ...c.gold ? ['gold'] : []].map((n, i) => chestPart(c, 'Loot' + i));      // gold comes last
function findChest(){
  chestTo = null; if (doorRun || seatRun || !player.onFloor) return; const p = player.root.position;
  for (const c of VIL.chests) if ((canWind(c) || !G_.chests.includes(c.id) && !(c.wind && clockWound)) && roomOfChest(c) && Math.hypot(c.x - p.x, c.z - p.z) < CHEST_REACH) chestTo = c;
}
function stepChests(dt){
  for (const c of VIL.chests){
    const lid = chestPart(c, 'Lid'); if (!lid) continue; const to = G_.chests.includes(c.id) ? CHEST_OPEN : 0, seen = here?.home === c.home;
    lid.rotation.x = seen && lid.userData.seen ? lid.rotation.x + clamp(to - lid.rotation.x, -dt*4, dt*4) : to; lid.userData.seen = seen;
    if (!lid.userData.set){ lid.userData.set = true; lootOf(c).forEach(l => { l.visible = false; l.userData.home = l.position.clone(); }); }
  }
}
// What is in the great clock's chest: 65% something common, 25% something to use up, 10% a blueprint found nowhere else (one you have never had, while there is one)
const PRIZE_RARE = .1, PRIZE_UNCOMMON = .25, PRIZE_GOLD = 5, PRIZE_SCRAP = 3, PRIZE_SHEETS = ['cog_soldier', 'watch_fairy'], anyOf = a => a[Math.floor(Math.random()*a.length)];
function drawPrize(){                                         // {gold}, {scrap:{material: n}}, {item} or {sheet}
  const luck = Math.random();
  if (luck < PRIZE_RARE){ const fresh = PRIZE_SHEETS.filter(s => !sheetsOf(s) && !G_.toys.some(t => t.species === s)); return {sheet: anyOf(fresh.length ? fresh : PRIZE_SHEETS)}; }
  if (luck < PRIZE_RARE + PRIZE_UNCOMMON){ const fits = Object.keys(CONSUMABLES).filter(n => holds(n) < HOLD); if (fits.length) return {item: anyOf(fits)}; }      // no room for either: something common instead
  if (Math.random() < .5) return {gold: PRIZE_GOLD};
  const scrap = {}; for (let i = 0; i < PRIZE_SCRAP; i++){ const m = anyOf(Object.keys(MATERIALS)); scrap[m] = (scrap[m] || 0) + 1; } return {scrap};
}
const canWind = c => !!c.wind && G_.chests.includes(c.id) && G_.woundDay !== today();      // once a day, when its chest is empty
const lookAt = (x, z) => { const p = player.root.position; player.heading = Math.atan2(x - p.x, z - p.z); showBeside({root: {position: {x, z}}}); };
function windClock(c){                                        // its works race, the lid falls shut, and there is something in the chest again
  G_.woundDay = today(); G_.chests = G_.chests.filter(k => k !== c.id); chestTo = null; saveGame();
  clockWound = CLOCK_WIND; Snd.play('wind'); lookAt(c.wind[0], c.wind[1]); toast('Tick, tock... The great clock is wound, and something rattles in the chest!', 4);
}
function surprise(c){                                         // one thing a day, and nobody knows which
  const got = drawPrize(); G_.gold += got.gold || 0; for (const m in got.scrap) G_.scrap[m] = have(m) + got.scrap[m]; if (got.item) G_.consumables[got.item] = holds(got.item) + 1; if (got.sheet) G_.sheets[got.sheet] = sheetsOf(got.sheet) + 1;
  G_.chests.push(c.id); chestTo = null; saveGame(); showItems(); showXP(false); Snd.play('door'); lookAt(c.x, c.z);
  const show = got.gold ? ['gold'] : got.item ? [got.item] : got.sheet ? ['sheet'] : Object.entries(got.scrap).flatMap(([m, n]) => Array(n).fill(m));
  toast((got.gold ? `You found ${got.gold} gold!` : got.item ? `You found a ${got.item}!` : got.sheet ? `A rare blueprint: ${SPECIES[got.sheet].name}! Build it at the workbench.` : `You found some scrap: ${scrapText(got.scrap)}.`) + (G_.woundDay === today() ? '\nWind the clock again tomorrow.' : ''), 5);
  show.forEach((n, i) => {                                    // there can be two of a kind
    const from = chestPart(c, 'Loot' + c.holds.indexOf(n)), l = from.clone(); from.parent.add(l); l.userData.home = from.userData.home.clone(); l.userData.home.x += (i - (show.length - 1)/2)*.3;
    lootRise(l, .45 + .25*i, n === 'gold' ? 'gold' : n === 'sheet' ? 'upgrade' : 'item').then(() => l.removeFromParent());
  });
}
// The great clock (same as great_clock.gd): its hands show your own time and its works turn; winding it up makes them race for a moment
const CLOCK_WIND = 1.7; let clockWound = 0, clockAt = 0;
function stepClock(dt){
  clockWound = Math.max(0, clockWound - dt); const c = VIL.chests.find(q => q.wind); if (here?.home !== c.home) return;
  const part = n => roomOfChest(c).getObjectByName('Great' + n), d = new Date(), min = d.getMinutes() + d.getSeconds()/60, pace = clockWound ? 14 : 1; if (!part('Hour')) return;
  part('Minute').rotation.z = -min/60*Math.PI*2; part('Hour').rotation.z = -(d.getHours() % 12 + min/60)/12*Math.PI*2;
  clockAt += dt; part('Pendulum').rotation.z = .14*Math.sin(clockAt*Math.PI); part('Cog1').rotateZ(-.35*pace*dt); part('Cog2').rotateZ(.49*pace*dt);
  if (clockWound) part('Key').rotateZ(-9*Math.max(0, Math.sin(clockAt*15))*dt);      // turned by hand: a push, a rest, a push
}
function openChest(){
  const c = chestTo; if (!c || G_.inBattle) return false;
  if (canWind(c)){ windClock(c); return true; } if (c.wind){ surprise(c); return true; }
  const full = c.holds.find(n => holds(n) + c.holds.filter(k => k === n).length > HOLD); if (full){ toast(`You can't carry another ${full}. Use one, then come back.`, 4); return true; }
  for (const n of c.holds) G_.consumables[n] = holds(n) + 1; G_.gold += c.gold; G_.chests.push(c.id); chestTo = null; saveGame(); showItems(); showXP(false);
  Snd.play('door'); lookAt(c.x, c.z); toast(`You found ${[...new Set(c.holds.map(n => { const k = c.holds.filter(h => h === n).length; return k > 1 ? `${k} ${n}s` : 'a ' + n; })), ...c.gold ? [c.gold + ' gold'] : []].join(' and ')}!`, 4.5);
  lootOf(c).forEach((l, i) => lootRise(l, .45 + .25*i, i < c.holds.length ? 'item' : 'gold')); return true;
}
async function lootRise(l, after, sound){                             // one thing comes up out of the chest, turns for a moment and is gone
  await wait(after); const from = l.userData.home; l.visible = true; Snd.play(sound);
  await run(2.65, k => { const t = k*2.65, up = Math.min(1, t/.7) - 1, y = .85*(1 + 2.7*up**3 + 1.7*up**2); l.position.set(from.x, from.y + y, from.z); l.rotation.y = Math.sin(Math.min(1, t/2.4)*Math.PI/2)*Math.PI*2; l.scale.setScalar(t < .5 ? .4 + 1.2*t : t < 2.4 ? 1 : 1 - .95*(t - 2.4)/.25); });
  l.visible = false;
}
