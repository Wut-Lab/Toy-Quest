// ---- Tin's errand (same as errand.gd; the words are in layout.py). A grandfather clock fell across the back door of his shop, and he only lets somebody help
// ---- him whom his friend Brass has vouched for. Brass lives up the snowy pass, behind the barrier between the two castle towers.
// ---- G_.errand: 0 = not asked yet, 1 = off to Brass, 2 = on the way back with his note, 3 = the clock stands again and the back door is free.
const ERR = VIL.errand, AWAY = 1e6, onPass = p => p.x > VIL.bridge.climb[0] && p.x < INDOORS;
const barSpot = new THREE.Vector3(ERR.bar.at[0], 0, ERR.bar.at[1]), loose = (x, z, hx, hz, top) => { const b = {x, z, hx, hz, top, on: x}; BOXES.push(b); return b; };      // loose = something solid that can be taken away again
const poleBox = loose(barSpot.x, barSpot.z, .25, ERR.bar.half, 3), clockBoxes = ['down', 'up'].map(k => loose(ERR.clock.x + ERR.clock[k][0], ...ERR.clock[k].slice(1)));
const solidIf = (b, on) => { b.x = on ? b.on : AWAY; }, somebody = n => minis.find(m => m.def.name === n);
let pole = null, flame = null, barOpen = false;
function placeErrand(kit){                                // the barrier's pole and the flames of Brass's fire move, so they are not part of the village's batches
  const gate = new THREE.Group(); gate.position.copy(barSpot); gate.rotation.y = ERR.bar.rot*Math.PI/180; gate.scale.setScalar(ERR.bar.s);
  pole = kit.getObjectByName('BarDoor').clone(true); pole.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; }); gate.add(pole);
  flame = kit.getObjectByName('camp_flame').clone(true); flame.position.fromArray(ERR.fire); scene.add(gate, flame);
}
function watchErrand(t){
  if (!pole) return; const p = player.root.position, up = G_.errand >= 3;
  flame.scale.set(1 + .05*Math.sin(t*7), 1 + .11*Math.sin(t*9.3) + .06*Math.sin(t*15.1), 1 + .05*Math.cos(t*8.1)); flame.rotation.y = .12*Math.sin(t*3.7);
  clockBoxes.forEach((b, i) => solidIf(b, up === !!i));
  const shop = here?.home === 'ClockShop' && here.node; if (shop){ shop.getObjectByName('ClockDown').visible = !up; shop.getObjectByName('ClockUp').visible = up; }
  if (!G_.errand){ if (barOpen){ barOpen = false; pole.rotation.y = 0; } solidIf(poleBox, true); return; }      // (another game may have been loaded)
  if (barOpen || G_.inBattle || Math.hypot(p.x-barSpot.x, p.z-barSpot.z) > ERR.bar.near) return;
  barOpen = true; solidIf(poleBox, false); Snd.play('door'); run(1.1, k => { if (barOpen) pole.rotation.y = 1.55*ease(k); });
  if (G_.errand === 1 && p.x < barSpot.x) speak(ERR.guards[0], [ERR.open]);
}
// the back door: only from the inside, so whoever is behind the shop can always get back in
const blocked = d => G_.errand < 3 && d.out === ERR.clock.door;
function stuckDoor(){ Snd.play('bonk'); speak(ERR.from, [ERR.stuck]); }
// talking
function speak(who, all, then){ const m = typeof who === 'string' ? somebody(who) : who, text = tell(m, all, then); personSays(m, text, lineLeft + .3); }
let asked = null;                                        // somebody asks you something: {text, choices: [[what the button says, what happens]]}
let leaveAt = 2.6;                                       // walk this far away from him and the window closes; further if you were further away when he began
function ask(who, text, choices){ const m = somebody(who); toggleLessons(true, m); leaveAt = Math.max(2.6, player.root.position.distanceTo(m.root.position) + 1); asked = {text, choices}; showLessons(); }
function showAsked(){
  $('lessonText').textContent = asked.text; $('lessonHint').textContent = '';
  $('lessonRow').replaceChildren(...asked.choices.map(([words, then]) => { const b = mk('button', '', words); b.addEventListener('click', () => { toggleLessons(false); cv.focus({preventScroll:true}); then?.(); }); return b; }));
}
function errandAnswer(who){                               // what somebody in this story says when you talk to them; '' = nothing to do with it (now)
  if (who === prat) return ratAnswer(); const n = who.def.name, at = G_.errand;
  if (ERR.guards.includes(n)) return at ? n + ': ' + ERR.guard[ERR.guards.indexOf(n)] : '';
  return '';
}
// Tin and Brass tell their story in the window at the bottom, a page at a time. then = what happens after the last page, last = what its button says
function story(who, pages, then = null, last = 'Bye'){
  const m = somebody(who), key = document.body.classList.contains('touch') ? '' : '   E'; Snd.play('talk'); m.talk(player); m.talkLeft = 0;
  ask(who, pages[0], [pages.length > 1 ? ['Next' + key, () => story(who, pages.slice(1), then, last)] : [last + key, then]]);
}
function errandTells(who){                                // false when it is somebody else
  const n = who.def?.name, at = G_.errand;
  if (n === ERR.from){
    if (at === 0){ const again = G_.heard.includes(ERR.id); if (!again) G_.heard.push(ERR.id); story(n, again ? [ERR.again] : ERR.ask, askTin, 'Next'); }
    else if (at === 1) story(n, [ERR.where]); else if (at === 2) story(n, ERR.read, liftClock, 'Ready!'); else story(n, [ERR.done, who.def.line.slice(n.length + 2)]);
    return true;
  }
  if (n === ERR.to){ if (at === 1) story(n, [ERR.hush], () => askBrass(0), '...'); else story(n, [at === 0 ? ERR.hush : at === 2 ? ERR.after : ERR.told]); return true; }
  return false;
}
const askTin = () => ask(ERR.from, ERR.please, [[ERR.yes, () => { G_.errand = 1; saveGame(); Snd.play('item'); story(ERR.from, ERR.go, () => toast(ERR.got, 4), "I'm off!"); }], [ERR.no, () => story(ERR.from, [ERR.later])]]);
function askBrass(i){                                     // he lets you explain, one thing at a time
  const [words, says] = ERR.tell[i], more = i + 1 < ERR.tell.length;
  ask(ERR.to, i ? ERR.tell[i-1][1] : ERR.well, [[words, () => more ? askBrass(i + 1) : story(ERR.to, [says, ...ERR.note], () => { G_.errand = 2; saveGame(); Snd.play('item'); toast(ERR.noted, 4); }, 'Take the note')], [ERR.leave, null]]);
}
async function liftClock(){                               // Tin takes the top, you take the bottom. It happens while the screen is dark
  const me = player, tin = somebody(ERR.from), [x, z] = ERR.clock.up; if (doorRun || here?.home !== 'ClockShop') return;
  doorRun = true; Object.assign(me, {guided: 'stand', vy: 0, windup: -1, airT: -1, kx: 0, kz: 0}); personSays(tin, ERR.from + ': ' + ERR.lift, 2);
  await wait(1.1); await fade(1); Snd.play('bonk'); G_.errand = 3;
  me.root.position.copy(clearSpot(me, new THREE.Vector3(ERR.clock.x + x + 1.15, 0, z + .35), 0, 1)); me.heading = me.model.rotation.y = -Math.PI/2; cam.yaw = 0; cam.peek = null; cam.y = null; cam.now = undefined;
  await wait(.6); Snd.play('upgrade'); await fade(0); me.guided = null; me.onFloor = true; doorRun = false; saveGame(); story(ERR.from, ERR.up, () => toast(ERR.free, 4));
}
