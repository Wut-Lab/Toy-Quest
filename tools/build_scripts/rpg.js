// ==== RPG: the same numbers and rules as the Godot version (game_state.gd, wild_toy.gd, battle.gd) ====
// hp = health, atk = damage dealt, def = damage shrugged off, spd = who goes first and dodging, luck = chance of a big hit
const SPECIES = {
  nutcracker: {name:'Nutcracker', type:'wood', role:'All-rounder', special:'crunch', hp:30, atk:8, def:5, spd:5, luck:4, up:{hp:4, atk:1.5, def:1, spd:1, luck:.4}},
  rat: {name:'Rat Soldier', type:'wood', role:'Soldier', special:'thrust', hp:22, atk:7, def:3, spd:6, luck:3, up:{hp:3, atk:1.4, def:.8, spd:1, luck:.3},
    chases:true, drops:['wood','tin'], xp:8, scale:1, cz:0, walk:.4, hitT:.58, top:1.15},
  train: {name:'Toy Train', type:'wood', role:'Tough', special:'steam', hp:30, atk:5, def:7, spd:2, luck:2, up:{hp:5, atk:1.1, def:1.4, spd:.4, luck:.2},
    rarity:'Common', cost:{wood:2, tin:1}, xp:6, scale:.6, cz:.43, walk:.35, hitT:.2, top:.7},
  windup_rat: {name:'Wind-up Rat', type:'tin', role:'Quick and lucky', special:'nip', hp:15, atk:5, def:2, spd:11, luck:8, up:{hp:3, atk:1.3, def:.6, spd:1.7, luck:.8},
    rarity:'Common', cost:{tin:2}, xp:3, scale:1, cz:0, walk:.55, hitT:.2, top:.7, key:'MouseKey', keyAxis:[0,1,0], wheels:['MouseWheels_Front','MouseWheels_Back']},
  fairy: {name:'Trumpet Fairy', type:'paper', role:'Hard hitter', special:'high_note', hp:20, atk:9, def:3, spd:6, luck:5, up:{hp:3.5, atk:1.9, def:.8, spd:1, luck:.5},
    rarity:'Rare', cost:{paper:3, tin:2}, xp:6, scale:1, cz:0, walk:.45, hitT:.2, top:1, key:'FairyKey', keyAxis:[0,0,1], wings:['FairyWing_L','FairyWing_R'], hover:.16, shout:'Toot!'},
  bear: {name:'Teddy Drummer', type:'plush', role:'Healer', special:'rally', hp:34, atk:5, def:4, spd:3, luck:3, up:{hp:5.5, atk:1.2, def:.9, spd:.5, luck:.3},
    rarity:'Uncommon', cost:{plush:2, wood:1}, xp:6, scale:1, cz:0, walk:.38, hitT:.2, top:.85, shout:'Boom!',
    drum:[['BearArm_L', [.034,.16,.15], [-.044,-.05,.203], 1.6, 1], ['BearArm_R', [.06,-.04,.187], [-.05,.11,.15], .7, 1]]},   // drum = parts that swing to a beat: [part, from, to, sharpness, share of the swing kept when not attacking]
  goose: {name:'Glass Goose', type:'glass', role:'Trickster', special:'goose_chase', hp:19, atk:6, def:3, spd:9, luck:6, up:{hp:3.2, atk:1.5, def:.7, spd:1.3, luck:.6},
    rarity:'Uncommon', cost:{glass:3, tin:1}, chases:true, xp:6, scale:1, cz:0, walk:.5, hitT:.3, top:.9, shout:'HONK!',
    drum:[['GooseNeck', [0,1,.12], [0,.8,.62], 1, .2], ['GooseWing_L', [.39,.56,-.82], [1,.75,-.45], 1, .12], ['GooseWing_R', [-.39,.56,-.82], [-1,.75,-.45], 1, .12]]}};
// Moves: everyone has COMMON, each species adds one special attack. power 1 = a plain hit; hits = lands that often; first = goes before slower moves;
// sure = can't be dodged; pierce = share of Defense ignored; defToo = share of own Defense added; all = hits their whole side; heal = share of full health everyone standing on its own side gets back; dizzy = chance that whoever it hits misses with their next attack;
// guard = half damage now and a stronger next hit; rest = rounds to wind back up
const COMMON = ['bonk','brace'], GUARD = .5, CHARGED = 1.5;
const BATTLE_MOVES = {
  bonk: {name:'Bonk', note:'A solid hit', power:1},
  brace: {name:'Brace', note:'Take half, next hit +50%', guard:true, first:true},
  crunch: {name:'Crunch', note:'Big bite, very strong', power:1.6, rest:3},
  thrust: {name:'Spear Thrust', note:'Goes through Defense', power:1.2, pierce:.6, rest:3},
  steam: {name:'Full Steam', note:'Defense adds to the hit', power:1, defToo:.5, rest:3},
  nip: {name:'Double Nip', note:'Two quick bites', power:.75, hits:2, rest:2},
  high_note: {name:'High Note', note:'Hits all of them', power:.65, all:true, sure:true, rest:3},
  rally: {name:'Rally Beat', note:'Hits and heals your side', power:.8, heal:.15, rest:3},
  goose_chase: {name:'Wild Goose Chase', note:'Hard peck, makes dizzy', power:1.1, dizzy:.5, rest:3}};
