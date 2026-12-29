// ---- treasure chests: the action key opens one; what is in it rises out and goes into the bag, and it stays open for good (same as chests.gd)
const CHEST_REACH = 1.45, CHEST_OPEN = -1.9, roomOfChest = c => VIL.rooms.find(q => q.home === c.home).node; let chestTo = null;
const chestPart = (c, n) => roomOfChest(c)?.getObjectByName(c.id + n);
const lootOf = c => [...c.holds, ...c.gold ? ['gold'] : []].map((n, i) => chestPart(c, 'Loot' + i));      // gold comes last
function findChest(){
  chestTo = null; if (doorRun || seatRun || !player.onFloor) return; const p = player.root.position;
  for (const c of VIL.chests) if (!G_.chests.includes(c.id) && roomOfChest(c) && Math.hypot(c.x - p.x, c.z - p.z) < CHEST_REACH) chestTo = c;
}
function stepChests(dt){
  for (const c of VIL.chests){
    const lid = chestPart(c, 'Lid'); if (!lid) continue; const to = G_.chests.includes(c.id) ? CHEST_OPEN : 0, seen = here?.home === c.home;
    lid.rotation.x = seen && lid.userData.seen ? lid.rotation.x + clamp(to - lid.rotation.x, -dt*4, dt*4) : to; lid.userData.seen = seen;
    if (!lid.userData.set){ lid.userData.set = true; lootOf(c).forEach(l => { l.visible = false; l.userData.home = l.position.clone(); }); }
  }
}
function openChest(){
  const c = chestTo; if (!c || G_.inBattle) return false;
  const full = c.holds.find(n => holds(n) + c.holds.filter(k => k === n).length > HOLD); if (full){ toast(`You can't carry another ${full}. Use one, then come back.`, 4); return true; }
  for (const n of c.holds) G_.consumables[n] = holds(n) + 1; G_.gold += c.gold; G_.chests.push(c.id); chestTo = null; saveGame(); showItems(); showXP(false);
  Snd.play('door'); const p = player.root.position; player.heading = Math.atan2(c.x - p.x, c.z - p.z); showBeside({root: {position: {x: c.x, z: c.z}}}); toast(`You found ${[...c.holds.map(n => 'a ' + n), ...c.gold ? [c.gold + ' gold'] : []].join(' and ')}!`, 4.5);
  lootOf(c).forEach((l, i) => lootRise(l, .45 + .25*i, i < c.holds.length ? 'item' : 'gold')); return true;
}
async function lootRise(l, after, sound){                             // one thing comes up out of the chest, turns for a moment and is gone
  await wait(after); const from = l.userData.home; l.visible = true; Snd.play(sound);
  await run(2.65, k => { const t = k*2.65, up = Math.min(1, t/.7) - 1, y = .85*(1 + 2.7*up**3 + 1.7*up**2); l.position.set(from.x, from.y + y, from.z); l.rotation.y = Math.sin(Math.min(1, t/2.4)*Math.PI/2)*Math.PI*2; l.scale.setScalar(t < .5 ? .4 + 1.2*t : t < 2.4 ? 1 : 1 - .95*(t - 2.4)/.25); });
  l.visible = false;
}
