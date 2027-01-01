// ---- The rat soldiers' hideout (same as hideout.gd; people, places and words are in hideout_plan.py). Two stand in front of the cabin: one fights, the other opens up and runs. Inside, two sit at
// ---- their desks and lose a page of the plans each; with both pages the boss's door opens: first his guard, then Lieutenant Rind with the last page. The parts lie in the corner of his room, and at the
// ---- workbench outside pages and parts become the Mini-Zeppelin (zeppelin.js). Howard comes up, shows you how to fly with it, and leaves. How far you are is in G_.heard (HUT.ids); who is beaten stays beaten.
const HUT = VIL.hideout, HUT_MATE = HUT.rats.length, HUT_DESKS = {HutClocks: 'clocks', HutRocks: 'rocks', HutBoss: 'boss'}, hutDid = k => G_.heard.includes(HUT.ids[k]), hutBuilt = () => G_.upgrades.includes(HUT.upgrade);
const hutNote = k => { if (!hutDid(k)) G_.heard.push(HUT.ids[k]); saveGame(); }, hutPlan = i => HUT.rats[i] || HUT.mate, hutOver = i => i === HUT_MATE ? hutDid('door') : hutDid(HUT.rats[i].key);
const hutPages = () => hutBuilt() ? [] : ['clocks', 'rocks', 'boss'].flatMap((k, i) => hutDid(k) ? [i] : []), hutParts = () => hutDid('parts') && !hutBuilt();      // what you carry; gone once it flies
class HutRat extends PassRat {
  constructor(i, r, name, kind = 'rat'){ super(r.at, 20 + i, kind); this.hut = i; this.face = this.heading = r.rot*Math.PI/180; this.def = {...this.def, name, line: name + ': ' + (r.wait || r.hide || '...')}; this.seat = r.sits || r.up0 || 0; }
  step(dt){
    if (!this.seat){ super.step(dt); return; }              // at his desk: he looks up, and that is all
    this.talkLeft = Math.max(0, this.talkLeft - dt); this.heading = this.face; this.root.position.y = this.seat; this.body.sit = true; this.body.play('Idle');
  }
  rise(x, z){ this.seat = 0; this.body.sit = false; this.root.position.set(x, 0, z); }
  run(way){ this.path = way.map(q => [...q]); this.ran = true; this.pace = 3.2; this.rad = 0; }
}
let hutRats = [], hutState = [], hutTold = {}, hutQuiet = 0, hutMumble = 2, hutLine = 0, hutBeaten = -1, hutParted = false, hutRout = -1, hutWild = null, hutSeen = '', hutOffer = '', hutFlying = false, hutReady = false, hutWay = [], hutWalks = '', ticker = null, hutArrow = null, hutToy = null;
const hutTalks = () => hutState.includes('talks'), hutBusy = () => hutFlying || !!speaker || !!duel || lessonsOpen() || doorRun, hutFar = g => g.root.position.distanceTo(player.root.position), hutUp = i => i < HUT_MATE && hutState[i] === 'waits' && (!HUT.rats[i].after || G_.heard.includes(HUT.rats[i].after));
function placeHut(kit){
  placePins();
  hutArrow = kit.getObjectByName('hide_arrow').clone(true); hutArrow.traverse(o => { o.castShadow = false; }); hutArrow.visible = false; scene.add(hutArrow);
  hutToy = kit.getObjectByName('bench_ship').clone(true); hutToy.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; }); const b = HUT.bench; hutToy.position.set(b.ship[0], roadY(...b.at) + b.up, b.ship[1]); hutToy.rotation.y = b.turn*Math.PI/180; scene.add(hutToy);
}
function hutStand(i){                                     // where he is while nothing happens
  const r = hutPlan(i), kind = r.species || 'rat'; if (!MODELS[kind]) return; if (hutRats[i]) hutGone(i);      // (the boss comes with his room)
  const g = hutRats[i] = new HutRat(i, r, r.species ? HUT.boss : HUT.name, kind); hutState[i] = 'waits'; minis.push(g); g.step(0); g.animate();
}
function hutGone(i){ const g = hutRats[i]; if (g){ if (speaker === g){ speaker = null; andThen = null; } dismiss([g]); } hutRats[i] = null; hutState[i] = 'gone'; }
function resetHut(){
  for (let i = 0; i <= HUT_MATE; i++){ hutGone(i); if (!hutOver(i)){ hutState[i] = 'waits'; hutStand(i); } } if (ticker){ dismiss([ticker]); ticker = null; }
  hutTold = {}; hutBeaten = hutRout = -1; hutWild = null; hutSeen = here?.home || ''; hutOffer = hutWalks = ''; hutFlying = hutReady = false; const h = howardOf('hideout'); if (h) putHoward(h, false);
}
function hutChallenge(i){                                 // he has seen you: up from his desk, says his piece, and then the battle
  const r = HUT.rats[i], g = hutRats[i], words = hutTold[i] ? r.again : r.first; hutState[i] = 'talks'; hutQuiet = 4; g.path = []; hutTold[i] = true;
  if (r.sits){ g.rise(r.at[0] + r.up[0], r.up[1]); Snd.play('bonk'); }
  if (r.window){ story(g, words, () => hutFight(i), r.last); showBeside(g); } else if (r.turns && words.length > 1) hutTurns(words, r.turns, () => hutFight(i)); else speak(g, words, () => hutFight(i));
}
function hutTurns(words, turns, then, k = 0){ speak(hutRats[turns[k] ? HUT_MATE : 0], [words[k]], k === words.length - 1 ? then : () => hutTurns(words, turns, then, k + 1)); }      // the two at the door finish each other's sentences
function hutFight(i){
  hutQuiet = 4; const r = HUT.rats[i], g = hutRats[i]; if (hutState[i] !== 'talks' || hutFar(g) > 5) return hutStand(i);
  const w = new Wild(r.species || 'rat', r.level, g.root.position.x, g.root.position.z, r.brings.map((s, k) => foeToy(s, r.level, r.picks[k]))); hutWild = {w, i};
  w.path = 4; w.heading = w.root.rotation.y = g.heading; w.root.position.y = g.root.position.y; w.lineUp(); wilds.push(w);
  startBattle(w, false); if (G_.inBattle) g.talkLeft = 0; else { w.free(); hutWild = null; hutStand(i); }
}
function hutResult(res, wild){                            // while the screen is still dark
  if (hutWild?.w !== wild) return; const i = hutWild.i; hutWild = null; hutQuiet = 4; if (res === 'win'){ hutNote(HUT.rats[i].key); hutBeaten = i; } else { wild.free(); hutStand(i); }
}
function hutLost(i){
  const r = HUT.rats[i], g = hutRats[i]; hutBeaten = -1; hutState[i] = 'leaves'; if (r.window){ hutParted = false; story(g, r.lost, null, '...'); showBeside(g); return; }
  Snd.play('flee'); guardSays(g, RAT + r.lost, 3); hutPage(r); g.run(r.flee); const mate = hutRats[HUT_MATE];
  if (!i && mate){ run(2.2, () => {}).then(() => { if (hutRats[HUT_MATE] === mate){ guardSays(mate, RAT + HUT.mate.yield, 3.6); wait(2.4).then(() => mate.run(HUT.mate.flee)); } }); hutState[HUT_MATE] = 'leaves'; toast(HUT.mate.toast, 4); }      // the other one has seen enough
}
function hutPage(r){ if (r.page){ Snd.play('item'); showItems(); } if (r.toast) toast(r.toast, 5); }
function hutRetreat(dt){                                  // the boss is beaten: his soldiers come running to him, he shows them the door, and he is the last to leave (hutRout = seconds since he called, -1 = nobody is retreating)
  const i = HUT_MATE - 1, r = HUT.rats[i].rout, was = hutRout; hutRout += dt;
  for (const [k, at, way, text] of r.come){
    if (was <= at && hutRout > at){ hutStand(k); const g = hutRats[k]; g.rise(...r.from); g.run(way); hutState[k] = 'comes'; Snd.play('flee'); }
    else if (hutState[k] === 'comes'){ const g = hutRats[k]; if (g.ran && !g.path.length){ g.ran = false; guardSays(g, RAT + text, r.says); } }
  }
  if (hutRout < r.when) return; hutRout = -1; const boss = hutRats[i]; guardSays(boss, HUT.boss + ': ' + r.shout, r.time); boss.run(HUT.rats[i].flee);
  for (const [k] of r.come) if (hutRats[k]){ hutState[k] = 'leaves'; hutRats[k].run(r.out); } Snd.play('flee');
}
function watchHutRats(dt){
  hutQuiet -= dt; if (hutRout >= 0) hutRetreat(dt); if (hutBeaten >= 0) hutLost(hutBeaten);
  for (let i = 0; i <= HUT_MATE; i++){
    const g = hutRats[i], r = hutPlan(i), at = hutState[i]; if (!g){ if (at === 'waits') hutStand(i); continue; }
    if (at === 'leaves'){
      if (r.window && !hutParted){ if (!lessonsOpen()){ hutParted = true; hutPage(r); hutRout = 0; } }      // he has finished, or you have heard enough
      else if (hutRout < 0 && g.ran && !g.path.length) hutGone(i);
    } else if (at === 'talks'){ if (r.window && !lessonsOpen()) hutStand(i); }      // you walked off, or closed the window
    else if (at === 'waits' && hutUp(i) && hutFar(g) < 12){
      if (r.walk && !g.path.length && g.talkLeft <= 0){ g.pace = .8; g.path = r.walk.map(q => [...q]); }
      if (hutQuiet > 0 || hutBusy() || !player.onFloor) continue; if (hutFar(g) < r.hears){ hutChallenge(i); return; }
      if (r.mumble && (hutMumble -= dt) < 0){ guardSays(g, RAT + r.mumble[hutLine++ % r.mumble.length], 3.4); hutMumble = 4.2; }
    }
  }
}
// Doors: the cabin's stays shut until the two in front of it are gone, the boss's until you have both pages
const hutBlocks = d => d.in === HUT.outdoor && !hutDid('door') ? 'door' : d.in === HUT.bossdoor && !hutDid('boss') && hutPages().length < 2 ? 'boss' : '';
function hutStuck(d){ Snd.play('bonk'); if (hutBlocks(d) === 'boss') toast(HUT.noentry.replace('{}', hutPages().length), 5); else if (hutUp(0) && !hutBusy()) hutChallenge(0); }
// The parts and the workbench
const hutRoom = k => VIL.rooms.find(q => q.home === k).node, hutPut = k => { const [x, z] = HUT[k].at; return new THREE.Vector3(x, roadY(x, z), z); };
function lookAroundHut(){
  const p = player.root.position, home = here?.home || ''; hutOffer = ''; const node = HUT_DESKS[home] && hutRoom(home);
  if (node){ node.getObjectByName('HutPage').visible = !hutDid(HUT_DESKS[home]); if (home === HUT.bossdoor){ node.getObjectByName('HutParts').visible = !hutDid('parts'); node.getObjectByName('HutArrow').visible = false; } }
  const want = home === HUT.bossdoor && hutDid('boss') && !hutDid('parts') && hutState[4] === 'gone' ? 'parts' : hutParts() && !hutFlying && !home && onPass(p) ? 'bench' : ''; hutArrow.visible = !!want;      // what the arrow hangs over
  if (want){ hutArrow.position.copy(hutPut(want)); hutArrow.position.y += (want === 'parts' ? HUT.parts.up : HUT.bench.mark) + .1*Math.sin(clock.value*4); if (want === 'bench') hutArrow.position.z = HUT.bench.ship[1]; hutArrow.rotation.y = clock.value*1.6; }
  hutToy.visible = !hutBuilt() && !hutFlying;
  if (home !== hutSeen && !doorRun){                      // what you are told as you come out of a room
    const from = hutSeen; hutSeen = home; if (from === HUT.bossdoor && hutDid('boss') && !hutDid('parts')) toast(HUT.parts.nudge, 5);
    if (from === HUT.outdoor && !home && hutParts() && !hutDid('nudge')){ hutNote('nudge'); toast(HUT.bench.here, 5); showBeside(hutToy.parent ? {root: hutToy} : player); }
  }
  if (hutBusy() || G_.inBattle || !player.onFloor) return;
  if (want === 'parts' && p.distanceTo(hutPut('parts')) < HUT.parts.reach) hutOffer = 'parts'; else if (!home && !hutBuilt() && hutDid('door') && p.distanceTo(hutPut('bench')) < HUT.bench.reach) hutOffer = 'bench';
}
const hutWords = () => hutOffer === 'parts' ? HUT.parts.card : hutParts() ? HUT.bench.build : HUT.bench.look, hutHead = {root: {position: new THREE.Vector3()}};
function useHut(){                                        // E: take the parts, or see to the ship on the bench
  if (!hutOffer || hutBusy() || G_.inBattle) return false; const what = hutOffer, q = hutPut(what); hutOffer = ''; lookAt(q.x, q.z);
  if (what === 'parts'){ hutNote('parts'); showItems(); Snd.play('item'); toast(HUT.parts.got, 5.5); } else if (hutParts()) hutBuild(); else toast(HUT.bench.not, 5); return true;
}
async function hutBuild(){                                // it flies!
  hutFlying = true; const me = player; me.guided = 'stand'; Snd.play('wind');
  try { await zepModel(); } catch { me.guided = null; hutFlying = false; toast("Couldn't load the Mini-Zeppelin. Try again.", 3); return; }
  hutCome(); const ship = newShip(hutToy.position, hutToy.rotation.y); hutToy.visible = false; spinShip(ship, 4.4);
  await run(.5, k => { ship.scale.setScalar(.9 + .35*ease(k)); }); await wait(.7); const y = ship.position.y, a = ship.rotation.y;
  await run(2.6, k => { ship.position.y = y + 1.25*ease(k); ship.rotation.y = a + 1.9*ease(k); }); await wait(.4); Reward.show(HUT.upgrade, () => { hutReady = true; shipLeaves(ship); });
}
// Howard: he walks up while it rises, shows you the map, and is off to the next town
const howTo = ([x, z]) => { const m = howardOf('hideout'); m.def.route = [[x, z]]; m.pick(); m.wait = 0; m.look = null; };
function hutCome(){ const m = howardOf('hideout'); putHoward(m, true); m.def.y = undefined; const [x, z] = HUT.howard.from[0]; m.root.position.set(x, roadY(x, z), z); hutWay = HUT.howard.from.slice(1); hutWalks = 'here'; howTo(hutWay.shift()); }
function watchHutHoward(){
  const m = howardOf('hideout'), p = player.root.position; if (!m) return; const far = m.root.position.distanceTo(p);
  if (!hutWalks){
    if (!hutBuilt() || hutDid('lesson') || hutFlying || zepOpen()) return;
    if (m.away){ if (onPass(p) && p.x > HUT.bowl){ hutCome(); hutReady = true; } } else if (far < 2.2 && !hutBusy()) hutLesson(); return;      // the game was closed in the middle of it, or you walked off
  }
  const [x, z] = m.def.route[0]; let there = Math.hypot(x - m.root.position.x, z - m.root.position.z) < .4; if (there && hutWay.length){ howTo(hutWay.shift()); there = false; }
  if (hutWalks === 'wait'){ m.wait = 1; m.look = player; m.walk.timeScale = 1; if (hutReady){ hutWalks = ''; hutLesson(); } return; }
  if (m.talkLeft <= 0){ m.speed = 1.7; m.wait = 0; m.walk.timeScale = 2.2; }
  if (hutWalks === 'here'){ if (there && !hutWay.length || far < HUT.howard.stop) hutWalks = 'wait'; } else if (far > 24 || there && !hutWay.length){ hutWalks = ''; putHoward(m, false); }
}
function hutLesson(){
  const m = howardOf('hideout'), H = HUT.howard, first = [...H.first]; if (document.body.classList.contains('touch')) first[1] = H.touch; hutReady = hutFlying = false; player.guided = null; lookAt(m.root.position.x, m.root.position.z);
  story(m, first, () => showZepMap(() => { story(m, H.then, hutFarewell, H.last); showBeside(m); }), H.show);
}
function hutFarewell(){ const m = howardOf('hideout'), H = HUT.howard; hutNote('lesson'); Snd.play('item'); toast(H.got, 4); personSays(m, 'Howard: ' + H.bye, 2.5); hutWay = H.off.map(q => [...q]); hutWalks = 'off'; m.def.route = [hutWay.shift()]; m.pick(); m.wait = 2.9; }
// Talking, losing, and the one who daydreams of clocks
function hutTells(who){                                   // false when it is somebody else
  if (who.def?.part === 'hideout'){ if (!hutWalks && !hutDid('lesson')) hutLesson(); return true; }
  if (who === ticker && !hutTold.ticker){ hutTold.ticker = true; story(ticker, HUT.tock.pages); return true; }
  if (who.def?.name === ERR.from && ticker && G_.errand === 3 && !hutDid('tin')){ hutNote('tin'); story(who, HUT.tock.tin); return true; }
  const i = who.hut ?? -1; if (i < 0 || !hutUp(i) || hutBusy()) return false; hutChallenge(i); return true;
}
function hutRest(at){ if (!(at.x > HUT_X && at.x < HUT_X + 480) && !(onPass(at) && at.x > HUT.bowl)) return null; toast(HUT.woke, 5); const q = VIL.errand.rat.rest; return new THREE.Vector3(q[0], roadY(...q), q[1]); }
const HUT_X = VIL.rooms.find(q => q.home === HUT.outdoor).x - 60;
function watchHut(dt){
  if (G_.inBattle || Title.on || !hutArrow) return; const p = player.root.position;
  if (!G_.heard.includes(HUT.need)){ const over = p.x - HUT.gap[0]; if (over > 0 && over < 1.5 && onPass(p) && p.z < 60){ p.x = HUT.gap[0]; if (hutQuiet < 0){ hutQuiet = 6; toast(HUT.gaptext, 5); } } }      // nobody gets past the roadblock before Howard has said what is going on
  watchHutRats(dt); watchHutHoward(); lookAroundHut();
  if (hutBuilt() && !ticker){ const T = HUT.tock; ticker = new HutRat(99, {at: T.at, rot: T.rot, sits: T.up}, T.name); ticker.hut = -1; ticker.def.line = T.name + ': ' + T.again; minis.push(ticker); ticker.step(0); }
}