const WEAPONS = {Sword:{atk:3, note:'+3 Attack'}, Scepter:{toyAtk:3, note:'+3 Attack for your toys'}, 'Candy Cane':{heal:.1, note:'heals 10% each round'}};
// The five toy materials. "cost" above = the scrap needed to build one, main material first (the one it always drops).
// No cost = an enemy you can't build; its scrap is listed in "drops" and it has no instruction sheet
const MATERIALS = {plush:{name:'Plush', color:'#e58fb1'}, glass:{name:'Glass', color:'#35c4d0'}, tin:{name:'Tin', color:'#7d93a8'}, wood:{name:'Wood', color:'#b07a45'}, paper:{name:'Paper', color:'#ecdca4'}};
const SHEET_CHANCE = .25, SECOND_SCRAP = .5, TRADE = 3, START_LEVELS = [1, 3];      // chance of a repeat sheet, chance of a second material, scrap given for 1 of another kind
const typeName = s => MATERIALS[SPECIES[s].type].name;       // the one material it counts as; no effect in battle yet
const typeTag = s => { const e = mk('span', 'ty', typeName(s)); e.style.setProperty('--c', MATERIALS[SPECIES[s].type].color); return e; };
const PARTY_MAX = 3, BRINGS = {rat:{toys:['windup_rat'], chance:.7}}, WILD = ['rat','train','windup_rat','fairy','bear','goose'];
const ORB_XP = 2, REGEN = .05, RESPAWN = 15, SEE = 2.6, TOUCH = .72;
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const statsOf = (s, lv) => { const o = {}; for (const k of STATS) o[k] = Math.floor(SPECIES[s][k] + SPECIES[s].up[k]*(lv-1) + 1e-6); return o; };
const xpNeeded = lv => 10*lv, LEVEL_MAX = 50;                // nobody goes higher, and XP stops counting there
const dodgeChance = (a, t) => clamp((t.luck - a.luck)*.01, 0, .3);        // only the luckier one can
const bigChance = a => clamp(a.luck*.01, 0, .4);
const movesOf = s => [...COMMON, SPECIES[s].special];
const battleState = () => ({rest:{}, charged:false, guard:false, dizzy:0});
const readyIn = (f, id) => f.rest[id] || 0;
const spend = (f, id) => { if (BATTLE_MOVES[id].rest) f.rest[id] = BATTLE_MOVES[id].rest + 1; };   // this round's end counts one off
function goesFirst(a, am, b, bm){ const x = !!BATTLE_MOVES[am].first, y = !!BATTLE_MOVES[bm].first; return x !== y ? x : a.stats.spd >= b.stats.spd; }
function rollHit(a, t, id, canDodge = true){                 // {dmg, big}; dmg 0 = dodged, or missed because the attacker was dizzy
  const m = BATTLE_MOVES[id];
  if (Math.random() < a.dizzy) return {dmg:0, big:false, missed:true};
  if (canDodge && !m.sure && Math.random() < dodgeChance(a.stats, t.stats)) return {dmg:0, big:false};
  const big = Math.random() < bigChance(a.stats), atk = a.stats.atk + a.stats.def*(m.defToo || 0), def = t.stats.def*(1 - (m.pierce || 0));
  const d = Math.max(1, Math.round(1.6*atk*atk/(atk + def)*rnd(.85, 1.15)))*m.power*(big ? 1.5 : 1)*(a.charged ? CHARGED : 1)*(t.guard ? GUARD : 1);
  return {dmg:Math.max(1, Math.round(d)), big};
}
function endRound(f){ f.guard = false; for (const id in f.rest) f.rest[id] = Math.max(0, f.rest[id]-1); }
function pickMove(f){                                        // half the time its special if ready, otherwise mostly a plain hit
  const s = SPECIES[f.species].special; if (!readyIn(f, s) && Math.random() < .5) return s;
  return Math.random() < .15 && !f.charged ? 'brace' : 'bonk';
}
const G_ = {level:1, xp:0, hp:30, toys:[], party:[], bag:[], scrap:{}, sheets:{}, beaten:[], inBattle:false};      // the saved game
const fullHp = () => statsOf('nutcracker', G_.level).hp;

// ---- saving: kept with your claude.ai account (so it follows you between devices), or in this browser elsewhere ----
const Save = {doc:null, local:false, ok:false, busy:false, again:false};
const timeLimit = (p, ms) => Promise.race([p, new Promise((_, no) => setTimeout(() => no(new Error('timeout')), ms))]);
async function loadSave(){
  try {
    const cl = window.claude;
    const [db, user] = cl?.use ? await timeLimit(Promise.all([cl.use('db'), cl.use('user')]), 10000) : [null, null];
    const id = db && user ? await timeLimit(user.id(), 10000) : null;
    if (id){
      const doc = db.doc('data/users/' + id + '/save'), snap = await timeLimit(doc.get(), 10000);
      if (!snap.exists && snap.metadata?.fromCache) throw new Error('not reached');
      Save.doc = doc; Save.ok = true;
      if (snap.exists) applySave(JSON.parse(snap.data().json));
      return;
    }
    const s = localStorage.getItem('nutcracker-rpg'); Save.local = Save.ok = true;
    if (s) applySave(JSON.parse(s));
  } catch (e){ console.warn('save not available', e); }          // never overwrite a save that could not be read
}
function applySave(d){
  G_.level = clamp(d.level|0, 1, LEVEL_MAX); G_.xp = Math.max(0, d.xp|0);
  G_.toys = (Array.isArray(d.toys) ? d.toys : []).filter(t => SPECIES[t.species] && t.species !== 'nutcracker').map(t => { const level = clamp(t.level|0, 1, LEVEL_MAX); return {species:t.species, level, xp:t.xp|0, hp:statsOf(t.species, level).hp}; });
  G_.party = [...new Set(Array.isArray(d.party) ? d.party : [])].filter(i => G_.toys[i]).slice(0, PARTY_MAX);
  G_.bag = Array.isArray(d.bag) ? d.bag : []; G_.hp = fullHp();
  const counts = (o, known) => Object.fromEntries(Object.entries(o || {}).filter(([k]) => known[k]).map(([k, n]) => [k, Math.max(0, n|0)]));
  const old = d.scrap?.plastic|0; if (old > 0) d.scrap = {...d.scrap, glass:(d.scrap.glass|0) + old};      // glass took the place of plastic
  G_.scrap = counts(d.scrap, MATERIALS); G_.sheets = counts(d.sheets, SPECIES); G_.beaten = (Array.isArray(d.beaten) ? d.beaten : []).filter(s => SPECIES[s]);
  for (const s in G_.sheets) if (!SPECIES[s].cost) delete G_.sheets[s];
  for (let i = G_.toys.length-1; i >= 0; i--) if (!SPECIES[G_.toys[i].species].cost){       // rat soldiers could be built for a short while: give their scrap back
    G_.toys.splice(i, 1); G_.party = G_.party.filter(k => k !== i).map(k => k > i ? k-1 : k); addScrap({wood:4, tin:2});
  }
}
async function saveGame(){
  if (!Save.ok) return;
  if (Save.busy){ Save.again = true; return; }
  Save.busy = true;
  do {
    Save.again = false;
    const json = JSON.stringify({level:G_.level, xp:G_.xp, toys:G_.toys.map(t => ({species:t.species, level:t.level, xp:t.xp})), party:G_.party, scrap:G_.scrap, sheets:G_.sheets, beaten:G_.beaten,
      bag:items.map(i => ({name:i.name, holder:i.holder ? chars.indexOf(i.holder) : -1}))});
    try { Save.doc ? await Save.doc.set({json}) : localStorage.setItem('nutcracker-rpg', json); } catch (e){ console.warn('save failed', e); }
  } while (Save.again);
  Save.busy = false;
}
function addXP(n){
  G_.xp += n; let up = false;
  while (G_.level < LEVEL_MAX && G_.xp >= xpNeeded(G_.level)){ G_.xp -= xpNeeded(G_.level); G_.level++; G_.hp = fullHp(); up = true; }
  if (G_.level === LEVEL_MAX) G_.xp = 0;
  if (up && !G_.inBattle) toast('Level up! Your nutcrackers are now level ' + G_.level);
  showXP(true); saveGame(); return up;
}
function addToyXP(t, n){ let up = false; t.xp += n; while (t.level < LEVEL_MAX && t.xp >= xpNeeded(t.level)){ t.xp -= xpNeeded(t.level); t.level++; up = true; } if (t.level === LEVEL_MAX) t.xp = 0; return up; }
function addToy(species, level){ G_.toys.push({species, level, xp:0, hp:statsOf(species, level).hp}); if (G_.party.length < PARTY_MAX) G_.party.push(G_.toys.length-1); saveGame(); showBox(); }

