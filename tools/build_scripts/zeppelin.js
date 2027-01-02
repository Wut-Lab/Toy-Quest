// ---- Fast travel with the Mini-Zeppelin (same as zeppelin.gd; places and words are in hideout_plan.py): Z, or Mini-Zeppelin in the Menu, opens a map of the world with a pin for every place it flies to. Only out of doors.
const FLY = VIL.hideout.fly, ZEP = {url: LOCAL ? 'mini_zeppelin.glb' : '/_blob/0'}, WORLD = {url: LOCAL ? 'world_map.webp' : '/_blob/0'}, CAPTAIN = {url: LOCAL ? 'rat_captain.glb' : '/_blob/0'};
const zepModel = () => ZEP.got ??= homeLoader.loadAsync(ZEP.url).then(g => { plainAll(g.scene); ZEP.model = g.scene; }, e => { ZEP.got = null; throw e; });      // both are only fetched when they are needed
const captainModel = () => CAPTAIN.got ??= homeLoader.loadAsync(CAPTAIN.url).then(g => { MODELS.rat_captain = fuse(g, []); }, e => { CAPTAIN.got = null; throw e; });
function newShip(at, turn){ const s = ZEP.model.clone(true); s.traverse(o => { if (o.isMesh) o.castShadow = true; }); s.position.copy(at); s.rotation.set(0, turn, 0); scene.add(s); return s; }
function spinShip(s, time){ const a = s.getObjectByName('ZepProp'), b = s.getObjectByName('ZepKey'), a0 = a.rotation.z, b0 = b.rotation.y; run(time, k => { a.rotation.z = a0 + time*16*k; b.rotation.y = b0 + time*3*k; }); }
function shipLeaves(s){ spinShip(s, 4); const p = s.position.clone(), a = s.rotation.y; run(3.6, k => { const e = k*k*(3 - 2*k); s.position.set(p.x + Math.sin(a)*7*e, p.y + 9*e, p.z + Math.cos(a)*7*e); }).then(() => scene.remove(s)); }
const zepEl = document.createElement('section'); zepEl.id = 'zep'; zepEl.setAttribute('aria-label', FLY.title);
zepEl.innerHTML = '<header><h2></h2><button id="zepX" class="x">Close</button></header><div id="zepMap"><img alt="A map of the world"><img id="zepShip" alt=""></div><p id="zepHint" role="status"></p><div id="zepList"></div>'; questsEl.after(zepEl);
zepEl.querySelector('h2').textContent = FLY.title;
const zepOpen = () => zepEl.classList.contains('show'), zepOwned = () => G_.upgrades.includes(VIL.hideout.upgrade), onChart = (x, z) => { const [a, b, c, d] = FLY.view; return [clamp((x - a)/(b - a), 0, 1)*100, clamp((z - c)/(d - c), 0, 1)*100]; };
let zepThen = null, zepAway = false;                     // zepThen: Howard is showing you around; what happens when you close the map
function placePins(){ for (const to of FLY.places) for (const [box, cls] of [[$('zepMap'), 'pin'], [$('zepList'), '']]){      // pins on the map; on a phone they are dots, and the names are buttons below it
  const b = mk('button', cls, to[0]); b.to = to; if (cls){ const [x, y] = onChart(to[1], to[2]); b.style.left = clamp(x, 9, 91) + '%'; b.style.top = y + '%'; } b.addEventListener('click', () => flyTo(to)); box.append(b);
} }
function showZepMap(then = null){                         // then = Howard shows it to you: it can't be used yet
  for (const f of [toggleMenu, toggleInv, toggleBox, toggleBench, toggleShop, toggleLessons, toggleQuests]) f(false); keys.clear(); zepModel().catch(() => {}); const im = $('zepMap').firstChild; if (!im.src) im.src = WORLD.url; $('zepShip').src = picOf(VIL.hideout.upgrade);
  zepThen = then; $('zepHint').textContent = then ? FLY.lesson : FLY.hint; $('zepX').textContent = then ? FLY.got : 'Close'; for (const b of zepEl.querySelectorAll('#zepMap button,#zepList button')) { b.disabled = !!then; b.hidden = !!b.to[4] && !G_.heard.includes(b.to[4]); }      // (some places must be found on foot first)
  const p = player.root.position, [x, y] = onChart(p.x, p.z); Object.assign($('zepShip').style, {left: x + '%', top: y + '%', transform: ''}); zepEl.classList.add('show'); $('zepX').focus({preventScroll:true, focusVisible:false});
}
function closeZep(){ if (zepAway || !zepOpen()) return; zepEl.classList.remove('show'); cv.focus({preventScroll:true}); const then = zepThen; zepThen = null; then?.(); }
function toggleZep(){
  if (zepOpen()) return closeZep(); if (!zepOwned() || G_.inBattle || doorRun || seatRun || player.guided || hutFlying || Title.on) return;
  if (player.root.position.x > INDOORS){ toggleMenu(false); toast(FLY.indoors, 3.5); return; } showZepMap();
}
async function flyTo(to){
  if (zepAway) return; zepAway = true; Snd.play('wind'); $('zepHint').textContent = `Off to ${to[0]}!`; const s = $('zepShip'), x0 = parseFloat(s.style.left), y0 = parseFloat(s.style.top), [x1, y1] = onChart(to[1], to[2]);
  await Promise.all([zepModel().catch(() => {}), run(1.5, k => { const e = ease(k); s.style.left = x0 + (x1 - x0)*e + '%'; s.style.top = y0 + (y1 - y0)*e - 7*Math.sin(e*Math.PI) + '%'; s.style.transform = x1 < x0 ? 'scaleX(-1)' : ''; })]);
  const me = player, p = me.root.position; doorRun = true; hopOff(me); Object.assign(me, {guided:'stand', vy:0, windup:-1, airT:-1, kx:0, kz:0}); await fade(1); zepEl.classList.remove('show');
  p.copy(clearSpot(me, new THREE.Vector3(to[1], roadY(to[1], to[2]), to[2]), 1, 0)); p.y = roadY(p.x, p.z); me.heading = me.model.rotation.y = to[3]*Math.PI/180; cam.yaw = 0; cam.peek = null; cam.y = null; cam.now = undefined; me.guided = null; me.onFloor = true;
  if (ZEP.model){ const ship = newShip(new THREE.Vector3(p.x, p.y + 2.9, p.z), me.heading + .9); ship.scale.setScalar(1.25); shipLeaves(ship); } await wait(.15); doorRun = zepAway = false; cv.focus({preventScroll:true}); saveHere(); await fade(0);
}
$('zepX').addEventListener('click', closeZep); $('zepB').addEventListener('click', toggleZep);
addEventListener('keydown', e => { if (!zepOpen()) return; if (['KeyZ', 'KeyE', 'Escape'].includes(e.code)){ e.preventDefault(); if (!e.repeat) closeZep(); } if (!['Tab', 'Enter', 'NumpadEnter', 'Space'].includes(e.code) || e.code === 'KeyE') e.stopPropagation(); }, true);      // nothing gets through to the game underneath
new MutationObserver(() => { const b = $('zepB'); if (b.hidden === zepOwned()) b.hidden = !zepOwned(); if (zepOpen() && !zepAway && ['menuL', 'inv', 'box', 'bench', 'shop', 'lessons', 'quests'].some(w => $(w).classList.contains('show'))) zepEl.classList.remove('show'); }).observe(document.body, {subtree:true, attributes:true, attributeFilter:['class']});