// ---- scrap and instruction sheets ----
const have = m => G_.scrap[m] || 0, sheetsOf = s => G_.sheets[s] || 0;
const addScrap = (what, times = 1) => { for (const m in what) G_.scrap[m] = have(m) + what[m]*times; };
const scrapText = what => Object.entries(what).map(([m, n]) => `${n} ${MATERIALS[m].name}`).join(', ');
function takeLoot(list){                                     // what beaten toys leave behind
  const got = {scrap:{}, sheets:[]};
  for (const s of list){
    (SPECIES[s].drops || Object.keys(SPECIES[s].cost)).forEach((m, i) => { if (!i || Math.random() < SECOND_SCRAP) got.scrap[m] = (got.scrap[m] || 0) + 1; });
    const first = !G_.beaten.includes(s); if (first) G_.beaten.push(s);
    if (SPECIES[s].cost && (first || Math.random() < SHEET_CHANCE)){ got.sheets.push(s); G_.sheets[s] = sheetsOf(s) + 1; }
  }
  addScrap(got.scrap); return got;
}
const canBuild = s => sheetsOf(s) > 0 && Object.entries(SPECIES[s].cost).every(([m, n]) => have(m) >= n);
function build(s){                                           // uses up one sheet and the scrap; the new toy starts at level 1 to 3
  if (!canBuild(s)) return false;
  const joins = G_.party.length < PARTY_MAX; G_.sheets[s]--; addScrap(SPECIES[s].cost, -1); addToy(s, START_LEVELS[0] + Math.floor(Math.random()*(START_LEVELS[1] - START_LEVELS[0] + 1))); showBench();
  toast(`You built a level ${G_.toys.at(-1).level} ${SPECIES[s].name}! It ${joins ? 'joined your party' : 'is in your Toy Box'}.`); return true;
}
function trade(from, to){ if (from === to || have(from) < TRADE) return false; addScrap({[from]:-TRADE, [to]:1}); saveGame(); return true; }
const spareSheet = s => sheetsOf(s) > 1 || (sheetsOf(s) === 1 && G_.toys.some(t => t.species === s));    // two of them, or you already own that toy
function salvageSheet(s){ if (!spareSheet(s)) return; G_.sheets[s]--; addScrap({[Object.keys(SPECIES[s].cost)[0]]:1}); saveGame(); showBench(); }
const partsOf = s => Object.fromEntries(Object.entries(SPECIES[s].cost).map(([m, n]) => [m, Math.ceil(n/2)]));   // taking a toy apart gives back half
function takeApart(i){
  addScrap(partsOf(G_.toys[i].species)); G_.toys.splice(i, 1); G_.party = G_.party.filter(k => k !== i).map(k => k > i ? k-1 : k); saveGame(); showBox();
}

// ---- the workbench panel ----
let tradeFrom = '';
const refocus = (e, sel, i) => { if (e.detail) cv.focus({preventScroll:true}); else document.querySelectorAll(sel)[i]?.focus(); };
function showBench(){
  $('scrap').replaceChildren(...Object.entries(MATERIALS).map(([m, d], i) => {
    const b = mk('button', m === tradeFrom ? 'on' : '', d.name); b.append(mk('b', '', have(m))); b.style.borderBottomColor = d.color;
    b.disabled = !tradeFrom && have(m) < TRADE; b.setAttribute('aria-label', `${d.name}: ${have(m)} scrap`);
    b.addEventListener('click', e => { if (!tradeFrom) tradeFrom = m; else { trade(tradeFrom, m); tradeFrom = ''; } showBench(); refocus(e, '#scrap button', i); }); return b;
  }));
  $('tradeT').textContent = tradeFrom ? `Trade ${TRADE} ${MATERIALS[tradeFrom].name} for 1 of which kind? Tap ${MATERIALS[tradeFrom].name} again to cancel.` : `Trade: tap a pile of ${TRADE} or more to swap ${TRADE} scrap for 1 of another kind.`;
  $('recipes').replaceChildren(...Object.keys(SPECIES).filter(s => SPECIES[s].cost).map((s, i) => {
    const o = SPECIES[s], li = mk('li'), d = mk('div', 'st'), h = mk('b', '', o.name), needs = mk('div', 'nums'), b = mk('button', 'go', 'Build');
    h.append(typeTag(s), mk('small', '', `${o.rarity}, ${o.role}`)); for (const m in o.cost) needs.append(mk('span', '', `${MATERIALS[m].name} ${have(m)}/${o.cost[m]}`));
    d.append(h, needs, mk('div', 'nums', sheetsOf(s) || G_.beaten.includes(s) ? `Instructions: ${sheetsOf(s)}` : 'Beat one to find its instructions')); li.append(d);
    if (spareSheet(s)){ const x = mk('button', '', 'Recycle sheet'); x.append(mk('small', '', '+1 ' + MATERIALS[Object.keys(o.cost)[0]].name)); x.addEventListener('click', e => { salvageSheet(s); refocus(e, '#recipes .go', i); }); li.append(x); }
    b.disabled = !canBuild(s); b.setAttribute('aria-label', 'Build ' + o.name); b.addEventListener('click', e => { build(s); refocus(e, '#recipes .go', i); }); li.append(b); return li;
  }));
}
function toggleBench(open = !$('bench').classList.contains('show')){
  if (open){ toggleInv(false); toggleBox(false); } tradeFrom = ''; showBench();
  $('bench').classList.toggle('show', open); $('benchB').setAttribute('aria-expanded', open);
}

function toggleParty(i){
  if (G_.party.includes(i)) G_.party = G_.party.filter(k => k !== i); else if (G_.party.length < PARTY_MAX) G_.party.push(i);
  saveGame(); showBox();
}
function regen(dt){
  G_.hp = Math.min(fullHp(), G_.hp + fullHp()*REGEN*dt);
  for (const t of G_.toys){ const f = statsOf(t.species, t.level).hp; t.hp = Math.min(f, t.hp + f*REGEN*dt); }
  const s = `Health ${Math.ceil(G_.hp)} / ${fullHp()}`; if ($('hpN').textContent !== s) $('hpN').textContent = s;
}

// ---- the Toy Box panel ----
const mk = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return e; };
let sure = false, apart = -1;                                  // apart = the toy whose "Take apart" was tapped once
function statRow(name, species, lv){
  const s = statsOf(species, lv), d = mk('div', 'st'), h = mk('b', '', `${name}  Lv ${lv}`), dl = mk('div', 'nums');
  h.append(typeTag(species), mk('small', '', SPECIES[species].role)); d.append(h);
  for (const [k, l] of [['hp','Health'],['atk','Attack'],['def','Defense'],['spd','Speed'],['luck','Luck']]){ const c = mk('span', '', l + ' '); c.append(mk('b', '', s[k])); dl.append(c); }
  d.append(dl, mk('div', 'nums', 'Special: ' + BATTLE_MOVES[SPECIES[species].special].name)); return d;
}
function showBox(){
  $('boxT').textContent = `Party ${G_.party.length} / ${PARTY_MAX}`;
  $('boxMe').replaceChildren(statRow('Nutcrackers', 'nutcracker', G_.level));
  $('toys').replaceChildren(...G_.toys.map((t, i) => {
    const li = mk('li'), inn = G_.party.includes(i), b = mk('button', '', inn ? 'Remove' : 'Add');
    b.disabled = !inn && G_.party.length >= PARTY_MAX; b.setAttribute('aria-label', `${b.textContent} ${SPECIES[t.species].name}, level ${t.level}`);
    b.addEventListener('click', e => { apart = -1; toggleParty(i); refocus(e, '#toys button', i*2); });
    const x = mk('button', 'apart', apart === i ? 'Sure?' : 'Take apart'); if (apart === i) x.append(mk('small', '', '+' + scrapText(partsOf(t.species))));
    x.addEventListener('click', e => { if (apart === i){ apart = -1; takeApart(i); } else { apart = i; showBox(); } refocus(e, '#toys button', i*2+1); });
    li.append(statRow((inn ? '★ ' : '') + SPECIES[t.species].name, t.species, t.level), b, x); return li;
  }));
  $('boxEmpty').hidden = G_.toys.length > 0;
  $('reset').textContent = sure ? 'Erase everything? Tap again' : 'Start over';
}
function toggleBox(open = !$('box').classList.contains('show')){
  if (open){ toggleInv(false); toggleBench(false); } sure = false; apart = -1; showBox();
  $('box').classList.toggle('show', open); $('toysB').setAttribute('aria-expanded', open);
}
async function startOver(){
  if (!sure){ sure = true; showBox(); return; }
  for (const it of items){ it.holder?.hold(null); it.holder = null; it.model.removeFromParent(); it.model.quaternion.identity(); it.model.scale.setScalar(1); it.model.position.set(0,0,0); it.wrap.add(it.model); scene.add(it.wrap); pickups.push(it); }
  items.length = 0; showItems();
  Object.assign(G_, {level:1, xp:0, toys:[], party:[], bag:[], scrap:{}, sheets:{}, beaten:[]}); G_.hp = fullHp(); toggleBox(false); showXP(false); saveGame(); toast('A fresh start');
}

// ---- the visible part of a creature: the rat's own clips, or simple bounces and tilts for toys without any ----
const MODELS = {}, bodies = new Set();
const kf = (f, t) => { let i = 1; while (i < f.length-1 && t > f[i][0]) i++; const a = f[i-1], b = f[i]; return a[1] + (b[1]-a[1])*THREE.MathUtils.smoothstep(t, a[0], b[0]); };
const MOVES = {Attack:[[0,0],[.12,-.35],[.21,.12],[.46,0]], Hit:[[0,0],[.09,.3],[.18,-.22],[.27,.12],[.36,0]], Defeat:[[0,0],[.2,-.2],[.65,Math.PI/2]]};
class ToyBody {
  constructor(species){
    const info = this.info = SPECIES[species], src = MODELS[species]; this.species = species;
    this.root = new THREE.Group(); this.pivot = new THREE.Group(); this.root.add(this.pivot);
    const m = src.animations.length ? cloneSkinned(src.scene) : src.scene.clone(true);
    m.position.set(0,0,0); m.scale.setScalar(info.scale); m.position.z = info.cz*info.scale; this.pivot.add(m);
    m.traverse(o => { if (o.isMesh){ o.castShadow = true; if (o.isSkinnedMesh) o.frustumCulled = false; } });
    const get = n => m.getObjectByName(n);
    this.key = info.key && get(info.key); this.keyAxis = info.keyAxis && new THREE.Vector3(...info.keyAxis);
    this.wheels = (info.wheels || []).map(get).filter(Boolean); this.wings = (info.wings || []).map(get).filter(Boolean);
    const v = a => new THREE.Vector3(...a).normalize();
    this.arms = (info.drum || []).map(([n, a, b, pow, idle]) => [get(n), new THREE.Quaternion().setFromUnitVectors(v(a), v(b)), pow, idle]); this.roll = this.beat = this.wild = 0;
    if (src.animations.length){
      this.mixer = new THREE.AnimationMixer(m); this.acts = {};
      for (const c of src.animations){ const a = this.acts[c.name.replace(/_loop$/, '')] = this.mixer.clipAction(c); if (!/^(Idle|Walk)/.test(c.name)){ a.setLoop(THREE.LoopOnce); a.clampWhenFinished = true; } }
      this.cur = this.acts.Idle; this.cur.play();
      this.mixer.addEventListener('finished', e => { if (e.action === this.cur && this.cur !== this.acts.Defeat) this.fade('Idle'); });
    }
    this.move = 'Idle'; this.act = null; this.t = Math.random()*6.28; this.at = 0;
    scene.add(this.root); bodies.add(this);
  }
  fade(n){ const a = this.acts[n]; if (a === this.cur && a.isRunning()) return; a.reset().play(); if (a !== this.cur) this.cur.crossFadeTo(a, .12, false); this.cur = a; }
  play(n){
    if (n === this.move && (n === 'Idle' || n === 'Walk')) return;
    this.move = n; if (n === 'Attack'){ this.roll = .8; this.beat = 0; }
    if (this.mixer) this.fade(n); else { this.act = MOVES[n] ? n : (this.act === 'Defeat' ? null : this.act); this.at = MOVES[n] ? 0 : this.at; }
    if (n === 'Attack' || n === 'Hit') this.move = 'Idle';
  }
  update(dt){
    if (this.mixer){ this.mixer.update(dt); return; }
    const p = this.pivot, h = this.info.hover || 0, down = this.move === 'Defeat', walk = this.move === 'Walk';
    this.at += dt; p.rotation.set(0,0,0);
    if (this.act){ p.rotation[this.act === 'Attack' ? 'x' : 'z'] = kf(MOVES[this.act], this.at); if (!down && this.at > .5) this.act = null; }
    if (down){ p.position.y = h + (.14-h)*Math.min(1, this.at/.6); return; }
    this.t += dt*(walk ? 11 : 3); p.scale.y = 1 + Math.sin(this.t)*(walk ? .035 : .015); p.position.y = h ? h + .03*Math.sin(this.t) : 0;
    this.key?.rotateOnAxis(this.keyAxis, dt*(walk ? 7 : 2));
    if (walk) for (const w of this.wheels) w.rotateX(dt*10);
    if (this.arms.length){
      this.roll = Math.max(0, this.roll-dt); this.beat += dt*6.283*(this.roll ? 5 : walk ? 1.6 : .7); this.wild = clamp(this.wild + dt*(this.roll ? 8 : -8), 0, 1);
      for (const [o, q, pow, idle] of this.arms) o.quaternion.identity().slerp(q, (.5-.5*Math.cos(this.beat))**pow*(idle + (1-idle)*this.wild));
    }
    this.wings.forEach((w, i) => { w.rotation.y = (1-2*i)*.3*Math.sin(clock.value*(walk ? 34 : 22)); });
  }
  free(){ scene.remove(this.root); bodies.delete(this); this.mixer?.stopAllAction(); }
}

// ---- wild toys: stroll like the minis; touching one starts a battle, bonking it first gives a free hit ----
let wilds = [];
function rollParty(species, lv){
  const out = [], b = BRINGS[species]; if (b) for (let i = 0; i < Math.min(PARTY_MAX, 1 + Math.floor((lv-1)/2)); i++) if (Math.random() < b.chance) out.push({species:b.toys[Math.floor(Math.random()*b.toys.length)], level:lv});
  return out;
}
class Wild {
  constructor(species, level, x, z, party = rollParty(species, level)){
    this.species = species; this.level = level; this.body = new ToyBody(species); this.root = this.body.root; this.root.position.set(x, 0, z);
    this.party = party; this.followers = party.map(t => new ToyBody(t.species));
    this.heading = rnd(-Math.PI, Math.PI); this.wait = rnd(.3, 1.5); this.calm = 2; this.stuck = 0; this.pick(); this.lineUp();
  }
  lineUp(){ const p = this.root.position; this.followers.forEach((f, i) => { f.root.position.set(p.x - Math.sin(this.heading)*.65*(i+1), 0, p.z - Math.cos(this.heading)*.65*(i+1)); f.root.rotation.y = this.heading; f.play('Idle'); }); }
  clear(x, z){ const p = this.root.position; for (let k = 1; k <= 12; k++) for (const b of BOXES) if (Math.abs(p.x+(x-p.x)*k/12-b.x) < b.hx+.4 && Math.abs(p.z+(z-p.z)*k/12-b.z) < b.hz+.4) return false; return true; }
  step(dt){
    const p = this.root.position, q = player.root.position, info = SPECIES[this.species], d = Math.hypot(q.x-p.x, q.z-p.z), level = Math.abs(q.y-p.y) < .45;
    this.calm = Math.max(0, this.calm - dt); let v = 0;
    if (!this.calm && level && d < TOUCH){ startBattle(this, false); return; }
    if (!this.calm && level && info.chases && d < SEE && this.clear(q.x, q.z)){
      this.wait = 0; this.tx = q.x; this.tz = q.z; if (Math.abs(this.turnTo(q.x, q.z, 3*dt)) < .7) v = info.walk*1.6;
    } else if (this.wait > 0){ this.wait -= dt; if (this.wait <= 0) this.pick(); }
    else { if (Math.abs(this.turnTo(this.tx, this.tz, 1.6*dt)) < .6) v = info.walk; if (Math.hypot(this.tx-p.x, this.tz-p.z) < .15) this.wait = rnd(.8, 2.5); }
    const x0 = p.x, z0 = p.z; p.x += Math.sin(this.heading)*v*dt; p.z += Math.cos(this.heading)*v*dt;
    if (v) for (const o of [...chars, ...minis, ...wilds]){
      if (o === this) continue; const o_ = o.root.position, dx = p.x-o_.x, dz = p.z-o_.z, e = Math.hypot(dx, dz), R = .25 + (o instanceof Nut ? RAD : .23);
      if (e < R && e > 1e-5 && Math.abs(o_.y-p.y) < .8){ p.x += dx*(R-e)/e; p.z += dz*(R-e)/e; }
    }
    this.stuck = v && Math.hypot(p.x-x0, p.z-z0) < v*dt*.4 ? this.stuck + dt : 0; if (this.stuck > .4){ this.stuck = 0; this.pick(); }
    this.root.rotation.y = this.heading; this.body.play(v ? 'Walk' : 'Idle');
    let a = p; for (const f of this.followers){                 // roll along behind
      const r = f.root.position, dx = a.x-r.x, dz = a.z-r.z, e = Math.hypot(dx, dz), far = e > .65;
      if (far){ const s = Math.min(e-.65, info.walk*2.2*dt); r.x += dx/e*s; r.z += dz/e*s; const w = Math.atan2(dx, dz) - f.root.rotation.y; f.root.rotation.y += Math.atan2(Math.sin(w), Math.cos(w))*Math.min(1, 8*dt); }
      f.play(far ? 'Walk' : 'Idle'); a = r;
    }
  }
  free(){ this.body.free(); for (const f of this.followers) f.free(); wilds = wilds.filter(w => w !== this); }
}
Wild.prototype.pick = Mini.prototype.pick; Wild.prototype.turnTo = Mini.prototype.turnTo;
function spawnWild(species, level = Math.max(1, G_.level - Math.floor(Math.random()*2)), party){
  let x = 0, z = 0;
  for (let i = 0; i < 300; i++){
    x = rnd(-4.8, 4.8); z = rnd(-4.8, 4.8);
    if ([...chars, ...minis, ...wilds].every(o => Math.hypot(o.root.position.x-x, o.root.position.z-z) > (o === player ? 3.5 : 1.2)) && BOXES.every(b => Math.abs(x-b.x) > b.hx+.7 || Math.abs(z-b.z) > b.hz+.7)) break;
  }
  const w = new Wild(species, level, x, z, party); wilds.push(w); return w;
}
let respawns = [];
function updateRespawns(dt){ for (const r of respawns) r.t -= dt; for (const r of respawns.filter(r => r.t <= 0)) spawnWild(r.species); respawns = respawns.filter(r => r.t > 0); }

// ---- turn-based battles. Each round one of yours meets one of theirs; only the one you sent forward can be hit back (except by moves that hit everyone) ----
const STAGE = new THREE.Vector3(0, 0, -2.2), LEADER_AT = [1.4, 0], TOYS_AT = [[1, .8], [1, -.85], [2.35, .6]];
let timers = [];                                              // game-time waits and moves, so a hidden tab simply pauses the battle
const run = (dur, fn) => new Promise(ok => timers.push({t:0, dur, fn, ok})), wait = s => run(s);
function updateTimers(dt){ for (const o of [...timers]){ o.t += dt; o.fn?.(Math.min(1, o.t/o.dur)); if (o.t >= o.dur){ timers = timers.filter(q => q !== o); o.ok(); } } }
const ease = k => k*k*(3-2*k);
const slide = (o, to, dur) => { const a = o.position.clone(); return run(dur, k => o.position.lerpVectors(a, to, ease(k))); };
const fade = to => { $('fade').style.opacity = to; return wait(.27); };
let B = null, choose = null, actions = [];
const say = t => { $('msg').textContent = t; };
const arrow = new THREE.Sprite(new THREE.SpriteMaterial({map: textTex('▼', '#ff8c73'), depthTest:false, depthWrite:false, toneMapped:false})); arrow.scale.set(.38, .16, 1); arrow.renderOrder = 9; arrow.visible = false; scene.add(arrow);

function fighter(mine, species, level, node, body, at, toy){
  const stats = statsOf(species, level), f = {mine, species, name:SPECIES[species].name, level, stats, hp:stats.hp, node, body, toy, leader:!toy && at === LEADER_AT,
    at:new THREE.Vector3(STAGE.x + (mine ? -at[0] : at[0]), 0, STAGE.z + at[1]), top:body ? SPECIES[species].top : 1.95, ...battleState()};
  node.position.copy(f.at); face(f, mine ? Math.PI/2 : -Math.PI/2); body?.play('Idle'); return f;
}
function face(f, h){ if (f.body) f.node.rotation.y = h; else { player.heading = h; player.model.rotation.y = h; } }
const walkF = (f, on) => { if (f.body) f.body.play(on ? 'Walk' : 'Idle'); else player.puppet = on; };
const foeUp = () => B.foes.find(f => f.hp > 0) || B.foes.at(-1);
function pointArrow(){ const f = foeUp(); arrow.visible = B.foes.length > 1; arrow.position.set(f.at.x, f.top + .22, f.at.z); }
function setStageVisible(on){ // everyone else steps out of view while you fight
  for (const c of chars) if (c !== player) c.root.visible = on;
  for (const m of minis) m.root.visible = on;
  for (const w of wilds) if (w !== B.wild) for (const b of [w.body, ...w.followers]) b.root.visible = on;
  for (const o of orbs) o.g.visible = o.spot.visible = on;
  for (const p of pickups) p.wrap.visible = on;
  for (const b of BOXES) b.mesh.visible = on;
}
async function startBattle(wild, firstHit){
  if (G_.inBattle) return;
  G_.inBattle = true; toggleInv(false); toggleBox(false); toggleBench(false);
  const home = player.root.position.clone(), homeH = player.heading, foeHome = wild.root.position.clone();
  B = {wild, my:[], foes:[], on:false};
  await fade(1);
  document.body.classList.add('battle'); keys.clear(); cam.drag.clear();
  const holding = items.find(i => i.holder === player); B.weapon = holding ? WEAPONS[holding.name] : {};
  Object.assign(player, {vy:0, onFloor:true, windup:-1, airT:-1, jState:player.jState ? -1 : 0, bonkT:-1, wobT:-1, kx:0, kz:0, puppet:false}); player.root.rotation.set(0,0,0);
  B.me = fighter(true, 'nutcracker', G_.level, player.root, null, LEADER_AT); B.me.hp = Math.ceil(G_.hp); B.me.stats.atk += B.weapon.atk || 0;
  G_.party.forEach((i, n) => {
    const t = G_.toys[i], b = new ToyBody(t.species), f = fighter(true, t.species, t.level, b.root, b, TOYS_AT[n], t);
    f.hp = t.hp >= 1 ? Math.ceil(t.hp) : 0; f.stats.atk += B.weapon.toyAtk || 0; if (!f.hp) b.play('Defeat'); B.my.push(f);
  });
  wild.party.forEach((t, n) => B.foes.push(fighter(false, t.species, t.level, wild.followers[n].root, wild.followers[n], TOYS_AT[n])));
  B.foes.push(fighter(false, wild.species, wild.level, wild.root, wild.body, LEADER_AT));
  setStageVisible(false); B.on = true;
  $('cardsL').replaceChildren(...[B.me, ...B.my].map(makeCard)); $('cardsR').replaceChildren(...[B.foes.at(-1), ...B.foes.slice(0, -1)].map(makeCard));
  pointArrow(); menu('off');
  const nm = B.foes.at(-1).name, n = B.foes.length - 1;
  say(!SPECIES[wild.species].chases ? `A wild ${nm} wants to play!` : n ? `A ${nm} attacks, with ${n} toy${n > 1 ? 's' : ''}!` : `A ${nm} attacks!`);
  await fade(0); await wait(.9);
  let res = '';
  if (firstHit){ say('You bonked first! Free hit.'); await wait(.5); await strike(B.me, foeUp(), 'bonk', false); res = await foeCheck(); }
  while (!res) res = await round();
  await finish(res, home, homeH, foeHome);
}
async function foeCheck(){
  if (B.foes.every(f => f.hp <= 0)) return 'win';
  const up = foeUp(); if (up !== B.foes[0] && !up.called){ up.called = true; pointArrow(); say(up.name + ' is up next!'); await wait(.9); }
  return '';
}
const pickAction = (which, who) => new Promise(ok => { choose = ok; menu(which, who); });
const team = mine => mine ? [B.me, ...B.my] : B.foes, everyone = () => [B.me, ...B.my, ...B.foes];
async function pickTurn(){                                    // walks through the menus: ['run'] or [move, who uses it]
  let which = 'main', who = B.me;
  for (;;){
    say(which === 'main' ? 'What will you do?' : which === 'toys' ? 'Send which toy?' : `What will ${who === B.me ? 'you' : 'your ' + who.name} do?`);
    const act = await pickAction(which, who);
    if (act === 'run') return [act];
    if (act === 'back') which = which === 'moves' && who !== B.me ? 'toys' : 'main';
    else if (act === 'fight'){ who = B.me; which = 'moves'; }
    else if (act === 'toys') which = 'toys';
    else if (which === 'toys'){ who = B.my[+act]; which = 'moves'; }
    else return [act, who];
  }
}
async function round(){
  const [act, mine] = await pickTurn(); menu('off'); const them = foeUp();
  if (act === 'run'){ say('You got away!'); await wait(.8); return 'run'; }
  const reply = pickMove(them);
  if (goesFirst(mine, act, them, reply)){ await useMove(mine, them, act); if (them.hp > 0) await useMove(them, mine, reply); }
  else { await useMove(them, mine, reply); if (mine.hp > 0 && B.me.hp > 0) await useMove(mine, them, act); }
  if (B.me.hp <= 0) return 'lose';
  if (await foeCheck()) return 'win';
  for (const f of everyone()){ endRound(f); fillCard(f); }
  if (B.weapon.heal && B.me.hp < B.me.stats.hp){
    const n = Math.min(Math.ceil(B.me.stats.hp*B.weapon.heal), B.me.stats.hp - B.me.hp); setHp(B.me, B.me.hp + n);
    popText(B.me.at.x, B.me.top, B.me.at.z, '+' + n, '#8dffa0'); say('The candy cane tastes good.'); await wait(.7);
  }
  return '';
}
async function useMove(a, t, id){
  say(`${a.mine ? 'Your ' : ''}${a.name} uses ${BATTLE_MOVES[id].name}!`); spend(a, id);
  if (BATTLE_MOVES[id].power) await strike(a, t, id); else await brace(a);
}
async function perform(a, id){                                // the little show each one puts on
  if (!a.body){ if (id === 'crunch') player.chomp(); else { player.bonkT = -1; player.bonk(); player.bonkHit = true; } await wait(.22); return; }
  a.body.play('Attack'); const s = SPECIES[a.species]; if (s.shout) popText(a.node.position.x, a.top, a.node.position.z, s.shout, '#ffd3e4'); await wait(s.hitT);
}
async function brace(a){                                      // hunkers down for the round
  run(.55, k => { const q = Math.sin(k*Math.PI); a.node.scale.set(1 + .08*q, 1 - .12*q, 1 + .08*q); }).then(() => a.node.scale.setScalar(1));
  a.guard = a.charged = true; popText(a.at.x, a.top, a.at.z, 'Brace!', '#b3f2ff'); fillCard(a); await wait(1);
}
async function strike(a, t, id, canDodge = true){             // step up, swing, land the hit (or hits), step back
  const m = BATTLE_MOVES[id], targets = m.all ? team(!a.mine).filter(f => f.hp > 0) : [t], way = t.at.clone().sub(a.at).normalize();
  if (!m.all){
    face(a, Math.atan2(way.x, way.z)); walkF(a, true);
    await slide(a.node, t.at.clone().addScaledVector(way, -.95), m.defToo ? .24 : .42); walkF(a, false);
  }
  let dazed = null;
  for (let n = 0; n < (m.hits || 1) && t.hp > 0; n++){
    await perform(a, id);
    for (const q of targets){
      const hit = rollHit(a, q, id, canDodge); land(q, hit, q.at.clone().sub(a.at).normalize());
      if (hit.dmg && m.dizzy && q.hp > 0){ q.dizzy = m.dizzy; dazed = q; }
    }
    await wait(.4);
  }
  a.charged = false; a.dizzy = 0; fillCard(a);
  if (dazed){ await wait(.4); popText(dazed.at.x, dazed.top, dazed.at.z, 'Dizzy!', '#c0b3ff'); fillCard(dazed); }
  if (m.heal){
    for (const f of team(a.mine)) if (f.hp > 0 && f.hp < f.stats.hp){
      const n = Math.min(Math.ceil(f.stats.hp*m.heal), f.stats.hp - f.hp), p = f.node.position; setHp(f, f.hp + n); popText(p.x, f.top, p.z, '+' + Math.ceil(n), '#80ff99');
    }
    await wait(.5);
  }
  if (m.all) await wait(.3); else { walkF(a, true); await slide(a.node, a.at, .36); walkF(a, false); face(a, a.mine ? Math.PI/2 : -Math.PI/2); }
  for (const q of targets) if (q.hp <= 0 && !q.leader){ say(`${q.mine ? 'Your ' : ''}${q.name} is worn out!`); await wait(.8); }
  await wait(.2);
}
function land(t, hit, way){                                   // shows one hit (or dodge) on the one it was aimed at
  setHp(t, t.hp - hit.dmg);
  if (hit.dmg){ if (t.body) t.body.play(t.hp <= 0 ? 'Defeat' : 'Hit'); else { player.wobT = 0; player.wx = way.x; player.wz = way.z; player.chomp(); } }
  popText(t.at.x, t.top, t.at.z, hit.missed ? 'Missed!' : !hit.dmg ? 'Dodged!' : hit.big ? 'Big hit! -' + hit.dmg : '-' + hit.dmg, hit.missed ? '#c0b3ff' : !hit.dmg ? '#b3f2ff' : hit.big ? '#ff9a4d' : '#ffe673');
  const push = t.at.clone().add(hit.dmg ? way.clone().multiplyScalar(.15) : new THREE.Vector3(0, 0, -.35));
  slide(t.node, push, hit.dmg ? .06 : .12).then(() => slide(t.node, t.at, .22));
}
function setHp(f, v){ f.hp = clamp(v, 0, f.stats.hp); if (f === B.me) G_.hp = f.hp; else if (f.toy) f.toy.hp = f.hp; fillCard(f); }
async function finish(res, home, homeH, foeHome){
  arrow.visible = false; const wild = B.wild, foe = B.foes.at(-1);
  if (res === 'win'){
    const gain = B.foes.reduce((s, f) => s + SPECIES[f.species].xp + 2*f.level, 0), ups = [];
    say(`You won! You got ${gain} XP.`);
    for (const f of B.my) if (addToyXP(f.toy, gain)) ups.push(`Your ${f.name} is now level ${f.toy.level}!`);
    if (addXP(gain)) ups.unshift(`Level up! Your nutcrackers are now level ${G_.level}.`);
    const loot = takeLoot(B.foes.map(f => f.species)); saveGame(); await wait(1.3);
    say(`They left some scrap: ${scrapText(loot.scrap)}.`); await wait(1.5);
    for (const s of loot.sheets){ say(`You found instructions: ${SPECIES[s].name}! Build it at the workbench.`); await wait(1.9); }
    for (const u of ups){ say(u); await wait(1.3); }
  } else if (res === 'lose'){
    await wait(.6); player.wobT = -1; say('Your nutcracker toppled over! Time for a rest...');
    run(.6, k => { player.root.rotation.set(0, 0, Math.PI/2*k*k); }); await wait(2.2);
  }
  await fade(1); player.root.rotation.set(0,0,0); setStageVisible(true); for (const f of B.my) f.body.free();
  if (res === 'lose'){ G_.hp = fullHp(); home = new THREE.Vector3(); homeH = 0; }
  if (res === 'win'){ wild.free(); respawns.push({species:wild.species, t:RESPAWN}); }
  else { wild.root.position.copy(foeHome); wild.root.scale.setScalar(1); wild.body.play('Idle'); wild.lineUp(); wild.calm = 5; }
  player.root.position.copy(home); player.heading = homeH; player.model.rotation.y = homeH; player.puppet = false; cam.y = null;
  B = null; G_.inBattle = false; document.body.classList.remove('battle'); showXP(false); saveGame(); await fade(0);
}
function makeCard(f){
  const c = mk('div', f.leader ? 'fc lead' : 'fc'), h = mk('div', 'fh'), t = mk('b', '', f.name), n = mk('span'), bar = mk('div', 'hb'), i = mk('i'), tags = mk('em');
  t.append(mk('small', '', ' Lv ' + f.level)); h.append(t, typeTag(f.species), n); bar.append(i); c.append(h, bar, tags); f.card = {n, i, tags}; fillCard(f); return c;
}
function fillCard(f){ f.card.n.textContent = `${Math.ceil(f.hp)} / ${f.stats.hp}`; f.card.i.style.width = 100*f.hp/f.stats.hp + '%';
  const tags = [f.guard ? 'Braced' : f.charged && 'Next hit +50%', f.dizzy && 'Dizzy, may miss'].filter(Boolean);
  f.card.tags.textContent = tags.join(', '); f.card.tags.hidden = !(f.hp > 0 && tags.length);
}
function menu(which, who){
  const box = $('acts'), bs = [...box.children];
  const set = (i, text, act, on, note = '') => { bs[i].children[1].textContent = text; bs[i].children[2].textContent = note; bs[i].disabled = !on; actions[i] = act; };
  box.classList.toggle('off', which === 'off'); if (which === 'off'){ for (const b of bs) b.disabled = true; return; }
  box.classList.toggle('three', which === 'main'); bs[3].hidden = which === 'main';
  if (which === 'moves'){
    movesOf(who.species).forEach((id, i) => { const m = BATTLE_MOVES[id], n = readyIn(who, id); set(i, (m.rest ? '★ ' : '') + m.name, id, !n, n ? `winding up: ${n} round${n > 1 ? 's' : ''}` : m.note); });
    set(3, 'Back', 'back', true); return;
  }
  if (which === 'toys'){ for (let i = 0; i < 3; i++) set(i, B.my[i]?.name || '(empty)', String(i), B.my[i]?.hp > 0, B.my[i] ? typeName(B.my[i].species) : ''); set(3, 'Back', 'back', true); return; }
  set(0, 'Fight', 'fight', true); set(1, B.my.length ? 'Toys' : 'No toys yet', 'toys', B.my.some(f => f.hp > 0));
  set(2, 'Run', 'run', true);
}
function press(i){ if (!choose || $('acts').children[i].hidden || $('acts').children[i].disabled) return; const ok = choose; choose = null; ok(actions[i]); }
[...$('acts').children].forEach((b, i) => b.addEventListener('click', () => press(i)));
function battleStep(dt){                                      // the nutcracker's own motions while the battle moves him
  if (player.bonkT >= 0){ player.bonkT += dt; if (player.bonkT >= SWING.at(-1)[0]) player.bonkT = -1; }
  player.stride = 1; player.mb = clamp(player.mb + (player.puppet ? 6 : -6)*dt, 0, 1);
}
function battleCamera(){
  const a = innerWidth/innerHeight;
  if (a < 1){ camera.position.set(STAGE.x - 5.5, 4.1, STAGE.z + 4.4); camera.lookAt(STAGE.x - .25, .95, STAGE.z + .1); camera.fov = 64; }   // over his shoulder
  else { const low = innerHeight < 460, d = (low ? 4.7 : 4.1)*Math.max(1, 1.6/a); camera.position.set(STAGE.x, 1.75, STAGE.z + d); camera.lookAt(STAGE.x, low ? .38 : .62, STAGE.z); camera.fov = 50; }
  camera.updateProjectionMatrix();
  sun.target.position.copy(STAGE); sun.position.set(STAGE.x + 2.1, 8.66, STAGE.z + 4.53);
}
$('toysB').addEventListener('click', e => { toggleBox(); if (e.detail) cv.focus({preventScroll:true}); });
$('boxX').addEventListener('click', e => { toggleBox(false); if (e.detail) cv.focus({preventScroll:true}); });
$('benchB').addEventListener('click', e => { toggleBench(); if (e.detail) cv.focus({preventScroll:true}); });
$('benchX').addEventListener('click', e => { toggleBench(false); if (e.detail) cv.focus({preventScroll:true}); });
$('reset').addEventListener('click', startOver);

