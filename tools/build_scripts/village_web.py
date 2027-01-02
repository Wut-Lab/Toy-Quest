# village step of patch_web.py (run from there, uses its r() helper): swaps the grid room for the village
import json as _j
_v = _j.load(open(r'C:\BlenderAndAI\assets\village.json')); BS = r'C:\BlenderAndAI\tools\build_scripts'
def cut(a, b, new=''):
    global t; assert t.count(a) == 1 and b in t, a; i = t.index(a); j = t.index(b, i); t = t[:i]+new+t[j:]
# ---- map, constants
r("const HALF = 6;                                         // room is 12 x 12 m\nconst BOXES = [{x:-1.3, z:2.4, hx:0.8, hz:0.8, top:0.5}, {x:1.5, z:3.0, hx:1.2, hz:0.8, top:0.8}];",
  "// the village map, made by layout.py and shared with the Godot version (village.json)\nconst VIL = "+_j.dumps({k: v for k, v in _v.items() if k not in ('dirt', 'lawns', 'paths', 'pebbles')}, separators=(',', ':'))+";\nconst HALF = VIL.half;                                  // the world reaches this far each way\nconst BOXES = VIL.boxes.map(([x, z, hx, hz, top]) => ({x, z, hx, hz, top}));")
r("const BOXES = VIL.boxes", "const INDOORS = 100;                                     // from this x on you are in one of the rooms, far off in the same world\nconst DOORS = VIL.doors.map(d => ({...d, x: d.at[0], z: d.at[1], rot: d.rot*Math.PI/180}));\nconst BOXES = VIL.boxes")
r("// the toy train by the far wall:", "// the toy train on show beside the road:")
r("x:-2.2, z:-4.4, scale:1.6, home: new THREE.Vector3(-2.2,0,-4.4)", "x:VIL.train[0], z:VIL.train[1], scale:1.6, home: new THREE.Vector3(VIL.train[0],0,VIL.train[1])")
r("const MINI_RAD = 0.22,", "const KIT = {url: LOCAL ? 'village_kit.glb' : '/_blob/e89f4d6e42b93265c8bd969227a606f4'};\nconst MINI_RAD = 0.22,")
r("TALK_RANGE = 1.0", "TALK_RANGE = 1.4"); r("const ORBS = 5, ", "const "); r("// orb count, height above", "// orb height above")
for a, (x, z) in zip(('x:0.7, z:3.1', 'x:1.5, z:3.1', 'x:2.3, z:3.1'), _v['picks']): r(a, f'x:{x}, z:{z}')
r("pos:[-1.4,0,-0.6]", "pos:[-1.1,0,-0.9]"); r("pos:[1.4,0,-0.6]", "pos:[1.1,0,-0.9]")
r("// the little ones: they stroll around on their own and can be talked to", "// the denizens' three looks; who lives where is in VIL.npcs")
for c in ("[-3,0,-2.5]", "[3,0,-3]", "[3.6,0,1]"): r(" line:'Hi!', pos:%s}" % c, " color:'%s'}" % {"[-3,0,-2.5]": 'green', "[3,0,-3]": 'red', "[3.6,0,1]": 'blue'}[c])
# ---- light and sky
r("scene.background = srgb(0.8,0.83,0.86);\n", ""); r("scene.environmentIntensity = 0.55;", "scene.environmentIntensity = 0.28;"); r("new THREE.PerspectiveCamera(55, 1, 0.05, 60)", "new THREE.PerspectiveCamera(55, 1, 0.08, 170)")
r("new THREE.HemisphereLight(srgb(.92,.96,1), srgb(.7,.74,.8), 1.1)", "new THREE.HemisphereLight(srgb(.72,.78,.98), srgb(.52,.48,.42), 1.0)"); r("new THREE.DirectionalLight(srgb(.96,.98,1), 2.0)", "new THREE.DirectionalLight(srgb(1,.82,.62), 2.7)")
r("{left:-4, right:4, top:4, bottom:-4, near:0.5, far:25}", "{left:-15, right:15, top:15, bottom:-15, near:1, far:80}"); r("sun.shadow.normalBias = 0.02;", "sun.shadow.normalBias = coarse ? 0.09 : 0.04;")
cut("const glowLight = ", "\n", ""); cut("// ---- glowing grid material", "// ---- XP orbs:", open(BS+r'\village.js', encoding='utf-8-sig').read().replace('\r\n', '\n')+open(BS+r'\doors.js', encoding='utf-8-sig').read().replace('\r\n', '\n')+'\n'+open(BS+r'\benches.js', encoding='utf-8-sig').read()+'\n')
# ---- orbs, bumps, standing
cut("function spawnOrbs(){\n", "\nfunction updateOrbs", """function spawnOrbs(){                                    // the market stall's stock: what was taken stays gone, until you start over
  for (const o of orbs) scene.remove(o.g, o.spot);
  orbs = VIL.orbs.map(([x, z], i) => ({x, z, i})).filter(o => !G_.orbsTaken.includes(o.i)).map(({x, z, i}) => { const o = makeOrb(x, .8, z); o.spot.scale.setScalar(.35); return Object.assign(o, {i}); });
}""")
cut("    const p = o.g.position;\n    for (const c of chars){", "  }\n  orbs = orbs.filter", "")
r("ORB_REACH = 0.42; ", "SHOP_REACH = 1.7; "); r("its surface, pickup radius", "its surface, how near one you must be to buy it")
r("const scrapText = what =>", """const ORB_PRICE = 1;                                    // scrap for one XP orb at the market stall, of any kind
function orbPrice(){                                    // what the next one costs you, taken from whatever you have most of; null = you can't pay
  const left = {...G_.scrap}, price = {};
  for (let n = 0; n < ORB_PRICE; n++){
    let best = null; for (const m in MATERIALS) if ((left[m] || 0) > (best ? left[best] : 0)) best = m;
    if (!best) return null;
    left[best]--; price[best] = (price[best] || 0) + 1;
  }
  return price;
}
let offer = null;                                       // the orb you would buy
function buyOrb(){
  if (!offer) return false;
  const price = orbPrice();
  if (!price){ toast(`You need ${ORB_PRICE} scrap. Beat a wild toy to get some`); return true; }
  addScrap(price, -1); G_.orbsTaken.push(offer.i); offer.pop = 0; offer = null; addXP(ORB_XP); updateTalk(); return true;      // addXP also saves
}
const scrapText = what =>""")
r("function action(){ talk() || player.bonk(); }", "let doing = 'Bonk';\nfunction action(){ talk() || buyOrb() || player.bonk(); }"); r("tapBtn('talk', () => talk());", "tapBtn('talk', () => talk() || buyOrb());")
r("was = talkTo; let best = TALK_RANGE; talkTo = null;", "was = doing; let best = TALK_RANGE; talkTo = null;")
cut("  placeOver($('talk'), talkTo, 1.0,", "\n  placeOver($('say')", """  offer = null; best = SHOP_REACH;                        // nobody to talk to: at the market stall it buys an orb
  if (!talkTo) for (const o of orbs){ const d = Math.hypot(o.g.position.x-p.x, o.g.position.z-p.z); if (o.pop < 0 && d < best){ best = d; offer = o; } }
  if (offer){ const price = orbPrice(); $('talk').firstChild.textContent = price ? 'Buy XP orb for ' + scrapText(price) : `XP orb: ${ORB_PRICE} scrap`; }
  else if (talkTo) $('talk').firstChild.textContent = 'Talk';
  offer ? placeOver($('talk'), {root: offer.g}, .35, true) : placeOver($('talk'), talkTo, 1.0, !!talkTo && talkTo.talkLeft <= 0);""")
cut("  if (!!was !== !!talkTo){", "\n  }\n}\nfunction takeNearby", """  doing = talkTo ? 'Talk' : offer ? 'Buy' : 'Bonk';
  if (was !== doing){
    const what = {Talk:'Talk to the villager', Buy:'Buy an XP orb', Bonk:'Bonk with the item in hand'}[doing];
    $('bBonk').textContent = doing; $('bBonk').setAttribute('aria-label', what); $('talk').setAttribute('aria-label', what);""")
r("sheets:{}, beaten:[], inBattle:false}", "sheets:{}, beaten:[], orbsTaken:[], inBattle:false}"); r("beaten:G_.beaten,\n", "beaten:G_.beaten, orbsTaken:G_.orbsTaken,\n")
r("G_.bag = Array.isArray(d.bag) ? d.bag : [];", "G_.bag = Array.isArray(d.bag) ? d.bag : []; G_.orbsTaken = Array.isArray(d.orbsTaken) ? d.orbsTaken : [];")
r("sheets:{}, beaten:[]}); G_.hp = fullHp();", "sheets:{}, beaten:[], orbsTaken:[]}); spawnOrbs(); G_.hp = fullHp();")
r("// fresh orbs every time; level, XP and toys are kept", "// level, XP, toys and the stall's stock are kept"); r("Collect XP orbs to level up.", "Win battles to level up; the market stall sells a few XP orbs for scrap.")
r("jolts = jolts.filter(j => j.b !== b); jolts.push({b, x: fx, z: fz, t: 0});", "if (b.mesh){ jolts = jolts.filter(j => j.b !== b); jolts.push({b, x: fx, z: fz, t: 0}); }")
r("    let g = 0;\n    for (const b of BOXES){", "    let g = roadY(x, z);\n    for (const b of BOXES){")
r("if (p.y <= ground && this.vy <= 0)", "if ((p.y <= ground || this.onFloor && p.y - ground < .08) && this.vy <= 0)")
r("d = Math.hypot(dx,dz), R = RAD + MINI_RAD;", "d = Math.hypot(dx,dz), R = RAD + (o.rad ?? MINI_RAD);")
# ---- denizens
r("// ---- a mini nutcracker: strolls slowly, stops", "// ---- a denizen: stands at its house or walks a short path, stops")
_m = "class Mini {\n  constructor(gltf, def){\n    this.def = def; this.root = new THREE.Group(); "
r(_m+"this.root.position.fromArray(def.pos); scene.add(this.root);\n    this.model = gltf.scene; this.model.scale.setScalar(4);", _m+"this.root.position.set(def.route[0][0], 0, def.route[0][1]); scene.add(this.root);\n    this.model = gltf.scene; this.model.scale.setScalar(MINI_SCALE*def.size); this.speed = MINI_WALK*MINI_SCALE/4*def.size; this.rad = .34; this.leg = 0; this.way = 1; this.face = def.face*Math.PI/180;")
r("const rnd = (a, b) =>", "const MINI_SCALE = 7.6;                                 // denizens stand about 1.5 m tall\nconst rnd = (a, b) =>")
r("    this.heading = rnd(-Math.PI, Math.PI); this.wait = rnd(0.3, 1.5); this.talkLeft", "    this.heading = this.face; this.wait = rnd(0.3, 1.5); this.talkLeft")
r("  pick(){                                  // a random spot nearby with a clear, straight way to it\n    const p = this.root.position;\n", """  pick(){                                  // next point of its path; toys without one: a random spot nearby with a clear, straight way to it
    const p = this.root.position, way = this.def?.route;
    if (way){
      if (way.length === 1){ this.tx = p.x; this.tz = p.z; this.wait = 3; return; }
      if (this.def.loop){                    // round and round: after a chat on to the same corner; with somebody in the way it turns back
        if (blocked) this.way = -this.way;
        if (blocked || Math.hypot(way[this.leg][0]-p.x, way[this.leg][1]-p.z) < .2) this.leg = (this.leg + this.way + way.length) % way.length;
        [this.tx, this.tz] = way[this.leg]; return;
      }
      if (!way[this.leg + this.way]) this.way = -this.way;
      this.leg += this.way; [this.tx, this.tz] = way[this.leg]; return;
    }
""")
r("> HALF - 1) continue;", "> HALF - 2) continue;")
r("      if (this.look) this.turnTo(this.look.root.position.x, this.look.root.position.z, 4*dt);\n", "      if (this.look) this.turnTo(this.look.root.position.x, this.look.root.position.z, 4*dt);\n      else if (this.def.route.length === 1) this.turnTo(p.x + Math.sin(this.face), p.z + Math.cos(this.face), MINI_TURN*dt);\n")
r("< 0.6) v = MINI_WALK;", "< 0.6) v = this.speed;"); r("< 0.15) this.wait = rnd(0.8, 2.5);\n    }\n    const x0", "< 0.15) this.wait = this.leg === 0 || this.leg === this.def.route.length - 1 ? rnd(0.8, 2.5) : 0.01;\n    }\n    const x0")
r("p.z += Math.cos(this.heading)*v*dt;\n    if (v) for (const o of [...chars, ...minis]){", "p.z += Math.cos(this.heading)*v*dt; p.y = roadY(p.x, p.z);\n    if (v) for (const o of [...chars, ...minis]){")
r("R = MINI_RAD + (o instanceof Mini ? MINI_RAD : RAD);", "R = this.rad + (o.rad ?? RAD);")
r("$('talk'), talkTo, 1.0,", "$('talk'), talkTo, 1.75,"); r("$('say'), sayer, 1.0,", "$('say'), sayer, 1.75,"); r("aria-label=\"Talk to this mini nutcracker\"", "aria-label=\"Talk to this villager\""); r("#say{font-size:22px;", "#say{font-size:18px;white-space:normal;width:max-content;max-width:min(320px,80vw);text-wrap:balance;text-align:center;")
# ---- camera: a house in the way brings it closer
r("d = cam.dist * (innerHeight > innerWidth ? 1.25 : 1);", """want = cam.dist * (innerHeight > innerWidth ? 1.25 : 1), ux = Math.sin(th)*c, uz = Math.cos(th)*c;
  let far = want;
  for (const b of BOXES) if (b.top === 6){
    let t0 = 0, t1 = want + .3;
    for (const [o, v, h] of [[t.x-b.x, ux, b.hx], [t.z-b.z, uz, b.hz]]){ const v_ = Math.abs(v) < 1e-5 ? 1e-5 : v, a = (-h-o)/v_, e = (h-o)/v_; t0 = Math.max(t0, Math.min(a, e)); t1 = Math.min(t1, Math.max(a, e)); }
    if (t0 < t1) far = Math.min(far, Math.max(.9, t0 - .3));
  }
  const d = cam.now = cam.now === undefined || far < cam.now ? far : cam.now + (far - cam.now)*Math.min(1, 4*dt);""")
r("  sun.target.position.set(t.x, t.y, t.z);\n  sun.position.set(t.x + 2.1, t.y + 8.66, t.z + 4.53);", "  aimSun(t);")
# ---- wild toys and battles (rpg.js)
r("const x0 = p.x, z0 = p.z; p.x += Math.sin(this.heading)*v*dt; p.z += Math.cos(this.heading)*v*dt;\n    if (v) for (const o of [...chars, ...minis, ...wilds]){", "const x0 = p.x, z0 = p.z; p.x += Math.sin(this.heading)*v*dt; p.z += Math.cos(this.heading)*v*dt; p.y = roadY(p.x, p.z);\n    if (v) for (const o of [...chars, ...minis, ...wilds]){")
r("R = .25 + (o instanceof Nut ? RAD : .23);", "R = .25 + (o.rad ?? (o instanceof Nut ? RAD : .23));")
r("f.play(far ? 'Walk' : 'Idle'); a = r;", "r.y = roadY(r.x, r.z); f.play(far ? 'Walk' : 'Idle'); a = r;")
r("const STAGE = new THREE.Vector3(0, 0, -2.2)", "const STAGE = new THREE.Vector3(0, .05, 0)"); r("(mine ? -at[0] : at[0]), 0, STAGE.z + at[1])", "(mine ? -at[0] : at[0]), STAGE.y, STAGE.z + at[1])")
r("for (const b of BOXES) b.mesh.visible = on;", "TRAIN.mesh.visible = on;"); r("sun.target.position.copy(STAGE); sun.position.set(STAGE.x + 2.1, 8.66, STAGE.z + 4.53);", "aimSun(STAGE);")
r("setStageVisible(false); B.on = true;", "setStageVisible(false); for (const o of [player, wild, ...wild.followers]){ o.root.visible = true; detail(o, true); } B.on = true;")
# ---- loading
r("const prog = [...CHARS, ...PICKUPS, ...MINIS, TRAIN, ...CREATURES]", "const prog = [...CHARS, ...PICKUPS, ...MINIS, TRAIN, ...CREATURES, KIT]"); r(".then(g => new Mini(g, def)))),", ")),")
r("+ 1 + i))), loadSave()])", "+ 1 + i))), load(KIT, CHARS.length + PICKUPS.length + MINIS.length + 1 + CREATURES.length), loadSave()])"); r("[list, found, little, train, beasts]", "[list, found, looks, train, beasts, kit]")
r("    minis = little;\n", "    buildVillage(kit);\n    minis = VIL.npcs.map(n => { const g = looks[MINIS.findIndex(m => m.color === n.color)]; return new Mini({scene: cloneSkinned(g.scene), animations: g.animations}, {...n, line: n.name + ': ' + n.line}); });\n")
r("  renderer.render(scene, camera);", "  cull(); renderer.render(scene, camera);"); r("window.__game = {minis,", "window.__game = {renderer, scene, camera, BOXES, roadY, isFree, minis,"); r("Loading the nutcrackers…", "Loading the village…", 2)
r("in a glowing grid room, fight", "in a small village with a cobbled road, fight"); r("from the tall box and equip", "from the market stall and equip"); r("Three mini nutcrackers wander around and say hi when you talk to them.", "Twelve villagers stand by their houses or stroll about and chat when you talk to them.")
r("Nutcracker room", "Nutcracker village")
# ---- one Menu button for the bag, toys and workbench
r('<button id="bag"', '<div id="menu"><button id="menuB" aria-expanded="false" aria-controls="menuL"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>Menu<kbd>M</kbd></button><div id="menuL"><button id="bag"')
r("Craft<kbd>C</kbd></button>", "Craft<kbd>C</kbd></button></div></div>")
r("</style>", """#hud{z-index:3}#menu{position:relative}
#menuB{display:flex;align-items:center;gap:8px;min-height:44px;padding:8px 14px 8px 11px;border:1px solid rgba(79,214,255,.7);border-radius:999px;background:var(--glass);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);font-weight:600}
#menuB[aria-expanded=true]{background:#bff0ff}
#menuB kbd{font:inherit;font-size:13px;padding:1px 7px;border-radius:6px;background:var(--deep);color:#fff}
.touch #menuB kbd{display:none}
#menuL{display:none;position:absolute;left:0;top:calc(100% + 8px);width:176px;flex-direction:column;gap:6px;padding:8px;border:1px solid rgba(79,214,255,.7);border-radius:16px;background:rgba(244,249,252,.94);box-shadow:0 6px 20px rgba(11,38,51,.25)}
#menuL.show{display:flex;animation:cardIn .15s ease-out}
#menuL button{width:100%;border-radius:10px;background:#fff}#menuL kbd{margin-left:auto}
</style>""")
r("function toggleInv(open = !$('inv').classList.contains('show')){\n", """function toggleMenu(open = !$('menuL').classList.contains('show')){      // the drop-down with Bag, Toys and Craft; one thing open at a time
  if (open){ toggleInv(false); toggleBox(false); toggleBench(false); }
  $('menuL').classList.toggle('show', open); $('menuB').setAttribute('aria-expanded', open);
}
$('menuB').addEventListener('click', e => { toggleMenu(); if (e.detail) cv.focus({preventScroll:true}); });
addEventListener('pointerdown', e => { if (!$('menu').contains(e.target)) toggleMenu(false); }, true);
function toggleInv(open = !$('inv').classList.contains('show')){
  if (open) toggleMenu(false);
""")
r("  if (open){ toggleInv(false); toggleBox(false); } tradeFrom", "  if (open){ toggleMenu(false); toggleInv(false); toggleBox(false); } tradeFrom"); r("  if (open){ toggleInv(false); toggleBench(false); } sure", "  if (open){ toggleMenu(false); toggleInv(false); toggleBench(false); } sure")
r("  if (e.code === 'KeyC') toggleBench();", "  if (e.code === 'KeyC') toggleBench();\n  if (e.code === 'KeyM') toggleMenu();")
r("if (e.code === 'Escape'){ toggleInv(false);", "if (e.code === 'Escape'){ toggleMenu(false); toggleInv(false);"); r("G_.inBattle = true; toggleInv(false);", "G_.inBattle = true; toggleMenu(false); toggleInv(false);")
r("<b>I</b> bag · <b>T</b> toys · <b>C</b> craft · drag", "<b>M</b> menu · drag"); r("state: G_, Save,", "state: G_, toggleMenu, Save,")
# ---- the playable nutcrackers: 2 m tall instead of 1.7
r("WALK = 0.8, RUN = 1.8, BACK = 0.5,", "WALK = 0.94, RUN = 2.1, BACK = 0.59,"); r("RAD = 0.3;", "RAD = 0.35;"); r("const HEIGHT = 1.72; ", "const HEIGHT = 2.02; "); r("this.model.scale.setScalar(4);", "this.model.scale.setScalar(4.7);")
r("this.held.scale.setScalar(1/this.model.scale.x);", "this.held.scale.setScalar(1/4);"); r("{dist: 3.4, look: 1.15,", "{dist: 3.8, look: 1.35,"); r("SWITCH_RANGE = 1.05, CARD_Y = 1.98;", "SWITCH_RANGE = 1.2, CARD_Y = 2.3;"); r("SPECIES[species].top : 1.95,", "SPECIES[species].top : 2.25,")
# ---- cards and speech bubbles never leave the screen
r("if (show) el.style.transform = `translate(${(_v.x*0.5+0.5)*innerWidth}px,${(-_v.y*0.5+0.5)*innerHeight}px)", "const w = el.offsetWidth/2 + 8;\n    if (show) el.style.transform = `translate(${Math.max(w, Math.min(innerWidth - w, (_v.x*0.5+0.5)*innerWidth))}px,${Math.max(el.offsetHeight + 16, (-_v.y*0.5+0.5)*innerHeight)}px)")
# ---- doors and the test room (doors.js)
r("const MINI_RAD = 0.22,", "const EXIT = {url: LOCAL ? 'exit_door.glb' : '/_blob/1fa6e64ad1a419469dec130a009578f1'};\nconst MINI_RAD = 0.22,")
r("CREATURES, KIT]", "CREATURES, KIT, EXIT]"); r("+ 1 + CREATURES.length), loadSave()])", "+ 1 + CREATURES.length), load(EXIT, CHARS.length + PICKUPS.length + MINIS.length + 2 + CREATURES.length), loadSave()])"); r("beasts, kit])", "beasts, kit, exit])"); r("    buildVillage(kit);\n", "    buildVillage(kit); placeExit(exit);\n")
r("buyOrb() || player.bonk(); }", "buyOrb() || useDoor() || player.bonk(); }"); r("tapBtn('talk', () => talk() || buyOrb());", "tapBtn('talk', () => talk() || buyOrb() || useDoor());"); r("function action(){ talk()", "function action(){ doorRun || talk()")
r("was = doing; let best = TALK_RANGE; talkTo = null;", "was = doing; let best = TALK_RANGE; talkTo = null; findDoor();")
r("  for (const m of minis) m.setNear(", "  if (doorRun || doorDist < best || seatTo && !doorTo && seatDist < best) talkTo = null;           // a door or a free seat closer by wins\n  for (const m of minis) m.setNear(")
r("  if (!talkTo) for (const o of orbs)", "  if (!talkTo && !doorRun) for (const o of orbs)")
r("  offer ? placeOver($('talk'), {root: offer.g}, .35, true)", "  if (talkTo || offer) doorTo = null;\n  if (doorTo){ $('talk').firstChild.textContent = 'Open door'; doorHead.root.position.copy(doorSpot(doorTo, 0, doorTo.wall)); }\n  doorTo ? placeOver($('talk'), doorHead, 1.95, true) : offer ? placeOver($('talk'), {root: offer.g}, .35, true)")
r("offer ? 'Buy' : 'Bonk';", "offer ? 'Buy' : doorTo ? 'Open' : 'Bonk';"); r("Buy:'Buy an XP orb', ", "Buy:'Buy an XP orb', Open:'Open the door', ")
r("function swap(){\n  if (chars.length < 2)", "function swap(){\n  if (doorRun || chars.length < 2)"); r("function takeNearby(){\n  if (!nearby)", "function takeNearby(){\n  if (doorRun || !nearby)")
r("startBattle(wild, firstHit){\n  if (G_.inBattle)", "startBattle(wild, firstHit){\n  if (G_.inBattle || doorRun)")
r("if (!this.onFloor || this.windup >= 0) return;", "if (this.guided || !this.onFloor || this.windup >= 0) return;")
r("    const p = this.root.position;\n    if (!this.onFloor) this.vy -= G*dt;", """    const p = this.root.position;
    if (this.guided){                                       // on his way through a door
      this.model.rotation.y = this.heading; this.moving = this.guided === 'walk'; this.stride = 1; this.mb = Math.max(0, Math.min(1, this.mb + (this.moving ? 6 : -6)*dt)); return;
    }
    if (!this.onFloor) this.vy -= G*dt;""")
r("    p.x = Math.max(-HALF+RAD, Math.min(HALF-RAD, p.x)); p.z = Math.max(-HALF+RAD, Math.min(HALF-RAD, p.z));", "    [p.x, p.z] = keepIn(p.x, p.z, RAD);")
r("    if (Math.max(Math.abs(x), Math.abs(z)) > HALF - r) popText(Math.max(-HALF+.1, Math.min(HALF-.1, x)), y + 0.6, Math.max(-HALF+.1, Math.min(HALF-.1, z)));", "    const [ix, iz] = keepIn(x, z, r); if (Math.hypot(ix-x, iz-z) > 1e-4) popText(ix, y + 0.6, iz);")
r("  cull(); renderer.render(scene, camera);", "  surroundings(); cull(); renderer.render(scene, camera);"); r("window.__game = {renderer,", "window.__game = {DOORS, doorSpot, get doorTo(){ return doorTo; }, get doorRun(){ return doorRun; }, renderer,")
# ---- the path's toys (new ones for every visit, drawn by rarity) and the two rat soldiers beside it
r("chance:.7}}, WILD = ['rat','train','windup_rat','fairy','bear','goose'];", "chance:.7}}, WILD_TOYS = 6, TICKETS = {Common:6, Uncommon:3, Rare:1};      // toys on the path at a time; tickets each kind has in the draw, by rarity")
r("REGEN = .05, RESPAWN = 15, SEE", "REGEN = .05, SEE")
cut("function spawnWild(species, level", "\n// ---- turn-based battles. Each round", """const offPath = (x, z) => Math.min(...VIL.trail.map(([a, b]) => Math.hypot(a-x, b-z)));
Wild.prototype.pick = function(){                          // toys stay on and beside the path; a soldier walks to the next point of its patrol
  const p = this.root.position, way = this.route;
  if (way){ if (!way[this.leg + this.way]) this.way = -this.way; this.leg += this.way; [this.tx, this.tz] = way[this.leg]; return; }
  const most = Math.max(2.6, offPath(p.x, p.z));
  for (let i = 0; i < 40; i++){
    const a = rnd(-Math.PI, Math.PI), d = rnd(1, 5), x = p.x + Math.sin(a)*d, z = p.z + Math.cos(a)*d;
    if (x > 28 && offPath(x, z) < most && this.clear(x, z)){ this.tx = x; this.tz = z; return; }
  }
  this.tx = p.x; this.tz = p.z;
};
const wildLevel = () => Math.max(1, G_.level - Math.floor(Math.random()*2));
function rollWild(){ const draw = Object.keys(SPECIES).flatMap(s => Array(TICKETS[SPECIES[s].rarity] || 0).fill(s)); return draw[Math.floor(Math.random()*draw.length)]; }
function spawnWild(species, level = wildLevel(), party){
  let x = 40, z = 0;
  for (let i = 0; i < 300; i++){
    const t = VIL.trail[Math.floor(Math.random()*VIL.trail.length)]; x = t[0] + rnd(-1, 1); z = t[1] + rnd(-2.6, 2.6);
    if (x > 29 && isFree(x, z, .7) && [...chars, ...wilds].every(o => Math.hypot(o.root.position.x-x, o.root.position.z-z) > (o === player ? 6 : 2.5))) break;
  }
  const w = new Wild(species, level, x, z, party); wilds.push(w); return w;
}
let beenOut = false;                                    // someone has been out on the path since it was last filled
function loadPath(){                                    // new toys, drawn by rarity, and the two rat soldiers on their patrols
  beenOut = false; for (const w of [...wilds]) w.free();
  const pair = VIL.bosses.map(way => { const w = new Wild('rat', wildLevel(), ...way[0]); Object.assign(w, {route: way, leg: 0, way: 1, turns: 0, wait: 1}); wilds.push(w); return w; });
  pair[0].partner = pair[1]; pair[1].partner = pair[0];
  for (let i = 0; i < WILD_TOYS; i++) spawnWild(rollWild());
}
function watchPath(){                                   // they change once you are back in the village, so you never see them appear
  if (doorRun || G_.inBattle) return; const x = player.root.position.x;
  if (x > VIL.end && x < VIL.east[0] + 5) beenOut = true; else if (beenOut && (x < 14 || x > INDOORS)) loadPath();
}
""")
r("Wild.prototype.pick = Mini.prototype.pick; ", ""); r("regen(dt); updateRespawns(dt);", "regen(dt); watchPath();"); r("wild.free(); respawns.push({species:wild.species, t:RESPAWN}); }", "wild.free(); }")
r("for (const s of WILD) spawnWild(s);", "loadPath();"); r("toast('A fresh start');", "loadPath(); toast('A fresh start');")
r("    if (!this.calm && level && info.chases && d < SEE", "    const chased = this.chasing; this.chasing = false;\n    if (!this.calm && level && info.chases && d < SEE")
r("      this.wait = 0; this.tx = q.x; this.tz = q.z;", "      this.wait = 0; this.chasing = true; this.tx = q.x; this.tz = q.z;")
r("{ this.wait -= dt; if (this.wait <= 0) this.pick(); }\n    else { if (Math.abs(this.turnTo(this.tx, this.tz, 1.6*dt)) < .6) v = info.walk; if (Math.hypot(this.tx-p.x, this.tz-p.z) < .15) this.wait = rnd(.8, 2.5); }", """{
      this.wait -= dt; const o = this.partner;
      if (this.wait <= 0){ if (o && wilds.includes(o) && o.turns < this.turns && !o.chasing) this.wait = .1; else this.pick(); }      // soldiers turn round together
    } else {
      if (chased && this.route) [this.tx, this.tz] = this.route[this.leg];      // lost you: back to its patrol
      if (Math.abs(this.turnTo(this.tx, this.tz, 1.6*dt)) < .6) v = info.walk;
      if (Math.hypot(this.tx-p.x, this.tz-p.z) < .15){
        if (!this.route) this.wait = rnd(.8, 2.5); else if (this.leg === 0 || this.leg === this.route.length-1){ this.turns++; this.wait = 1.2; } else this.pick();
      }
    }""")
r("startBattle, spawnWild,", "startBattle, spawnWild, loadPath, rollWild, offPath,")
# ---- benches (benches.js)
r("useDoor() || player.bonk(); }", "useDoor() || useSeat() || player.bonk(); }"); r("buyOrb() || useDoor());", "buyOrb() || useDoor() || useSeat());"); r("function action(){ doorRun || talk()", "function action(){ doorRun || seatRun || talk()")
r("talkTo = null; findDoor();", "talkTo = null; findDoor(); findSeat();"); r("  if (doorTo){ $('talk')", "  if (talkTo || offer || doorTo) seatTo = null;\n  if (seatTo){ $('talk').firstChild.textContent = 'Sit'; doorHead.root.position.copy(seatSpot(seatTo, 0, 0)); }\n  if (doorTo){ $('talk')")
r("  doorTo ? placeOver($('talk'), doorHead, 1.95, true)", "  doorTo || seatTo ? placeOver($('talk'), doorHead, doorTo ? 1.95 : 1.25, true)")
r("doorTo ? 'Open' : 'Bonk';", "doorTo ? 'Open' : player.seat ? 'Stand' : seatTo ? 'Sit' : 'Bonk';"); r("Open:'Open the door', ", "Open:'Open the door', Sit:'Sit on the bench', Stand:'Get up', ")
r("if (doorRun || chars.length < 2)", "if (doorRun || seatRun || chars.length < 2)"); r("if (doorRun || !nearby)", "if (doorRun || seatRun || !nearby)"); r("if (G_.inBattle || doorRun) return;", "if (G_.inBattle || doorRun || seatRun) return;\n  hopOff(player);")
r("if (this.guided || !this.onFloor", "if (this.seat && this === player){ useSeat(); return; }\n    if (this.guided || !this.onFloor")
r("const inp = readInput(); acc += dt;", "const inp = readInput(); acc += dt; if (player.seat && !seatRun && (inp.fwd || inp.turn)) getUp();")
r("this.bonkT = -1; this.swung = false;", "this.sit = 0; this.seat = null; this.satDown = false; this.legs = ['Leg_L','Leg_R'].map(n => ({bone: this.model.getObjectByName(n), clean: new THREE.Quaternion()}));      // no knees: sitting, they stick straight out\n    this.bonkT = -1; this.swung = false;")
r("    this.mixer.update(dt);\n    if (this.bonkT", "    if (this.satDown){ for (const a of this.legs) a.bone.quaternion.copy(a.clean); this.satDown = false; }\n    this.mixer.update(dt);\n    if (this.sit > 0){ for (const a of this.legs){ a.clean.copy(a.bone.quaternion); a.bone.quaternion.multiply(this._q.setFromAxisAngle(AX, -1.5*this.sit)); } this.satDown = true; }\n    if (this.bonkT")
r("window.__game = {DOORS,", "window.__game = {VIL, SEATS, seatSpot, get seatTo(){ return seatTo; }, get seatRun(){ return seatRun; }, DOORS,")
# ---- the market stall and its shop (shop.js)
cut("let offer = null; ", "const scrapText = ", open(BS+r'\shop.js', encoding='utf-8-sig').read().replace('\r\n', '\n'))
cut("function spawnOrbs(){", "function updateOrbs(dt){", ""); r("spawnOrbs();", "restock(true);", 2)
cut("    if (o.pop >= 0){", "    o.t += dt;\n", ""); r("  orbs = orbs.filter(o => !o.dead);\n", ""); r(", pop: -1}", "}")
cut("    if (chars.some(c => { const q", "  }\n}\n", "")
r("  for (const it of [...pickups]){\n    it.t += dt;", "  watchStall();\n  for (const it of pickups){\n    if (!it.shown) continue; it.t += dt;")
r("// ---- items: the sword and scepter wait on the tall box until somebody runs into them ----", "// ---- items: three things at a time lie on the market stall (shop.js) ----")
r("p.wrap.visible = on;", "p.wrap.visible = on && !!p.shown;")
r("talk() || buyOrb() || useDoor()", "talk() || useShop() || useDoor()", 2)
cut("  offer = null; best = SHOP_REACH;", "  else if (talkTo) $('talk')", "  atStall = !talkTo && !doorRun && stallDist(p) < SHOP_REACH; if (stallDist(p) >= SHOP_REACH && $('shop').classList.contains('show')) toggleShop(false);      // he walked away\n  if (atStall){ $('talk').firstChild.textContent = 'Shop'; const s = stallAt(p); doorHead.root.position.set(s.x, s.top, s.z); }\n")
r("  if (talkTo || offer) doorTo = null;\n  if (talkTo || offer || doorTo)", "  if (talkTo || atStall) doorTo = null;\n  if (talkTo || atStall || doorTo)")
r("offer ? placeOver($('talk'), {root: offer.g}, .35, true)", "atStall ? placeOver($('talk'), doorHead, 1, !$('shop').classList.contains('show'))")
r("offer ? 'Buy' : doorTo", "atStall ? 'Shop' : doorTo"); r("Buy:'Buy an XP orb'", "Shop:'Open the shop'")
r("function toggleMenu(open = !$('menuL').classList.contains('show')){", "function toggleMenu(open = !$('menuL').classList.contains('show')){ if (open) toggleShop(false);")
for _f, _i in (('Inv', 'inv'), ('Box', 'box'), ('Bench', 'bench')): r("function toggle%s(open = !$('%s').classList.contains('show')){\n" % (_f, _i), "function toggle%s(open = !$('%s').classList.contains('show')){\n  if (open) toggleShop(false);\n" % (_f, _i))
r("toggleBox(false); toggleBench(false); }\n});", "toggleBox(false); toggleBench(false); toggleShop(false); }\n});")
r("G_.inBattle = true; toggleMenu(false);", "G_.inBattle = true; toggleShop(false); toggleMenu(false);")
r('<section id="box" aria', '<section id="shop" aria-label="Market stall"><header><h2>Market Stall</h2><button id="shopX" class="x">Close</button></header><div id="shopTabs"></div><ul id="wares"></ul><p id="shopScrap"></p></section>\n<section id="box" aria')
r("#box .x,#bench .x{display", "#box .x,#bench .x,#shop .x{display"); r("#box,#bench{position", "#box,#bench,#shop{position"); r("#box.show,#bench.show{", "#box.show,#bench.show,#shop.show{")
r("#box header,#bench header{", "#box header,#bench header,#shop header{"); r("#box h2,#bench h2{", "#box h2,#bench h2,#shop h2{"); r("#box .x,#bench .x{border", "#box .x,#bench .x,#shop .x{border")
r("#toys,#recipes{", "#toys,#recipes,#wares{"); r("#toys li,#recipes li{display", "#toys li,#recipes li,#wares li{display"); r("#toys button,#recipes button{", "#toys button,#recipes button,#wares button{"); r("#recipes button:disabled,", "#recipes button:disabled,#wares button:disabled,")
r("body:has(#bench.show,#box.show)", "body:has(#bench.show,#box.show,#shop.show)"); r(".battle #bench{display:none", ".battle #bench,.battle #shop{display:none"); r("#box,#bench{top", "#box,#bench,#shop{top")
r("#scrap{display:grid", "#shopTabs{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:12px}#shopTabs button{min-height:44px;border-radius:10px;border:1px solid var(--line);background:#fff;color:inherit;font-weight:600}#shopTabs button[aria-pressed=true]{background:#bff0ff;border-width:2px}\n#shopScrap{margin:10px 0 0;font-size:13px}#shopScrap:empty{display:none}#scrap{display:grid")
r("startBattle, spawnWild, loadPath,", "startBattle, get shown(){ return shown; }, restock, toggleShop, orbsLeft, STALL, spawnWild, loadPath,")
r("function orbPrice(){                                    // what the next one costs you, taken from whatever you have most of; null = you can't pay", "const WEAPON_PRICE = 3;                                 // and for a weapon\nfunction priceOf(amount){                               // which scrap pays for it, taken from whatever you have most of; null = you can't pay")
r("n < ORB_PRICE; n++", "n < amount; n++")
# ---- the guide at the start of the path: one more look, and a new tip each time
r("color:'blue'}];", "color:'blue'},\n                {url: LOCAL ? 'mini_guide.glb' : '/_blob/7aab8eaa6241be015490110bbe63cb49', color:'guide'}];"); r("three looks; who lives", "looks; who lives")
r("{...n, line: n.name + ': ' + n.line}); });", "{...n, line: n.name + ': ' + n.line, lines: n.lines && n.lines.map(l => n.name + ': ' + l)}); });")
r("this.talkLeft = 2.2; this.wait = 2.6; this.chompT = 0;", "const d = this.def; this.talkLeft = 2.2; if (d?.lines){ this.said = this.said || 0; d.line = d.lines[this.said++ % d.lines.length]; this.talkLeft = 4.5; } this.wait = this.talkLeft + 0.4; this.chompT = 0;")
r("$('talk'), talkTo, 1.75,", "$('talk'), talkTo, 1.75 + (talkTo?.def.up || 0),"); r("$('say'), sayer, 1.75,", "$('say'), sayer, 1.75 + (sayer?.def.up || 0),")
# ---- gold: opponents pay it, shops take it. Scrap is for building toys
cut("const ORB_PRICE = 1;", "// ---- the market stall.", """const ORB_PRICE = 5, TIPS_NEEDED = 2;                   // gold for one XP orb; how many of Howard's tips you must hear before he lets you onto the path
const goldFor = (s, level, brought) => SPECIES[s].gold ? SPECIES[s].gold + 2*level + 2*brought : 0;      // what an opponent pays when beaten; wild toys pay nothing
function pay(amount){ if (G_.gold < amount) return false; G_.gold -= amount; return true; }
""")
r("Sword:{atk:3", "Sword:{price:20, atk:3"); r("Scepter:{toyAtk", "Scepter:{price:25, toyAtk"); r("'Candy Cane':{heal", "'Candy Cane':{price:30, heal")
r("drops:['wood','tin']", "gold:8")
r("orbsTaken:[], inBattle:false}", "orbsTaken:[], gold:0, tips:0, inBattle:false}"); r("beaten:G_.beaten, orbsTaken:G_.orbsTaken,", "beaten:G_.beaten, orbsTaken:G_.orbsTaken, gold:G_.gold, tips:G_.tips,")
r("G_.xp = Math.max(0, d.xp|0);", "G_.xp = Math.max(0, d.xp|0); G_.gold = Math.max(0, d.gold|0); G_.tips = Math.max(0, d.tips|0);")
r("orbsTaken:[]}); restock(true);", "orbsTaken:[], gold:0, tips:0}); setGate(); restock(true);")
r('<span id="hpN"></span>', '<span id="hpN"></span><span id="goldN"></span>')
r("$('hpN').textContent = s;", "$('hpN').textContent = s; const g = `Gold ${G_.gold}`; if ($('goldN').textContent !== g) $('goldN').textContent = g;")
r("const loot = takeLoot(B.foes.map(f => f.species)); saveGame();", "const loot = takeLoot(B.foes.map(f => f.species)), paid = goldFor(foe.species, foe.level, B.foes.length-1); G_.gold += paid; saveGame();")
r("for (const s of loot.sheets){ say(", "if (paid){ say(`You earned ${paid} gold!`); await wait(1.3); }\n    for (const s of loot.sheets){ say(")
# ---- Howard blocks the path until you have heard two of his tips
r("const d = this.def; this.talkLeft = 2.2; if (d?.lines){ this.said = this.said || 0; d.line = d.lines[this.said++ % d.lines.length]; this.talkLeft = 4.5; }", "const d = this.def; if (d?.lines && this.talkLeft > TIP_TIME - 1.5) return; this.talkLeft = 2.2;      // he has only just begun this tip\n    if (d?.lines){ const i = this.said++ % d.lines.length; d.line = i || !document.body.classList.contains('touch') ? d.lines[i] : d.touch; this.talkLeft = TIP_TIME; heardTip(this.said); }\n   ")
r("talk(to){ this.look = to; const d", "talk(to){ const d"); r("this.wait = this.talkLeft + 0.4; this.chompT = 0;", "this.look = to; this.wait = this.talkLeft + 0.4; this.chompT = 0;")
r("lines: n.lines && n.lines.map(l => n.name + ': ' + l)}", "lines: n.lines && n.lines.map(l => n.name + ': ' + l), touch: n.name + ': ' + n.touch}")
r("if (way.length === 1){ this.tx = p.x; this.tz = p.z; this.wait = 3; return; }", "if (way.length === 1){ [this.tx, this.tz] = way[0]; if (Math.hypot(this.tx-p.x, this.tz-p.z) < .2) this.wait = 3; return; }      // walks back to its place if it isn't there")
r("function watchPath(){", """// Howard stands in the middle of the road and lets nobody by, not even over the grass, until you have heard two of his tips; then he steps aside
const TIP_TIME = 8; let warned = 0;
const gatekeeper = () => minis.find(m => m.def.block), gateShut = () => G_.tips < TIPS_NEEDED;
function setGate(){
  const g = gatekeeper(); if (!g) return; g.post = g.post || g.def.route[0]; g.said = G_.tips; g.talkLeft = 0; const at = gateShut() ? g.def.block.at : g.post;
  g.def.route = [at]; g.root.position.set(at[0], 0, at[1]); g.pick();
}
function heardTip(n){
  const was = gateShut(); G_.tips = Math.max(G_.tips, n); saveGame();
  if (was && !gateShut()){ const g = gatekeeper(); g.def.route = [g.post]; toast('The path is open!'); }
}
function watchGate(dt){
  warned -= dt; const p = player.root.position, g = gatekeeper(); if (!g || !gateShut() || p.x <= g.def.block.line || p.x > INDOORS) return;
  p.x = g.def.block.line; if (warned > 0 || g.talkLeft > 0) return; warned = 4;
  const text = 'Howard: ' + (G_.tips ? 'One more tip, then off you go!' : 'Hold on! Hear two of my tips before you go.');
  if (p.distanceTo(g.root.position) < 6){ g.look = player; g.talkLeft = 3; g.wait = 3.4; sayer = g; $('say').textContent = text; } else toast(text);
}
function watchPath(){""")
r("      for (const m of minis) m.step(1/60);\n", "      watchGate(1/60); for (const m of minis) m.step(1/60);\n")
r("showItems(); restock(true); showXP(false); ", "showItems(); restock(true); setGate(); showXP(false); ")
# ---- Howard's words, a lighter load and smoother play
cut("function watchGate(dt){", "function watchPath(){", """let goer = null, goerX = 0, beside = false;                              // who was walking here a moment ago, and where
function howardSays(g, text){ if (player.root.position.distanceTo(g.root.position) < 6){ g.look = player; g.talkLeft = 3; g.wait = 3.4; sayer = g; $('say').textContent = text; } else toast(text); }
function watchGate(dt){
  warned -= dt; const p = player.root.position, g = gatekeeper(); if (!g) return;
  const line = g.def.block.line, out = line - 1.5, passed = goer === player && goerX <= out && p.x > out && p.x - goerX < 1; goer = player; goerX = p.x;      // on the way out just now, while Howard is still in view
  if (!gateShut()){ if (passed && p.distanceTo(g.root.position) < 6) howardSays(g, 'Howard: Good luck, friend!'); return; }
  const d = p.distanceTo(g.root.position), came = !beside && d < 2.4; beside = d < (beside ? 4 : 2.4);      // walked up to him
  if (p.x > line && p.x < INDOORS) p.x = goerX = line; else if (!came) return;
  if (warned > 0 || g.talkLeft > 0) return; warned = 4;
  howardSays(g, 'Howard: Hey! Hold on! Hear me out, before you adventure off.');
}
""")
# everyone moves by exactly the time a picture takes, so walking is even on every screen (60, 90, 120 Hz...)
cut("    const inp = readInput(); acc += dt;", "    regen(dt); watchPath();", """    const inp = readInput(), n = Math.max(1, Math.ceil(dt*60 - .2)), h = dt/n; if (player.seat && !seatRun && (inp.fwd || inp.turn)) getUp();
    for (let i = 0; i < n && !B; i++){
      for (const c of chars) c.step(h, c === player ? inp : NEUTRAL, chars.filter(o => o !== c));
      watchGate(h); for (const m of minis) m.step(h);
      for (const w of [...wilds]) if (!B) w.step(h);
    }
""")
r("let last = performance.now(), acc = 0;\n", """let last = performance.now();
// slower devices: when it stays below 45 pictures a second, draw fewer pixels and refresh the shadows every other time; a step that brings nothing is taken back
const Q = {level: 0, t: -4, n: 0, slow: 0, before: 0, settled: false}; let turn = 0;
function setQuality(l){ Q.level = l; const full = Math.min(devicePixelRatio, coarse ? 1.75 : 2); renderer.setPixelRatio(Math.max(Math.min(full, .6), full*[1,.8,.64,.5][l])); }
function judge(took){
  if (Q.before && took > Q.before*.95){ setQuality(Q.level - 1); Q.before = 0; Q.settled = true; return; }
  Q.before = 0; Q.slow = took > 1/45 ? Q.slow + 1 : 0;
  if (Q.slow >= 2 && Q.level < 3){ Q.slow = 0; Q.before = took; setQuality(Q.level + 1); }
}
function watchSpeed(s){
  if (Q.settled) return; if (s > .25){ Q.t = Q.n = 0; return; }
  Q.t += s; if (Q.t < 0) return; Q.n++; if (Q.t >= 2){ judge(Q.t/Q.n); Q.t = Q.n = 0; }
}
""")
r("  const real = Math.min(0.05, (now - last)/1000); last = now;\n", "  const took = Math.max(0, (now - last)/1000), real = Math.min(0.05, took); last = now; watchSpeed(took);\n")
r("surroundings(); cull(); renderer.render(scene, camera);", "surroundings(); cull(); renderer.shadowMap.needsUpdate = !(coarse || Q.level) || !(turn++ & 1); renderer.render(scene, camera);")
r("renderer.shadowMap.enabled = true;", "renderer.shadowMap.enabled = true; renderer.shadowMap.autoUpdate = false;")
cut("  for (const o of [...chars, ...minis, ...wilds.flatMap(w => [w, ...w.followers])]){\n", "\n// ---- doors:", """  for (const o of chars) look(o); for (const o of minis) look(o); for (const w of wilds){ look(w); for (const f of w.followers) look(f); }
}
function look(o){
  const d = ball.center.copy(o.root.position).distanceTo(camera.position); o.root.visible = d < (coarse ? 30 : 50) && view.intersectsSphere(ball);
  detail(o, d < 13);
}
""")
# nobody sees them: no need to work out their animation
r("    this.mixer.update(dt); this.model.rotation.y = this.heading;\n", "    if (this.root.visible) this.mixer.update(dt); this.model.rotation.y = this.heading;\n")
r("    if (this.mixer){ this.mixer.update(dt); return; }\n", "    if (!this.root.visible) return; if (this.mixer){ this.mixer.update(dt); return; }\n")
r("    this.mixer.update(dt);\n    if (this.sit > 0)", "    if (this.root.visible || this === player) this.mixer.update(dt);\n    if (this.sit > 0)")
r("im.computeBoundingSphere(); scene.add(im);", "im.computeBoundingSphere(); im.matrixAutoUpdate = false; scene.add(im);")
# writing the same label again made the browser lay the page out anew every time
r("$('talk').firstChild.textContent = ", "TALK.label = ", 4)
r("let talkTo = null, sayer = null;\n", "let talkTo = null, sayer = null;\nconst TALK = {el: $('talk').firstChild, set label(s){ if (this.el.textContent !== s) this.el.textContent = s; }};\n")
r("clear(x, z){ const p = this.root.position; for (let k = 1; k <= 12; k++) for (const b of BOXES) if (", "clear(x, z){ const p = this.root.position, mx = (p.x+x)/2, mz = (p.z+z)/2, rx = Math.abs(x-p.x)/2 + .4, rz = Math.abs(z-p.z)/2 + .4; for (const b of BOXES) if (Math.abs(b.x-mx) < b.hx+rx && Math.abs(b.z-mz) < b.hz+rz) for (let k = 1; k <= 12; k++) if (")
# once a battle has begun nothing else may start, not even while the screen fades
r("  if (doorRun || seatRun || chars.length < 2) return;\n", "  if (G_.inBattle || doorRun || seatRun || chars.length < 2) return;\n")
r("  if (doorRun || seatRun || !nearby) return;\n", "  if (G_.inBattle || doorRun || seatRun || !nearby) return;\n")
r("function action(){ doorRun ||", "function action(){ G_.inBattle || doorRun ||")
r("tapBtn('talk', () => talk() ||", "tapBtn('talk', () => G_.inBattle || talk() ||")
r("tapBtn('bJump', () => player?.jump());", "tapBtn('bJump', () => G_.inBattle || player?.jump());")
# the camera never ends up inside a fence or a tree
r("  const d = cam.now = cam.now === undefined || far < cam.now ? far : cam.now", """  const ex = t.x + ux*far, ez = t.z + uz*far, ey = cam.y - Math.sin(cam.pitch)*far; let soft = far;
  for (const b of BOXES) if (b.top !== 6 && ey < b.top + .15 && Math.abs(ex-b.x) < b.hx+.25 && Math.abs(ez-b.z) < b.hz+.25){
    const into = Math.max(Math.abs(ux) > 1e-4 ? (b.x - Math.sign(ux)*(b.hx+.25) - t.x)/ux : 0, Math.abs(uz) > 1e-4 ? (b.z - Math.sign(uz)*(b.hz+.25) - t.z)/uz : 0); if (into > 0) soft = Math.min(soft, Math.max(.9, into));
  }
  const d = cam.now = cam.now === undefined || far < cam.now && soft === far ? soft : soft < far && cam.now > soft ? Math.min(cam.now, far) + (soft - Math.min(cam.now, far))*Math.min(1, 12*dt) : cam.now""")
r("cam.now + (far - cam.now)*Math.min(1, 4*dt);", "cam.now + (soft - cam.now)*Math.min(1, 4*dt);")
r("window.__game = {VIL,", "window.__game = {VIL, Q, judge, setQuality, watchGate,")
# ---- Howard's menu: pick a lesson, or leave (same as lessons.gd)
r('<section id="shop"', '<section id="lessons" aria-label="Howard\'s lessons"><header><h2>Howard</h2><span id="lessonHint"></span></header><p id="lessonText" aria-live="polite"></p><div id="lessonRow"></div></section>\n<section id="shop"')
r('#shopTabs{display:grid;', """#lessons{position:fixed;left:50%;bottom:calc(env(safe-area-inset-bottom) + 16px);transform:translateX(-50%);z-index:3;display:none;width:min(700px,calc(100vw - 24px));padding:14px 16px;border-radius:16px;border:2px solid var(--line);background:rgba(244,249,252,.93);box-shadow:0 0 18px rgba(79,214,255,.5)}
#lessons.show{display:block;animation:cardIn .15s ease-out}#lessons header{display:flex;align-items:baseline;gap:10px;margin-bottom:6px}#lessons h2{font-size:20px;line-height:1.2;margin:0;font-weight:600;flex:1}#lessonHint{font-size:14px}
#lessonText{margin:0 0 12px;font-size:17px;line-height:1.4;min-height:4.2em}#lessonRow{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}#lessonRow button{min-height:44px;border-radius:10px;border:1px solid var(--line);background:#fff;color:inherit;font-weight:600}#lessonRow button[aria-pressed=true]{background:#bff0ff;border-width:2px}
@media (max-width:560px){#lessonRow{grid-template-columns:1fr 1fr}#lessonText{font-size:16px;min-height:5.6em}}.battle #lessons{display:none!important}
body:has(#lessons.show) :is(#help,#stick,#btns){display:none!important}
#shopTabs{display:grid;""")
cut("  talk(to){ const d = this.def;", "    this.look = to; this.wait", "  talk(to){ this.talkLeft = this.def.lessons ? 0 : 2.2;\n")
r(" lines: n.lines && n.lines.map(l => n.name + ': ' + l), touch: n.name + ': ' + n.touch}", "}")
r("orbsTaken:[], gold:0, tips:0, inBattle:false}", "orbsTaken:[], gold:0, heard:[], inBattle:false}"); r("orbsTaken:[], gold:0, tips:0});", "orbsTaken:[], gold:0, heard:[]}); toggleLessons(false);")
r(" G_.tips = Math.max(0, d.tips|0);", " G_.heard = [...new Set(Array.isArray(d.heard) ? d.heard : [0,1,2].slice(0, d.tips|0))];      // older saves only counted them")
r("tips:G_.tips,", "heard:G_.heard,"); r("TIPS_NEEDED = 2;                   // gold for one XP orb; how many of Howard's tips", "LESSONS_NEEDED = 2;                // gold for one XP orb; how many of Howard's lessons")
r("const TIP_TIME = 8; let warned = 0;", "let warned = 0;"); r("until you have heard two of his tips;", "until you have heard two of his lessons;")
r("G_.tips < TIPS_NEEDED", "G_.heard.length < LESSONS_NEEDED"); r(" g.said = G_.tips;", "")
cut("function heardTip(n){", "let goer = null,", """const lessonsOpen = () => $('lessons').classList.contains('show'); let teacher = null, lesson = -1;
function toggleLessons(open, who){
  if (open){ teacher = who; lesson = -1; toggleShop(false); toggleMenu(false); toggleInv(false); toggleBox(false); toggleBench(false); showLessons(); }
  $('lessons').classList.toggle('show', open);
}
function showLessons(){
  const all = teacher.def.lessons, now = all[lesson], more = LESSONS_NEEDED - G_.heard.length;
  $('lessonText').textContent = !now ? 'What would you like to learn?' : now.touch && document.body.classList.contains('touch') ? now.touch : now.text;
  $('lessonHint').textContent = more > 0 ? `Hear ${more} more to open the path` : '';
  $('lessonRow').replaceChildren(...all.map((l, i) => {
    const b = mk('button', '', l.title + (G_.heard.includes(i) ? ' \\u2713' : '')); b.setAttribute('aria-pressed', i === lesson);
    b.addEventListener('click', e => { pickLesson(i); refocus(e, '#lessonRow button', i); }); return b;
  }), (() => { const b = mk('button', '', 'Leave'); b.addEventListener('click', () => { toggleLessons(false); cv.focus({preventScroll:true}); }); return b; })());
}
function pickLesson(i){
  const was = gateShut(); lesson = i; teacher.talk(player); if (!G_.heard.includes(i)){ G_.heard.push(i); saveGame(); }
  if (was && !gateShut()){ teacher.def.route = [teacher.post]; toast('The path is open!'); }      // he steps aside once you leave the menu
  showLessons();
}
function watchLessons(){                                   // he waits and looks at you; walk away and the menu closes
  if (!lessonsOpen()) return; if (doorRun || player.root.position.distanceTo(teacher.root.position) > 2.6){ toggleLessons(false); return; }
  teacher.look = player; teacher.wait = Math.max(teacher.wait, .5);
}
""")
r("if (warned > 0 || g.talkLeft > 0) return; warned = 4;", "if (warned > 0 || g.talkLeft > 0 || lessonsOpen()) return; warned = 4;")
r("function talk(){ if (!talkTo) return false; talkTo.talk(player);", "function talk(){ if (!talkTo) return false; if (talkTo.def.lessons){ toggleLessons(!lessonsOpen(), talkTo); if (!lessonsOpen()) return true; } talkTo.talk(player);")
r("!!talkTo && talkTo.talkLeft <= 0);", "!!talkTo && (talkTo.talkLeft <= 0 || !!talkTo.def.lessons) && !lessonsOpen());")
r("!!sayer && sayer.talkLeft > 0);\n", """!!sayer && sayer.talkLeft > 0);
  if (talkTo?.def.lessons && sayer === talkTo && talkTo.talkLeft > 0) $('talk').style.transform = $('say').style.transform.replace('calc(-100% - 8px)', '-2px');      // a teacher can be asked while he speaks: the prompt sits under his words
""")
r("talkTo = null; findDoor(); findSeat();", "talkTo = null; watchLessons(); findDoor(); findSeat();")
r("toggleShop(false); toggleMenu(false); toggleInv(false); toggleBox(false); toggleBench(false);\n", "toggleLessons(false); toggleShop(false); toggleMenu(false); toggleInv(false); toggleBox(false); toggleBench(false);\n")
r("toggleBench(false); toggleShop(false); }\n", "toggleBench(false); toggleShop(false); toggleLessons(false); }\n")
r("{ if (open) toggleShop(false);      // the drop-down", "{ if (open){ toggleShop(false); toggleLessons(false); }      // the drop-down"); r("  if (open) toggleShop(false);\n", "  if (open){ toggleShop(false); toggleLessons(false); }\n", 3)
r("  if (open){ toggleMenu(false); toggleInv(false); toggleBox(false); toggleBench(false); showShop(); }", "  if (open){ toggleLessons(false); toggleMenu(false); toggleInv(false); toggleBox(false); toggleBench(false); showShop(); }")
r("window.__game = {VIL,", "window.__game = {VIL, lessonsOpen, toggleLessons,")
# a tap opens a window as the finger lands; lifting it must not press whatever has appeared underneath (Leave, on a phone)
r("const tapBtn = (id, fn) =>", """const windowAt = e => e.target.closest?.('#lessons,#shop,#inv,#box,#bench,#menuL') || null; let pressedIn = null;
addEventListener('pointerdown', e => { pressedIn = windowAt(e); }, true);
addEventListener('click', e => { const at = windowAt(e); if (e.detail && at && at !== pressedIn){ e.preventDefault(); e.stopPropagation(); } }, true);
const tapBtn = (id, fn) =>""")
# ---- battle screens (arenas in layout.py): a small stage of its own for each kind of place, and nothing else is drawn. Any number of gates.
r("const STAGE = new THREE.Vector3(0, .05, 0)", "const STAGE = new THREE.Vector3(0, 0, -300)")
r("// only draw what matters: grass close by,", """const arenas = [];
function buildArenas(gltf){
  const kit = gltf.scene, mats = {}, up = new THREE.Vector3(0, 1, 0), M = new THREE.Matrix4(), T = new THREE.Matrix4();
  scene.getObjectByName('ground').traverse(o => { if (o.isMesh) mats[/turf|cobble|dirt/i.exec(o.material.name)?.[0].toLowerCase()] = o.material; });
  for (const a of VIL.arenas){
    const g = new THREE.Group(); g.position.copy(STAGE); g.visible = false; g.from = a.from; g.name = a.name; arenas.push(g); scene.add(g);
    for (const [k, x, z, hx, hz, y, tile] of a.floor){
      const geo = new THREE.PlaneGeometry(hx*2, hz*2).rotateX(-Math.PI/2).translate(x, y, z), p = geo.attributes.position, uv = geo.attributes.uv; if (tile) for (let i = 0; i < 4; i++) uv.setXY(i, p.getX(i)/tile, p.getZ(i)/tile);
      if (mats[k].vertexColors) geo.setAttribute('color', new THREE.BufferAttribute(new Float32Array(16).fill(1), 4));
      const m = new THREE.Mesh(geo, mats[k]); m.receiveShadow = true; m.renderOrder = k === 'dirt' ? 1 : 0; g.add(m);
    }
    for (const [kind, places] of Object.entries(a.put)) kit.getObjectByName(kind).traverse(o => {
      if (!o.isMesh) return; const glow = /Flame|Glass/.test(o.name + o.parent.name), im = new THREE.InstancedMesh(o.geometry, o.material, places.length);
      places.forEach(([x, z, rot, s, sx], i) => im.setMatrixAt(i, M.compose(new THREE.Vector3(x, 0, z), new THREE.Quaternion().setFromAxisAngle(up, rot*Math.PI/180), new THREE.Vector3(s*sx, s, s)).multiply(T.copy(o.matrixWorld))));
      im.castShadow = !glow && !kind.startsWith('grass'); im.receiveShadow = !glow; im.computeBoundingSphere(); g.add(im);
    });
    for (const l of a.put.streetlight || []){ const h = new THREE.Sprite(haloMat); h.position.set(l[0], 3.64, l[1]); h.scale.setScalar(1.7); g.add(h); }
  }
}
// five lights shared by all lamps: they sit in the five nearest (every light costs time, wherever it stands)
let haloMat = null; const lampLights = [];
function lightLamps(){
  const near = VIL.lamps.map(l => [Math.hypot(l[0]-camera.position.x, l[2]-camera.position.z), l]).sort((a, b) => a[0]-b[0]).slice(0, lampLights.length).map(q => q[1]);
  const free = lampLights.filter(p => !near.includes(p.lamp)); for (const l of near) if (!lampLights.some(p => p.lamp === l)){ const p = free.pop(); p.lamp = l; p.position.fromArray(l); }
}
// only draw what matters: grass close by,""")
r("  for (const l of VIL.lamps){\n    const p = new THREE.PointLight(srgb(1, .84, .62), 26, 14, 1.8); p.position.fromArray(l); const h = new THREE.Sprite(halo); h.position.copy(p.position); h.scale.setScalar(1.7); scene.add(p, h);\n  }",
  "  haloMat = halo;\n  VIL.lamps.forEach((l, i) => {\n    const h = new THREE.Sprite(halo); h.position.fromArray(l); h.scale.setScalar(1.7); scene.add(h);\n    if (i < 5){ const p = new THREE.PointLight(srgb(1, .84, .62), 26, 14, 1.8); p.position.fromArray(l); p.lamp = l; lampLights.push(p); scene.add(p); }\n  });")
r("  if (B) return;\n  camera.updateMatrixWorld();", "  if (B) return; lightLamps();\n  camera.updateMatrixWorld();")
r("buildVillage(kit); placeExit(exit);", "buildVillage(kit); buildArenas(kit); placeExit(exit);")
cut("function setStageVisible(on){", "async function startBattle(", """let stash = [];
function setStageVisible(on, x){ // during a battle only its own small screen and the fighters are drawn
  for (const a of arenas) a.visible = false;
  if (on){ for (const o of stash) o.visible = true; stash = []; return; }
  const show = arenas.filter(a => x >= a.from).at(-1), keep = new Set([show, sun, sun.target, hemi, ...everyone().map(f => f.node)]); show.visible = true;
  stash = scene.children.filter(o => o.visible && !keep.has(o)); for (const o of stash) o.visible = false;
}
""")
r("setStageVisible(false); for", "setStageVisible(false, home.x); for")
r("  await fade(0); await wait(.9);\n  let res", "  await wait(.15); await fade(0); await wait(.9);\n  let res")
r(", LESSONS_NEEDED = 2;                // gold for one XP orb; how many of Howard's lessons you must hear before he lets you onto the path", ";                                    // gold for one XP orb")
r("let warned = 0;\nconst gatekeeper = () => minis.find(m => m.def.block), gateShut = () => G_.heard.length < LESSONS_NEEDED;", "const gates = () => minis.filter(m => m.def.block), heardOf = g => g.def.lessons.filter(l => G_.heard.includes(l.id)).length, gateShut = g => heardOf(g) < g.def.block.needs;")
r("  const g = gatekeeper(); if (!g) return; g.post = g.post || g.def.route[0]; g.talkLeft = 0; const at = gateShut() ? g.def.block.at : g.post;\n  g.def.route = [at]; g.root.position.set(at[0], 0, at[1]); g.pick();",
  "  for (const g of gates()){ g.warned = 0; g.post = g.post || g.def.route[0]; g.talkLeft = 0; const at = gateShut(g) ? g.def.block.at : g.post; g.def.route = [at]; g.root.position.set(at[0], 0, at[1]); g.pick(); }")
r("more = LESSONS_NEEDED - G_.heard.length;", "more = teacher.def.block.needs - heardOf(teacher);"); r("!now ? 'What would you like to learn?'", "!now ? teacher.def.greet"); r("`Hear ${more} more to open the path`", "`Hear ${more} more ${teacher.def.block.hint}`"); r("G_.heard.includes(i) ? ' ", "G_.heard.includes(l.id) ? ' ")
r("const was = gateShut(); lesson = i; teacher.talk(player); if (!G_.heard.includes(i)){ G_.heard.push(i); saveGame(); }", "const was = gateShut(teacher), id = teacher.def.lessons[i].id; lesson = i; teacher.talk(player); if (!G_.heard.includes(id)){ G_.heard.push(id); saveGame(); }")
r("if (was && !gateShut()){ teacher.def.route = [teacher.post]; toast('The path is open!'); }", "if (was && !gateShut(teacher)){ teacher.def.route = [teacher.post]; toast(teacher.def.block.open); }")
r("let goer = null, goerX = 0, beside = false;                              // who was walking here a moment ago, and where", "let goer = null, goerX = 0;                              // who was walking here a moment ago, and where")
cut("function watchGate(dt){", "function watchPath(){", """function watchGate(dt){
  const p = player.root.position, was = goer === player ? goerX : Infinity;
  for (const g of gates()){
    g.warned -= dt; const {line, bye, hold} = g.def.block, out = line - 1.5, d = p.distanceTo(g.root.position);
    if (!gateShut(g)){ if (was <= out && p.x > out && p.x - was < 1 && d < 6) howardSays(g, 'Howard: ' + bye); continue; }      // on the way out just now, while he is still in view
    const came = !g.beside && d < 2.4; g.beside = d < (g.beside ? 4 : 2.4);      // walked up to him
    if (p.x > line && p.x < INDOORS) p.x = line; else if (!came) continue;
    if (g.warned > 0 || g.talkLeft > 0 || lessonsOpen()) continue; g.warned = 4; howardSays(g, 'Howard: ' + hold);
  }
  goer = player; goerX = p.x;
}
""")
r("window.__game = {VIL,", "window.__game = {VIL, arenas, lampLights, setGate,")
# ---- types: who beats whom, and toys of one type in the party boost each other (same numbers as BEATS and TEAM in game_state.gd)
r("type:'wood', role:'All-rounder'", "type:'owner', role:'All-rounder'"); r("type:'wood', role:'Soldier'", "type:'owner', role:'Soldier'")
r("const typeName = s => MATERIALS[SPECIES[s].type].name;       // the one material it counts as; no effect in battle yet", """// toy owners are no material: no strength, no weakness, no team boost
const OWNER = {name:'Heirloom', color:'#d9a531'}, typeOf = s => MATERIALS[SPECIES[s].type] || OWNER, typeName = s => typeOf(s).name;
// Wood cracks Glass, Glass cuts Paper, Paper wraps up Plush, Plush jams Tin, Tin saws Wood: 25% more damage
const BEATS = {wood:'glass', glass:'paper', paper:'plush', plush:'tin', tin:'wood'}, STRONG = 1.25, beats = (a, b) => BEATS[SPECIES[a].type] === SPECIES[b].type;
// for every other toy of its own type beside it in your party: [stat, share more, stat, share less]
const TEAM = {wood:['def', .15, 'spd', .05], tin:['atk', .15, 'luck', .05], paper:['spd', .3, 'hp', .05], plush:['hp', .15, 'atk', .05], glass:['luck', .5, 'def', .05]}, STAT_NAMES = {hp:'Health', atk:'Attack', def:'Defense', spd:'Speed', luck:'Luck'};
const partyToys = () => G_.party.map(i => G_.toys[i]), mates = t => partyToys().includes(t) ? partyToys().filter(o => SPECIES[o.species].type === SPECIES[t.species].type).length - 1 : 0;
// quirks: what sets one toy of a kind apart from the next. Every toy you own has 2 points more and 2 points less somewhere (t.quirk: points for each of STATS).
// A point is worth 1 (Health: 3) and makes that stat grow 10% faster or slower
const STATS = ['hp','atk','def','spd','luck'], POINT = [3, 1, 1, 1, 1], POINT_GROWTH = .1;
function rollQuirk(species){                                 // no stat goes both ways or drops below 1, and what is low to begin with is less likely to drop
  const q = [0, 0, 0, 0, 0], base = STATS.map(k => SPECIES[species][k]);
  for (let i = 0; i < 2; i++) q[Math.floor(Math.random()*5)]++;
  for (let i = 0; i < 2; i++){
    const odds = base.map((b, k) => q[k] > 0 || b + (q[k] - 1)*POINT[k] < 1 ? 0 : Math.min(b/5, 1)); let r = Math.random()*odds.reduce((a, b) => a + b), k = -1;
    do r -= odds[++k]; while (r >= 0 && k < 4); while (!odds[k]) k--; q[k]--;
  }
  return q;
}
const goodQuirk = q => Array.isArray(q) && q.length === 5 && q.every(Number.isInteger) && q.reduce((a, n) => a + Math.max(n, 0), 0) === 2 && q.reduce((a, n) => a + Math.min(n, 0), 0) === -2;
const ownStats = t => Object.fromEntries(STATS.map((k, i) => { const s = SPECIES[t.species], n = t.quirk[i]; return [k, Math.max(1, Math.floor(s[k] + n*POINT[i] + s.up[k]*(1 + n*POINT_GROWTH)*(t.level - 1) + 1e-6))]; }));      // before its party changes them
function toyStats(t){ const s = ownStats(t), n = mates(t); if (n > 0){ const [u, more, d, less] = TEAM[SPECIES[t.species].type]; s[u] *= 1 + more*n; s[d] *= 1 - less*n; s.hp = Math.round(s.hp); } return s; }
function teamText(){
  const t = partyToys().find(o => mates(o) > 0); if (!t) return ''; const n = mates(t), [u, more, d, less] = TEAM[SPECIES[t.species].type], pc = v => Math.round(v*n*100) + '%';
  return `${typeName(t.species)} team of ${n + 1}: ${STAT_NAMES[u]} +${pc(more)}, ${STAT_NAMES[d]} -${pc(less)}`;
}""")
r("e.style.setProperty('--c', MATERIALS[SPECIES[s].type].color)", "e.style.setProperty('--c', typeOf(s).color)")
r("{                 // {dmg, big}; dmg 0", "{                 // {dmg, big, strong}; dmg 0")
r("*m.power*(big ? 1.5 : 1)*", "*m.power*(big ? 1.5 : 1)*(strong ? STRONG : 1)*"); r("const big = Math.random() < bigChance(a.stats), atk", "const strong = beats(a.species, t.species), big = Math.random() < bigChance(a.stats), atk"); r("Math.round(d)), big};", "Math.round(d)), big, strong};")
r("const f = statsOf(t.species, t.level).hp; t.hp =", "const f = toyStats(t).hp; t.hp =")
r("f.hp = t.hp >= 1 ? Math.ceil(t.hp) : 0;", "f.stats = toyStats(t); f.hp = t.hp >= 1 ? Math.ceil(t.hp) : 0;")
r("hit.big ? 'Big hit! -' + hit.dmg : '-' + hit.dmg", "(hit.strong ? 'Strong! ' : '') + (hit.big ? 'Big hit! ' : '') + '-' + hit.dmg"); r("hit.big ? '#ff9a4d'", "hit.big || hit.strong ? '#ff9a4d'")
r("B.my[i] ? typeName(B.my[i].species) : ''", "B.my[i] ? typeName(B.my[i].species) + (beats(B.my[i].species, foeUp().species) ? ', strong here' : beats(foeUp().species, B.my[i].species) ? ', weak here' : '') : ''")
r("function statRow(name, species, lv){\n  const s = statsOf(species, lv), d", "function statRow(name, species, lv, s = statsOf(species, lv)){\n  const d"); r("c.append(mk('b', '', s[k])); dl", "c.append(mk('b', '', Math.round(s[k]))); dl")
r("t.species, t.level), b, x);", "t.species, t.level, toyStats(t)), b, x);"); r("statRow('Nutcrackers', 'nutcracker', G_.level));", "statRow('Nutcrackers', 'nutcracker', G_.level), ...(teamText() ? [mk('div', 'nums', teamText())] : []));")
r("window.__game = {VIL,", "window.__game = {toyStats, teamText, beats, VIL,")
# ---- the station grounds: worn earth up to a placeholder box
r("""    for (const [k, x, z, hx, hz, y, tile] of a.floor){
""", """    layFloor(a.floor, mats, g);
""")
cut("      const geo = new THREE.PlaneGeometry(hx*2, hz*2)", "    for (const [kind, places] of Object.entries(a.put))", "")
r("const arenas = [];\n", """const arenas = [];
function layFloor(list, mats, into){                       // flat pieces of ground: [material, x, z, half x, half z, height, metres per tile (0 = one picture)]
  for (const [k, x, z, hx, hz, y, tile] of list){
    const geo = new THREE.PlaneGeometry(hx*2, hz*2).rotateX(-Math.PI/2).translate(x, y, z), p = geo.attributes.position, uv = geo.attributes.uv; if (tile) for (let i = 0; i < 4; i++) uv.setXY(i, p.getX(i)/tile, p.getZ(i)/tile);
    if (mats[k].vertexColors) geo.setAttribute('color', new THREE.BufferAttribute(new Float32Array(16).fill(1), 4));
    const m = new THREE.Mesh(geo, mats[k]); m.receiveShadow = true; m.renderOrder = k === 'dirt' ? 1 : 0; into.add(m);
  }
}
""")
r("  for (const a of VIL.arenas){\n", "  layFloor(VIL.patches, mats, scene);\n  for (const a of VIL.arenas){\n")
# ---- the wood around the village: firs without shadows
r("for (const [kind, places] of Object.entries(VIL.put)){", "for (const [kind, places, bare] of [...Object.entries(VIL.put), ['tree_fir', VIL.ring, true]]){")
r("im.castShadow = !isGrass && !glow; im.receiveShadow = !glow; im.computeBoundingSphere(); im.matrixAutoUpdate", "im.castShadow = !isGrass && !glow && !bare; im.receiveShadow = !glow; im.computeBoundingSphere(); im.matrixAutoUpdate")
# ---- Pine Block Station: a second, small file of pieces, and a platform to walk up on
r("const EXIT = {", "const STK = {url: LOCAL ? 'station_kit.glb' : '/_blob/0'};\nconst EXIT = {")
r("CREATURES, KIT, EXIT]", "CREATURES, KIT, EXIT, STK]"); r("+ 2 + CREATURES.length), loadSave()])", "+ 2 + CREATURES.length), load(STK, CHARS.length + PICKUPS.length + MINIS.length + 3 + CREATURES.length), loadSave()])"); r("beasts, kit, exit])", "beasts, kit, exit, stk])")
r("buildVillage(kit); buildArenas", "for (const c of [...stk.scene.children]) kit.scene.add(c);\n    buildVillage(kit); buildArenas")
r("  const o = Math.min(Math.abs(x), Math.abs(z)); return o < VIL.road", "  for (const q of VIL.raised) if (x < q.x1 && x > q.x0 - q.slope && z > q.z0 && z < q.z1) return q.top*(x < q.x0 ? 1 - (q.x0 - x)/q.slope : 1);      // the platform, and the slope of its steps\n  const o = Math.min(Math.abs(x), Math.abs(z)); return o < VIL.road")
r("im.castShadow = !isGrass && !glow && !bare;", "im.castShadow = !isGrass && !glow && !bare && !/^(track|kerb|platform)$/.test(kind);")
# ---- pieces that stand higher than the ground, and small lamps on a wall
r("([x, z, rot, s, sx], i) => im.setMatrixAt(i, M.compose(new THREE.Vector3(x, 0, z)", "([x, z, rot, s, sx, y = 0], i) => im.setMatrixAt(i, M.compose(new THREE.Vector3(x, y, z)", 2)
r("h.position.fromArray(l); h.scale.setScalar(1.7); scene.add(h);", "h.position.fromArray(l); h.scale.setScalar(l[1] > 3 ? 1.7 : 1.1); scene.add(h);")
r("p.lamp = l; p.position.fromArray(l); }", "p.lamp = l; p.position.fromArray(l); p.intensity = l[1] > 3 ? 26 : 5; }")
# ---- easier on phones (light.js)
r("const arenas = [];\n", open(BS+r'\light.js', encoding='utf-8-sig').read().replace('\r\n', '\n')+"const arenas = [];\n")
r(".then(g => new Nut(g, def))", ".then(g => new Nut(fuse(g), def))")
r("beasts.forEach((g, i) => { MODELS[CREATURES[i].key] = g; }); MODELS.train = {scene: train.scene.clone(true), animations: []};", "const parts = k => { const s = Object.values(SPECIES).find(s => (s.model || '') === k) || SPECIES[k] || {}; return [s.key, s.shot, ...(s.wheels || []), ...(s.wings || []), ...(s.drum || []).map(d => d[0])].filter(Boolean); };\n    for (const g of looks) fuse(g); beasts.forEach((g, i) => { MODELS[CREATURES[i].key] = fuse(g, parts(CREATURES[i].key)); }); MODELS.train = fuse({scene: train.scene.clone(true), animations: []}, parts('train')); plainAll(kit.scene); plainAll(stk.scene);")
r("src.animations.length ? cloneSkinned(src.scene) : src.scene.clone(true)", "cloneSkinned(src.scene)")
r("{ o.castShadow = true; if (o.isSkinnedMesh) o.frustumCulled = false; }", "{ if (o.isSkinnedMesh) o.frustumCulled = false; else o.castShadow = true; }")
r("this.model.traverse(o => { if (o.isMesh) o.castShadow = true; });", "")
r("this.model.traverse(o => { if (o.isMesh){ o.castShadow = true; o.frustumCulled = false; } });", "this.model.traverse(o => { if (o.isMesh){ o.castShadow = !o.isSkinnedMesh; o.frustumCulled = false; } });")
r("  o.root.traverse(m => { if (!m.isMesh) return;\n", "  o.root.traverse(m => { if (!m.isMesh) return; if (m.material === shadeMat){ m.castShadow = m.visible = dark; return; } if (m.geometry.far){ m.castShadow = false; m.geometry = near ? m.geometry.fine : m.geometry.far; return; }\n")
r("function look(o){\n", "function look(o){\n  if (!o.calm_){ o.calm_ = true; const all = o.root.updateMatrixWorld; o.root.updateMatrixWorld = function(f){ if (this.visible) all.call(this, f); }; }      // who isn't in view needs no working out\n")
r("new THREE.PerspectiveCamera(55, 1, 0.08, 170)", "new THREE.PerspectiveCamera(55, 1, 0.08, coarse ? 56 : 170)"); r(", .0085);", ", coarse ? .025 : .0085);      // phones see less far, behind a thicker evening haze"); r("d < (coarse ? 30 : 50)", "d < (coarse ? 26 : 50)")
r("detail(o, d < 13);", "detail(o, d < (coarse && o !== player ? 8 : 13), d < (coarse ? 9 : 13));"); r("function detail(o, near){", "function detail(o, near, dark = near){"); r("if (o.near_ === near) return; o.near_ = near;", "if (o.near_ === near && o.dark_ === dark) return; o.near_ = near; o.dark_ = dark;"); r("  if (B) return; lightLamps();", "  if (B) return; farShapes(); lightLamps();")
r("scene.add(im); if (isGrass) grass.push(im);", "scene.add(im); if (isGrass) grass.push(im); else { simplerFar(im, kind, T.copy(o.matrixWorld).getMaxScaleOnAxis()); trifle(im); }")
r("    kit.getObjectByName(kind).traverse(o => {\n      if (!o.isMesh || leaf", "    const casts = !isGrass && !bare && !/^(track|kerb|platform|mountain|snow|ridge)$/.test(kind), solid = [];\n    kit.getObjectByName(kind).traverse(o => {\n      if (!o.isMesh || leaf")
r("im.castShadow = !isGrass && !glow && !bare && !/^(track|kerb|platform)$/.test(kind); im.receiveShadow", "im.receiveShadow")
r("simplerFar(im, kind, T.copy(o.matrixWorld).getMaxScaleOnAxis()); trifle(im); }\n      }\n    });\n", """simplerFar(im, kind, T.copy(o.matrixWorld).getMaxScaleOnAxis()); trifle(im); }
      }
      if (casts && !glow) solid.push(o);
    });
    if (casts) for (const [g, m] of shadowsOf(solid, kind)) for (const list of Object.values(cells)){
      const im = new THREE.InstancedMesh(g, m, list.length); list.forEach(([x, z, rot, s, sx, y = 0], i) => im.setMatrixAt(i, M.compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromAxisAngle(up, rot*Math.PI/180), new THREE.Vector3(s*sx, s, s))));
      im.castShadow = true; im.computeBoundingSphere(); im.matrixAutoUpdate = false; scene.add(im);
    }
""")
r("t.anisotropy = 8;", "t.anisotropy = coarse ? 2 : 8;"); r("m.roughness = 1; m.envMapIntensity = 0;", "if (m.isMeshStandardMaterial){ m.roughness = 1; m.envMapIntensity = 0; }")
r("if (i < 5){ const p", "if (i < (coarse ? 3 : 5)){ const p")
r("p.intensity = l[1] > 3 ? 26 : 5; }\n", "}\n  const next = Math.min(...VIL.lamps.filter(l => !near.includes(l)).map(l => Math.hypot(l[0]-camera.position.x, l[2]-camera.position.z)));      // the furthest one fades out before its light moves on\n  for (const p of lampLights) p.intensity = (p.lamp[1] > 3 ? 26 : 5)*Math.max(0, Math.min(1, (next - Math.hypot(p.lamp[0]-camera.position.x, p.lamp[2]-camera.position.z))/2.5));\n")
r("renderer.shadowMap.type = THREE.PCFSoftShadowMap;", "renderer.shadowMap.type = coarse ? THREE.PCFShadowMap : THREE.PCFSoftShadowMap;")
r("coarse ? 1.75 : 2", "coarse ? 1.5 : 2", 2)
r("renderer.shadowMap.needsUpdate = !(coarse || Q.level) || !(turn++ & 1);", "renderer.shadowMap.needsUpdate = !(turn++ % (coarse ? 3 : Q.level ? 2 : 1));")
r("Q.before = 0; Q.settled = true; return; }", "Q.before = 0; Q.settled = true; Q.base = took; return; }")
r("  if (Q.settled) return; if (s > .25)", "  if (Q.settled && !Q.base) return; if (s > .25)")
r("if (Q.t >= 2){ judge(Q.t/Q.n);", "if (Q.t >= 2){ if (!Q.settled) judge(Q.t/Q.n); else if (Q.t/Q.n > Math.max(Q.base*1.3, 1/45)){ if (++Q.slow > 2){ Q.settled = false; Q.slow = 0; } } else Q.slow = 0;      // it got much slower later on (a warm phone): look again\n")
r("</style>", "@media (pointer:coarse){:root{--glass:rgba(244,249,252,.9)}*,*::before,*::after{backdrop-filter:none!important;-webkit-backdrop-filter:none!important}}      /* blurring a moving picture costs phones a lot */\n</style>")
r("g.talkLeft = 0; const at = gateShut(g) ? g.def.block.at : g.post;", "g.talkLeft = 0; const at = gateShut(g) ? g.def.block.at : g.post; g.face = (at === g.post ? g.def.block.face ?? g.def.face : g.def.face)*Math.PI/180;")
# ---- keepsakes: sold at the station (shop.js), worn by the nutcrackers. The bag shows two slots, Weapon and Keepsake; tapping one lists what fits it
r("const fullHp = () => statsOf('nutcracker', G_.level).hp;", "const fullHp = () => meStats().hp;")
r("gold:0, heard:[], inBattle:false}", "gold:0, heard:[], keepsakes:[], worn:'', inBattle:false}"); r("gold:G_.gold, heard:G_.heard,", "gold:G_.gold, heard:G_.heard, keepsakes:G_.keepsakes, worn:G_.worn,")
r("  G_.bag = Array.isArray(d.bag) ? d.bag : [];", "  G_.keepsakes = Object.keys(KEEPSAKES).filter(k => Array.isArray(d.keepsakes) && d.keepsakes.includes(k)); G_.worn = G_.keepsakes.includes(d.worn) ? d.worn : '';\n  G_.bag = Array.isArray(d.bag) ? d.bag : [];")
r("gold:0, heard:[]}); toggleLessons(false);", "gold:0, heard:[], keepsakes:[], worn:''}); showItems(); toggleLessons(false);")
r("statRow('Nutcrackers', 'nutcracker', G_.level)", "statRow('Nutcrackers', 'nutcracker', G_.level, meStats())")
r("player.root, null, LEADER_AT); B.me.hp", "player.root, null, LEADER_AT); B.me.stats = meStats(); B.me.hp")
r("if (addToyXP(f.toy, gain))", "if (addToyXP(f.toy, Math.round(gain*(worn().toyXp || 1))))")
r("say('The candy cane tastes good.'); await wait(.7);\n  }\n", """say('The candy cane tastes good.'); await wait(.7);
  }
  const tired = worn().toyHeal ? B.my.filter(f => f.hp > 0 && f.hp < f.stats.hp) : [];
  if (tired.length){
    for (const f of tired){ const n = Math.min(Math.ceil(f.stats.hp*worn().toyHeal), f.stats.hp - f.hp); setHp(f, f.hp + n); popText(f.at.x, f.top, f.at.z, '+' + Math.ceil(n), '#8dffa0'); }
    say('The music box plays for your toys.'); await wait(.7);
  }
""")
cut("function showItems(){", "function useItem(it){", """let bagTab = 0;                                              // 0 = weapons, 1 = keepsakes
function showItems(){
  const mine = items.find(i => i.holder === player);
  $('slots').replaceChildren(...[['Weapon', mine?.name], ['Keepsake', G_.worn]].map(([t, n], i) => {
    const b = mk('button'); b.append(mk('small', '', t), mk('b', n ? '' : 'none', n || 'None')); b.setAttribute('aria-pressed', i === bagTab);
    b.addEventListener('click', e => { bagTab = i; showItems(); refocus(e, '#slots button', i); }); return b;
  }));
  const row = (name, note, on, verbs, who, use, i) => {
    const li = mk('li', on ? 'on' : ''), s = mk('span', '', name), b = mk('button', '', verbs[+on]); s.append(mk('small', '', note)); if (who) s.append(mk('small', '', who));
    b.setAttribute('aria-label', b.textContent + ' ' + name.toLowerCase()); b.addEventListener('click', e => { use(); refocus(e, '#items button', i); }); li.append(s, b); return li;
  };
  $('items').replaceChildren(...(bagTab ? G_.keepsakes.map((n, i) => row(n, KEEPSAKES[n].note, n === G_.worn, ['Wear', 'Take off'], '', () => wear(n), i))
    : items.map((it, i) => row(it.name, WEAPONS[it.name].note, it === mine, ['Equip', 'Unequip'], it.holder && it !== mine ? it.holder.def.name + ' has it' : '', () => useItem(it), i))));
  $('invEmpty').hidden = $('items').children.length > 0; $('invEmpty').textContent = bagTab ? 'No keepsakes yet. The keepsake shop in Minute City sells them.' : 'No weapons yet. The market stall in the village sells them.';
}
""")
r("<h2>Inventory</h2>", "<h2>Bag</h2>"); r('<p id="invEmpty">', '<div id="gear"><canvas id="me" role="img" aria-label="Your nutcracker, with what he holds"></canvas><div id="slots"></div></div><p id="invEmpty">')
r("#items{list-style:none", """#gear{display:grid;grid-template-columns:132px 1fr;gap:10px;margin-bottom:10px}#inv #me{position:static;display:block;width:132px;height:172px;border-radius:12px;border:1px solid var(--line)}#slots{display:grid;gap:8px}
#slots button{min-height:52px;padding:6px 10px;border-radius:10px;border:1px solid var(--line);background:#fff;color:inherit;text-align:left}#slots button[aria-pressed=true]{background:#bff0ff;border-width:2px}
#slots small{display:block;font-size:12px}#slots b{font-weight:600}#slots .none{font-weight:500;opacity:.65}
#inv{max-height:calc(100dvh - 84px);overflow:auto;touch-action:pan-y}#items li.on{background:#d5f4e0}
#items{list-style:none""")
r("toggleShop, orbsLeft,", "toggleShop, toggleInv, meStats, buyKeepsake, wear, KEEPSAKES, orbsLeft,")
# ---- the nutcracker himself in the bag: the same model, drawn on his own (layer 5) into a corner of the big picture and copied out before that is drawn. Costs nothing while the bag is closed
r("let bagTab = 0; ", """const meCam = new THREE.PerspectiveCamera(25.5, 132/172, .5, 12), ME = 5; meCam.layers.set(ME); let meTurn = 0, meAt = 0;      // he turns slowly, so what is on his back shows too
function portrait(){
  if (!$('inv').classList.contains('show')){ meAt = 0; return; }
  if (!player || G_.inBattle || meTurn++ % (coarse ? 3 : 2)) return;
  const pic = $('me'), W = 132, H = 172, pr = renderer.getPixelRatio(), w = Math.floor(W*pr), h = Math.floor(H*pr), p = player.root.position; meAt = meAt || performance.now(); const a = player.heading + .3 + Math.max(0, performance.now() - meAt - 1500)/1000*.55;
  if (pic.width !== w || pic.height !== h){ pic.width = w; pic.height = h; }
  for (const c of chars) c.root.traverse(o => { if (c === player) o.layers.enable(ME); else o.layers.disable(ME); });
  for (const o of scene.children) if (o.isLight) o.layers.enable(ME);
  meCam.position.set(p.x + Math.sin(a)*5, p.y + 1.35, p.z + Math.cos(a)*5); meCam.lookAt(p.x, p.y + 1.0, p.z);
  const sky = scene.background, bright = renderer.toneMappingExposure; scene.background = MEBACK; renderer.toneMappingExposure = bright*1.25; renderer.shadowMap.needsUpdate = false;
  renderer.setScissorTest(true); renderer.setScissor(0, 0, W, H); renderer.setViewport(0, 0, W, H); renderer.render(scene, meCam);
  pic.getContext('2d').drawImage(cv, 0, cv.height - h, w, h, 0, 0, w, h);
  renderer.setScissorTest(false); renderer.setViewport(0, 0, innerWidth, innerHeight); scene.background = sky; renderer.toneMappingExposure = bright;
}
const MEBACK = srgb(.62, .76, .84);
let bagTab = 0; """)
r("cull(); renderer.shadowMap.needsUpdate =", "cull(); portrait(); renderer.shadowMap.needsUpdate =")
r("#inv h2{font-size:17px}}", "#inv h2{font-size:17px}#inv{width:300px;max-height:calc(100dvh - 70px)}}")
# ---- the keepsake shows on all three (keepsakes.py): every one is already in place, so it only has to hang on the right part of him
r("const EXIT = {", "const KEEPS = {url: LOCAL ? 'keepsakes.glb' : '/_blob/b2d2117f27723e17d5e24877b4728574'}, keepModels = {};\nconst EXIT = {")
r("KIT, EXIT, STK]", "KIT, EXIT, STK, KEEPS]"); r("+ 3 + CREATURES.length), loadSave()])", "+ 3 + CREATURES.length), load(KEEPS, CHARS.length + PICKUPS.length + MINIS.length + 4 + CREATURES.length), loadSave()])"); r("beasts, kit, exit, stk])", "beasts, kit, exit, stk, keeps])")
r("plainAll(stk.scene);", "plainAll(stk.scene); plainAll(keeps.scene); for (const o of keeps.scene.children) keepModels[o.name] = o;")
r("  support(x, z, y){ ", """  wear(name){
    if (name === this.worn) return; this.worn = name; this.keep?.removeFromParent(); const m = keepModels[name.replace(' ', '')]; this.keep = m ? m.clone() : null;
    if (m) this.model.getObjectByName(name === 'Old Ribbon' ? 'Head' : 'Spine').add(this.keep);
  }
  support(x, z, y){ """)
r("function showItems(){\n", "function showItems(){\n  for (const c of chars) c.wear(G_.worn);\n")
# ---- the second path out of the station's square, who lives on it, and the two rat soldiers in front of it (Godot: village/orders.gd, village/rat_guard.gd)
r("b = [Math.max(0, Math.min(ex-r, x)), Math.max(-ez+r, Math.min(ez-r, z))];\n  return Math.hypot(a[0]-x, a[1]-z) <= Math.hypot(b[0]-x, b[1]-z) ? a : b;", "b = [Math.max(0, Math.min(ex-r, x)), Math.max(-ez+r, Math.min(ez-r, z))], q = VIL.south, c = [Math.max(q.x0+r, Math.min(q.x1-r, x)), Math.max(0, Math.min(q.z1-r, z))];\n  let best = a, off = Infinity; for (const o of [a, b, c]){ const d = Math.hypot(o[0]-x, o[1]-z); if (d < off){ off = d; best = o; } } return best;")
r("const INDOORS = 100;", "const onSecond = p => p.x > VIL.south.x0 && p.x < VIL.south.x1 && p.z > VIL.south.z0;      // on the second path, the one that leaves the station's square\nconst INDOORS = 100;")
r("setStageVisible(false, home.x);", "setStageVisible(false, onSecond(home) ? VIL.end + 1 : home.x);")      # the second path looks like the first
r("cost:{glass:3, tin:1}, chases:true, xp:6, scale:1, cz:0, walk:.5, hitT:.3, top:.9, shout:'HONK!',\n    drum:[['GooseNeck', [0,1,.12], [0,.8,.62], 1, .2], ['GooseWing_L', [.39,.56,-.82], [1,.75,-.45], 1, .12], ['GooseWing_R', [-.39,.56,-.82], [-1,.75,-.45], 1, .12]]}};", """cost:{glass:3, tin:1}, chases:true, xp:6, scale:1, cz:0, walk:.5, hitT:.3, top:.9, shout:'HONK!',
    drum:[['GooseNeck', [0,1,.12], [0,.8,.62], 1, .2], ['GooseWing_L', [.39,.56,-.82], [1,.75,-.45], 1, .12], ['GooseWing_R', [-.39,.56,-.82], [-1,.75,-.45], 1, .12]]},
  dove: {name:'Paper Dove', type:'paper', role:'Quick messenger', special:'delivery', hp:22, atk:7, def:3, spd:10, luck:5, up:{hp:3.5, atk:1.4, def:.8, spd:1.5, luck:.5},
    rarity:'Common', cost:{paper:2}, xp:3, scale:1, cz:0, walk:.5, hitT:.2, top:.85, hover:.14, shout:'Coo!', pace:2.2,      // its wings swing like the drumsticks do, "pace" times as fast
    drum:[['DoveWing_L', [.91,.41,0], [.95,-.3,0], 1, .7], ['DoveWing_R', [-.91,.41,0], [-.95,-.3,0], 1, .7]]}};""")
r("power:1.1, dizzy:.5, rest:3}};", "power:1.1, dizzy:.5, rest:3},\n  delivery: {name:'Special Delivery', note:'Lands first, never misses', power:1, first:true, sure:true, rest:3}};")
r("(this.roll ? 5 : walk ? 1.6 : .7)", "(this.roll ? 5 : (this.info.pace || 1)*(walk ? 1.6 : .7))")
r("{key:'goose', url: LOCAL", "{key:'dove', url: LOCAL ? 'paper_dove.glb' : '/_blob/c8b9e059f11509093db835bfb232d237'}, {key:'goose', url: LOCAL")
r("worn:'', inBattle:false}", "worn:'', orders:0, soldiers:[], inBattle:false}"); r("keepsakes:[], worn:''}); showItems();", "keepsakes:[], worn:'', orders:0, soldiers:[]}); setGuards(); showItems();")
r("  G_.toys = (Array.isArray(d.toys)", "  G_.orders = Math.max(0, Math.min(2, d.orders|0)); G_.soldiers = [0, 1, 2].filter(i => G_.orders === 2 && Array.isArray(d.soldiers) && d.soldiers.includes(i));\n  G_.toys = (Array.isArray(d.toys)"); r("keepsakes:G_.keepsakes, worn:G_.worn,", "keepsakes:G_.keepsakes, worn:G_.worn, orders:G_.orders, soldiers:G_.soldiers,")
r("const offPath = (x, z) => Math.min(...VIL.trail.map(([a, b]) => Math.hypot(a-x, b-z)));", "const TRAILS = [...VIL.trail, ...VIL.trail2, ...VIL.trail3], offPath = (x, z) => { let d = Infinity; for (const [a, b] of TRAILS) d = Math.min(d, (a-x)**2 + (b-z)**2); return Math.sqrt(d); };")
r("if (x > 28 && offPath(x, z) < most", "if (forToys(x, z) && offPath(x, z) < most")
r("this.calm = Math.max(0, this.calm - dt); let v = 0;", "if (d > 55) return;                                   // nobody can see it: it stands still and costs nothing\n    this.calm = Math.max(0, this.calm - dt); let v = 0;")
cut("function rollWild(){", "// Howard stands in the middle", """// who lives on each path (Station Lane East, Station Lane South, Ridge Line Road), and how many at a time
const PATHS = [{way: VIL.trail, who: ['windup_rat', 'train', 'bear', 'fairy'], n: WILD_TOYS}, {way: VIL.trail2, who: ['dove', 'goose', 'fairy'], n: 5}, {way: VIL.trail3, who: ['dove', 'goose', 'fairy'], n: 6}], RIDGE = VIL.lanes.woods;
const onRidgeRoad = p => p.x > RIDGE[0] && p.x < RIDGE[1] && p.z > RIDGE[2] && p.z < RIDGE[3];
const forToys = (x, z) => z > RIDGE[2] && x < 60 ? x < RIDGE[1] : x > 28 && (x < 70 || z > VIL.orders.clear);      // not into the village, the station's square or the town, nor past the rat soldiers
function rollWild(path = 0){ const draw = PATHS[path].who.flatMap(s => Array(TICKETS[SPECIES[s].rarity] || 0).fill(s)); return draw[Math.floor(Math.random()*draw.length)]; }
function spawnWild(species, level = wildLevel(), party, path = 0){
  const way = PATHS[path].way, wide = path === 1 ? [2.6, 1] : [1, 2.6]; let [x, z] = path ? way[45] : [40, 0];      // the second path runs south, the others along x
  for (let i = 0; i < 300; i++){
    const t = way[Math.floor(Math.random()*way.length)]; x = t[0] + rnd(-1, 1)*wide[0]; z = t[1] + rnd(-1, 1)*wide[1];
    if ((path === 2 || x > 29) && (path !== 1 || z > VIL.orders.clear + 1) && isFree(x, z, .7) && [...chars, ...wilds, ...minis].every(o => Math.hypot(o.root.position.x-x, o.root.position.z-z) > (o === player ? 6 : 2.5))) break;
  }
  const w = new Wild(species, level, x, z, party); w.path = path; wilds.push(w); return w;
}
const been = PATHS.map(() => false);                     // someone has been out on that path since it was last filled
function loadPath(){ PATHS.forEach((_, i) => stockPath(i)); }
function stockPath(path){                                // new toys, drawn by rarity
  been[path] = false;
  for (const w of [...wilds]) if (w.path === path) w.free();
  for (let i = 0; i < PATHS[path].n; i++) spawnWild(rollWild(path), undefined, undefined, path);
}
// The rat soldiers' story. Two of them stand in front of the second path and let nobody by until they get their new orders: a letter
// that Post has for them on the platform. It is from the third one, at the end of the path: nobody passes without a duel, one at a time.
// Each of the two runs to the third when he is beaten; when he is beaten too, they all run away.
// G_.orders: 0 = nobody has the letter yet, 1 = you carry it, 2 = delivered. G_.soldiers: who has been beaten (0, 1, 2).
let guards = [], halts = 0, warned = 0, duel = null, beatenG = null, leaving = false;      // duel = {g, t, wild}: who is about to fight, in how many seconds, and his stand-in once it has begun
class Guard {
  constructor([x, z], i, kind = 'rat'){
    this.def = {name: 'Rat Soldier', up: -.45, route: [[x, z]], line: ''}; this.body = new ToyBody(kind); this.root = this.body.root; this.root.position.set(x, 0, z);
    this.rad = .34; this.i = i; this.heading = this.face = Math.PI; this.wait = this.talkLeft = 0; this.look = null; this.path = [];
  }
  talk(to){ this.look = to; }
  setNear(){}
  animate(){ this.root.rotation.y = this.heading; }
  step(dt){
    const p = this.root.position, to = this.path[0]; let v = 0; this.talkLeft = Math.max(0, this.talkLeft - dt);
    if (this.talkLeft && this.look) this.turnTo(this.look.root.position.x, this.look.root.position.z, 4*dt);
    else if (to){ if (Math.abs(this.turnTo(...to, 10*dt)) < .8) v = this.pace ?? 3.2; if (Math.hypot(to[0]-p.x, to[1]-p.z) < .35) this.path.shift(); }
    else this.turnTo(p.x + Math.sin(this.face), p.z + Math.cos(this.face), MINI_TURN*dt);
    p.x += Math.sin(this.heading)*v*dt; p.z += Math.cos(this.heading)*v*dt; this.body.play(v ? 'Walk' : 'Idle');
  }
}
Guard.prototype.turnTo = Mini.prototype.turnTo;
const RAT = 'Rat Soldier: ', lost = i => G_.soldiers.includes(i), front = () => guards.filter(g => g.i < 2 && !lost(g.i));      // front = the ones who still bar the way
function dismiss(who = guards){ for (const g of who) g.body.free(); minis = minis.filter(m => !who.includes(m)); if (who.includes(sayer)) sayer = null; if (who.includes(talkTo)) talkTo = null; guards = guards.filter(g => !who.includes(g)); }
function setGuards(){ dismiss(); duel = beatenG = null; leaving = false; const o = VIL.orders; if (!lost(2)){ guards = [0, 1, 2].map(i => new Guard(i === 2 || lost(i) ? o.ends[i] : o.rats[i], i)); minis.push(...guards); } }
const halt = () => RAT + VIL.orders.halt[halts++ % 2];
function challenge(g){ duel = {g, t: 1.6}; return RAT + (g.i === 2 ? VIL.orders.last : VIL.orders.duel[G_.soldiers.length]); }      // he says so first; the battle starts a moment later
function guardSays(g, text, time = 3){ g.look = player; g.talkLeft = time; sayer = g; $('say').textContent = text; }
function answer(who){                                    // what somebody says when you talk to them: their part of this story, or their own line
  const o = VIL.orders;
  if (guards.includes(who)){
    if (lost(who.i)) return RAT + o.hide; if (who.i === 2) return challenge(who); if (G_.orders === 0) return halt(); if (G_.orders === 2) return challenge(who);
    G_.orders = 2; saveGame(); toast(o.fight); return RAT + o.read;
  }
  if (who.def.name === o.from && G_.orders < 2){ if (G_.orders === 1) return o.from + ': ' + o.again; G_.orders = 1; saveGame(); toast(o.got); return o.from + ': ' + o.letter; }
  return who.def.line;
}
function watchGuards(dt){
  warned -= dt; if (!guards.length || G_.inBattle) return; const p = player.root.position, o = VIL.orders;
  if (beatenG) runAway();
  if (leaving){ const gone = guards.filter(g => !g.path.length); if (gone.length) dismiss(gone); return; }
  const bar = front(), over = bar.length && p.z > o.line && p.x >= VIL.south.x0 && p.x <= 90; if (over) p.z = o.line;      // (the platform reaches a little further than the fence)
  if (duel){ duel.t -= dt; if (duel.t <= 0){ if (duel.g.root.position.distanceTo(p) < 4) fight(); else duel = null; } return; }
  const quiet = warned <= 0 && guards.every(g => !g.talkLeft);
  if (over){
    const g = bar.sort((a, b) => a.root.position.distanceTo(p) - b.root.position.distanceTo(p))[0];
    if (quiet && g.root.position.distanceTo(p) < 3){ warned = 5; guardSays(g, G_.orders === 0 ? halt() : G_.orders === 1 ? RAT + 'Is that a letter?' : challenge(g)); }
  } else if (!bar.length && quiet && guards[2].root.position.distanceTo(p) < 3.2){ warned = 12; guardSays(guards[2], RAT + o.stop); }
}
function fight(){                                        // a wild rat soldier takes his place for the battle
  const g = duel.g, w = duel.wild = new Wild('rat', wildLevel(), g.root.position.x, g.root.position.z); w.path = 1; w.heading = w.root.rotation.y = g.heading; w.lineUp(); wilds.push(w);
  startBattle(w, false); if (G_.inBattle) g.talkLeft = 0; else { w.free(); duel = null; }      // not if you sat down, or went through a door
}
function duelOver(res, wild){                            // while the screen is still dark
  if (duel?.wild !== wild) return; if (res === 'win'){ G_.soldiers.push(duel.g.i); beatenG = duel.g; } else wild.free(); duel = null; warned = 5;
}
function runAway(){
  const o = VIL.orders, g = beatenG; beatenG = null;
  if (g.i === 2){ guardSays(g, RAT + o.end, 1.8); toast(o.gone); for (const k of guards) k.path = [...k.path.slice(0, -1), VIL.orders.flee[k.i]]; leaving = true; return; }
  guardSays(g, RAT + o.lost[G_.soldiers.length - 1], 2); if (!front().length) toast(o.open); const to = o.ends[g.i], z = g.root.position.z;
  g.path = [...VIL.trail2.filter((q, i) => i % 4 === 0 && q[1] > z + .5 && q[1] < to[1] - 2.5).map(q => [q[0] + (g.i ? .8 : -.8), q[1]]), to];
}
""")
r("B = null; G_.inBattle = false; document.body", "duelOver(res, wild); B = null; G_.inBattle = false; document.body")
r("const x = player.root.position.x;\n", "const x = player.root.position.x;\n  if (onRidgeRoad(player.root.position)) been[2] = true; else if (been[2] && x > 75) stockPath(2);      // across the square, or indoors\n  if (onSecond(player.root.position)) been[1] = true; else if (been[1] && (x < 62 || x > INDOORS)) stockPath(1);      // far enough from the station, or indoors\n")
r("beenOut = true; else if (beenOut && (x < 14 || x > INDOORS)) loadPath();", "been[0] = true; else if (been[0] && (x < 14 || x > INDOORS)) stockPath(0);")
r("watchGate(h); for", "watchGate(h); watchGuards(h); for")
r("$('say').textContent = talkTo.def.line; updateTalk();", "{ const said = talkTo.def.lessons ? talkTo.def.line : answer(talkTo); $('say').textContent = said; if (said !== talkTo.def.line){ talkTo.talkLeft = 5; talkTo.wait = 5.4; } } updateTalk();")
r("showItems(); restock(true); setGate(); showXP(false);", "showItems(); restock(true); setGate(); setGuards(); showXP(false);")
r("toggleShop, toggleInv, meStats,", "toggleShop, toggleInv, onSecond, answer, stockPath, get guards(){ return guards; }, talkNow(m){ talkTo = m; talk(); return $('say').textContent; }, meStats,")
# ---- Post's box and the envelope on his hat (post.py)
r("const EXIT = {", "const POST = {url: LOCAL ? 'post_kit.glb' : '/_blob/d838375431465c316672288465622e02'};\nconst EXIT = {")
r("KIT, EXIT, STK, KEEPS]", "KIT, EXIT, STK, KEEPS, POST]"); r("+ 4 + CREATURES.length), loadSave()])", "+ 4 + CREATURES.length), load(POST, CHARS.length + PICKUPS.length + MINIS.length + 5 + CREATURES.length), loadSave()])"); r("exit, stk, keeps])", "exit, stk, keeps, post])")
r("plainAll(keeps.scene);", "plainAll(keeps.scene); plainAll(post.scene);"); r("for (const c of [...stk.scene.children])", "for (const c of [...stk.scene.children, ...post.scene.children])")
r("    chars = list; found", "    farmSign(kit.scene);\n    for (const m of minis) if (m.def.hat) m.model.getObjectByName(m.def.on ?? 'Head').add(kit.scene.getObjectByName(m.def.hat).clone());      // already in place, so it only has to hang on his head\n    chars = list; found")
# ---- showing new players the way at the station (Godot: village/pointer.gd)
r("#hud{z-index:3}", "#goal{display:none;align-items:center;gap:8px;padding:6px 14px 6px 10px;border:1px solid rgba(79,214,255,.7);border-radius:14px;background:var(--glass);font-size:15px;line-height:1.25;font-weight:600;pointer-events:none}#goal.show{display:flex}#goal svg{flex:none}\nbody:has(#bench.show,#box.show,#shop.show,#inv.show,#lessons.show) #goal{display:none}\n#hud{z-index:3}")
r("function frame(now){\n", """// The letter floats over whoever comes next in the rat soldiers' story, and a small line says what to do, with an arrow
// that points the way. Only around the station, and only until the second path is open.
let mark = null, goalWas = '';
const goalEl = document.createElement('div'); goalEl.id = 'goal'; goalEl.innerHTML = '<svg width="22" height="22" viewBox="-12 -12 24 24" aria-hidden="true"><path d="M0-11 9 9 0 4-9 9Z" fill="#c22a30"/></svg><span role="status"></span>'; $('hud').append(goalEl);
function makeMark(letter){
  mark = letter; mark.visible = false;
  mark.traverse(o => { o.castShadow = false; }); scene.add(mark);
}
const ahead = new THREE.Vector3();
function showGoal(){
  const o = VIL.orders, p = player.root.position, on = G_.orders < 2 && !B && p.x > o.near;
  if (!on){ mark.visible = false; if (goalWas){ goalWas = ''; goalEl.classList.remove('show'); } return; }
  const post = G_.orders === 0, q = post && minis.find(m => m.def.name === o.from).root.position;
  let x = post ? q.x : (o.rats[0][0] + o.rats[1][0])/2, z = post ? q.z : o.rats[0][1];
  mark.visible = Math.hypot(x - p.x, z - p.z) > 2.4;       // close by, the "Talk" card takes over
  mark.position.set(x, (post ? q.y : 0) + 2.05 + Math.sin(clock.value*3)*.07, z); mark.rotation.y = Math.atan2(camera.position.x - x, camera.position.z - z);
  if (!o.goals.length) return;                             // the line is switched off (layout.py)
  const up = p.x > o.steps[0]; if (up !== post){ x = o.steps[0] + (up ? -.9 : .9); z = o.steps[1]; }      // the platform is only reached by its steps
  camera.getWorldDirection(ahead); const dx = x - p.x, dz = z - p.z, turn = Math.round(Math.atan2(dz*ahead.x - dx*ahead.z, dx*ahead.x + dz*ahead.z)*36/Math.PI)*5, now = G_.orders + ' ' + turn;
  if (now === goalWas) return;                             // the page is only touched when something changes
  if (now[0] !== goalWas[0]){ goalEl.lastChild.textContent = o.goals[G_.orders]; goalEl.classList.add('show'); }
  goalWas = now; goalEl.firstChild.style.transform = `rotate(${turn}deg)`;
}
function frame(now){
""")
r("  wasBattle = !!B?.on;\n", "  wasBattle = !!B?.on; showGoal();\n")
r("    chars = list; found", "    makeMark(kit.scene.getObjectByName('rat_letter').clone());\n    chars = list; found")
# ---- music and sound effects (sound.js, notes from music.py) and Post's thank-you
r("const arenas = [];\n", open(BS+r'\sound.js', encoding='utf-8-sig').read().replace('\r\n', '\n').replace('/*NOTES*/', open(r'C:\BlenderAndAI\assets\music.json', encoding='utf-8').read())+"const arenas = [];\n")
r('let last = performance.now();', 'Snd.init(); let last = performance.now();')
r('  wasBattle = !!B?.on; showGoal();', '  wasBattle = !!B?.on; showGoal(); Snd.tick(real);')
r('G_.orders === 2) return challenge(who);', 'G_.orders >= 2) return challenge(who);')
r('Math.min(2, d.orders|0)', 'Math.min(3, d.orders|0)')
r('G_.orders === 2 && Array.isArray(d.soldiers)', 'G_.orders >= 2 && Array.isArray(d.soldiers)')
r("G_.orders = 1; saveGame(); toast(o.got); return o.from + ': ' + o.letter; }", "G_.orders = 1; saveGame(); toast(o.got); Snd.play('item'); return o.from + ': ' + o.letter; }\n  if (who.def.name === o.from && G_.orders === 2){ G_.orders = 3; G_.gold += o.gift; saveGame(); showXP(false); toast(o.gave); Snd.play('gold'); return o.from + ': ' + o.thanks; }      // once")
r('const o = VIL.orders, g = beatenG; beatenG = null;', "const o = VIL.orders, g = beatenG; beatenG = null; Snd.play('flee');")
r('function guardSays(g, text, time = 3){', "function guardSays(g, text, time = 3){ Snd.play('talk');")
r('function howardSays(g, text){ if (player.root.position.distanceTo(g.root.position) < 6){', "function howardSays(g, text){ if (player.root.position.distanceTo(g.root.position) < 6){ Snd.play('talk');")
r('talkTo.talk(player); showBeside(talkTo);', "talkTo.talk(player); Snd.play('talk'); showBeside(talkTo);")
r('const me = player, p = me.root.position; doorRun = true; doorTo = null;', "const me = player, p = me.root.position; doorRun = true; doorTo = null; Snd.play('door');")
r('this.bonkT = 0; this.bonkHit = false; this.chomp(); }', "this.bonkT = 0; this.bonkHit = false; this.chomp(); Snd.play('swing'); }")
r('text = "Bonk!", col = "#ffd140"){\n', 'text = "Bonk!", col = "#ffd140"){\n  if (text === "Bonk!") Snd.play(\'bonk\');\n')
r('items.push(it); showItems(); saveGame(); restock(false); showShop();', "items.push(it); Snd.play('buy'); showItems(); saveGame(); restock(false); showShop();")
r('G_.keepsakes.push(name); showItems();', "G_.keepsakes.push(name); Snd.play('buy'); showItems();")
r('G_.orbsTaken.push(i); addXP(ORB_XP);', "G_.orbsTaken.push(i); Snd.play('buy'); addXP(ORB_XP);")
r('  if (!canBuild(s)) return false;\n', "  if (!canBuild(s)) return false; Snd.play('build');\n")
r('a.guard = a.charged = true; popText(', "a.guard = a.charged = true; Snd.play('brace'); popText(")
r('if (dazed){ await wait(.4); popText(', "if (dazed){ await wait(.4); Snd.play('dizzy'); popText(")
r('  if (m.heal){\n', "  if (m.heal){ Snd.play('heal');\n")
r("say('The candy cane tastes good.');", "Snd.play('heal'); say('The candy cane tastes good.');")
r("say('The music box plays for your toys.');", "Snd.play('heal'); say('The music box plays for your toys.');")
r('  setHp(t, t.hp - hit.dmg);\n', "  setHp(t, t.hp - hit.dmg); Snd.play(!hit.dmg ? 'miss' : hit.big || hit.strong ? 'big' : 'hit');\n")
r('    say(`You won! You got ${gain} XP.`);', "    Snd.finale('win'); say(`You won! You got ${gain} XP.`);")
r('if (paid){ say(', "if (paid){ Snd.play('gold'); say(")
r('for (const s of loot.sheets){ say(', "for (const s of loot.sheets){ Snd.play('item'); say(")
r('for (const u of ups){ say(u);', "for (const u of ups){ Snd.play('level'); say(u);")
r("  } else if (res === 'lose'){\n", "  } else if (res === 'lose'){ Snd.finale('lose');\n")
r('toggleShop, toggleInv, onSecond,', 'toggleShop, toggleInv, Snd, synth, MUS, onSecond,')
r("if (up && !G_.inBattle) toast(", "if (up && !G_.inBattle) Snd.play('level'), toast(")
# ---- title screen and main menu (title.js, credits from credits.py)
cut('#load{position:fixed', '#err{color', '#title{position:fixed;inset:0;z-index:20;color:#fff5dc;background:#16222f;transition:background-color .6s,opacity .35s,visibility .35s}\n#title.loaded{background:linear-gradient(90deg,rgba(8,18,30,.82),rgba(8,18,30,0) 72%)}\nbody:not(.titled) #title{opacity:0;visibility:hidden;pointer-events:none}\n.titled :is(#hud,#xp,#help,#stick,#btns,#card,#talk,#say,#toast){display:none!important}\n#tHome{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;gap:26px;padding:0 0 0 max(8vw,env(safe-area-inset-left))}\n#tHome h1{margin:0;font-size:clamp(72px,13vw,136px);line-height:1;font-weight:600;letter-spacing:-.02em;text-shadow:0 4px 0 #0d1a28,0 10px 34px rgba(0,0,0,.55)}\n#tFoot{width:min(300px,76vw);min-height:220px}\n#bar{height:8px;border-radius:8px;background:rgba(255,245,220,.2);overflow:hidden;margin:8px 0 10px}\n#bar span{display:block;height:100%;width:0;background:#ffcf5c}\n#lt{margin:0;font-size:16px}#title.loaded #bar{display:none}#title.loaded #lt{font-size:22px;font-weight:600;animation:tBlink 1.8s ease-in-out infinite}\n@keyframes tBlink{50%{opacity:.35}}\n#tMenu{display:none;flex-direction:column;gap:12px}\n#title[data-page=menu] #tMenu{display:flex}#title[data-page=menu] #tLoad{display:none}\n#title :is(#tMenu button,.tHead button,#tFull){min-height:54px;padding:10px 24px;border:2px solid var(--line);border-radius:14px;background:rgba(246,252,255,.95);color:var(--deep);font-weight:600;font-size:20px}\n#title .tHead button,#title #tFull{min-height:44px;padding:6px 18px;font-size:16px}\n#title button:focus-visible{outline:4px solid #ffcf5c;outline-offset:2px}\n.tSheet{display:none;position:absolute;inset:max(4vh,env(safe-area-inset-top)) max(4vw,calc(50vw - 440px)) max(4vh,env(safe-area-inset-bottom));flex-direction:column;border-radius:20px;background:#f4f9fc;color:var(--ink);overflow:hidden;box-shadow:0 18px 60px rgba(0,0,0,.45)}\n#title[data-page=files] #tFiles,#title[data-page=sure] #tSure,#title[data-page=quit] #tQuit,#title[data-page=options] #tOptions,#title[data-page=credits] #tCredits{display:flex}\n.tHead{display:flex;align-items:center;justify-content:space-between;padding:14px 22px;border-bottom:1px solid rgba(11,38,51,.15)}.tHead h2{margin:0;font-size:28px;font-weight:600}\n.tBody{overflow-y:auto;touch-action:pan-y;overscroll-behavior:contain;padding:18px 22px 30px;-webkit-overflow-scrolling:touch;user-select:text;-webkit-user-select:text}\n.tRow{display:grid;grid-template-columns:96px 1fr 52px;gap:14px;align-items:center;min-height:52px;font-size:17px;font-weight:600;max-width:520px}.tRow[hidden]{display:none}.tRow input{width:100%;height:32px;accent-color:#149bc8;touch-action:none}.tRow output{text-align:right;font-variant-numeric:tabular-nums}\n#tFull{justify-self:start}\n#title:not([data-page=start],[data-page=menu]) #tFoot{visibility:hidden}.tSheet.low{bottom:auto;top:50%;transform:translateY(-50%);max-height:92vh}#title :is(#tSlots,.tTwo) button{min-height:54px;padding:10px 18px;border:2px solid var(--line);border-radius:14px;background:#fff;color:var(--deep);font-weight:600;font-size:18px}\n#tSlots{display:grid;gap:12px}#title #tSlots button{min-height:84px;text-align:left}#title #tSlots button:disabled{opacity:.55}#tSlots small{display:block;margin-top:2px;font-size:15px;font-weight:500;line-height:1.4;white-space:pre-line}\n.tTwo{display:flex;flex-wrap:wrap;gap:12px;margin-top:18px}.tTwo button{flex:1 1 150px}#title .tTwo #tErase{border-color:#b3121b;color:#b3121b}#tSureT{margin:0;white-space:pre-line}#tQuitT{margin:0;font-size:18px}\n.tBody h3{margin:30px 0 10px;padding-bottom:6px;border-bottom:2px solid var(--line);font-size:22px;font-weight:700;line-height:1.2}.tBody h3:first-child{margin-top:0}\n#tCred section{margin:0 0 14px 18px}#tCred h4{margin:0 0 2px;font-size:16px;font-weight:700}#tCred section p{margin:0 0 0 34px}#tCred a{color:#0b6b8a}\n#tCred details{margin:0 0 12px 18px}#tCred summary{min-height:44px;display:flex;align-items:center;font-weight:700;cursor:pointer}#tCred summary::before{content:"+";width:22px;flex:none;font-size:20px}#tCred details[open] summary::before{content:"\\2212"}#tCred details p{white-space:pre-line;font-size:13px;margin:0 0 0 22px;max-width:70ch}\n#tKeys{display:grid;grid-template-columns:max-content 1fr;gap:8px 20px;margin:0}#tKeys dt{font-weight:700}#tKeys dd{margin:0}\n@media (max-aspect-ratio:1/1){#title.loaded{background:linear-gradient(180deg,rgba(8,18,30,.7),rgba(8,18,30,0) 34%,rgba(8,18,30,0) 56%,rgba(8,18,30,.78))}\n#tHome{align-items:center;justify-content:space-between;padding:calc(env(safe-area-inset-top) + 9vh) 0 calc(env(safe-area-inset-bottom) + 4vh);text-align:center}#tHome h1{font-size:clamp(72px,24vw,120px)}#tFoot{min-height:190px}}\n@media (max-height:460px){#tHome{gap:10px}#tHome h1{font-size:64px}#tFoot{min-height:178px}#title #tMenu button{min-height:46px;padding:6px 12px}#title[data-page=menu] #tMenu{display:grid;grid-template-columns:1fr 1fr}#tMenu button:first-child{grid-column:1/-1}#menu #menuL.show{display:grid;grid-template-columns:1fr 1fr;width:330px}}\n@media (prefers-reduced-motion:reduce){#title.loaded #lt{animation:none}}\n')
cut('<div id="load">', '<canvas' if False else '<div id="hud">' if t.index('<div id="hud">') > t.index('<div id="load">') else '\n', '<div id="title" data-page="start"><div id="tHome"><h1>Title</h1><div id="tFoot"><div id="tLoad"><div id="bar"><span></span></div><p id="lt" role="status">Loading the village…</p></div><nav id="tMenu" aria-label="Main menu"><button data-go="play">Play</button><button data-go="new">New Game</button><button data-go="options">Options</button><button data-go="credits">Credits</button><button data-go="quit">Quit</button></nav></div></div>\n<section id="tFiles" class="tSheet low" aria-labelledby="tFilesH"><div class="tHead"><h2 id="tFilesH">Pick a file</h2><button data-go="menu">Back</button></div><div class="tBody" id="tSlots"></div></section>\n<section id="tSure" class="tSheet low" aria-labelledby="tSureH"><div class="tHead"><h2 id="tSureH"></h2></div><div class="tBody"><p id="tSureT"></p><p><b>Are you sure? This save will be deleted for good.</b></p><div class="tTwo"><button data-go="files">Keep it</button><button id="tErase">Erase and start</button></div></div></section>\n<section id="tQuit" class="tSheet low" aria-label="Quit"><div class="tHead"><h2>See you soon!</h2><button data-go="menu">Back</button></div><div class="tBody"><p id="tQuitT" role="status"></p></div></section>\n<section id="tOptions" class="tSheet" aria-label="Options"><div class="tHead"><h2>Options</h2><button data-go="menu">Back</button></div><div class="tBody"><label class="tRow">Music<input id="tMusic" type="range" min="0" max="100" step="5"><output></output></label><label class="tRow">Sounds<input id="tSounds" type="range" min="0" max="100" step="5"><output></output></label><div class="tRow"><span>Full screen</span><button id="tFull">Off</button></div><h3 style="margin-top:22px">Controls</h3><dl id="tKeys"></dl></div></section>\n<section id="tCredits" class="tSheet" aria-label="Credits"><div class="tHead"><h2>Credits</h2><button data-go="menu">Back</button></div><div class="tBody"><div id="tCred"></div></div></section></div>')
r("const arenas = [];\n", open(BS+r'\title.js', encoding='utf-8-sig').read().replace('\r\n', '\n').replace('/*CREDITS*/', _j.dumps(_j.load(open(r'C:\BlenderAndAI\assets\credits.json', encoding='utf-8')), ensure_ascii=False, separators=(',', ':')))+"const arenas = [];\n")
r('Snd.init(); let last', 'Snd.init(); Title.init(); let last')
r('real = Math.min(0.05, took); last = now;', 'real = Math.min(0.05, took); last = now; if (Title.still){ Snd.tick(real); return; }')
r('if (B?.on) battleCamera(); else { if (wasBattle)', 'if (Title.on) Title.camera(real); else if (B?.on) battleCamera(); else { if (wasBattle)')
r('const inp = readInput(), n = ', 'const inp = Title.on ? NEUTRAL : readInput(), n = ')
r("$('load').style.opacity = 0; setTimeout(() => $('load').remove(), 450);", 'Title.ready(s && !s.titled, s?.file > 0 ? s.file : 0);')
r('snapshot?.(() => ({active,', 'snapshot?.(() => ({active, titled:Title.on, file:Save.file,')
r('toggleShop, toggleInv, Snd,', 'toggleShop, toggleInv, Title, Snd,')
r('#toysB,#benchB,#box .x,', '#mainB,#toysB,#benchB,#box .x,')
r('o.root.visible = d < (coarse ? 26 : 50) && view.intersectsSphere(ball);', 'o.root.visible = d < (coarse ? 26 : 50) && view.intersectsSphere(ball) && !Title.on;      // nobody about on the title screen')
r('Space+Grotesk:wght@500;600&', 'Space+Grotesk:wght@500;600;700&')
# ---- three save files; the first is the save from before there were more
r('<button id="reset">Start over</button>', ''); r("$('reset').addEventListener('click', startOver);\n", ''); r("  $('reset').textContent = sure ? 'Erase everything? Tap again' : 'Start over';\n", ''); cut('#reset{', '\n'); r('let sure = false, apart = -1;', 'let apart = -1;'); r('sure = false; apart = -1; showBox();', 'apart = -1; showBox();')
cut("const Save = {doc:null", "const timeLimit", "const Save = {ok:false, files:[null, null, null], file:-1, write:null, todo:new Set(), run:null, bad:false};      // files = the saves as text; file = the one being played, -1 = none yet\n")
cut("      const doc = db.doc('data/users/'", "  } catch (e){ console.warn('save not available', e); }", """      const docs = ['save', 'save2', 'save3'].map(n => db.doc('data/users/' + id + '/' + n)), snaps = await timeLimit(Promise.all(docs.map(d => d.get())), 10000);
      if (snaps.some(s => !s.exists && s.metadata?.fromCache)) throw new Error('not reached');
      Save.files = snaps.map(s => s.exists ? s.data().json : null); Save.write = (n, json) => docs[n].set({json}); Save.ok = true;
      return;
    }
    const keys = ['nutcracker-rpg', 'nutcracker-rpg-2', 'nutcracker-rpg-3'];
    Save.files = keys.map(k => localStorage.getItem(k)); Save.write = (n, json) => localStorage.setItem(keys[n], json); Save.ok = true;
""")
cut("async function saveGame(){", "function addXP(n){", """function saveGame(){
  if (!Save.ok || Save.file < 0) return;
  Save.files[Save.file] = JSON.stringify({level:G_.level, xp:G_.xp, toys:G_.toys.map(t => ({species:t.species, level:t.level, xp:t.xp, quirk:t.quirk})), party:G_.party, scrap:G_.scrap, sheets:G_.sheets, beaten:G_.beaten, orbsTaken:G_.orbsTaken, gold:G_.gold, heard:G_.heard, keepsakes:G_.keepsakes, worn:G_.worn, orders:G_.orders, soldiers:G_.soldiers,
    bag:items.map(i => ({name:i.name, holder:i.holder ? chars.indexOf(i.holder) : -1}))});
  Save.todo.add(Save.file); Save.run ||= writeSaves();
}
async function writeSaves(){                                   // one at a time, always the newest text of each file
  await null;
  while (Save.todo.size){ const [n] = Save.todo; Save.todo.delete(n); try { await Save.write(n, Save.files[n]); Save.bad = false; } catch (e){ Save.bad = true; console.warn('save failed', e); } }
  Save.run = null;
}
function fileInfo(json){                                       // what the main menu says about a save file
  let d; try { d = JSON.parse(json); } catch {} if (!d || typeof d !== 'object') return {ok:false, text:"This save can't be read"};
  const h = Array.isArray(d.heard) ? d.heard : [], n = d.toys?.length || 0, o = d.orders|0;
  return {ok:true, text:`Level ${Math.max(1, d.level|0)} · ${n} ${n === 1 ? 'toy' : 'toys'} · ${d.gold|0} gold\\n` + (d.soldiers?.length === 3 ? 'All three rat soldiers beaten' : o >= 2 ? 'Dueling the rat soldiers' : o === 1 ? 'Delivering the letter' : h.includes(3) && h.includes(4) ? 'At Pine Block Station' : h.length >= 2 ? 'On Station Lane East' : 'In Pine Block Village')};
}
function placeBag(){                                           // what was in the bag, and in whose hand
  for (const b of G_.bag){
    const it = pickups.find(p => p.name === b.name); if (!it) continue;
    pickups = pickups.filter(o => o !== it); scene.remove(it.wrap); it.wrap.remove(it.model); items.push(it);
    const who = chars[b.holder]; if (who && !items.some(o => o.holder === who)){ it.holder = who; who.hold(it); }
  }
}
""")
cut("async function startOver(){", "// ---- the visible part of a creature", """function openFile(n, anew){                                    // play a save file, or begin a new game in it (which writes over whatever was there)
  for (const it of items){ it.holder?.hold(null); it.holder = null; it.model.removeFromParent(); it.model.quaternion.identity(); it.model.scale.setScalar(1); it.model.position.set(0,0,0); it.wrap.add(it.model); scene.add(it.wrap); pickups.push(it); }
  items.length = 0; Save.file = n; toggleBox(false); toggleInv(false); toggleBench(false); toggleShop(false); toggleLessons(false);
  Object.assign(G_, {level:1, xp:0, toys:[], party:[], bag:[], scrap:{}, sheets:{}, beaten:[], orbsTaken:[], gold:0, heard:[], keepsakes:[], worn:'', orders:0, soldiers:[]});
  if (!anew && Save.files[n]) applySave(JSON.parse(Save.files[n])); else anew = true;
  atStart(); placeBag(); updateWho(); setGuards(); setGate(); restock(true); G_.hp = fullHp(); showXP(false); loadPath(); if (anew) saveGame();
}

""")
cut("    for (const b of G_.bag){                                  // what was in the bag", "    showItems(); restock(true); setGate(); setGuards(); showXP(false);")
r("""    if (!Save.ok) toast("Couldn't reach your save, so progress won't be kept this time");\n""", '')
r("    const s = saved && Array.isArray(saved.chars) ? saved : null;", "    const s = saved && Array.isArray(saved.chars) ? saved : null; atStart();")
r('takeApart, startOver, rollHit', 'takeApart, openFile, fileInfo, rollHit')
# ---- the Tin Cannon, and the third rat soldier who brings it
r("[-.95,-.3,0], 1, .7]]}};", """[-.95,-.3,0], 1, .7]]},
  cannon: {name:'Tin Cannon', type:'tin', role:'Slow and strong', special:'cork', hp:23, atk:7, def:4, spd:2, luck:3, up:{hp:3.8, atk:1.5, def:.8, spd:.4, luck:.3},
    rarity:'Uncommon', cost:{tin:3, wood:1}, xp:6, scale:1, cz:0, walk:.35, hitT:.15, top:.7, wheels:['CannonWheels'], shot:'CannonCork', shout:'Bang!',      // shot = the part that flies at its target
    drum:[['CannonCord', [0,-.66,-.75], [0,-.1,-1], 1, .12]]}};""")
r("power:1, first:true, sure:true, rest:3}};", "power:1, first:true, sure:true, rest:3},\n  cork: {name:'Cork Shot', note:'A big shot from afar', power:1.5, shot:true, rest:3}};      // shot = fired from where it stands")
r("{key:'dove', url: LOCAL", "{key:'cannon', url: LOCAL ? 'tin_cannon.glb' : '/_blob/b6d5b303786a244d2546cb389bb93244'}, {key:'dove', url: LOCAL")
r("face(a, Math.atan2(way.x, way.z)); walkF(a, true);\n    await slide(", "face(a, Math.atan2(way.x, way.z)); if (m.shot) await wait(.3); else { walkF(a, true);\n    await slide(")
r("m.defToo ? .24 : .42); walkF(a, false);\n", "m.defToo ? .24 : .42); walkF(a, false); }\n")
r("    await perform(a, id);\n", "    await perform(a, id); if (m.shot) await shoot(a, t);\n")
r("if (m.all) await wait(.3); else {", "if (m.all || m.shot){ await wait(.3); if (m.shot) face(a, a.mine ? Math.PI/2 : -Math.PI/2); } else {")
r("function land(t, hit, way){", """async function shoot(a, t){                                   // its cork flies at the target; a new one is in the barrel a moment later
  const cork = a.body.root.getObjectByName(SPECIES[a.species].shot), home = cork.position.clone(), to = cork.parent.worldToLocal(t.at.clone().setY(t.top*.5));
  Snd.play('cannon'); await run(.18, k => cork.position.lerpVectors(home, to, k)); cork.position.copy(home); cork.visible = false; wait(.9).then(() => { cork.visible = true; });
}
function land(t, hit, way){""")
r("const g = duel.g, w = duel.wild = new Wild('rat', wildLevel(), g.root.position.x, g.root.position.z);", "const g = duel.g, lv = wildLevel(), w = duel.wild = new Wild('rat', lv, g.root.position.x, g.root.position.z, VIL.orders.brings[g.i].map(species => ({species, level:lv})));")
# toy owners only leave gold, and bring what the map says; the workbench lists what can be found by now
r("BRINGS = {rat:{toys:['windup_rat'], chance:.7}}, ", "")
cut("function rollParty(species, lv){", "class Wild {", ""); r("party = rollParty(species, level)", "party = []")
r("(SPECIES[s].drops || Object.keys(SPECIES[s].cost)).forEach(", "Object.keys(SPECIES[s].cost).forEach("); r("if (SPECIES[s].cost && (first || Math.random() < SHEET_CHANCE)){", "if (first || Math.random() < SHEET_CHANCE){")
r("const loot = takeLoot(B.foes.map(f => f.species)), paid = goldFor(foe.species, foe.level, B.foes.length-1);", "const paid = goldFor(foe.species, foe.level, B.foes.length-1), loot = paid ? {scrap:{}, sheets:[]} : takeLoot(B.foes.map(f => f.species));      // toy owners only leave gold\n   ")
r("    say(`They left some scrap: ${scrapText(loot.scrap)}.`); await wait(1.5);", "    if (!paid){ say(`They left some scrap: ${scrapText(loot.scrap)}.`); await wait(1.5); }")
r("filter(s => SPECIES[s].cost).map((s, i) => {", "filter(s => SPECIES[s].cost && (FIRST.includes(s) || SECOND.includes(s) || sheetsOf(s))).map((s, i) => {")
r("if (this.stuck > 0.4){ this.stuck = 0; this.pick(); }", "if (this.stuck > 0.4){ this.stuck = 0; this.pick(true); }"); r("  pick(){                                  // next point", "  pick(blocked){                           // next point")
# ---- the station's waiting room and the log house's room (station_inside.py, house_inside.py)
r("const EXIT = {", "const WAITING = {url: LOCAL ? 'station_inside.glb' : '/_blob/1c8e74a546bc59cb8f40f3bd91d4f6de'}, HOME = {url: LOCAL ? 'house_inside.glb' : '/_blob/6a13d24b00ac78733c4e4d1088607a85'};\nconst EXIT = {")
r("KIT, EXIT, STK, KEEPS, POST]", "KIT, EXIT, STK, KEEPS, POST, WAITING, HOME]"); r("+ 5 + CREATURES.length), loadSave()])", "+ 5 + CREATURES.length), load(WAITING, CHARS.length + PICKUPS.length + MINIS.length + 6 + CREATURES.length), load(HOME, CHARS.length + PICKUPS.length + MINIS.length + 7 + CREATURES.length), loadSave()])"); r("exit, stk, keeps, post])", "exit, stk, keeps, post, wait_, home_])")
r("plainAll(post.scene);", "plainAll(post.scene); plainAll(wait_.scene); plainAll(home_.scene);"); r("placeExit(exit);", "placeExit(exit); placeInside(wait_, VIL.rooms[0]); placeInside(home_, VIL.rooms[1]);")
# the ticket clerk stands on a step behind the counter; somebody else wanders about the waiting room
r("p.y = roadY(p.x, p.z);\n    if (v) for (const o of [...chars, ...minis]){", "p.y = Math.max(roadY(p.x, p.z), this.def.y ?? 0);\n    if (v) for (const o of [...chars, ...minis]){")
r("way = this.def?.route;\n", "roam = this.def?.roam, way = roam ? null : this.def?.route;\n")
r("      if (Math.max(Math.abs(x), Math.abs(z)) > HALF - 2) continue;", "      if (roam ? x < roam[0] || z < roam[1] || x > roam[2] || z > roam[3] : Math.max(Math.abs(x), Math.abs(z)) > HALF - 2) continue;")
r("    this.tx = p.x; this.tz = p.z;\n  }\n  turnTo(x, z, step){", "    [this.tx, this.tz] = roam ? this.def.route[0] : [p.x, p.z];\n  }\n  turnTo(x, z, step){")
r("else if (this.def.route.length === 1) this.turnTo", "else if (this.def.route.length === 1 && !this.def.roam) this.turnTo")
# ---- Marbles, who owns toys and battles for fun (Godot: village/friends.gd)
r("{url: LOCAL ? 'mini_guide.glb'", "{url: LOCAL ? 'friend.glb' : '/_blob/9c704fa1510a26df7a211041519dd6cc', color:'friend'},\n                {url: LOCAL ? 'gregg.glb' : '/_blob/@gregg@', color:'gregg'},\n                {url: LOCAL ? 'tin.glb' : '/_blob/5bbe7c6d4023d689d58fc947484a413f', color:'tin'},\n                {url: LOCAL ? 'mini_guide.glb'")
r("    for (const g of looks) fuse(g);", "    looks.forEach((g, i) => fuse(g, MINIS[i].color === 'friend' ? ['TossMarble'] : [])); MODELS.friend = looks[MINIS.findIndex(m => m.color === 'friend')];")
r("  train: {name:'Toy Train',", """  friend: {name:'Marbles', type:'owner', role:'Toy collector', special:'lucky_marble', hp:22, atk:6, def:4, spd:6, luck:6, up:{hp:3, atk:1.3, def:.8, spd:1, luck:.4},      // battles for fun: pays gold only the first time
    friendly:true, gold:8, xp:8, scale:6.99, cz:0, walk:.55, hitT:.34, top:1.5, shot:'TossMarble', shotFx:'swing'},
  train: {name:'Toy Train',""")
r("power:1.5, shot:true, rest:3}};", "power:1.5, shot:true, rest:3},\n  lucky_marble: {name:'Lucky Marble', note:'Thrown from afar, never misses', power:1.2, shot:true, sure:true, rest:3}};")
r("Snd.play('cannon'); await run(.18", "Snd.play(SPECIES[a.species].shotFx || 'cannon'); await run(.18")
r("orders:0, soldiers:[], inBattle:false}", "orders:0, soldiers:[], pals:[], inBattle:false}"); r("worn:'', orders:0, soldiers:[]});\n", "worn:'', orders:0, soldiers:[], pals:[]});\n"); r("soldiers:G_.soldiers,", "soldiers:G_.soldiers, pals:G_.pals,")
r("  G_.toys = (Array.isArray(d.toys)", "  G_.pals = (Array.isArray(d.pals) ? d.pals : []).filter(s => SPECIES[s]);\n  G_.toys = (Array.isArray(d.toys)")
r("  say(!SPECIES[wild.species].chases ?", "  say(SPECIES[wild.species].friendly ? `${nm} wants a friendly battle, with ${n} toys!` : !SPECIES[wild.species].chases ?")
r("const paid = goldFor(foe.species, foe.level, B.foes.length-1), loot = paid ?", "const owner = SPECIES[foe.species].type === 'owner', paid = G_.pals.includes(foe.species) ? 0 : goldFor(foe.species, foe.level, B.foes.length-1), loot = owner ?")
r("    if (!paid){ say(`They left some scrap", "    if (!owner){ say(`They left some scrap")
r("say('Your nutcracker toppled over! Time for a rest...');", "say('Your nutcracker toppled over! ' + (friendly ? foe.name + ' helps you up.' : 'Time for a rest...'));")
r("  arrow.visible = false; const wild = B.wild, foe = B.foes.at(-1);", "  arrow.visible = false; const wild = B.wild, foe = B.foes.at(-1), friendly = SPECIES[foe.species].friendly;")
r("  if (res === 'lose'){ G_.hp = fullHp(); home =", "  if (friendly && res !== 'run'){ G_.hp = fullHp(); for (const t of G_.toys) t.hp = toyStats(t).hp; }      // everybody is fixed up, and nobody is sent home\n  else if (res === 'lose'){ G_.hp = fullHp(); home =")
r("  duelOver(res, wild); B = null;", "  duelOver(res, wild); playOver(res, wild); B = null;")
r("  const all = teacher.def.lessons, now = all[lesson], more = teacher.def.block.needs - heardOf(teacher);", "  const all = teacher.def.lessons, now = all[lesson], more = teacher.def.block ? teacher.def.block.needs - heardOf(teacher) : 0, duel = teacher.def.duel; $('lessons').querySelector('h2').textContent = teacher.def.name;")
r("!now ? teacher.def.greet :", "!now ? (duel && (teacher.met || G_.pals.includes(duel.species)) ? teacher.def.again : teacher.def.greet) :")
r("mk('button', '', 'Leave')", "mk('button', '', teacher.def.leave || 'Leave')")
r("function pickLesson(i){\n", "function pickLesson(i){\n  if (teacher.def.lessons[i].duel){ toggleLessons(false); cv.focus({preventScroll:true}); play = {g:teacher, t:1.6}; friendSays(teacher, teacher.def.duel.ready, 1.6); return; }      // a friendly battle instead\n")
r("function watchLessons(){", """// friendly battles: nobody is sent home, nobody is fixed up afterwards, and only the first win pays gold (G_.pals)
let play = null;                                         // {g, t, wild, after}: who is about to play, in how many seconds; the stand-in on the battle screen; what is said once you are back
function friendSays(g, text, time){ Snd.play('talk'); g.look = player; g.talkLeft = time; g.wait = time + .4; sayer = g; $('say').textContent = g.def.name + ': ' + text; }
function watchPlay(dt){
  if (!play || G_.inBattle) return; const g = play.g, d = g.def.duel;
  if (play.after){ friendSays(g, play.after, 5); play = null; return; }
  if ((play.t -= dt) > 0) return; if (g.root.position.distanceTo(player.root.position) > 4){ play = null; return; }      // you walked off
  const lv = wildLevel(), w = play.wild = new Wild(d.species, lv, g.root.position.x, g.root.position.z, d.brings.map(species => ({species, level:lv}))); w.path = 1; w.heading = w.root.rotation.y = g.heading; w.lineUp(); wilds.push(w);
  startBattle(w, false); if (G_.inBattle) g.talkLeft = 0; else { w.free(); play = null; }      // not if you sat down, or went through a door
}
function playOver(res, wild){                            // while the screen is still dark
  if (!play || play.wild !== wild) return; const known = G_.pals.includes(wild.species); play.after = play.g.def.duel[res === 'win' && known ? 'more' : res]; play.g.met = true;
  if (res !== 'win') wild.free(); else if (!known) G_.pals.push(wild.species);
}
function watchLessons(){""")
r("      watchGate(h); watchGuards(h);", "      watchGate(h); watchPlay(h); watchGuards(h);")
# ---- the Block Golem, whose Collapse leaves it in pieces for a round
r("shout:'Bang!',      // shot", "shout:'Bang!',      // shot "); r("[0,-.1,-1], 1, .12]]}};", """[0,-.1,-1], 1, .12]]},
  golem: {name:'Block Golem', type:'wood', role:'Sturdy bruiser', special:'collapse', hp:25, atk:7, def:5, spd:2, luck:3, up:{hp:4.2, atk:1.4, def:1, spd:.4, luck:.3},      // a rare find on the Mountain Pass; Marbles has one, too
    rarity:'Rare', cost:{wood:4, paper:1}, xp:6, scale:1.25, cz:0, walk:.35, hitT:.33, top:1, shout:'A-B-C!'}};""")
r("  lucky_marble: {name:", "  collapse: {name:'Collapse', note:'Huge, then rebuilds a turn', power:2.1, falls:true, hitT:.52, rest:3}, rebuild: {name:'Rebuild', note:'Puts itself back together'},      // falls = in pieces until the end of the next round\n  lucky_marble: {name:")
r("{key:'cannon', url: LOCAL", "{key:'golem', url: LOCAL ? 'block_golem.glb' : '/_blob/d5946a14f2b58abf65dd35e3387d01a3'}, {key:'cannon', url: LOCAL")
r("guard:false, dizzy:0});", "guard:false, dizzy:0, down:0, heap:false});")
r("f.rest[id] = Math.max(0, f.rest[id]-1); }", "f.rest[id] = Math.max(0, f.rest[id]-1); f.down = Math.max(0, f.down-1); }")
r("  const s = SPECIES[f.species].special; if (!readyIn", "  if (f.down) return 'rebuild'; const s = SPECIES[f.species].special; if (!readyIn")
r("this.cur !== this.acts.Defeat) this.fade('Idle')", "this.cur !== this.acts.Defeat && this.cur !== this.acts.Collapse) this.fade('Idle')")
r("if (n === 'Attack' || n === 'Hit') this.move = 'Idle';", "if (n === 'Attack' || n === 'Hit' || n === 'Rebuild') this.move = 'Idle';")
r("  for (const f of everyone()){ endRound(f); fillCard(f); }\n", "  for (const f of everyone()){ endRound(f); fillCard(f); }\n  for (const f of [...B.my, ...B.foes]) if (f.heap && !f.down && f.hp > 0) await rebuild(f);      // back on its feet at the end of the round it had to sit out\n")
r("async function useMove(a, t, id){\n", """async function rebuild(a){                                    // back in one piece, after a round of doing nothing else
  say(`${a.mine ? 'Your ' : ''}${a.name} puts itself back together.`); a.down = 0; a.heap = false; a.body.play('Rebuild'); Snd.play('build'); fillCard(a); await wait(1.3);
}
async function tumble(a){                                     // a pile of blocks tumbles back to its own side, still in pieces
  const from = a.node.position.clone(); await wait(.35);
  await run(.55, k => { a.node.position.lerpVectors(from, a.at, k); a.node.position.y += Math.abs(Math.sin(k*Math.PI*3))*.16*(1 - .6*k); }); a.node.position.copy(a.at); Snd.play('land'); face(a, a.mine ? Math.PI/2 : -Math.PI/2);
}
async function useMove(a, t, id){
  if (id === 'rebuild') return rebuild(a);
""")
r("a.body.play('Attack'); const s = SPECIES[a.species];", "const m = BATTLE_MOVES[id]; a.body.play(m.falls ? 'Collapse' : 'Attack'); if (m.falls) wait(.36).then(() => Snd.play('flee')); const s = SPECIES[a.species];"); r("await wait(s.hitT);\n}", "await wait(m.hitT || s.hitT);\n}")
r("a.charged = false; a.dizzy = 0; fillCard(a);", "a.charged = false; a.dizzy = 0; if (m.falls){ a.heap = true; a.down = 2; } fillCard(a);")
r("-Math.PI/2); } else { walkF(a, true); await slide(a.node, a.at, .36);", "-Math.PI/2); } else if (m.falls) await tumble(a); else { walkF(a, true); await slide(a.node, a.at, .36);")
r("if (t.body) t.body.play(t.hp <= 0 ? 'Defeat' : 'Hit'); else {", "if (t.heap); else if (t.body) t.body.play(t.hp <= 0 ? 'Defeat' : 'Hit'); else {")
r("f.dizzy && 'Dizzy, may miss']", "f.dizzy && 'Dizzy, may miss', f.heap && 'In pieces']")
r("B.my[i]?.hp > 0, B.my[i] ? typeName", "B.my[i]?.hp > 0 && !B.my[i].down, B.my[i]?.down ? 'in pieces' : B.my[i] ? typeName"); r("'toys', B.my.some(f => f.hp > 0));", "'toys', B.my.some(f => f.hp > 0 && !f.down));")
# ---- the Menu in the painted-toy look (Godot: ui_kit.gd toy_board/toy_button and menu.gd; both use the pictures in godot\\icons)
import base64 as _b64, glob as _gl, os as _os
_IC = r'C:\BlenderAndAI\game_versions\v2\godot\icons'+'\\'
_ic = {b: open(_IC+f+'.svg', encoding='utf8').read().replace(' xmlns="http://www.w3.org/2000/svg"', ' aria-hidden="true"').replace('width="48" height="48"', 'width="26" height="26"').replace('#fff5dc', 'currentColor') for b, f in {'bag': 'bag', 'toysB': 'toys', 'benchB': 'bench', 'questsB': 'quests', 'zepB': 'ship', 'saveB': 'save', 'optB': 'options', 'mainB': 'home'}.items()}
_pics = {_os.path.basename(f)[4:-5]: 'data:image/webp;base64,'+_b64.b64encode(open(f, 'rb').read()).decode() for f in sorted(_gl.glob(_IC+'pic_*.webp'))}
r("$('menuL').append(list, side);", "$('menuL').append(list, side); for (const [id, svg] of Object.entries("+_j.dumps(_ic).replace('</', '<\\/')+")) (document.getElementById(id) || [sv, o, b].find(e => e.id === id)).querySelector('svg').outerHTML = svg;")
r('Toys<kbd>T</kbd>', 'Toy Box<kbd>T</kbd>'); r('Craft<kbd>C</kbd>', 'Workbench<kbd>C</kbd>'); r('then build it with Craft.', 'then build it at the Workbench.')
# no name in the corner any more: the Menu shows who you are playing with
r('<button id="who" title="Switch nutcracker (Tab)"><i></i><span id="whoName">Goldfinch</span><small>switch</small></button>', '')
r("$('who').addEventListener('click', () => swap());\n", '')
r("""  $('whoName').innerHTML = player.def.name + '<span class="nc"> nutcracker</span>';\n  document.querySelector('#who i').style.background = player.def.dot;\n""", '')
r("@media (max-width:430px){#who .nc,#who small{display:none}}\n", '')
_a = t.index('#who{display:flex'); _z = t.index('#xp{position:fixed'); t = t[:_a]+t[_z:]
# the grain, the battle buttons' colours, and a block that is chosen with a key goes down too
r("const set = (i, text, act, on, note = '') => {", "const set = (i, text, act, on, note = '', edge = 'var(--wood)') => { bs[i].style.setProperty('--e', edge);")
r(": m.note); });", ": m.note, m.rest ? 'var(--orange)' : 'var(--red)'); });")
r("? ', weak here' : '') : ''); set(3,", "? ', weak here' : '') : '', B.my[i] && typeOf(B.my[i].species).color); set(3,")
r("set(0, 'Fight', 'fight', true);", "set(0, 'Fight', 'fight', true, '', 'var(--red)');")
r("B.my.some(f => f.hp > 0 && !f.down));", "B.my.some(f => f.hp > 0 && !f.down), '', 'var(--blue)');")
r("set(2, 'Run', 'run', true);", "set(2, 'Run', 'run', true, '', 'var(--orange)');")
r("const ok = choose; choose = null; ok(actions[i]); }", "const ok = choose, act = actions[i]; choose = null; $('acts').children[i].animate([{translate:'0 3px', scale:.94}, {translate:'0 3px', scale:.94, offset:.4}, {translate:'0', scale:1}], 220); setTimeout(() => ok(act), 90); }      // time to see the block go down")
# the side board
r("scene.background = sky; renderer.toneMappingExposure = bright;\n}", "scene.background = sky; renderer.toneMappingExposure = bright; return true;\n}")
r("b = mk('button', '', inn ? 'Remove' : 'Add');", "b = mk('button', inn ? 'rem' : 'add', inn ? 'Remove' : 'Add');")
r("b.style.borderBottomColor = d.color;", "b.style.setProperty('--e', d.color); if (['paper', 'glass', 'plush'].includes(m)) b.classList.add('pale');")
r("function toggleMenu(open", "const PICS = "+_j.dumps(_pics)+""";
function menuLine(pic, big, title, note, hp, most, more){
  const d = mk('div', big ? 'mLine big' : 'mLine'), im = mk('img'), w = mk('div'), n = mk('p'), bar = mk('i'); im.src = PICS[pic]; im.alt = '';
  n.append(mk('span', '', note), mk('span', '', `${Math.ceil(hp)} / ${Math.round(most)}`)); bar.style.setProperty('--v', Math.min(1, hp/most)); w.append(mk('b', '', title), n, bar); if (more) w.append(mk('small', '', more)); d.append(im, w); return d;
}
function showSide(){                                            // the nutcracker you play as, and the toys in your party
  const has = [items.find(i => i.holder === player)?.name, G_.worn].filter(Boolean).join(', ');
  $('menuS').replaceChildren(menuLine(player.def.name.toLowerCase().replace(' ', ''), true, player.def.name, `Lv ${G_.level}   Nutcracker`, G_.hp, fullHp(), has || 'Nothing equipped'), mk('h3', '', `Your party   ${G_.party.length} / ${PARTY_MAX}`),
    ...G_.party.map(i => { const t = G_.toys[i]; return menuLine(t.species, false, SPECIES[t.species].name, `Lv ${t.level}   ${typeName(t.species)}`, t.hp, toyStats(t).hp); }));
  if (!G_.party.length) $('menuS').append(mk('p', '', G_.toys.length ? `Pick up to ${PARTY_MAX} toys in the Toy Box.` : 'No toys yet. Beat a wild one, then build it at the Workbench.'));
}
let stillFor = 0;                                               // pictures drawn since the game was paused
const paused = () => Title.over || (!Title.on && ['menuL', 'inv', 'box', 'bench'].some(w => $(w).classList.contains('show')));      // the game stands still while the Menu, the Bag, the Toy Box or the Workbench is open
function toggleMenu(open""")
r("  $('menuL').classList.toggle('show', open);", "  if (open){ showSide(); keys.clear(); } $('menuL').classList.toggle('show', open);")
r("addEventListener('pointerdown', e => { if (!$('menu')", "addEventListener('pointerdown', e => { if (!Title.over && !$('menu')")
r("  if (e.code === 'KeyT') toggleBox();", "  if (paused() && !['KeyT', 'KeyC', 'KeyM', 'KeyI', 'Escape'].includes(e.code) && !($('inv').classList.contains('show') && ['Tab', 'KeyQ'].includes(e.code))) return;\n  if (e.code === 'KeyT') toggleBox();")
r("if (Title.still){ Snd.tick(real); return; } watchSpeed(took);", "if (Title.still){ Snd.tick(real); return; }\n  if (paused()){ Snd.tick(real); Q.t = Q.n = 0; const him = portrait(); if (stillFor++ < 3 || him){ renderer.shadowMap.needsUpdate = stillFor < 4; renderer.render(scene, camera); } return; }      // three pictures, then nothing to draw (but him in the Bag)\n  stillFor = 0; watchSpeed(took);")
r("addEventListener('resize', resize); resize();", "addEventListener('resize', () => { resize(); stillFor = 0; }); resize();")
# Low, Medium and High in Options (Godot: quality.gd). Until somebody picks one, the game finds out by itself.
r("function setQuality(l){ Q.level = l;", """function chooseLooks(n, keep = true){ Q.settled = true; Q.base = Q.before = Q.slow = 0; setQuality([3, 1, 0][n]); stillFor = 0; if (keep) try { localStorage.setItem('nutcracker-graphics', n); } catch {} }
function setQuality(l){ Q.level = l;""")
r("function judge(took){", "try { const n = localStorage.getItem('nutcracker-graphics'); if (['0', '1', '2'].includes(n)) chooseLooks(+n, false); } catch {}\nfunction judge(took){")
r('<div class="tRow"><span>Full screen</span>', '<div class="tRow"><span>Graphics</span><div id="tLooks" role="group" aria-label="Graphics"><button value="0">Low</button><button value="1">Medium</button><button value="2">High</button></div></div><div class="tRow"><span>Full screen</span>')
r("body:not(.titled) #title{", "body:not(.titled,.over) #title{")
r("</style>", """#tLooks{display:flex;gap:8px;grid-column:2/-1}#title #tLooks button{flex:1;min-width:0;min-height:44px;padding:6px 4px;font-size:16px}
:root{--red:#b9261f;--green:#23703a;--blue:#2358b0;--orange:#b56a0c;--wood:#9a5f2c;--ivory:#fff5dc;--rule:#d9c69c;--grain:#3a2413;--grain-pic:url(GRAINPIC)}
/* wooden letter blocks: --e = the painted edges */
:is(#menu button,#inv button,#box button,#bench button,#shop button,#lessons button,#title button,#acts button,#talk,#card):not(#_#_){border:4px solid var(--e);border-radius:9px;--veil:rgba(245,223,180,.5);background:linear-gradient(var(--veil),var(--veil)),var(--grain-pic) var(--gx,0) var(--gy,0) #f5dfb4;color:var(--grain);font-weight:600;--low:color-mix(in srgb,var(--e) 55%,#000);box-shadow:inset 0 1.5px 0 rgba(255,255,255,.5),0 4px 0 var(--low),0 8px 9px rgba(30,15,5,.38);backdrop-filter:none;-webkit-backdrop-filter:none;transform-origin:50% 50%;transition:translate .16s,scale .26s cubic-bezier(.3,2.6,.5,1),box-shadow .12s}
:is(#menu button,#inv button,#box button,#bench button,#shop button,#lessons button,#title button,#acts button,#talk,#card):not(#_#_):nth-of-type(2n){--gx:-110px;--gy:-46px}:is(#menu button,#inv button,#box button,#bench button,#shop button,#lessons button,#title button,#acts button,#talk,#card):not(#_#_):nth-of-type(3n){--gx:-215px;--gy:-83px}:is(#toys,#recipes,#wares,#items) li:nth-child(2n) button:not(#_#_#_){--gx:-60px;--gy:-20px}
:is(#menu button,#inv button,#box button,#bench button,#shop button,#lessons button,#title button,#acts button,#talk,#card):not(#_#_):active:enabled{translate:0 3px;scale:.95;transition-duration:.05s;box-shadow:inset 0 1.5px 0 rgba(255,255,255,.5),0 1px 0 var(--low),0 3px 4px rgba(30,15,5,.38)}:is(#menu button,#inv button,#box button,#bench button,#shop button,#lessons button,#title button,#acts button,#talk,#card):not(#_#_):is([aria-pressed=true],.on){--veil:transparent;background-color:var(--e);color:var(--ivory)}:is(#menu button,#inv button,#box button,#bench button,#shop button,#lessons button,#title button,#acts button,#talk,#card):not(#_#_).on.pale{color:var(--grain)}:is(#menu button,#inv button,#box button,#bench button,#shop button,#lessons button,#title button,#acts button,#talk,#card):not(#_#_):disabled{opacity:.55}
@media (hover:hover){:is(#menu button,#inv button,#box button,#bench button,#shop button,#lessons button,#title button,#acts button,#talk,#card):not(#_#_):enabled:hover:not([aria-pressed=true],.on){background-color:#fdf3df}}:is(#menu button,#inv button,#box button,#bench button,#shop button,#lessons button,#title button,#acts button,#talk,#card):not(#_#_):focus-visible{outline:3px solid #eeb43a;outline-offset:2px}
:is(#menu,#inv,#box,#bench,#shop,#lessons,#title){--e:var(--f)}#menu #menuB,#menu #benchB{--e:var(--green)}#menu #bag{--e:var(--blue)}#menu #toysB{--e:var(--red)}#menu #optB{--e:var(--orange)}#menu #mainB{--e:var(--wood)}
#tSlots button,#recipes .go,#toys .add,#wares button,#tMenu button:nth-child(1){--e:var(--green)}#recipes button:not(.go),#toys .rem{--e:var(--orange)}#toys .apart,#tErase,#tMenu button:nth-child(4){--e:var(--red)}#shopTabs button,#tLooks button,#tMenu button:nth-child(2){--e:var(--blue)}#tMenu button:nth-child(5){--e:var(--wood)}
#menu button:not(#_){display:flex;align-items:center;gap:10px;min-height:46px;padding:5px 10px;white-space:nowrap}#menu button svg{color:var(--e);stroke-width:2}
#menu kbd{font:inherit;font-size:14px;padding:1px 8px;border-radius:6px;background:var(--e);color:var(--ivory)}.touch #menu kbd{display:none}
/* painted boards: --f = the frame */
#title,#menu{--f:var(--orange)}#menu .board,#box,#shop,#cmd{--f:var(--red)}#menu #menuS,#inv{--f:var(--blue)}#bench,#lessons{--f:var(--green)}
:is(.board,#inv,#box,#bench,#shop,#lessons,#cmd,.tSheet):not(#_#_){--pin:radial-gradient(circle at 50% 50%,#eeb43a 0 4px,#8a6420 4.6px 5.2px,transparent 5.8px);border:9px solid transparent;border-radius:18px;color:var(--ink);box-shadow:0 5px 14px rgba(30,15,5,.4);background:var(--pin) left 4px top 4px/12px 12px no-repeat border-box,var(--pin) left 4px bottom 4px/12px 12px no-repeat border-box,var(--pin) right 4px top 4px/12px 12px no-repeat border-box,var(--pin) right 4px bottom 4px/12px 12px no-repeat border-box,linear-gradient(#f6e8c9,#f6e8c9) padding-box,linear-gradient(var(--f),var(--f)) border-box}
#inv #me,.tHead,.tBody h3{border-color:var(--rule)}.tRow{min-height:58px}.tRow input{accent-color:var(--blue)}#toys,#recipes,#wares,#items{gap:9px}:is(#toys,#recipes,#wares,#items) li:not(.on){background:rgba(90,55,20,.09)}#scrap{gap:7px}#tSlots{padding-bottom:4px}#tMenu{gap:15px}
/* the battle screen, and what pops up beside people, doors and stalls */
.fc:not(#_){border:4px solid var(--red);border-radius:12px;background:#f6e8c9;color:var(--ink);box-shadow:0 3px 7px rgba(30,15,5,.35)}#cardsL .fc:not(#_){border-color:var(--blue)}.hb{background:var(--rule)}.hb i{background:#2f9a4c}
@media (max-height:460px){.fh:not(#_){flex-wrap:nowrap}.fcs:not(#_){width:220px}}@media (min-width:601px) and (min-height:461px){.fcs{width:290px}}#acts{gap:10px;padding-bottom:4px}#acts button{--e:var(--wood)}@media (max-width:600px){#cmd:not(#_){padding:6px 8px 8px}#msg:not(#_){font-size:16px;min-height:1.6em;margin-bottom:6px}#acts:not(#_){gap:8px}#acts button:not(#_){min-height:44px;padding:2px 4px;font-size:14px;line-height:1.2}#acts small:not(#_){font-size:11.5px;line-height:1.15}}      /* upright phones: smaller, so more of the battle shows */
#acts kbd,#talk kbd,#card kbd{background:var(--e)!important;color:var(--ivory)!important}
#talk,#card{--e:var(--green)}:is(#talk,#card):not(#_#_){padding:4px 11px;font-size:17px}#talk::after,#card::after{border-color:var(--e);border-width:0 4px 4px 0;bottom:-10px;width:13px;height:13px;margin-left:-7px;background:#f5dfb4}
#say,#toast,#say::after{border-color:var(--wood);background:#f6e8c9;color:var(--grain)}#say:not(#_),#toast:not(#_){border:4px solid var(--wood);border-radius:12px;box-shadow:0 4px 8px rgba(30,15,5,.35)}#say::after{border-width:0 4px 4px 0;bottom:-10px;width:13px;height:13px;margin-left:-7px}
body:has(:is(#box,#bench).show) :is(#help,#stick,#btns),body:has(#inv.show) :is(#help,#stick,#btns>:not(#bSwap)){display:none!important}      /* the game is paused; in the Bag the next nutcracker can still step up */
#menu #menuL{width:auto;padding:0 0 8px;border:0;border-radius:18px;background:none;box-shadow:none;gap:12px;max-height:calc(100dvh - 76px);overflow:auto;overscroll-behavior:contain}#menu #menuL.show{display:flex;flex-direction:row;align-items:flex-start;width:max-content}
#menu .board{display:flex;flex-direction:column;gap:11px;flex:none;width:262px;box-sizing:border-box;padding:12px 13px 14px}
#menu #menuS{width:320px;gap:9px}#menu #menuL button{width:auto;font-size:18px}#menu #menuL{padding-bottom:10px}
#menuS h3{margin:0;padding-top:9px;border-top:3px solid #d9c69c;font-size:16px;font-weight:600;white-space:pre}#menuS>p{margin:0;font-size:15px}
.mLine{display:flex;align-items:center;gap:12px}.mLine img{flex:none;width:52px;height:52px}.mLine.big img{width:84px;height:84px}.mLine>div{flex:1;min-width:0}.mLine b{font-weight:600;font-size:16px}.mLine.big b{font-size:20px}
.mLine p{display:flex;justify-content:space-between;margin:0 0 3px;font-size:13px;white-space:pre;font-variant-numeric:tabular-nums}.mLine i{display:block;height:10px;border-radius:5px;background:linear-gradient(#2f9a4c,#2f9a4c) 0 0/calc(var(--v)*100%) 100% no-repeat #d9c69c}.mLine small{display:block;margin-top:3px;font-size:13px}
@media (max-width:620px){#menu #menuL.show{flex-direction:column}#menu .board,#menu #menuS{width:min(320px,calc(100vw - 24px))}}
@media (max-height:460px) and (min-width:621px){#menu .board{width:220px;padding:8px 9px 11px;gap:9px}#menu #menuL .board button:not(#_){min-height:38px;padding:1px 9px;font-size:16px}#menu #menuS{width:300px}.mLine img{width:40px;height:40px}.mLine.big img{width:56px;height:56px}#menu #menuS{gap:5px}#menuS h3{padding-top:4px;font-size:14px}.mLine b{font-size:14px;line-height:1.2}.mLine.big b{font-size:17px}.mLine p{font-size:12px;margin-bottom:1px;line-height:1.3}.mLine i{height:7px}.mLine small{font-size:12px;margin-top:1px;line-height:1.3}}
@media (max-width:430px){#title #tLooks{gap:5px}#title #tLooks button{font-size:14px;padding:6px 0}}
</style>""")
r("GRAINPIC", 'data:image/webp;base64,'+_b64.b64encode(open(_IC+'grain.webp', 'rb').read()).decode())
# ---- the Bag in two halves (him, and four sections), and a Workbench that lists only the blueprints you have
r('<div id="gear"><canvas id="me" role="img" aria-label="Your nutcracker, with what he holds"></canvas><div id="slots"></div></div><p id="invEmpty">Your bag is empty.</p><ul id="items"></ul></section>',
  '<div id="bagIn"><div id="gear"><canvas id="me" role="img" aria-label="Your nutcracker, with what he holds"></canvas><div id="worn"></div></div><div><div id="slots"></div><div id="bagList"><ul id="items"></ul><p id="invEmpty"></p></div></div></div></section>')
r("</style>", """#inv:not(#_){width:min(660px,calc(100vw - 24px));overflow:hidden auto}#bagIn{display:grid;grid-template-columns:168px 1fr;gap:16px}#gear:not(#_){display:block;margin:0}#inv #me:not(#_){width:168px;height:219px}
#worn{margin-top:8px;font-size:14px;line-height:1.45}#worn b{display:block;font-size:18px;font-weight:600}#worn i{display:block;height:9px;margin:3px 0 6px;border-radius:5px;background:linear-gradient(#2f9a4c,#2f9a4c) 0/calc(var(--v)*100%) 100% no-repeat var(--rule)}#worn p{margin:0}
#slots:not(#_){grid-template-columns:repeat(4,1fr);gap:7px;margin-bottom:12px}#slots button:not(#_#_#_){padding:4px 2px;min-height:44px;text-align:center;font-size:14px}
#bagList{height:346px;overflow:hidden auto;touch-action:pan-y;padding-bottom:4px}#items li{min-height:56px}#items li>span{flex:1}#items img,#recipes img{width:46px;height:46px;object-fit:contain;flex:none}#items em{font-style:normal;font-size:13px;font-weight:600;opacity:.65}#items em.ok{color:var(--green);opacity:1}
#items u{width:24px;height:24px;border-radius:6px;border:2px solid rgba(30,15,5,.35);flex:none}#items strong{font-size:20px;padding-right:8px}#invEmpty:not(:empty){margin:8px 4px 0;font-size:14px}
@media (max-width:600px){#recipes li:has(button+button) .st:not(#_){flex:1 1 calc(100% - 60px)}#bagIn{grid-template-columns:1fr;gap:12px}#gear:not(#_){display:flex;gap:14px;align-items:center}#inv #me:not(#_){width:110px;height:143px}#worn{flex:1;margin:0}#slots:not(#_){gap:5px}#slots button:not(#_#_#_){font-size:12.5px;border-width:3px}#bagList{height:min(312px,calc(100dvh - 400px))}}
@media (max-height:460px){#inv:not(#_){top:calc(env(safe-area-inset-top) + 8px);left:50%;transform:translateX(-50%);max-height:calc(100dvh - 16px);width:min(620px,calc(100vw - 24px))}#inv #me:not(#_){width:84px;height:109px}#bagIn{grid-template-columns:150px 1fr}#worn{font-size:12.5px;line-height:1.4;margin-top:4px}#bagList{height:calc(100dvh - 162px)}#slots:not(#_){margin-bottom:9px}#slots button:not(#_#_#_){font-size:13px}}
</style>""")
r("let bagTab = 0;                                              // 0 = weapons, 1 = keepsakes", "let bagTab = 0; const BAG = ['Weapons', 'Keepsakes', 'Blueprints', 'Materials'];")
_i = t.index("  $('slots').replaceChildren("); _j2 = t.index("  const row = (name, note, on", _i); t = t[:_i]+"""  if (!$('inv').classList.contains('show')) return;
  const bar = mk('i'), name = mk('b', '', player.def.name), most = fullHp(); bar.style.setProperty('--v', Math.min(1, G_.hp/most));
  $('worn').replaceChildren(name, mk('p', '', `Lv ${G_.level} \u00b7 Health ${Math.ceil(G_.hp)} / ${most}`), bar, mk('p', '', 'Weapon: ' + (mine?.name || 'None')), mk('p', '', 'Keepsake: ' + (G_.worn || 'None')));
  $('slots').replaceChildren(...BAG.map((n, i) => { const b = mk('button', '', n); b.setAttribute('aria-pressed', i === bagTab); b.addEventListener('click', e => { bagTab = i; showItems(); $('bagList').scrollTop = 0; refocus(e, '#slots button', i); }); return b; }));
"""+t[_j2:]
_i = t.index("  $('items').replaceChildren(...(bagTab ?"); _j2 = t.index("\n}", _i); t = t[:_i]+"""  const plan = s => {                                          // a blueprint: the toy, what it takes, and whether you have that
    const o = SPECIES[s], li = mk('li'), im = mk('img'), w = mk('span', '', `${o.name}  x${sheetsOf(s)}`), ok = canBuild(s); im.src = PICS[s]; im.alt = '';
    w.append(mk('small', '', 'Needs ' + Object.keys(o.cost).map(m => `${MATERIALS[m].name} ${have(m)}/${o.cost[m]}`).join(', '))); li.append(im, w, mk('em', ok ? 'ok' : '', ok ? 'Ready to build' : 'Need more')); return li;
  }, pile = m => { const li = mk('li'), dot = mk('u'); dot.style.background = MATERIALS[m].color; li.append(dot, mk('span', '', MATERIALS[m].name), mk('strong', '', have(m))); return li; };
  $('items').replaceChildren(...[() => items.map((it, i) => row(it.name, WEAPONS[it.name].note, it === mine, ['Equip', 'Unequip'], it.holder && it !== mine ? it.holder.def.name + ' has it' : '', () => useItem(it), i)),
    () => G_.keepsakes.map((n, i) => row(n, KEEPSAKES[n].note, n === G_.worn, ['Wear', 'Take off'], '', () => wear(n), i)),
    () => Object.keys(SPECIES).filter(s => sheetsOf(s) > 0).map(plan), () => Object.keys(MATERIALS).map(pile)][bagTab]());
  $('invEmpty').textContent = $('items').children.length ? ['', '', 'Build toys at the Workbench.', 'Trade and build at the Workbench.'][bagTab]
    : ['No weapons yet. The market stall in the village sells them.', 'No keepsakes yet. The keepsake shop in Minute City sells them.', 'No blueprints yet. Beat a wild toy to get its blueprint.'][bagTab];"""+t[_j2:]
r("  $('inv').classList.toggle('show', open); $('bag')", "  $('inv').classList.toggle('show', open); if (open) showItems(); $('bag')")
r("filter(s => SPECIES[s].cost && (FIRST.includes(s) || SECOND.includes(s) || sheetsOf(s))).map((s, i) => {", "filter(s => sheetsOf(s) > 0).map((s, i) => {")
r("sheetsOf(s) || G_.beaten.includes(s) ? `Instructions: ${sheetsOf(s)}` : 'Beat one to find its instructions')); li.append(d);", "`Blueprints: ${sheetsOf(s)}`)); const im = mk('img'); im.src = PICS[s]; im.alt = ''; li.append(im, d);")
r("'Recycle sheet'", "'Recycle one'")
r("function toggleBench(open", "// nothing to build yet\nfunction noPlans(){ if (!$('recipes').children.length) $('recipes').append(mk('p', '', 'No blueprints yet. Beat a wild toy to get its blueprint.')); }\nfunction toggleBench(open")
r("tradeFrom = ''; showBench();\n  $('bench')", "tradeFrom = ''; showBench();\n  $('bench')"); r("b.addEventListener('click', e => { build(s); refocus(e, '#recipes .go', i); }); li.append(b); return li;\n  }));", "b.addEventListener('click', e => { build(s); refocus(e, '#recipes .go', i); }); li.append(b); return li;\n  })); noPlans();")
r("Beat one to find its instructions, then", "Beat one to get its blueprint, then"); r("scrap and instruction sheets", "scrap and blueprints", 2)
r("You found instructions: ${", "You found a blueprint: ${")
# ---- pictures of the goods in the shops and the Bag, and of whoever is talking (icons/pic_*.webp)
r("</style>", """#shop:not(#_){width:min(560px,calc(100vw - 24px))}#shop.five:not(#_){width:min(690px,calc(100vw - 24px))}#wares:not(#_){grid-template-columns:repeat(3,1fr);gap:9px}#shop.five #wares:not(#_){grid-template-columns:repeat(5,1fr)}
#wares li:not(#_#_){flex-direction:column;align-items:stretch;gap:4px;padding:8px 7px 11px;text-align:center}#wares img{width:84px;height:84px;object-fit:contain;margin:0 auto}#wares .got img{opacity:.55}#wares .st{line-height:1.25}#wares .nums{display:block;font-size:13px;margin-top:2px}#wares button:not(#_#_#_){min-width:0;padding:4px 2px;font-size:14px}#shopG{font-size:15px;font-weight:600;white-space:nowrap}
#lessons:not(#_){width:min(780px,calc(100vw - 24px));grid-template-columns:auto 1fr;column-gap:14px}#lessons.show{display:grid}#face{width:104px;height:104px;grid-row:1/3;border:3px solid var(--rule);border-radius:12px;background:#9ec2d6}#lessonRow{grid-column:1/3}#lessons:not(:has(#face[src])) #face{display:none}
@media (max-width:600px){#shop.five #wares:not(#_){grid-template-columns:repeat(3,1fr)}#wares img{width:66px;height:66px}#wares li:not(#_#_){padding:6px 4px 9px}#wares .st>b{font-size:14px}#wares .nums{font-size:12px}#wares button:not(#_#_#_){font-size:12px;border-width:3px}#shopG{font-size:14px}
  #face{width:64px;height:64px;grid-row:1}#lessons header:not(#_){align-self:center;margin:0;flex-direction:column;align-items:flex-start;gap:3px}#toast:not(#_){white-space:normal;width:max-content;max-width:calc(100vw - 24px);box-sizing:border-box;text-align:center}#lessonText:not(#_){grid-column:1/3;margin-top:8px}}
@media (max-height:460px){#wares img{width:56px;height:56px}#wares li:not(#_#_){padding:5px 5px 9px;gap:2px}#shop header{margin-bottom:6px}#wares .nums{font-size:12px}#face{width:84px;height:84px}#lessonText:not(#_){min-height:3em;font-size:15px}}
</style>""")
r('<button id="shopX"', '<span id="shopG"></span><button id="shopX"'); r('<section id="lessons" aria-label="Howard\'s lessons">', '<section id="lessons" aria-label="Howard\'s lessons"><img id="face" alt="">')
r("function menuLine(pic, big,", "const picOf = name => PICS[name.toLowerCase().replaceAll(' ', '_')] || '';      // by the name it goes by\nfunction menuLine(pic, big,")
r("d.append(mk('b', '', name), mk('div', 'nums', note));\n    b.disabled = !on;", "d.append(mk('b', '', name), mk('div', 'nums', note)); const im = mk('img'); im.src = picOf(name); im.alt = ''; if (!on && !label.includes('gold')) li.className = 'got';\n    b.disabled = !on;")
r("refocus(e, '#wares button', i); }); li.append(d, b); return li;", "refocus(e, '#wares button', i); }); li.append(im, d, b); return li;")
r("station ? 'Keepsake Shop' : 'Market Stall';", "station ? 'Keepsake Shop' : 'Market Stall'; $('shop').classList.toggle('five', station); $('shopG').textContent = `Your gold: ${G_.gold}`;")
r("`Your gold: ${G_.gold}. Your nutcrackers can wear one keepsake at a time.`", "'Your nutcrackers can wear one keepsake at a time.'"); r("`Your gold: ${G_.gold}. Beat opponents on the path to earn more.`", "'Beat opponents on the path to earn more gold.'")
r("$('lessons').querySelector('h2').textContent = teacher.def.name;", "$('lessons').querySelector('h2').textContent = teacher.def.name; const pic = picOf(teacher.def.name); if (pic) $('face').src = pic; else $('face').removeAttribute('src');")
r("e => { use(); refocus(e, '#items button', i); }); li.append(s, b); return li;", "e => { use(); refocus(e, '#items button', i); }); const im = mk('img'); im.src = picOf(name); im.alt = ''; li.append(im, s, b); return li;")
# ---- the Toy Box: your party and the others as tiles, and the chosen toy beside them
r('<h2>Toy Box<span id="boxT"></span></h2>', '<h2>Toy Box</h2>'); r('<div id="boxMe"></div>', ''); r('<ul id="toys"></ul></section>', '<div id="boxIn"><div id="toyCard"></div><div><h3 id="partyT"></h3><div id="party" class="tiles"></div><p id="teamT"></p><h3 id="restT"></h3><div id="toys" class="tiles"></div></div></div></section>')
r("</style>", """#box:not(#_){width:min(680px,calc(100vw - 24px))}#boxIn{display:grid;grid-template-columns:200px 1fr;gap:18px}#boxIn[hidden]{display:none}#box h3{margin:0 0 7px;font-size:15px;font-weight:600}#teamT{margin:9px 0 0;font-size:13px}#teamT:empty{display:none}#restT:not(#_){margin-top:12px;padding-top:9px;border-top:3px solid var(--rule)}
.tiles:not(#_){display:grid;grid-template-columns:repeat(4,1fr);gap:10px 8px}#toys.tiles{height:236px;overflow:hidden auto;align-content:start;padding-bottom:6px;touch-action:pan-y}#box .tiles button:not(#_#_#_){min-width:0;min-height:98px;padding:4px 1px;font-size:12px;line-height:1.25;font-weight:600}.tiles img{display:block;width:50px;height:50px;object-fit:contain;margin:0 auto}#box .tiles small{display:block;font-size:12px;font-weight:500}.tiles i{display:grid;place-items:center;min-height:98px;border:3px solid var(--rule);border-radius:9px;background:rgba(90,55,20,.07);font-style:normal;font-size:13px;opacity:.7}#box .tiles .on{--e:var(--red)!important}
#toyCard{display:flex;flex-direction:column;gap:5px;font-size:14px}#toyCard>img{width:100%;height:132px;object-fit:contain;box-sizing:border-box;padding:6px;border:3px solid var(--rule);border-radius:12px;background:#9ec2d6}#toyCard b{font-size:19px;font-weight:600;line-height:1.2}#toyCard p{margin:0}#toyCard .hpb{height:9px;border-radius:5px;background:linear-gradient(#2f9a4c,#2f9a4c) 0/calc(var(--v)*100%) 100% no-repeat var(--rule)}#toyCard .six{display:grid;grid-template-columns:1fr 1fr;gap:0 10px}#toyCard .own{font-weight:700}#toyCard .acts2{display:grid;gap:9px;margin-top:auto;padding-top:6px}#toyCard .acts2 button:not(#_#_#_){min-height:44px;padding:4px 8px;font-size:15px}#toyCard .put{--e:var(--green)}#toyCard .out{--e:var(--orange)}#toyCard .apart{--e:var(--red)}.giveAsk{display:grid;gap:9px;grid-column:1/-1}.acts2:has(.giveAsk):not(#_#_){grid-template-columns:1fr}.giveAsk p{font-weight:600}
@media (max-width:600px){#boxIn{grid-template-columns:1fr;gap:12px}#toyCard:not(#_){display:grid;grid-template-columns:112px 1fr;gap:2px 12px;font-size:13px}#toyCard>img:not(#_){height:112px;grid-row:1/6}#toyCard .acts2:not(#_){grid-column:1/3;grid-template-columns:1fr 1fr;margin:0}#toyCard .acts2 button:not(#_#_#_){font-size:13.5px}#toys.tiles:not(#_){height:auto;overflow:visible}.tiles:not(#_){gap:9px 6px}#box .tiles button:not(#_#_#_){font-size:11px;min-height:92px}.tiles i{min-height:92px}}
@media (max-height:460px){#boxIn:not(#_){grid-template-columns:216px 1fr;gap:14px}#box header{margin-bottom:4px}#toyCard:not(#_){display:grid;grid-template-columns:78px 1fr;gap:2px 9px;font-size:12.5px;align-content:start}#toyCard b{font-size:16px}#toyCard>img:not(#_){height:72px;grid-row:1/4;padding:3px}#toyCard .hpb{align-self:center}#toyCard :is(.six,.six~p,.acts2):not(#_){grid-column:1/3}#toyCard .acts2:not(#_){margin:0}#toys.tiles:not(#_){height:auto;overflow:visible}}
</style>""")
_i = t.index("function statRow("); _j2 = t.index("function toggleBox(", _i); t = t[:_i]+"""let toyPick = 0;                                                // the toy shown large
function toyTile(i){
  const o = G_.toys[i], d = SPECIES[o.species], b = mk('button', i === toyPick ? 'on' : ''), im = mk('img'); im.src = PICS[o.species]; im.alt = ''; b.dataset.i = i;
  b.style.setProperty('--e', typeOf(o.species).color); b.setAttribute('aria-pressed', i === toyPick); b.append(im, d.name, mk('small', '', 'Lv ' + o.level));
  b.addEventListener('click', e => { toyPick = i; apart = -1; showBox(); refocus(e, `#box [data-i="${i}"]`, 0); }); return b;
}
function toyCard(i){                                            // everything about it, and what you can do with it
  const o = G_.toys[i], d = SPECIES[o.species], s = toyStats(o), m = BATTLE_MOVES[d.special], im = mk('img'), bar = mk('div', 'hpb'), six = mk('div', 'six'), two = mk('div', 'acts2'), inn = G_.party.includes(i), full = !inn && G_.party.length >= PARTY_MAX;
  im.src = PICS[o.species]; im.alt = ''; bar.style.setProperty('--v', Math.min(1, o.hp/s.hp));
  six.append(...STATS.map((k, j) => { const n = o.quirk[j], e = mk('span', '', k === 'hp' ? `Health ${Math.ceil(o.hp)} / ${Math.round(s.hp)}` : `${STAT_NAMES[k]} ${Math.round(s[k])}`); if (n) e.className = 'own'; return e; }));      // bold: only a hint that this one is out of the ordinary, up or down
  const b = mk('button', inn ? 'out' : 'put', inn ? 'Take out of party' : full ? 'Party is full' : 'Add to party'), x = mk('button', 'apart', apart === i ? 'Sure? +' + scrapText(partsOf(o.species)) : 'Take apart');
  b.disabled = full; b.addEventListener('click', e => { apart = -1; toggleParty(i); refocus(e, '#toyCard button', 0); });
  x.addEventListener('click', e => { if (apart === i){ apart = -1; toyPick = 0; takeApart(i); } else { apart = i; showBox(); } refocus(e, '#toyCard button', 1); });
  two.append(b, x); const sp = mk('p', '', `\u2605 ${m.name}: ${m.note}`); $('toyCard').replaceChildren(im, mk('b', '', d.name), mk('p', '', `Lv ${o.level} \u00b7 ${typeName(o.species)} \u00b7 ${d.role}`), bar, six, sp, two);
}
function showBox(){
  const n = G_.toys.length; $('boxEmpty').hidden = n > 0; $('boxIn').hidden = !n; if (!n) return;
  toyPick = Math.min(toyPick, n-1); toyCard(toyPick); const rest = G_.toys.map((_, i) => i).filter(i => !G_.party.includes(i)), at = $('toys').scrollTop;
  $('partyT').textContent = `Your party  ${G_.party.length} / ${PARTY_MAX}`; $('party').replaceChildren(...Array.from({length:PARTY_MAX}, (_, k) => k < G_.party.length ? toyTile(G_.party[k]) : mk('i', '', 'Empty')));
  $('teamT').textContent = teamText(); $('restT').textContent = `In the box  ${rest.length}`; $('toys').replaceChildren(...rest.map(toyTile)); $('toys').scrollTop = at;
}
"""+t[_j2:]
r("apart = -1; showBox();\n  $('box')", "apart = -1; toyPick = G_.party[0] || 0; showBox();\n  $('box')")
r("bar, mk('p', '', 'Weapon: '", "bar, mk('p', '', `Attack ${Math.round(meStats().atk)} \u00b7 Defense ${Math.round(meStats().def)}`), mk('p', '', `Speed ${Math.round(meStats().spd)} \u00b7 Luck ${Math.round(meStats().luck)}`), mk('p', '', 'Weapon: '")
# ---- on GitHub Pages the models lie next to the page too, as on this computer
r(r"/^(localhost|127\.0\.0\.1)$/.test(location.hostname);", r"/^(localhost|127\.0\.0\.1|.+\.github\.io)$/.test(location.hostname);")

# ---- battles: their plan for the round is shown before you choose, and you pick who to hit (plan_round in game_state.gd, signs in battle.gd)
r("dizzy:0, down:0, heap:false})", "dizzy:0, down:0, heap:false, went:false, aimed:false})")
r("const G_ = {level:1,", """// What the other side will do this round: {who, move, at}. Settled before you choose, so you can see it coming.
// Any of theirs may step up and go for any of yours; toy owners look harder for a good target than wild toys do.
function planRound(theirs, yours){
  const up = theirs.filter(f => f.hp > 0), fit = up.filter(f => !f.down), who = fit.length ? likely(fit, eagerness) : up[0], focus = theirs.some(f => SPECIES[f.species].type === 'owner') ? 2 : 1;
  const at = likely(yours.filter(f => f.hp > 0 && !f.down), f => appeal(who, f)**focus);
  for (const f of theirs) f.went = f === who;
  for (const f of yours) f.aimed = f === at;
  return {who, move:pickMove(who), at};
}
const eagerness = f => (f.went ? .5 : 1)*(f.charged ? 2 : 1)*(f.dizzy ? .5 : 1);      // how much one of theirs wants to step up
const appeal = (who, at) => (beats(who.species, at.species) ? 1.5 : beats(at.species, who.species) ? .7 : 1)*(1.5 - .5*at.hp/at.stats.hp)*(at.aimed ? .5 : 1);      // how good a target one of yours is
function likely(pool, weight){                                // picks one at random; the higher its weight, the likelier
  const w = pool.map(weight); let left = Math.random()*w.reduce((a, b) => a + b, 0);
  return pool.find((_, i) => (left -= w[i]) < 0) || pool.at(-1);
}
const G_ = {level:1,""")
r("Each round one of yours meets one of theirs; only the one you sent forward can be hit back (except by moves that hit everyone)", "Each round one of theirs goes for one of yours (signs show who, what and whom before you choose), and you pick who acts and whom they hit")
cut("const arrow = new THREE.Sprite(", "\nfunction fighter(", """// signs float over the fighters while you choose: their plan, or the numbers of your targets
const signs = Array.from({length:PARTY_MAX + 1}, () => { const s = new THREE.Sprite(new THREE.SpriteMaterial({depthTest:false, depthWrite:false, toneMapped:false})); s.center.set(.5, 0); s.renderOrder = 9; s.visible = false; scene.add(s); return s; });
function showSigns(list = []){                                // [[fighter, text, color], ...]; none = take them all down
  const size = innerWidth < innerHeight ? .72 : innerHeight < 460 ? .56 : .42;      // easy to read on a phone too
  signs.forEach((s, i) => { s.visible = i < list.length; if (!s.visible) return;
    const [f, text, col] = list[i], map = textTex(text + ' \\u25bc', col); s.material.map = map; s.material.needsUpdate = true; s.scale.set(size*map.image.width/384, size*160/384, 1); s.position.set(f.at.x, (f === B.me ? 1.95 : f.top) + .08, f.at.z); });      // close to his hat, or a low screen cuts it off
}
""")
cut("const foeUp = ", "let stash = [];", """const standing = side => side.filter(f => f.hp > 0);
const aimedAt = () => { const m = BATTLE_MOVES[B.plan.move]; return !m.power ? [] : m.all ? standing(team(true)) : [B.plan.at]; };      // which of yours their plan is aimed at
function forecast(){                                          // their plan in words
  const {who, move, at} = B.plan, m = BATTLE_MOVES[move];
  return move === 'rebuild' ? `${who.name} is about to put itself back together.` : !m.power ? `${who.name} is about to brace itself.`
    : `${who.name} is about to use ${m.name} on ${m.all ? 'all of you' : at === B.me ? 'you' : 'your ' + at.name}!`;
}
function showPlan(){
  const {who, move, at} = B.plan, m = BATTLE_MOVES[move], list = [[who, (m.rest ? '\\u2605 ' : '') + m.name, '#ffd966']];
  if (m.power && !m.all) list.push([at, 'Target', '#ff8c73']);      // a move for everybody shows on the cards
  showSigns(list);
}
""")
r("  pointArrow(); menu('off');", "  menu('off');"); r("strike(B.me, foeUp(), 'bonk', false); res = await foeCheck(); }", "strike(B.me, standing(B.foes)[0], 'bonk', false); res = foeCheck(); }")
cut("async function foeCheck(){", "const pickAction = ", "const foeCheck = () => standing(B.foes).length ? '' : 'win';\n")
r("['run'] or [move, who uses it]", "['run'] or [move, who uses it, on whom]"); r("let which = 'main', who = B.me;", "let which = 'main', who = B.me, move = '';")
r("say(which === 'main' ? 'What will you do?' : ", "say(which === 'main' ? forecast() : which === 'targets' ? 'Target?' : ")
r("    const act = await pickAction(which, who);", "    if (which === 'targets') showSigns(standing(B.foes).map((f, i) => [f, String(i + 1), '#ffd966'])); else showPlan();\n    const act = await pickAction(which, who);")
r("which = which === 'moves' && who !== B.me ? 'toys' : 'main';", "which = which === 'targets' ? 'moves' : which === 'moves' && who !== B.me ? 'toys' : 'main';")
r("    else return [act, who];", """    else if (which === 'targets') return [move, who, standing(B.foes)[+act]];
    else { move = act; const m = BATTLE_MOVES[move], up = standing(B.foes); if (up.length === 1 || m.all || !m.power) return [move, who, up[0]]; which = 'targets'; }      // no question when there is nothing to pick""")
r("  const [act, mine] = await pickTurn(); menu('off'); const them = foeUp();", """  B.plan = planRound(B.foes, team(true)); for (const f of aimedAt()) fillCard(f);
  const [act, mine, target] = await pickTurn(), {who:them, move:reply, at:theirTarget} = B.plan, struck = aimedAt(); menu('off');
  B.plan = null; for (const f of struck) fillCard(f);""")
r("  const reply = pickMove(them);\n", "")
r("await useMove(mine, them, act); if (them.hp > 0) await useMove(them, mine, reply); }", "await useMove(mine, target, act); if (them.hp > 0) await useMove(them, theirTarget, reply); }")
r("await useMove(them, mine, reply); if (mine.hp > 0 && B.me.hp > 0) await useMove(mine, them, act); }", "await useMove(them, theirTarget, reply); if (mine.hp > 0 && B.me.hp > 0) await useMove(mine, target, act); }")
r("  if (await foeCheck()) return 'win';", "  if (foeCheck()) return 'win';"); r("  arrow.visible = false; const wild = B.wild,", "  const wild = B.wild,")
r("f.heap && 'In pieces']", "f.heap && 'In pieces', aim && innerHeight >= 460 && 'Targeted']")      # a low screen has no room for another line, only for the outline
r("  const tags = [f.guard ?", "  const aim = !!B?.plan && aimedAt().includes(f); f.card.c.classList.toggle('aim', aim);\n  const tags = [f.guard ?"); r("f.card = {n, i, tags};", "f.card = {c, n, i, tags};")
r("if (which === 'off'){ for (const b of bs) b.disabled = true; return; }", "if (which === 'off'){ showSigns(); for (const b of bs) b.disabled = true; return; }")
r("bs[3].hidden = which === 'main';", """const up = standing(B.foes), n = which === 'main' ? 3 : which === 'targets' ? up.length + 1 : 4; bs.forEach((b, i) => { b.hidden = i >= n; }); box.style.setProperty('--n', n); box.classList.toggle('count', which === 'targets');
  if (which === 'targets'){
    up.forEach((f, i) => set(i, f.name, String(i), true, `Lv ${f.level}  ` + typeName(f.species) + (beats(who.species, f.species) ? `  +${Math.round((STRONG - 1)*100)}%` : ''), typeOf(f.species).color));
    set(up.length, 'Back', 'back', true); return;
  }""")
r("(beats(B.my[i].species, foeUp().species) ? ', strong here' : beats(foeUp().species, B.my[i].species) ? ', weak here' : '')", "(up.some(f => beats(B.my[i].species, f.species)) ? ', strong here' : up.some(f => beats(f.species, B.my[i].species)) ? ', weak here' : '')")
r("<button><kbd>4</kbd><span></span><small></small></button>", "<button><kbd>4</kbd><span></span><small></small></button><button hidden><kbd>5</kbd><span></span><small></small></button>")
r("['1','2','3','4'].indexOf(e.key)", "['1','2','3','4','5'].indexOf(e.key)")
r("</style>", ".touch #acts.count kbd{display:inline}.fc.aim{outline:3px solid #ff8c73;outline-offset:1px}@media (min-width:601px){#acts:not(.three){grid-template-columns:repeat(var(--n,4),1fr)}}</style>")

# ---- permanent upgrades, earned at big moments in the story: always on, for all three (UPGRADES in game_state.gd). The first are the roller skates (skates.py)
r("const worn = () => KEEPSAKES", """// pace = they walk and run this many times as fast (not the Speed stat, which counts in battle); parts = what turns on the screen when you get it
const UPGRADES = {'Roller Skates':{pace:1.4, note:'walk and run 40% faster', parts:() => SKATES.pair}};
const pace = () => G_.upgrades.reduce((k, n) => k*(UPGRADES[n].pace || 1), 1);
function gainUpgrade(n){ if (!G_.upgrades.includes(n)) G_.upgrades.push(n); if (n === VIL.orders.parcel.upgrade) G_.parcel = false; showItems(); saveGame(); }
const worn = () => KEEPSAKES""")
r("keepsakes:[], worn:'', orders:0, soldiers:[], pals:[], inBattle:false}", "keepsakes:[], worn:'', upgrades:[], parcel:false, orders:0, soldiers:[], pals:[], inBattle:false}")
r("Object.assign(G_, {level:1, xp:0, toys:[],", "Object.assign(G_, {upgrades:[], parcel:false, level:1, xp:0, toys:[],")
r("keepsakes:G_.keepsakes, worn:G_.worn,", "keepsakes:G_.keepsakes, worn:G_.worn, upgrades:G_.upgrades, parcel:G_.parcel,")
r("  G_.keepsakes = Object.keys(KEEPSAKES).filter(", "  G_.upgrades = Object.keys(UPGRADES).filter(k => Array.isArray(d.upgrades) && d.upgrades.includes(k)); G_.parcel = d.parcel === true && G_.soldiers.includes(2);\n  G_.keepsakes = Object.keys(KEEPSAKES).filter(")
r("RUN = 2.1,", "RUN = 2.4,"); r("(running ? RUN : WALK) : BACK;", "(running ? RUN : WALK) : BACK)*pace();      // on skates he glides: faster, with the same steps"); r("const speed = inp.fwd > 0 ? (running", "const speed = (inp.fwd > 0 ? (running")
r("const BAG = ['Weapons', 'Keepsakes', 'Blueprints',", "const BAG = ['Weapons', 'Keepsakes', 'Upgrades', 'Blueprints',")
r("() => wear(n), i)),\n    () => Object.keys(SPECIES)", "() => wear(n), i)),\n    () => G_.upgrades.map(n => { const li = mk('li'), im = mk('img'), s = mk('span', '', n); im.src = picOf(n); im.alt = ''; s.append(mk('small', '', UPGRADES[n].note)); li.append(im, s, mk('em', 'ok', 'Always on')); return li; }),\n    () => Object.keys(SPECIES)")
r("['', '', 'Build toys at the Workbench.'", "['', '', '', 'Build toys at the Workbench.'"); r("'No blueprints yet. Beat a wild toy to get its blueprint.'][bagTab]", "'No upgrades yet. You earn them at big moments in the story.', 'No blueprints yet. Beat a wild toy to get its blueprint.'][bagTab]")
# the Bag's five tabs in one row, on a narrow phone three above two
r("</style>", """#slots:not(#_){grid-template-columns:repeat(5,auto);gap:5px} #slots button:not(#_#_#_){font-size:12.5px;border-width:3px}
@media (max-width:600px){#slots:not(#_){grid-template-columns:repeat(6,1fr)} #slots button:not(#_#_#_){grid-column:span 2} #slots button:nth-child(n+4):not(#_#_#_){grid-column:span 3}}
#reward{--f:var(--blue);--e:var(--green);position:fixed;inset:0;z-index:9;display:none;align-items:flex-end;justify-content:center;padding:0 12px calc(env(safe-area-inset-bottom) + 24px)}#reward.show{display:flex}
#reward>div{width:min(460px,100%);box-sizing:border-box;padding:14px 18px 18px;text-align:center;animation:cardIn .25s ease-out}#reward h2{margin:0;font-size:28px;line-height:1.2}#reward p{margin:6px 0 0;font-size:18px}#reward small{display:block;margin:4px 0 12px;font-size:14px}
#reward button{min-width:160px;min-height:46px;font-size:18px}body.reward :is(#talk,#say,#help,#stick,#btns,#card,#toast,#goal){display:none!important}
@media (max-height:460px){#reward{padding-bottom:10px}#reward>div{padding:8px 16px 12px}#reward h2{font-size:22px}#reward p{margin:0;font-size:16px}#reward small{margin:0 0 6px}#reward button:not(#_#_#_){min-height:44px}}
</style>""")
# talks of several lines, the parcel for Post that the rat soldiers leave behind, and the big moment when he opens it (Godot: village/orders.gd, reward.gd)
r("function watchGuards(dt){", """// Somebody has more to say: several lines, one after the other. E goes on to the next one.
let speaker = null, lines = [], lineLeft = 0, andThen = null;
function tell(who, all, then = null){ speaker = who; lines = [...all]; andThen = then; return nextLine(); }
function nextLine(){ const text = lines.shift(); lineLeft = Math.min(5, Math.max(2.5, 1.4 + text.length*.05)); return speaker.def.name + ': ' + text; }      // time to read it
function goOn(){ if (lines.length) return nextLine(); lineLeft = 0; return $('say').textContent; }
function keepTalking(dt){
  if (!speaker || (lineLeft -= dt) > 0 || doorRun || seatRun) return;
  if (lines.length){ const text = nextLine(); personSays(speaker, text, lineLeft + .3); return; }
  const then = andThen; speaker.talkLeft = 0; speaker = null; then?.();
}
function personSays(m, text, time){ m.talk(player); Snd.play('talk'); m.talkLeft = time; m.wait = time + .4; sayer = m; $('say').textContent = text; }
// The third soldier has a parcel that belongs to Post. It stays behind when they run (G_.parcel = you carry it). Post opens it and gives you what is in it.
let parcel = null, atOffice = false;                     // atOffice = you were in the post office a moment ago
const liesThere = () => !G_.parcel && !G_.upgrades.includes(VIL.orders.parcel.upgrade), aboutParcel = before => lost(2) ? VIL.orders.parcel.left : before;      // Post knows more once the soldiers have run
function watchParcel(){
  parcel.visible = liesThere();
  if (parcel.visible && lost(2) && !guards.some(g => g.i === 2) && player.root.position.distanceTo(parcel.position) < 1.4){ G_.parcel = true; saveGame(); Snd.play('item'); toast(VIL.orders.parcel.got, 4); }
  if (doorRun) return; const office = here?.home === 'PostOffice'; if (office && !atOffice && G_.parcel) toast(VIL.orders.parcel.nobody, 4); atOffice = office;      // the label says Post, but he works at the station
}
function openParcel(){ const o = VIL.orders, post = minis.find(m => m.def.name === o.from); Reward.show(o.parcel.upgrade, () => { const text = tell(post, o.parcel.bye); personSays(post, text, lineLeft + .3); }); }
// The big moment when you earn a permanent upgrade: the game stands still, the thing turns in front of the camera and a card tells what it does. It is yours once you close the card.
const Reward = {
  name:'', age:0, spin:null, fit:1, then:null,
  show(name, then){
    this.name = name; this.then = then; this.age = 0; keys.clear(); for (const m of [toggleMenu, toggleInv, toggleBox, toggleBench, toggleShop, toggleLessons]) m(false);
    const row = new THREE.Group(), box = new THREE.Box3(), all = new THREE.Box3(); let wide = 0; this.spin = new THREE.Group();      // its parts side by side, turning about their middle
    for (const part of UPGRADES[name].parts()){ const o = part.clone(); o.position.set(0, 0, 0); o.traverse(m => { m.castShadow = false; m.frustumCulled = false; }); box.setFromObject(o); const w = box.max.x - box.min.x; o.position.x = wide - box.min.x; box.translate(o.position); all.union(box); wide += w*1.15; row.add(o); }
    row.position.copy(all.getCenter(new THREE.Vector3())).negate(); this.spin.add(row); scene.add(this.spin); this.fit = 1/all.getSize(new THREE.Vector3()).length();
    const note = UPGRADES[name].note; $('rewardH').textContent = name + '!'; $('rewardT').textContent = note[0].toUpperCase() + note.slice(1); $('reward').classList.add('show'); document.body.classList.add('reward'); $('rewardB').focus({preventScroll:true, focusVisible:false}); Snd.play('upgrade');
  },
  turn(dt){                                              // true while there is something to draw
    if (!this.name) return false; this.age += dt; const g = this.spin, half = 1.2*Math.tan(camera.fov*Math.PI/360), size = Math.min(1, 1.6*camera.aspect)*half, k = Math.min(1, this.age/.45);
    g.quaternion.setFromAxisAngle(AX, .3).premultiply(camera.quaternion).multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), .6 + this.age*1.5));      // seen a little from above
    g.scale.setScalar(this.fit*size*Math.max(.01, 1 - (1 - k)**3)); g.position.set(0, .48*half, -1.2).applyQuaternion(camera.quaternion).add(camera.position); return true;
  },
  close(){ if (!this.name || this.age < .7) return; const n = this.name; this.name = ''; this.spin.removeFromParent(); $('reward').classList.remove('show'); document.body.classList.remove('reward'); gainUpgrade(n); this.then?.(); },
};
$('rewardB').addEventListener('click', () => Reward.close());
addEventListener('keydown', e => { if (!Reward.name) return; e.stopPropagation(); e.preventDefault(); if (!e.repeat && ['Enter', 'NumpadEnter', 'Space', 'KeyE', 'Escape'].includes(e.code)) Reward.close(); }, true);      // nothing gets through to the game underneath
function watchGuards(dt){""")
r("Snd.play('gold'); return o.from + ': ' + o.thanks; }      // once\n", "Snd.play('gold'); return o.from + ': ' + o.thanks; }      // once\n  if (who.def.name === o.from && G_.parcel) return tell(who, o.parcel.gift, openParcel);\n  if (who.def.name === o.from && liesThere()) return o.from + ': ' + aboutParcel(o.parcel.ask);\n")
r("return o.from + ': ' + o.thanks; }", "return tell(who, [o.thanks, ...(G_.parcel ? [o.parcel.here, ...o.parcel.gift] : liesThere() ? [aboutParcel(o.parcel.lost)] : [])], G_.parcel ? openParcel : null); }")
r("  const o = VIL.orders;\n  if (guards.includes(who)){", "  const o = VIL.orders; if (who === speaker) return goOn();\n  if (guards.includes(who)){")
r("guardSays(g, RAT + o.end, 1.8); toast(o.gone);", "guardSays(g, RAT + o.end, 2.6); toast(o.gone, 4);")
r("function toast(msg){", "function toast(msg, time = 2.2){"); r("classList.remove('show'), 2200); }", "classList.remove('show'), time*1000); }")
r("#talk,#card):not(#_#_)", "#talk,#card,#reward button):not(#_#_)", 10); r("watchGuards(h);", "watchGuards(h); if (!G_.inBattle){ watchParcel(); keepTalking(h); }")
r("const paused = () => Title.over ||", "const paused = () => !!Reward.name || Title.over ||")
r("const him = portrait(); if (stillFor++ < 3 || him){", "const him = portrait(), won = Reward.turn(real); if (stillFor++ < 3 || him || won){")
r("function setGuards(){ dismiss();", "function setGuards(){ dismiss(); speaker = null; if (parcel) parcel.visible = liesThere();")
r("on = G_.orders < 2 && !B && p.x > o.near;", "on = (G_.orders < 2 || G_.parcel) && !B && p.x > o.near;")
r("const post = G_.orders === 0, q = post", "const post = G_.orders === 0 || G_.parcel, q = post")
r("  if (!o.goals.length) return; ", "  mark.children[0].visible = !G_.parcel; mark.children[1].visible = G_.parcel; if (!o.goals.length || G_.parcel) return; ")
r("  mark = letter; mark.visible = false;", "  mark = new THREE.Group(); mark.visible = false; parcel.scale.setScalar(1.5); parcel.position.y = -.2; mark.add(letter, parcel);")
r("function makeMark(letter){", "function makeMark(letter, parcel){"); r("makeMark(kit.scene.getObjectByName('rat_letter').clone());", "{ const p = kit.scene.getObjectByName('parcel'); makeMark(kit.scene.getObjectByName('rat_letter').clone(), p.clone()); parcel = p.clone(); parcel.rotation.y = Math.PI + .35; { const o = VIL.orders; parcel.position.set(o.ends[2][0] + o.parcel.at[0], 0, o.ends[2][1] + o.parcel.at[1]); } scene.add(parcel); }")
r('<section id="lessons"', '<section id="reward" role="dialog" aria-modal="true" aria-labelledby="rewardH" aria-describedby="rewardT"><div class="board"><h2 id="rewardH"></h2><p id="rewardT"></p><small>Yours for good, for all three nutcrackers</small><button id="rewardB">Hooray!</button></div></section>\n<section id="lessons"')
# the skates hang on his legs, already in place, and lift him by the height of their wheels (HEIGHT in skates.py)
r("const EXIT = {", "const SKATES = {url: LOCAL ? 'roller_skates.glb' : '/_blob/7f60071eae5d06b2901517e288d8e048', lift:.014*4.7};\nconst EXIT = {")
r("STK, KEEPS, POST, WAITING, HOME]", "STK, KEEPS, POST, WAITING, HOME, SKATES]"); r(" + 7 + CREATURES.length), loadSave()])", " + 7 + CREATURES.length), load(SKATES, CHARS.length + PICKUPS.length + MINIS.length + 8 + CREATURES.length), loadSave()])")
r("post, wait_, home_]) => {", "post, wait_, home_, skates]) => {"); r("plainAll(keeps.scene);", "plainAll(keeps.scene); plainAll(skates.scene); SKATES.pair = ['SkateL', 'SkateR'].map(n => skates.scene.getObjectByName(n));")
r("  for (const c of chars) c.wear(G_.worn);", "  for (const c of chars){ c.wear(G_.worn); c.skate(G_.upgrades.includes('Roller Skates')); }")
r("    if (this.sit > 0){ for (const a of this.legs)", "    this.model.position.y = this.skates ? SKATES.lift*(1 - this.sit) : 0;      // up on his wheels, but not higher on a bench\n    if (this.sit > 0){ for (const a of this.legs)")
r("  wear(name){\n", """  skate(on){                                            // the roller skates, under his boots once you own them
    if (on === !!this.skates || !SKATES.pair) return; this.skates?.forEach(o => o.removeFromParent()); this.skates = on ? SKATES.pair.map(o => o.clone()) : null;
    this.skates?.forEach((o, i) => this.model.getObjectByName(i ? 'Leg_R' : 'Leg_L').add(o));
  }
  wear(name){
""")
# ---- things to use up (CONSUMABLES in game_state.gd): sold at the market stall, used in battle or from the Bag; and Post's rounds, a letter a day (village/orders.gd)
r("const worn = () => KEEPSAKES", """// mend = share of full health it gives back to one of your side (no help for a toy that is out of action)
const CONSUMABLES = {'Patch Kit':{price:8, mend:.25, note:"restores 25% of one fighter's Health"}}, HOLD = 9;      // the most you can carry of each
const holds = n => G_.consumables[n] || 0, canMend = (health, most) => health >= 1 && Math.ceil(health) < most;
function useUp(n, health, most){ G_.consumables[n]--; return Math.min(health + Math.ceil(most*CONSUMABLES[n].mend), most); }      // the health it brings somebody to
const worn = () => KEEPSAKES""")
r("upgrades:[], parcel:false, orders:0,", "upgrades:[], parcel:false, consumables:{}, mail:'', mailDay:0, orders:0,")
r("Object.assign(G_, {upgrades:[], parcel:false,", "Object.assign(G_, {upgrades:[], parcel:false, consumables:{}, mail:'', mailDay:0,")
r("parcel:G_.parcel,", "parcel:G_.parcel, consumables:G_.consumables, mail:G_.mail, mail_day:G_.mailDay,")
r("G_.parcel = d.parcel === true && G_.soldiers.includes(2);\n", """G_.parcel = d.parcel === true && G_.soldiers.includes(2);
  for (const k in CONSUMABLES) G_.consumables[k] = clamp((d.consumables?.[k])|0, 0, HOLD);
  G_.mail = person(d.mail) ? d.mail : ''; G_.mailDay = d.mail_day|0;
""")
# the Bag
r("'Upgrades', 'Blueprints', 'Materials'];", "'Upgrades', 'Consumables', 'Blueprints', 'Materials']; let using = '';      // the consumable you are picking somebody for")
r("bagTab = i; showItems(); $('bagList')", "bagTab = i; using = ''; showItems(); $('bagList')")
r("mk('p', '', 'Keepsake: ' + (G_.worn || 'None')));", "mk('p', '', 'Keepsake: ' + (G_.worn || 'None')), ...(G_.mail ? [mk('p', '', 'Letter for: ' + G_.mail)] : []));")
r("  $('items').replaceChildren(...[() => items.map(", """  if (!holds(using)) using = '';
  const supplies = () => {                                     // what you can use up; once you have picked one, your nutcrackers and the toys in your party
    if (!using) return Object.keys(CONSUMABLES).filter(holds).map((n, i) => { const li = row(n, CONSUMABLES[n].note, false, ['Use'], '', () => { using = n; showItems(); }, i); li.querySelector('span').firstChild.data = `${n}  x${holds(n)}`; return li; });
    const top = mk('li', 'ask'), back = mk('button', '', 'Back'), patient = (name, pic, hp, most, set, i) => {
      const li = mk('li'), im = mk('img'), s = mk('span', '', name), b = mk('button', '', 'Use'); im.src = PICS[pic]; im.alt = ''; s.append(mk('small', '', hp >= 1 ? `Health ${Math.ceil(hp)} / ${most}` : 'Out of action, resting')); b.disabled = !canMend(hp, most); b.setAttribute('aria-label', 'Use on ' + name.toLowerCase());
      b.addEventListener('click', e => { set(); Snd.play('heal'); saveGame(); showItems(); showBox(); refocus(e, '#items button', i); }); li.append(im, s, b); return li;
    };
    back.addEventListener('click', () => { using = ''; showItems(); }); top.append(mk('span', '', `Use a ${using} on whom? (you have ${holds(using)})`), back);
    return [top, patient('Your nutcrackers', player.def.name.toLowerCase().replaceAll(' ', ''), G_.hp, fullHp(), () => { G_.hp = useUp(using, G_.hp, fullHp()); }, 1),
      ...G_.party.map((k, i) => { const o = G_.toys[k], most = toyStats(o).hp; return patient(SPECIES[o.species].name, o.species, o.hp, most, () => { o.hp = useUp(using, o.hp, most); }, i + 2); })];
  };
  $('items').replaceChildren(...[() => items.map(""")
r("() => Object.keys(SPECIES).filter(s => sheetsOf(s) > 0).map(plan)", "supplies, () => Object.keys(SPECIES).filter(s => sheetsOf(s) > 0).map(plan)")
r("['', '', '', 'Build toys at", "['', '', '', '', 'Build toys at"); r("big moments in the story.', 'No blueprints yet.", "big moments in the story.', 'Nothing to use yet. The market stall in the village sells Patch Kits.', 'No blueprints yet.")
# the market stall
r("SHOP_TABS = ['Weapons', 'XP Orbs'];", "SHOP_TABS = ['Weapons', 'Supplies'];")
r("$('wares').replaceChildren(n ? offer('XP Orb', note, ORB_PRICE, buyOrb) : row('XP Orb', note, 'Sold out', false));", """$('wares').replaceChildren(n ? offer('XP Orb', note, ORB_PRICE, buyOrb) : row('XP Orb', note, 'Sold out', false),
    ...Object.entries(CONSUMABLES).map(([k, c], i) => { const note = `${c.note}\\nYou have ${holds(k)}`; return holds(k) < HOLD ? offer(k, note, c.price, () => buyConsumable(k), i + 1) : row(k, note, 'Bag is full', false); }));""")
r("function buyOrb(){", "function buyConsumable(n){ if (holds(n) >= HOLD || !pay(CONSUMABLES[n].price)) return; G_.consumables[n] = holds(n) + 1; Snd.play('buy'); showItems(); saveGame(); showShop(); }\nfunction buyOrb(){")
# in battle
r("  if (goesFirst(mine, act, them, reply)){", "  if (CONSUMABLES[act]){ await mend(act, mine); await useMove(them, theirTarget, reply); }      // always comes first\n  else if (goesFirst(mine, act, them, reply)){")
r("async function rebuild(a){", """async function mend(n, f){                                    // one of yours gets something from the bag
  const before = f.hp; setHp(f, useUp(n, f.hp, f.stats.hp));
  say(`You use a ${n} on ${f === B.me ? 'yourself' : 'your ' + f.name}.`); popText(f.at.x, f.top, f.at.z, '+' + Math.ceil(f.hp - before), '#8dffa0'); Snd.play('heal'); await wait(1);
}
async function rebuild(a){""")
r("walks through the menus: ['run'] or [move, who uses it, on whom]", "walks through the menus: ['run'], [move, who uses it, on whom] or [consumable, who gets it]")
r("which === 'targets' ? 'Target?' : which === 'toys'", "which === 'targets' ? 'Target?' : which === 'bag' ? 'Use what?' : which === 'patients' ? `Use a ${move} on whom?` : which === 'toys'")
r("who !== B.me ? 'toys' : 'main';", "who !== B.me ? 'toys' : which === 'patients' ? 'bag' : 'main';")
r("    else if (act === 'toys') which = 'toys';\n", "    else if (act === 'toys') which = 'toys';\n    else if (act === 'bag') which = 'bag';\n    else if (which === 'bag'){ move = act; which = 'patients'; }\n    else if (which === 'patients') return [move, team(true)[+act]];\n")
r("box.classList.toggle('three', which === 'main'); const up = standing(B.foes), n = which === 'main' ? 3 : which === 'targets' ? up.length + 1 : 4;", "box.classList.toggle('slim', which === 'main'); const up = standing(B.foes), mine = team(true), goods = Object.keys(CONSUMABLES), n = which === 'targets' ? up.length + 1 : which === 'patients' ? mine.length + 1 : which === 'bag' ? goods.length + 1 : 4;")
r("  set(0, 'Fight', 'fight', true, '', 'var(--red)');", """  if (which === 'bag'){ goods.forEach((k, i) => set(i, `${k} x${holds(k)}`, k, holds(k) > 0, CONSUMABLES[k].note, 'var(--green)')); set(goods.length, 'Back', 'back', true); return; }
  if (which === 'patients'){ mine.forEach((f, i) => set(i, i ? f.name : 'You', String(i), canMend(f.hp, f.stats.hp), f.hp > 0 ? `${Math.ceil(f.hp)} / ${f.stats.hp}` : 'out of action', typeOf(f.species).color)); set(mine.length, 'Back', 'back', true); return; }
  set(0, 'Fight', 'fight', true, '', 'var(--red)');""")
r("  set(2, 'Run', 'run', true, '', 'var(--orange)');", "  { const full = goods.some(holds); set(2, full ? 'Bag' : 'Bag (empty)', 'bag', full, '', 'var(--green)'); } set(3, 'Run', 'run', true, '', 'var(--orange)');")
r("</style>", """#slots:not(#_){grid-template-columns:repeat(6,auto);gap:4px} #slots button:not(#_#_#_){font-size:12px;padding:4px 6px} #inv:not(#_){width:min(740px,calc(100vw - 24px))} #wares .nums{white-space:pre-line} #items li.ask:not(#_){background:none} #acts.slim button:not(#_#_#_){min-height:44px}
@media (max-height:460px){#slots button:not(#_#_#_){padding:4px 3px;font-size:11.5px}}
@media (max-width:600px){#slots:not(#_){grid-template-columns:repeat(3,1fr)} #slots button:nth-child(n):not(#_#_#_){grid-column:auto}}
</style>""")
# Post's rounds, once you have the skates: a letter a day for somebody in the village (G_.mail = who it is for; words in layout.py)
r("function watchParcel(){", """const today = () => { const d = new Date(); return Math.floor((d.getTime() - d.getTimezoneOffset()*60000)/864e5); };      // as a number, by the player's own clock
const person = n => VIL.orders.rounds.to.find(p => p[0] === n);      // [who, where they are, what they say]
const mailWaits = () => G_.upgrades.includes(VIL.orders.parcel.upgrade) && !G_.mail && G_.mailDay !== today();
function mailRound(post){
  const o = VIL.orders.rounds; if (G_.mail) return tell(post, [o.still.replace('{}', G_.mail), person(G_.mail)[1]]);
  if (!mailWaits()) return post.def.name + ': ' + o.done;
  G_.mailDay = today(); const to = o.to[G_.mailDay % o.to.length]; G_.mail = to[0]; saveGame(); Snd.play('item'); toast(o.got.replace('{}', to[0]), 3);      // everybody gets their turn
  return tell(post, [o.ask[0].replace('{}', to[0]), to[1], o.ask[1]]);
}
function deliver(who){
  const o = VIL.orders.rounds, text = person(G_.mail)[2]; G_.mail = ''; G_.gold += o.gold; saveGame(); showXP(false); Snd.play('gold'); toast(o.gave.replace('{}', o.gold), 3); return tell(who, [text]);
}
function watchParcel(){""")
r("if (who === speaker) return goOn();\n", "if (who === speaker) return goOn(); if (G_.mail && who.def.name === G_.mail) return deliver(who);\n")
r("  return who.def.line;\n}\n// Somebody has more", "  if (who.def.name === o.from) return mailRound(who);\n  return who.def.line;\n}\n// Somebody has more")
r("on = (G_.orders < 2 || G_.parcel) && !B && p.x > o.near;", "story = G_.orders < 2 || G_.parcel, on = !B && (story ? p.x > o.near : G_.mail ? p.x < 150 : mailWaits() && p.x > o.near);      // indoors is far off to the east")
r("const post = G_.orders === 0 || G_.parcel, q = post && minis.find(m => m.def.name === o.from).root.position;", "const post = !story || G_.orders === 0 || G_.parcel, q = post && minis.find(m => m.def.name === (!story && G_.mail || o.from)).root.position;")
r("  mark.position.set(x, (post ? q.y : 0) + 2.05 +", "  const big = !story && G_.mail ? clamp(Math.hypot(camera.position.x - x, camera.position.z - z)/12, 1, 3) : 1; mark.scale.setScalar(big);      // to be found from afar\n  mark.position.set(x, (post ? q.y : 0) + 2.05 + (big - 1)*1.2 +")
r("mark.children[0].visible = !G_.parcel; mark.children[1].visible = G_.parcel; if (!o.goals.length || G_.parcel) return;", "mark.children[0].visible = story && !G_.parcel; mark.children[1].visible = story && G_.parcel; mark.children[2].visible = !story; if (!o.goals.length || G_.parcel || !story) return;")
r("function makeMark(letter, parcel){", "function makeMark(letter, parcel, mail){"); r("mark.add(letter, parcel);", "{ const c = new THREE.Box3().setFromObject(mail).getCenter(new THREE.Vector3()); mail.position.sub(c); const g = new THREE.Group(); g.add(mail); g.scale.setScalar(14); mark.add(letter, parcel, g); }      // the mail is the letter from Post's hat, made bigger")
r("makeMark(kit.scene.getObjectByName('rat_letter').clone(), p.clone());", "makeMark(kit.scene.getObjectByName('rat_letter').clone(), p.clone(), kit.scene.getObjectByName('post_letter').clone());")
# ---- the homes on the village's east road (homes.py): fetched one after the other once the game runs (doors.js); ids as below
r("const loader = new GLTFLoader();", "const loader = homeLoader = new GLTFLoader(), fetch_ = loader.loadAsync.bind(loader);\n  loader.loadAsync = (...a) => fetch_(...a).then(shareTextures).then(smoothLoops);");
r("function start(saved){\n", """// Many models carry the same wood. A picture's name ends in a mark of its bytes (light_web.py), and here each one goes to the graphics card once.
const pictures = new Map();
function shareTextures(g){
  g.scene.traverse(o => { for (const m of [].concat(o.material || [])) for (const t of Object.values(m)){
    if (!t?.isTexture || !t.name.includes('#')) continue;
    const one = pictures.get(t.name); if (!one){ pictures.set(t.name, t.source); continue; }
    if (t.source !== one){ t.source.data?.close?.(); t.source = one; }
  } });
  return g;
}
// Makes the looping clips loop without a hitch (same as smooth_loop.gd): their first picture came one frame after the start, so the start gets
// the same picture as the end. The bounce of the body in a walk turned round very sharply, which shook at a run: it is rounded off.
function smoothLoops(g){
  const N = 24;
  for (const c of g.animations) if (/^(Idle|Walk)(_loop)?$/.test(c.name)) for (const t of c.tracks){
    const n = t.getValueSize(); if (t.times.length < 2) continue;
    if (t.times[0] > .001){ t.times = Float32Array.from([0, ...t.times]); t.values = Float32Array.from([...t.values.slice(-n), ...t.values]); }
    if (!c.name.startsWith('Walk') || !t.name.endsWith('.position')) continue;
    const it = t.createInterpolant(); let at = Array.from({length:N}, (_, i) => [...it.evaluate(c.duration*i/N)]);
    for (let k = 0; k < 2; k++) at = at.map((v, i) => v.map((x, q) => (at[(i+N-1)%N][q] + 2*x + at[(i+1)%N][q])/4));
    t.times = Float32Array.from({length:N+1}, (_, i) => c.duration*i/N); t.values = Float32Array.from([...at, at[0]].flat());
  }
  return g;
}
function start(saved){
"""); r("    requestAnimationFrame(t => { last = t; frame(t); });\n  })", "    requestAnimationFrame(t => { last = t; frame(t); }); fetchHomes();\n  })")
for _k, _id in {'pip':'10d580fdecae8ba3f15ac7cf489248c1', 'maple':'1d8be52225e9d04e4c890907d3694059', 'figgy':'b47329eee80d1c7c588d0469871bd2aa'}.items(): r('@'+_k+'@', _id)
# ---- how a game begins (benches.js), the players' house (player_house.py) (takes the place of the old test room's door); locked houses
r("const EXIT = {url: LOCAL ? 'exit_door.glb' : '/_blob/1fa6e64ad1a419469dec130a009578f1'};\n", "const HOUSE = {url: LOCAL ? 'home_kit.glb' : '/_blob/@house@'};\n")
r("CREATURES, KIT, EXIT, STK, KEEPS, POST, WAITING, HOME, SKATES]", "CREATURES, KIT, HOUSE, STK, KEEPS, POST, WAITING, HOME, SKATES]"); r("load(EXIT, ", "load(HOUSE, "); r("kit, exit, stk, keeps, post, wait_, home_, skates])", "kit, house, stk, keeps, post, wait_, home_, skates])")
r("[...stk.scene.children, ...post.scene.children]", "[...stk.scene.children, ...post.scene.children, ...house.scene.children]"); r("plainAll(home_.scene);", "plainAll(home_.scene); plainAll(house.scene);")
r("placeExit(exit); placeInside(wait_, VIL.rooms[0]); placeInside(home_, VIL.rooms[1]);", "for (const [g, m] of [[wait_, 'station'], [home_, 'house']]) placeInside(g, VIL.rooms.find(q => q.model === m + '_inside'));")
r("TALK.label = 'Open door';", "TALK.label = doorWords(doorTo);"); r("doorTo ? 'Open' : player.seat", "doorTo ? doorTo.climb ? 'Stairs' : locked(doorTo) ? 'Locked' : 'Open' : player.seat"); r("Open:'Open the door', ", "Open:'Open the door', Stairs:'Take the stairs', Locked:'This door is locked', ")
r("z:c.root.position.z, h:c.heading}))}));", "z:c.root.position.z, h:c.heading, seat:SEATS.indexOf(c.seat)}))}));")
r("if (chars[i] && c){ chars[i].root.position.set(c.x, c.y, c.z); chars[i].heading = c.h; } });", "if (chars[i] && c){ hopOff(chars[i]); if (SEATS[c.seat]) seatAt(chars[i], SEATS[c.seat]); else { chars[i].root.position.set(c.x, c.y, c.z); chars[i].heading = c.h; } } });")
r("active = s && chars[s.active] ? s.active : 0;", "if (s && chars[s.active]) active = s.active;")
for _k, _id in {'ours':'be24f33dba0b3a3e11bfc4538a04e027', 'house':'ef8ca4ab06ecfc50894b048b4fa01f68'}.items(): r('@'+_k+'@', _id)
# ---- the town square at the end of Station Lane South: a region of its own, wider than the path; the third rat soldier guards the road into it
r("p.x < VIL.south.x1 && p.z > VIL.south.z0;", "p.x < VIL.south.x1 && p.z > VIL.south.z0 || p.x > VIL.town.x0 && p.x < VIL.town.x1 && p.z > VIL.town.z0;")
r("c = [Math.max(q.x0+r, Math.min(q.x1-r, x)), Math.max(0, Math.min(q.z1-r, z))];", "c = [Math.max(q.x0+r, Math.min(q.x1-r, x)), Math.max(0, Math.min(q.z1-r, z))], w = VIL.town, d_ = [Math.max(w.x0+r, Math.min(w.x1-r, x)), Math.max(w.z0+r, Math.min(w.z1-r, z))];")
r("for (const o of [a, b, c]){", "for (const o of [a, b, c, d_]){")
r("  if (duel){ duel.t -= dt; if (duel.t <= 0)", "  const past = p.x < INDOORS && p.z > o.line2; if (past) p.z = o.line2;\n  if (duel){ duel.t -= dt; if (duel.t <= 0)")
r("!bar.length && quiet && guards[2]", "!bar.length && quiet && (past || guards[2]"); r("distanceTo(p) < 3.2){ warned = 12;", "distanceTo(p) < 3.2)){ warned = 12;")
for _k, _id in {'postin':'16a82c8be31c2ebd5c1d330f05750a04', 'tower1':'74762e6084cfb4e19f3c580100cb7d47', 'tower2':'c021e37b5994525f2a15e2db1aec2b9a', 'tower3':'ef5d746b3162aec6c8084f1179230bde', 'shopin':'6a817da91e2d468f119bc23460f41354', 'clockin':'c382713d3041787fada5346a8e6a0545'}.items(): r('@'+_k+'@', _id)
# ---- the clock bridge, east of the square: its road climbs over the railway (VIL.bridge: prof = the height along x, reg = where you can walk)
r("const INDOORS = 100;", "const INDOORS = 200;"); r("p.z > VIL.town.z0;", "p.z > VIL.town.z0 || onBridge(p);"); r("const onSecond = p =>", "const onBridge = p => [VIL.bridge.reg, VIL.bridge.pass, VIL.lanes.woods, VIL.lanes.yard].some(b => p.x > b[0] && p.x < b[1] && p.z > b[2] && p.z < b[3]);      // or on the road beyond it, to the mountain pass, or on one of the other two paths out of the town\nconst onSecond = p =>")
r("Math.max(w.z0+r, Math.min(w.z1-r, z))];", "Math.max(w.z0+r, Math.min(w.z1-r, z))], [e_, f_, ...g_] = [VIL.bridge.reg, VIL.bridge.pass, VIL.lanes.woods, VIL.lanes.yard].map(v => [Math.max(v[0]+r, Math.min(v[1]-r, x)), Math.max(v[2]+r, Math.min(v[3]-r, z))]);"); r("for (const o of [a, b, c, d_]){", "for (const o of [a, b, c, d_, e_, f_, ...g_]){")
r("  for (const q of VIL.raised) if (x < q.x1", "  const br = VIL.bridge; if (Math.abs(x - br.x) < br.half && Math.abs(z - br.z) < br.hw + .3){ const t = (x - br.prof[0][0])/.7, i = Math.min(br.prof.length - 2, Math.floor(t)); return br.prof[i][1] + (br.prof[i+1][1] - br.prof[i][1])*(t - i); }\n  for (const q of VIL.raised) if (x < q.x1")
r("  layFloor(VIL.patches, mats, scene);\n", "  layFloor(VIL.patches, mats, scene); layBridge(mats.cobble);\n")
r("function buildArenas(gltf){", """function layBridge(mat){                                  // the cobbles that climb over the bridge
  const {prof, z, hw} = VIL.bridge, pos = [], uv = [], ix = []; let on = 0;
  prof.forEach(([x, y], i) => { if (i) on += Math.hypot(x - prof[i-1][0], y - prof[i-1][1]); for (const s of [-1, 1]){ pos.push(x, y + .024, z + s*hw); uv.push((prof[0][0] + on)/2.1, (z + s*hw)/2.1); } if (i){ const k = i*2; ix.push(k-2, k-1, k, k-1, k+1, k); } });
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); if (mat.vertexColors) geo.setAttribute('color', new THREE.BufferAttribute(new Float32Array(prof.length*8).fill(1), 4));
  geo.setIndex(ix); geo.computeVertexNormals(); const m = new THREE.Mesh(geo, mat); m.receiveShadow = true; scene.add(m);
}
function buildArenas(gltf){""")
# ---- where the three are belongs to the save file (Godot: note_places, save_here and resume in character_switcher.gd), and the Menu has a Save button (title.js)
r("#menu #optB{--e:var(--orange)}", "#menu #saveB{--e:var(--blue)}#menu #optB{--e:var(--orange)}")
r("soldiers:G_.soldiers, pals:G_.pals,\n", "soldiers:G_.soldiers, pals:G_.pals, where:G_.where,\n"); r("function applySave(d){\n", "function applySave(d){\n  const at = d.where?.at?.[d.where.active]; G_.where = at ? [d.where.active, ...at.map(Number)] : Array.isArray(d.where) ? d.where : null;      // for a day it held all three\n")
r("Object.assign(G_, {upgrades:[],", "Object.assign(G_, {where:null, upgrades:[],"); r("  atStart(); placeBag(); updateWho(); setGuards();", "  atStart(); resumeHere(); placeBag(); updateWho(); setGuards();")
r("function openFile(n, anew){", """const SAVE_EVERY = 20;                                     // seconds between two saves while you walk about
let noted = 0, unsaved = 0; const savedAt = new THREE.Vector3(Infinity, 0, 0);
function notePlaces(){                                       // unless somebody is on his way through a door, up in the air or in a battle
  if (Title.on || G_.inBattle || doorRun || seatRun || !player.onFloor && !player.seat) return;
  const n = v => Math.round(v*100)/100, p = player.root.position; G_.where = [active, n(p.x), n(p.y), n(p.z), n(player.heading), +!!player.seat];
}
function saveHere(){ if (Title.on) return; notePlaces(); unsaved = 0; savedAt.copy(player.root.position); saveGame(); }
function autoSave(dt){ unsaved += dt; if (Title.on || (noted += dt) < .25) return; noted = 0; notePlaces(); if (unsaved > SAVE_EVERY && !G_.inBattle && player.root.position.distanceTo(savedAt) > 1) saveHere(); }
document.addEventListener('visibilitychange', () => { if (document.hidden && window.__game) saveHere(); }); addEventListener('pagehide', () => { if (window.__game) saveHere(); });
function resumeHere(){                                       // back to where you were in this save file
  const w = G_.where; if (w?.length !== 6 || !w.every(Number.isFinite)) return; const [i, x, y, z, h, sits] = w, who = chars[i] ? i : 1; atStart(who);
  const room = x => x > INDOORS ? VIL.rooms.find(q => Math.abs(x - q.x) < q.hx) : true, seat = sits && SEATS.find(s => seatSpot(s, -.05, .07).distanceTo(new THREE.Vector3(x, y, z)) < .3 && !chars.some(o => o.seat === s));
  if (seat) seatAt(player, seat);
  else if (!room(x) || BOXES.some(b => Math.abs(x-b.x) < b.hx+.15 && Math.abs(z-b.z) < b.hz+.15 && y < b.top-.1)) return updateWho();      // the village has changed since: begin at the house
  else { player.root.position.set(x, y, z); player.heading = player.model.rotation.y = h; }
  updateWho();
  const home = room(player.root.position.x).home; if (HOMES[home] && !HOMES[home].in){      // its room may still be on its way
    $('fade').style.opacity = 1; doorRun = true; homeOf(home).catch(() => { atStart(who); updateWho(); }).then(() => { doorRun = false; fade(0); });
  }
}
function openFile(n, anew){""")
r("homeLoader.loadAsync(HOMES[k].url).then(g => { plainAll(g.scene); placeInside(g, VIL.rooms.find(q => q.home === k)); }", "homeLoader.loadAsync(HOMES[k].url).then(g => { plainAll(g.scene); placeInside(g, VIL.rooms.find(q => q.home === k)); HOMES[k].in = true; }")
r("  stillFor = 0; watchSpeed(took);\n", "  stillFor = 0; watchSpeed(took); autoSave(real);\n")
r("  await wait(.1); await fade(0); if (!stairs) swingDoor(out, 0, .5);\n  doorRun = false;\n", "  await wait(.1); await fade(0); if (!stairs) swingDoor(out, 0, .5);\n  doorRun = false; saveHere();\n")
r("  $('menuS').replaceChildren(menuLine(", "  $('saveB').lastElementChild.textContent = 'Save';\n  $('menuS').replaceChildren(menuLine(")
# the three are like costumes: switching happens on the spot (become in benches.js)
r("""  if (G_.inBattle || doorRun || seatRun || chars.length < 2) return;
  active = (active + 1) % chars.length; player = chars[active]; cam.yaw = 0; cam.peek = null;
  updateWho();
""", "  become((active + 1) % chars.length);\n")
r("""  if (G_.inBattle || doorRun || seatRun || !nearby) return;
  active = chars.indexOf(nearby); player = nearby; cam.yaw = 0; cam.peek = null;
  updateWho(); updateCard();
""", "  if (nearby){ become(chars.indexOf(nearby)); updateCard(); }\n")
# nothing is written twice
r("  Save.files[Save.file] = JSON.stringify({level:", "  const json = JSON.stringify({level:"); r("i.holder ? chars.indexOf(i.holder) : -1}))});\n  Save.todo", "i.name), weapon:G_.weapon});\n  if (json === Save.files[Save.file] && !Save.bad) return; Save.files[Save.file] = json;\n  Save.todo")
# all equipment belongs to the save file: the weapon in use is in the hand of whoever you play as
r("bag:items.map(i => ({name:i.name, holder:i.name)", "bag:items.map(i => i.name)")
r("const item = {name: def.name, model, holder: null, def, t: 0};", "const item = {name: def.name, model, def, t: 0};")
r("  const mine = items.find(i => i.holder === player);\n", "")
r("function showItems(){\n", "function showItems(){\n  const mine = items.find(i => i.name === G_.weapon) || null; for (const c of chars){ const it = c === player ? mine : null; if ((c.held || null) !== (it && it.model)) c.hold(it); }\n")
r("it.holder && it !== mine ? it.holder.def.name + ' has it' : '', () => useItem(it)", "() => useItem(it)")
r("const row = (name, note, on, verbs, who, use, i) => {", "const row = (name, note, on, verbs, use, i) => {"); r(" if (who) s.append(mk('small', '', who));\n", "\n")
r("false, ['Use'], '', () => {", "false, ['Use'], () => {"); r("['Wear', 'Take off'], '', () =>", "['Wear', 'Take off'], () =>")
cut("function useItem(it){", "let toastT;", "function useItem(it){ G_.weapon = G_.weapon === it.name ? '' : it.name; showItems(); saveGame(); }      // take it in hand, or put it away\n")
r("const has = [items.find(i => i.holder === player)?.name, G_.worn]", "const has = [G_.weapon, G_.worn]")
r("  const holding = items.find(i => i.holder === player); B.weapon = holding ? WEAPONS[holding.name] : {};", "  B.weapon = WEAPONS[G_.weapon] || {};")
r("function placeBag(){                                           // what was in the bag, and in whose hand\n  for (const b of G_.bag){\n    const it = pickups.find(p => p.name === b.name);", "function placeBag(){                                           // what was in the bag\n  for (const n of G_.bag){\n    const it = pickups.find(p => p.name === n);")
r("    const who = chars[b.holder]; if (who && !items.some(o => o.holder === who)){ it.holder = who; who.hold(it); }\n", "")
r("  for (const it of items){ it.holder?.hold(null); it.holder = null; it.model.removeFromParent();", "  chars.forEach(c => c.hold(null)); for (const it of items){ it.model.removeFromParent();")
r("G_.bag = Array.isArray(d.bag) ? d.bag : [];", """const bag = Array.isArray(d.bag) ? d.bag : [], held = bag.filter(b => b?.holder >= 0);
  G_.bag = bag.map(b => b?.name ?? b); G_.weapon = d.weapon || (held.find(b => b.holder === G_.where?.[0]) || held[0])?.name || ''; if (!G_.bag.includes(G_.weapon)) G_.weapon = '';      // each nutcracker used to hold his own: keep the one you had in hand, or else any
 """)
r("party:[], bag:[], scrap:{}", "party:[], bag:[], weapon:'', scrap:{}", 2)
r("Your nutcrackers can wear one", "You can wear one"); r("patient('Your nutcrackers',", "patient('You',"); r("<small>Yours for good, for all three nutcrackers</small>", "<small>Yours for good</small>")
r("Your nutcrackers are now level", "You are now level", 2)
# ---- the board in the post office: who today's letter is for and how far it has come (Godot: _fill_board in orders.gd). Every name and note is a part of its own in the room (town_rooms.py)
r("function watchParcel(){\n", """let onBoard = '';
function fillBoard(room){
  const to = VIL.orders.rounds.to, who = G_.mail || to[today() % to.length][0], note = G_.mail ? 'carried' : G_.mailDay === today() ? 'delivered' : 'waiting';
  if (onBoard === who + note) return; onBoard = who + note;
  room.traverse(o => { if (o.name.startsWith('Mail_')) o.visible = o.name === 'Mail_' + who || o.name === 'Mail_' + note; });
}
function watchParcel(){
  if (here?.home === 'PostOffice' && here.node) fillBoard(here.node);
""")
# ---- the dark forest behind Clock Repair and on the ledge above Ridge Line Road: no doors, you just walk in and come out somewhere else; for now by way of a wood of its own (forest.py), a "room" without walls
r("ClockShop: {url: LOCAL ? 'clockshop_inside.glb'", "DarkForest: {url: LOCAL ? 'forest_inside.glb' : '/_blob/ff29cdc1581009277b23df681772255a'}, ClockShop: {url: LOCAL ? 'clockshop_inside.glb'")
r("return new THREE.Vector3(d.x + x*c + z*s, d.climb ?", "return new THREE.Vector3(d.x + x*c + z*s, d.y ? d.y : d.climb ?"); r("g.position.set(d.x, 0, d.z); g.rotation.y = d.rot;", "g.position.set(d.x, d.y || 0, d.z); g.rotation.y = d.rot;")
r("if (b.top === 6){", "if (b.top >= 6){"); r("if (b.top !== 6 && ey", "if (b.top < 6 && ey")
r("scene.background = now ? srgb(.2,.13,.09) : o.sky;", "const dark = w?.light === 'dark'; scene.background = dark ? srgb(.05,.075,.11) : now ? srgb(.2,.13,.09) : o.sky;")
r("scene.fog.density = now ? 0 : o.fog; scene.environmentIntensity = now ? .35 : o.env;", "scene.fog.density = dark ? .065 : now ? 0 : o.fog; scene.fog.color.copy(dark ? srgb(.05,.075,.11) : o.haze); scene.environmentIntensity = dark ? .06 : now ? .35 : o.env;"); r("OUTDOORS = {sky: scene.background,", "OUTDOORS = {haze: scene.fog.color.clone(), sky: scene.background,")
r("sun.color.copy(now ? srgb(1,.86,.68) : o.sun);", "sun.color.copy(dark ? srgb(.62,.74,1) : now ? srgb(1,.86,.68) : o.sun);"); r("hemi.color.copy(now ? srgb(1,.88,.72) : o.up); hemi.groundColor.copy(now ? srgb(.62,.48,.36) : o.down);", "hemi.color.copy(dark ? srgb(.52,.64,.95) : now ? srgb(1,.88,.72) : o.up); hemi.groundColor.copy(dark ? srgb(.10,.13,.16) : now ? srgb(.62,.48,.36) : o.down);")
r("  for (const s of inRoom.stairs ?? []) DOORS.push(", "  for (const n in inRoom.gates ?? {}) DOORS.push({gate: 1, x: inRoom.x + inRoom.gates[n][0], z: inRoom.z + inRoom.gates[n][1], rot: inRoom.gates[n][2]*Math.PI/180, wall: 0, stand: 0, front: 0, top: 0, hw: 0, trip: .65, off: 1.7, out: n});\n  for (const s of inRoom.stairs ?? []) DOORS.push(")
r("  for (const d of DOORS){ const s = doorSpot(d, 0, d.stand), far", """  for (const d of DOORS) if (d.gate){                      // the dark forest takes him in as he walks into it
    const dx = p.x-d.x, dz = p.z-d.z, c = Math.cos(d.rot), s = Math.sin(d.rot), out = dx*s + dz*c; if (Math.abs(dx*c - dz*s) < 1.6 && out < d.trip && out > -1 && Math.abs(p.y - (d.y || 0)) < .6 && player.moving && Math.cos(player.heading - d.rot) < -.3){ goThrough(d); return; }
  }
  for (const d of DOORS) if (!d.gate){ const s = doorSpot(d, 0, d.stand), far""")
r("doorRun = true; doorTo = null; Snd.play('door');\n  const room = d.to ?? d.in, stairs = !!d.climb;", "doorRun = true; doorTo = null; if (!d.gate) Snd.play('door');\n  const room = d.to ?? d.in, stairs = !!d.climb || !!d.gate;      // nothing to open there")
r("sun.intensity = now ? 1.2 : o.sunI;", "sun.intensity = dark ? .5 : now ? 1.2 : o.sunI;"); r("hemi.intensity = now ? 1 : o.hemiI;", "hemi.intensity = dark ? .8 : now ? 1 : o.hemiI;")
# the mushrooms there share the lamps' five lights, in colours of their own, and have no halo
r("  VIL.lamps.forEach((l, i) => {\n    const h = new THREE.Sprite(halo); h.position.fromArray(l); h.scale.setScalar(l[1] > 3 ? 1.7 : 1.1); scene.add(h);", "  VIL.lamps.forEach((l, i) => {\n    if (!l[3]){ const h = new THREE.Sprite(halo); h.position.fromArray(l); h.scale.setScalar(l[1] > 3 ? 1.7 : 1.1); scene.add(h); }")
r("const p = free.pop(); p.lamp = l; p.position.fromArray(l); }", "const p = free.pop(); p.lamp = l; p.position.fromArray(l); p.color.copy(l[3] === 1 ? srgb(.35,1,.9) : l[3] ? srgb(.72,.5,1) : srgb(1,.84,.62)); }")
r("(p.lamp[1] > 3 ? 26 : 5)*", "(p.lamp[3] ? 7 : p.lamp[1] > 3 ? 26 : 5)*")
# ---- low, round hills of turf that you can walk over (Godot: _hills in village.gd)
r("function layBridge(mat){", """function hillAt(x, z){
  for (const [hx, hz, rad, top] of VIL.hills){ const d = Math.hypot(x - hx, z - hz)/rad; if (d < 1) return top*(d < .4 ? 1 : .5 + .5*Math.cos(Math.PI*(d - .4)/.6)); }
  return 0;
}
function layHills(mat){
  for (const [hx, hz, rad, , tile] of VIL.hills){
    const geo = new THREE.PlaneGeometry(rad*2, rad*2, 20, 20).rotateX(-Math.PI/2).translate(hx, 0, hz), p = geo.attributes.position, uv = geo.attributes.uv;
    for (let i = 0; i < p.count; i++){ const y = hillAt(p.getX(i), p.getZ(i)); p.setY(i, y || -.004); uv.setXY(i, p.getX(i)/tile, p.getZ(i)/tile); }
    if (mat.vertexColors) geo.setAttribute('color', new THREE.BufferAttribute(new Float32Array(p.count*4).fill(1), 4));
    geo.computeVertexNormals(); const m = new THREE.Mesh(geo, mat); m.receiveShadow = true; scene.add(m);
  }
}
function layBridge(mat){""")
r("layBridge(mats.cobble);", "layBridge(mats.cobble); layHills(mats.turf);")
r("  for (const q of VIL.raised) if (x < q.x1", "  const hill = hillAt(x, z); if (hill) return hill;\n  for (const q of VIL.raised) if (x < q.x1")
# ---- the Spare Spring, which gets a toy up that is out of action, and treasure chests (chests.js)
r("""'Patch Kit':{price:8, mend:.25, note:"restores 25% of one fighter's Health"}}, HOLD""", """'Patch Kit':{price:8, mend:.25, note:"restores 25% of one fighter's Health"}, 'Spare Spring':{wake:.25, note:'gets a knocked-out toy up with 25% Health'}}, HOLD""")
r("// mend = share of full health it gives back to one of your side (no help for a toy that is out of action)\n", "// price = at the market stall (without one it can't be bought); mend = share of full health it gives back to one of your side (no help for a toy that is out of action); wake = only for such a toy: gets it up with this share\n")
r("canMend = (health, most) => health >= 1 && Math.ceil(health) < most;", "canUse = (n, health, most, toy) => CONSUMABLES[n].wake ? toy && health < 1 : health >= 1 && Math.ceil(health) < most;")
r("G_.consumables[n]--; return Math.min(", "G_.consumables[n]--; return CONSUMABLES[n].wake ? Math.ceil(most*CONSUMABLES[n].wake) : Math.min(")
r("b.disabled = !canMend(hp, most);", "b.disabled = !canUse(using, hp, most, i > 1);")
r("...Object.entries(CONSUMABLES).map(([k, c], i)", "...Object.entries(CONSUMABLES).filter(([, c]) => c.price).map(([k, c], i)")
r("sells Patch Kits.', 'No blueprints", "sells Patch Kits, and treasure chests hold things too.', 'No blueprints")
r("canMend(f.hp, f.stats.hp), f.hp > 0", "canUse(using, f.hp, f.stats.hp, i > 0), f.hp > 0")
r("pickAction = (which, who) => new Promise(ok => { choose = ok; menu(which, who); });", "pickAction = (which, who, using) => new Promise(ok => { choose = ok; menu(which, who, using); });      // using: the consumable picked"); r("await pickAction(which, who);", "await pickAction(which, who, move);"); r("function menu(which, who){", "function menu(which, who, using){")
r("  say(`You use a ${n} on ${f === B.me ? 'yourself' : 'your ' + f.name}.`);", """  say(`You use a ${n} on ${f === B.me ? 'yourself' : 'your ' + f.name}.`);
  if (before <= 0){ Object.assign(f, {charged:false, guard:false, dizzy:0, down:0}); f.body.play(f.heap ? 'Rebuild' : 'Idle'); f.heap = false; fillCard(f); say(`Your ${f.name} is wound up and back on its feet!`); }      // nothing is left of what was wrong with it
 """)
r("consumables:{}, mail:'', mailDay:0, orders:0,", "consumables:{}, chests:[], mail:'', mailDay:0, orders:0,"); r("parcel:false, consumables:{}, mail:'', mailDay:0,", "parcel:false, consumables:{}, chests:[], mail:'', mailDay:0,")
r("consumables:G_.consumables, mail:G_.mail,", "consumables:G_.consumables, chests:G_.chests, mail:G_.mail,"); r("  G_.mail = person(d.mail) ?", "  G_.chests = VIL.chests.map(c => c.id).filter(k => d.chests?.includes(k));\n  G_.mail = person(d.mail) ?")
r("function findSeat(){", open(BS+r'\chests.js', encoding='utf-8-sig').read().replace('\r\n', '\n')+"function findSeat(){")
r("useShop() || useDoor() || useSeat()", "useShop() || useDoor() || openChest() || useSeat()", 2); r("findDoor(); findSeat();", "findDoor(); findSeat(); findChest();")
r("  if (seatTo){ TALK.label = 'Sit';", "  if (talkTo || atStall || doorTo) chestTo = null; if (chestTo){ seatTo = null; TALK.label = 'Open chest'; doorHead.root.position.set(chestTo.x, 0, chestTo.z); }\n  if (seatTo){ TALK.label = 'Sit';")
r("  doorTo || seatTo ? placeOver($('talk'), doorHead, doorTo ? 1.95 : 1.25, true)", "  doorTo || seatTo || chestTo ? placeOver($('talk'), doorHead, doorTo ? 1.95 : chestTo ? 1.15 : 1.25, true)")
r("seatTo ? 'Sit' : 'Bonk';", "seatTo ? 'Sit' : chestTo ? 'Unlock' : 'Bonk';"); r("Sit:'Sit on the bench',", "Sit:'Sit on the bench', Unlock:'Open the treasure chest',")
r("$('bBonk').textContent = doing;", "$('bBonk').textContent = doing === 'Unlock' ? 'Open' : doing;")
r("updateCard(); updateTalk(); }", "updateCard(); updateTalk(); stepChests(real); }")
# ---- the Clockwork Swan, who lives only in the dark forest, and a battle screen for that forest (at_forest in layout.py, forest_kit.py)
r("  cannon: {name:'Tin Cannon',", """  swan: {name:'Clockwork Swan', type:'tin', role:'Fragile striker', special:'swan_song', hp:16, atk:10, def:2, spd:7, luck:5, up:{hp:2.7, atk:2, def:.5, spd:1, luck:.5},
    rarity:'Uncommon', cost:{tin:3, glass:1}, xp:6, scale:1.1, cz:0, walk:.45, hitT:.25, top:.95, key:'SwanKey', keyAxis:[0,1,0], wheels:['SwanCogs_Front','SwanCogs_Back'], gears:{SwanGear1:1, SwanGear2:-1.5, SwanGear3:-2}, shout:'Tick-tock!',      // gears = clockwork that shows: how fast each turns, and which way
    drum:[['SwanNeck', [0,1,.12], [0,.7,.72], 1, .12], ['SwanWing_L', [.25,.45,-.85], [.95,.75,-.35], 1, .14], ['SwanWing_R', [-.25,.45,-.85], [-.95,.75,-.35], 1, .14]]},
  cannon: {name:'Tin Cannon',""")
r("  cork: {name:'Cork Shot',", "  swan_song: {name:'Swan Song', note:\"Stronger the more it's hurt\", power:1.1, hurt:.9, rest:3},      // hurt = this much is added to its power as its own Health runs out\n  cork: {name:'Cork Shot',")
r("*m.power*(big ?", "*(m.power + (m.hurt || 0)*(1 - a.hp/a.stats.hp))*(big ?")
r("{key:'cannon', url: LOCAL", "{key:'swan', url: LOCAL ? 'clockwork_swan.glb' : '/_blob/63b384d2b3e0c2c65947f38b0ab20e77'}, {key:'cannon', url: LOCAL")
r("{way: VIL.trail3, who: ['dove', 'goose', 'fairy'], n: 6}]", "{way: VIL.trail3, who: ['dove', 'goose', 'fairy'], n: 6}, {way: VIL.trail4, who: ['windup_rat', 'cannon', 'swan'], n: 6}]"); r("(Station Lane East, Station Lane South, Ridge Line Road)", "(Station Lane East, Station Lane South, Ridge Line Road, the dark forest)")
r("...VIL.trail3], offPath", "...VIL.trail3, ...VIL.trail4], offPath")
r("const forToys = (x, z) => ", "const inForest = p => roomAt(p.x)?.light === 'dark';\nconst forToys = (x, z) => x > INDOORS ? offPath(x, z) < .7 : ")
r("wide = path === 1 ? [2.6, 1] : [1, 2.6];", "wide = path === 1 ? [2.6, 1] : path === 3 ? [.3, .3] : [1, 2.6];"); r("the second path runs south, the others along x", "the second path runs south, the first and third along x"); r("if ((path === 2 || x > 29)", "if ((path >= 2 || x > 29)")
r("  if (onRidgeRoad(player.root.position)) been[2]", "  if (inForest(player.root.position)) been[3] = true; else if (been[3]) stockPath(3);\n  if (onRidgeRoad(player.root.position)) been[2]")
r("const SKATES = {url:", "const SHROOMS = {url: LOCAL ? 'forest_kit.glb' : '/_blob/20480c94480371e320d47c7c9f919507'};\nconst SKATES = {url:")
r("WAITING, HOME, SKATES]", "WAITING, HOME, SKATES, SHROOMS]"); r(" + 8 + CREATURES.length), loadSave()])", " + 8 + CREATURES.length), load(SHROOMS, CHARS.length + PICKUPS.length + MINIS.length + 9 + CREATURES.length), loadSave()])"); r("wait_, home_, skates]) => {", "wait_, home_, skates, shrooms]) => {")
r("...house.scene.children]) kit.scene.add(c);", "...house.scene.children, ...shrooms.scene.children]) kit.scene.add(c);")
r("g.from = a.from; g.name = a.name;", "g.from = a.from; g.name = a.name; g.glow = a.glow || [];")
r("  stash = scene.children.filter(o => o.visible && !keep.has(o));", "  show.glow.forEach((l, i) => { const p = lampLights[i]; p.lamp = null; p.position.fromArray(l).add(STAGE); p.color.copy(mushroomLight(l[3])); p.intensity = 9; keep.add(p); });      // glowing mushrooms borrow the lamps' lights\n  stash = scene.children.filter(o => o.visible && !keep.has(o));")
r("    const v = a => new THREE.Vector3(...a).normalize();\n", "    this.gears = Object.entries(info.gears || {}).map(([n, s]) => [get(n), s]); const v = a => new THREE.Vector3(...a).normalize();\n")
r("    this.key?.rotateOnAxis(", "    for (const [o, s] of this.gears) o.rotateZ(dt*s*(walk || this.roll ? 4 : 1.2));\n    this.key?.rotateOnAxis("); r("return [s.key, s.shot,", "return [s.key, s.shot, ...Object.keys(s.gears || {}),")
r("p.color.copy(l[3] === 1 ? srgb(.35,1,.9) : l[3] ? srgb(.72,.5,1) : srgb(1,.84,.62));", "p.color.copy(l[3] ? mushroomLight(l[3]) : srgb(1,.84,.62));"); r("let haloMat = null;", "const mushroomLight = k => k === 1 ? srgb(.35,1,.9) : srgb(.72,.5,1);\nlet haloMat = null;")
r("function surroundings(){\n", "function surroundings(){\n  if (B) return;                                         // a battle keeps the light of the place it began in\n")
# ---- a line stays up for as long as it takes to read
r("if (said !== talkTo.def.line){ talkTo.talkLeft = 5; talkTo.wait = 5.4; }", "if (!talkTo.def.lessons || said !== talkTo.def.line){ talkTo.talkLeft = said === talkTo.def.line ? clamp(said.length*.05, 2.2, 7) : 5; talkTo.wait = talkTo.talkLeft + .4; }")
# ---- Avery, Tin's pet cannon: a toy that lives with somebody. It moves about like the denizens do, so only its looks differ
r("this.model = gltf.scene; this.model.scale.setScalar(MINI_SCALE*def.size); this.speed", "this.speed")
r(" this.root.add(this.model);\n    \n    const clip = n => gltf.animations.find(a => a.name === n || a.name === n + '_loop');\n    this.mixer = new THREE.AnimationMixer(this.model);\n    [this.idle, this.walk, this.chompA] = ['Idle','Walk','Chomp'].map(n => this.mixer.clipAction(clip(n)));\n    this.chompA.setLoop(THREE.LoopOnce); this.chompDur = clip('Chomp').duration;\n    this.idle.play(); this.walk.play(); this.idle.time = Math.random()*2;", " this.build(gltf);")
r("  pick(blocked){                           // next point", "  build(gltf){                             // what it looks like, and its moves\n    this.model = gltf.scene; this.model.scale.setScalar(MINI_SCALE*this.def.size); this.root.add(this.model);\n    const clip = n => gltf.animations.find(a => a.name === n || a.name === n + '_loop');\n    this.mixer = new THREE.AnimationMixer(this.model);\n    [this.idle, this.walk, this.chompA] = ['Idle','Walk','Chomp'].map(n => this.mixer.clipAction(clip(n)));\n    this.chompA.setLoop(THREE.LoopOnce); this.chompDur = clip('Chomp').duration;\n    this.idle.play(); this.walk.play(); this.idle.time = Math.random()*2;\n  }\n" + "  pick(blocked){                           // next point")
r("class Guard {", """class Pet extends Mini {                                 // def.pet = its species; it never fights
  build(){ this.body = new ToyBody(this.def.pet); this.model = this.body.root; this.model.scale.setScalar(this.def.size); this.root.add(this.model); }
  talk(to){ this.talkLeft = 2.2; this.look = to; this.wait = this.talkLeft + .4; this.body.play('Attack'); }
  animate(){ this.body.play(this.wait > 0 ? 'Idle' : 'Walk'); this.model.rotation.y = this.heading; }
}
class Guard {""")
r("minis = VIL.npcs.map(n => {", "minis = VIL.npcs.map(n => { if (n.pet) return new Pet(null, {...n, line: n.name + ': ' + n.line});")
# ---- the great clock's chest: a surprise that you can win again every day (chests.js, draw_prize in game_state.gd), and the two toys whose blueprints are only in there
r("chests:[], mail:'', mailDay:0, orders:0,", "chests:[], mail:'', mailDay:0, woundDay:0, orders:0,"); r("chests:[], mail:'', mailDay:0, level:1", "chests:[], mail:'', mailDay:0, woundDay:0, level:1")
r("mail_day:G_.mailDay,", "mail_day:G_.mailDay, wound_day:G_.woundDay,"); r("G_.mailDay = d.mail_day|0;", "G_.mailDay = d.mail_day|0; G_.woundDay = d.wound_day|0;")
r("TALK.label = 'Open chest';", "TALK.label = canWind(chestTo) ? 'Wind the clock' : 'Open chest';"); r(": chestTo ? 'Unlock' :", ": chestTo ? canWind(chestTo) ? 'Wind' : 'Unlock' :"); r("stepChests(real); }", "stepChests(real); stepClock(real); }")
r("#toast.show{opacity:1}", "#toast.show{opacity:1;white-space:pre;text-align:center}")
r("  swan: {name:'Clockwork Swan',", """  cog_soldier: {name:'Cog Soldier', type:'tin', role:'All-rounder', special:'broad_slash', hp:25, atk:7, def:5, spd:6, luck:4, charm:4, up:{hp:3.9, atk:1.5, def:1, spd:.9, luck:.4, charm:.2},      // made of cogs: strides, levels its needle to strike, and gets stuck for a moment now and then
    rarity:'Rare', cost:{tin:4, wood:1}, xp:6, scale:1.15, cz:0, walk:.45, hitT:.42, top:.9, key:'SoldierKey', keyAxis:[0,0,1], gears:{SoldierGear1:1, SoldierGear2:-1.4, SoldierGear3:1.8}, legs:['SoldierLeg_L','SoldierLeg_R'], blade:'SoldierArm_R', jams:true, shout:'Click-clack!'},
  watch_fairy: {name:'Pocket Watch Fairy', type:'glass', role:'Quick time-bender', special:'slow_time', hp:21, atk:7, def:3, spd:12, luck:7, charm:5, up:{hp:3.2, atk:1.4, def:.7, spd:1.7, luck:.7, charm:.2},      // a pocket watch with wings
    rarity:'Rare', cost:{glass:3, tin:2}, xp:6, scale:1.1, cz:0, walk:.5, hitT:.25, top:1.05, hover:.16, wings:['WatchWing_L','WatchWing_R'], gears:{WatchHour:-.12, WatchMinute:-1.4}, shout:"Time's up!", drum:[['WatchChain', [-.2,-1,.1], [.35,-1,-.15], 1, .6]]},
  swan: {name:'Clockwork Swan',""")
r("{key:'swan', url: LOCAL", "{key:'cog_soldier', url: LOCAL ? 'cog_soldier.glb' : '/_blob/5b593b46b40084aceb53efced9690965'}, {key:'watch_fairy', url: LOCAL ? 'watch_fairy.glb' : '/_blob/51ae2544351072ccd3581dfcf2a4adcf'}, {key:'swan', url: LOCAL")
r("  swan_song: {name:'Swan Song',", "  broad_slash: {name:'Broad Slash', note:'Hits two at once', power:.8, two:true, rest:3}, slow_time: {name:'Slow Time', note:'Slows them all down', power:.6, all:true, sure:true, slow:true, rest:3},      // two = also hits the one standing nearest to its target, slow = see SLOW\n  swan_song: {name:'Swan Song',")
r("const battleState = () => ({", "const SLOW = .35;      // added to your chance to dodge the next attack of someone slowed, and to the chance that the next hit on them is a big one\nconst battleState = () => ({late:0, open:0, ")
r("Math.random() < dodgeChance(a.stats, t.stats))", "Math.random() < dodgeChance(a.stats, t.stats) + (a.late ? SLOW : 0))"); r("big = Math.random() < bigChance(a.stats),", "big = Math.random() < bigChance(a.stats) + (t.open ? SLOW : 0),")
r("f.down = Math.max(0, f.down-1); }", "for (const k of ['down', 'late', 'open']) f[k] = Math.max(0, f[k]-1); }")
r("const aimedAt = () => { const m = BATTLE_MOVES[B.plan.move]; return !m.power ? [] : m.all ? standing(team(true)) : [B.plan.at]; };", """const struckBy = (id, t) => {                                  // whom a move aimed at one of them hits: that one, everybody, or also the one standing nearest to it
  const m = BATTLE_MOVES[id], up = standing(team(t.mine)); return !m.power ? [] : m.all ? up : up.sort((a, b) => a.at.distanceTo(t.at) - b.at.distanceTo(t.at)).slice(0, m.two ? 2 : 1);
};
const aimedAt = () => struckBy(B.plan.move, B.plan.at);""")
r("${m.all ? 'all of you' : at === B.me ? 'you' : 'your ' + at.name}!`", "${m.all ? 'all of you' : team(true).filter(f => aimedAt().includes(f)).map(f => f === B.me ? 'you' : 'your ' + f.name).join(' and ')}!`"); r("const {who, move, at} = B.plan, m = BATTLE_MOVES[move]", "const {who, move} = B.plan, m = BATTLE_MOVES[move]", 2)
r("if (m.power && !m.all) list.push([at, 'Target', '#ff8c73']);", "if (m.power && !m.all) for (const f of aimedAt()) list.push([f, 'Target', '#ff8c73']);")
r("if (up.length === 1 || m.all || !m.power)", "if (up.length <= (m.two ? 2 : 1) || m.all || !m.power)")
r("targets = m.all ? team(!a.mine).filter(f => f.hp > 0) : [t], way = t.at.clone().sub(a.at).normalize();", "targets = struckBy(id, t), goal = targets.reduce((s, f) => s.add(f.at), new THREE.Vector3()).divideScalar(targets.length), way = goal.clone().sub(a.at).normalize();      // goal: between them, if there are two")
r("await slide(a.node, t.at.clone().addScaledVector(way, -.95),", "await slide(a.node, goal.clone().addScaledVector(way, -.95),")
r("q.dizzy = m.dizzy; dazed = q; }\n", "q.dizzy = m.dizzy; dazed = q; }\n      q.open = 0; if (hit.dmg && m.slow && q.hp > 0) q.late = q.open = 2;      // until the end of the next round, or until it is used up\n")
r("a.charged = false; a.dizzy = 0; if (m.falls)", "a.charged = false; a.dizzy = a.late = 0; if (m.falls)")
r("  if (m.heal){ Snd.play('heal');\n", "  if (m.slow){ await wait(.4); Snd.play('dizzy'); for (const q of targets) if (q.late){ popText(q.at.x, q.top, q.at.z, 'Slowed!', '#99d9ff'); fillCard(q); } }\n  if (m.heal){ Snd.play('heal');\n")
r("f.heap && 'In pieces', aim", "(f.late || f.open) && 'Slowed', f.heap && 'In pieces', aim")
r("Hit:[[0,0],[.09,.3]", "Slash:[[0,0],[.28,-1],[.48,1.15],[.6,1.15],[.9,0]], Hit:[[0,0],[.09,.3]"); r("const MOVES = {Attack:", "const LEVEL = [[0,0],[.22,Math.PI/2],[.6,Math.PI/2],[.9,0]];      // the arm with the needle, in a slash\nconst MOVES = {Attack:")
r("    if (src.animations.length){\n", "    this.legs = (info.legs || []).map(get); this.blade = info.blade && get(info.blade); this.jam = info.jams ? rnd(1.5, 6) : Infinity;      // jam: seconds until its works get stuck for a moment; below zero = stuck\n    if (src.animations.length){\n")
r("if (this.mixer) this.fade(n); else {", "if (this.blade && n === 'Attack'){ this.act = 'Slash'; this.at = 0; this.jam = Math.max(this.jam, 2); } else if (this.mixer) this.fade(n); else {")
r("p.rotation[this.act === 'Attack' ? 'x' : 'z'] = kf(MOVES[this.act], this.at); if (!down && this.at > .5) this.act = null; }", """p.rotation[this.act === 'Attack' ? 'x' : this.act === 'Slash' ? 'y' : 'z'] = kf(MOVES[this.act], this.at); if (!down && this.at > (this.act === 'Slash' ? .9 : .5)) this.act = null; }
    if (this.blade) this.blade.rotation.x = this.act === 'Slash' ? kf(LEVEL, this.at) : 0;""")
r("    this.t += dt*(walk ? 11 : 3); p.scale.y", """    this.jam -= dt; if (this.jam < 0){                       // stuck: it shudders on the spot, and then everything runs again
      if (this.jam < -.55 || this.act) this.jam = rnd(3.5, 8); else { const j = Math.sign(Math.sin(this.jam*95))*.045; p.rotation.set(j*.6, j, 0); return; }
    }
    this.legs.forEach((l, i) => { l.rotation.x += ((walk ? (1-2*i)*.5*Math.sin(this.t*.8) : 0) - l.rotation.x)*Math.min(1, dt*14); });
    this.t += dt*(walk ? 11 : 3); p.scale.y""")
r("return [s.key, s.shot,", "return [s.key, s.shot, s.blade, ...(s.legs || []),")
# light copies of the models, made by slim_all.ps1
# (upload changed ones to the artifact as assets, then put their new ids here)
import re as _re
for _f, _id in {'green':'78250dbd0b56268853f5b86601faa155', 'red':'c09c43f6fe03ad7281062ba46802f1c8', 'blue':'c5242ab70650853ae7e2f110b5896c35', 'mini_green':'8b19f5f7f43b21654f8cab764b251408', 'mini_red':'ad63a8fe97de5ef19f0c05b7adf26e31', 'mini_blue':'d5ac9307c071cb728d2e8030f57f9fdf', 'mini_guide':'bae2d0a46181555640cd967be8b2480e', 'rat_soldier':'d5757a9601b5a24bb6763a87bae7c87c', 'teddy_drummer':'b51de0ec3bd34fa02c79837456c39c13', 'toy_train':'3fd3e49a29ebc29cc2968166a497b512', 'glass_goose':'57ac3a8f79df9eaab7e3b1c2b2696942', 'windup_fairy':'89803eddd48f5163987ef00e931dd3a3', 'village_kit':'5355c3664ee53f0752c6c33831338198', 'station_kit':'eeead59d1c685872e82f197bb1e2a102'}.items():
    t, _n = _re.subn(r"'"+_f+r"\.glb'( *): '/_blob/[0-9a-f]+'", "'"+_f+".glb' : '/_blob/"+_id+"'", t); assert _n == 1, (_f, _n)
import shutil as _s
for _a, _b in {'green':'green', 'red':'red', 'blue':'blue', 'nutcracker_mini_green':'mini_green', 'nutcracker_mini_red':'mini_red', 'nutcracker_mini_blue':'mini_blue', 'nutcracker_mini_guide':'mini_guide', 'rat_soldier':'rat_soldier', 'teddy_drummer_game':'teddy_drummer', 'toy_train':'toy_train', 'glass_goose':'glass_goose', 'windup_fairy':'windup_fairy', 'village_kit':'village_kit'}.items():
    _s.copy(r'C:\BlenderAndAI\assets\models\slim'+'\\'+_a+'.glb', V2+'\\'+_b+'.glb')
_s.copy(r'C:\BlenderAndAI\assets\models\slim\home_kit.glb', V2+r'\home_kit.glb')
_s.copy(r'C:\BlenderAndAI\assets\models\roller_skates.glb', V2+r'\roller_skates.glb')
_s.copy(r'C:\BlenderAndAI\assets\models\keepsakes.glb', V2+r'\keepsakes.glb')
_s.copy(r'C:\BlenderAndAI\assets\models\paper_dove.glb', V2+r'\paper_dove.glb')
for _f in ('clockwork_swan', 'slim\\forest_kit', 'cog_soldier', 'watch_fairy'): _s.copy(r'C:\BlenderAndAI\assets\models'+'\\'+_f+'.glb', V2+'\\'+_f.split('\\')[-1]+'.glb')
_s.copy(r'C:\BlenderAndAI\assets\models\tin_cannon.glb', V2+r'\tin_cannon.glb')
_s.copy(r'C:\BlenderAndAI\assets\models\station_inside.glb', V2+r'\station_inside.glb')
_s.copy(r'C:\BlenderAndAI\assets\models\house_inside.glb', V2+r'\house_inside.glb')
for _k in ('pip', 'maple', 'figgy', 'ours', 'post', 'tower1', 'tower2', 'tower3', 'shop', 'clockshop', 'slim\\forest'): _s.copy(r'C:\BlenderAndAI\assets\models'+'\\'+_k+'_inside.glb', V2+'\\'+_k.split('\\')[-1]+'_inside.glb')
_s.copy(r'C:\BlenderAndAI\assets\models\block_golem.glb', V2+r'\block_golem.glb')
_s.copy(r'C:\BlenderAndAI\assets\models\friend.glb', V2+r'\friend.glb')
_s.copy(r'C:\BlenderAndAI\assets\models\post_kit.glb', V2+r'\post_kit.glb')
_s.copy(r'C:\BlenderAndAI\assets\models\slim\station_kit.glb', V2+r'\station_kit.glb')
# ---- quirks (see toyStats): rolled for a new toy; one from an older save gets its own now, once
r("function addToy(species, level){ G_.toys.push({species, level, xp:0, hp:statsOf(species, level).hp});", "function addToy(species, level){ const t = {species, level, xp:0, quirk:rollQuirk(species)}; t.hp = ownStats(t).hp; G_.toys.push(t);")
r("return {species:t.species, level, xp:t.xp|0, hp:statsOf(t.species, level).hp}; });", "const known = goodQuirk(t.quirk), o = {species:t.species, level, xp:t.xp|0, quirk:known ? t.quirk : rollQuirk(t.species)}; if (!known) newQuirks = true; o.hp = ownStats(o).hp; return o; });")
r("function applySave(d){\n", "let newQuirks = false;\nfunction applySave(d){\n"); r("loadPath(); if (anew) saveGame();", "loadPath(); if (anew || newQuirks) saveGame(); newQuirks = false;")
r("window.__game = {toyStats,", "window.__game = {toyStats, ownStats, rollQuirk,")
r("!!sayer && sayer.talkLeft > 0);", "!!sayer && sayer.talkLeft > 0 && sayer.root.position.distanceTo(player.root.position) < 20);")      # nobody is heard from further away
# ---- Gregg, who runs the keepsake shop. He stands behind the counter, where nobody can come close enough to talk to him with E: he says hello once a visit
r("let atStall = false, stallFar = false,", "let atStall = false, stallFar = false, greeted = false,")
r("function useShop(){", "function gregg(text){ const g = minis.find(m => m.def.name === 'Gregg'); personSays(g, 'Gregg: ' + text, 3.5); }\nfunction useShop(){")
r("  atStall = !talkTo && !doorRun && stallDist(p) < SHOP_REACH;", "  atStall = !talkTo && !doorRun && stallDist(p) < SHOP_REACH; if (atStall && stallAt(p) !== STALL && !greeted){ greeted = true; gregg('Welcome, welcome! Every keepsake on this counter has a story. Have a look!'); } else if (stallDist(p) > 20) greeted = false;")
r("G_.keepsakes.push(name);", "G_.keepsakes.push(name); gregg('Good choice! It suits you.');")
r("placeOver($('talk'), doorHead, 1, !$('shop').classList.contains('show'))", "placeOver($('talk'), doorHead, 1, !$('shop').classList.contains('show') && !(sayer?.def.name === 'Gregg' && sayer.talkLeft > 0))")      # not over his words
# ---- the highest level: no use for XP orbs any more
r("replaceChildren(n ? offer('XP Orb', note, ORB_PRICE, buyOrb)", "replaceChildren(G_.level === LEVEL_MAX ? row('XP Orb', note, 'Top level', false) : n ? offer('XP Orb', note, ORB_PRICE, buyOrb)")
r("function buyOrb(){\n", "function buyOrb(){\n  if (G_.level === LEVEL_MAX) return;      // it would be wasted\n")
r("window.__game = {toyStats,", "window.__game = {toyStats, dodgeChance, bigChance, addToyXP, buyOrb,")
# ---- Charm (the sixth stat), the base chance to dodge, running by Speed, and a bonus to pick for a toy every ten levels
import re as _re
for _k, (_c, _u) in {'nutcracker':(3,.2), 'rat':(2,.1), 'friend':(5,.3), 'train':(3,.15), 'windup_rat':(3,.2), 'fairy':(5,.2), 'bear':(6,.25), 'goose':(2,.1), 'dove':(5,.2), 'cannon':(2,.15), 'golem':(4,.15), 'swan':(4,.2)}.items():
    _old = _re.search(r"\n  %s: \{name:.*?luck:[\d.]+, up:\{.*?luck:[\d.]+\}" % _k, t)[0]; _new = _re.sub(r"(luck:[\d.]+)(, up:\{.*?luck:[\d.]+)\}$", lambda m: f"{m[1]}, charm:{_c}{m[2]}, charm:{_u}}}", _old); assert _new != _old; r(_old, _new)
r("spd:'Speed', luck:'Luck'}", "spd:'Speed', luck:'Luck', charm:'Charm'}"); r("const STATS = ['hp','atk','def','spd','luck'], POINT = [3, 1, 1, 1, 1],", "const STATS = ['hp','atk','def','spd','luck','charm'], POINT = [3, 1, 1, 1, 1, 1],")
r("const q = [0, 0, 0, 0, 0], base", "const q = STATS.map(() => 0), base"); r("q[Math.floor(Math.random()*5)]++", "q[Math.floor(Math.random()*q.length)]++"); r("while (r >= 0 && k < 4);", "while (r >= 0 && k < q.length - 1);")
r("Array.isArray(q) && q.length === 5 &&", "Array.isArray(q) && q.length === STATS.length &&")
r("const ownStats = t => Object.fromEntries(", """// milestones: every ten levels you pick one of two small bonuses for a toy, for good (t.marks: which ones so far)
// up = share of a stat it gets on top, big and dodge = added to those chances, team = its team boosts are this much stronger,
// mends = share of full health it gets back each round, quick = rounds its special is ready sooner, wind = stays up once per battle
const MILESTONES = [
  [{name:'Fresh Paint', note:'+10% Health', up:['hp', .1]}, {name:'Oiled Joints', note:'+10% Speed', up:['spd', .1]}],
  [{name:'Tight Screws', note:'+10% Attack', up:['atk', .1]}, {name:'Extra Glue', note:'+10% Defense', up:['def', .1]}],
  [{name:'Glitter', note:'+5% chance of a big hit', big:.05}, {name:'Polish', note:'+5% chance to dodge', dodge:.05}],
  [{name:'Good Company', note:'Team boosts 10% stronger', team:.1}, {name:'Spare Parts', note:'Mends 3% each round', mends:.03}],
  [{name:'Well Wound', note:'Special ready a round sooner', quick:1}, {name:'Second Wind', note:'Stays up once per battle', wind:1}]], MILESTONE_EVERY = 10;
const marksOf = t => (t.marks || []).map((w, i) => MILESTONES[i][w]), perk = (t, sort) => marksOf(t).reduce((a, m) => a + (m[sort] || 0), 0);
const milestoneDue = t => { const n = (t.marks || []).length; return n < Math.min(Math.floor(t.level/MILESTONE_EVERY), MILESTONES.length) ? (n + 1)*MILESTONE_EVERY : 0; };      // the level it still has to pick a bonus for, or 0
function pickMilestone(t, which){ if (!milestoneDue(t)) return; t.marks = [...(t.marks || []), which]; saveGame(); }
const ownStats = t => { const s = bareStats(t); for (const {up} of marksOf(t)) if (up) s[up[0]] = Math.max(s[up[0]] + 1, Math.round(s[up[0]]*(1 + up[1]))); return s; };      // before its party changes them
const teamBoost = t => TEAM[SPECIES[t.species].type][1]*mates(t)*(1 + Math.min((ownStats(t).charm + meStats().charm)*.01, .3) + perk(t, 'team'));      // its Charm and yours make it stronger: 1% per point, 30% at most
const bareStats = t => Object.fromEntries(""")
r("*(t.level - 1) + 1e-6))]; }));      // before its party changes them", "*(t.level - 1) + 1e-6))]; }));")
r("const [u, more, d, less] = TEAM[SPECIES[t.species].type]; s[u] *= 1 + more*n; s[d] *= 1 - less*n; s.hp = Math.round(s.hp); } return s; }", "const [u, , d, less] = TEAM[SPECIES[t.species].type]; s[u] *= 1 + teamBoost(t); s[d] *= 1 - less*n; s.hp = Math.round(s.hp); } s.big = perk(t, 'big'); s.dodge = perk(t, 'dodge'); return s; }")
r("const n = mates(t), [u, more, d, less] = TEAM[SPECIES[t.species].type], pc = v => Math.round(v*n*100) + '%';", "const n = mates(t), [u, , d, less] = TEAM[SPECIES[t.species].type], pc = v => Math.round(v*100) + '%';")
r("+${pc(more)}, ${STAT_NAMES[d]} -${pc(less)}", "+${pc(teamBoost(t))}, ${STAT_NAMES[d]} -${pc(less*n)}")
r("const dodgeChance = (a, t) => clamp((t.luck - a.luck)*.01, 0, .3);        // only the luckier one can", "const dodgeChance = (a, t) => clamp(.03 + Math.max(t.luck - a.luck, 0)*.01, 0, .3) + (t.dodge || 0);        // 3% for everybody, more for the luckier one")
r("const bigChance = a => clamp(a.luck*.01, 0, .4);", """const bigChance = a => clamp(a.luck*.01, 0, .4) + (a.big || 0);
// getting away: 75%, and 2% more or less per point of Speed the fastest of yours is ahead of or behind the fastest of theirs. Better with each try
const runChance = (yours, theirs, tries) => { const top = side => Math.max(...side.map(f => f.stats.spd)); return clamp(.75 + (top(yours) - top(theirs))*.02, .4, 1) + tries*.2; };""")
r("f.rest[id] = BATTLE_MOVES[id].rest + 1; };", "f.rest[id] = BATTLE_MOVES[id].rest + 1 - (f.quick || 0); };")
# the save file
r("xp:t.xp, quirk:t.quirk}))", "xp:t.xp, quirk:t.quirk, marks:t.marks || []}))")
r("const known = goodQuirk(t.quirk), o = {species:t.species, level, xp:t.xp|0, quirk:known ? t.quirk : rollQuirk(t.species)}; if (!known) newQuirks = true;", "if (Array.isArray(t.quirk) && t.quirk.length === 5) t.quirk.push(0);      // from before there was Charm\n    const known = goodQuirk(t.quirk), o = {species:t.species, level, xp:t.xp|0, quirk:known ? t.quirk : rollQuirk(t.species), marks:[]}; if (!known) newQuirks = true;\n    for (const m of Array.isArray(t.marks) ? t.marks : []) if (milestoneDue(o)) o.marks.push(clamp(m|0, 0, 1));\n   ")
# battles
r("if (!f.hp) b.play('Defeat'); B.my.push(f);", "f.quick = perk(t, 'quick'); f.mends = perk(t, 'mends'); f.wind = perk(t, 'wind') > 0; if (!f.hp) b.play('Defeat'); B.my.push(f);")
r("  if (act === 'run'){ say('You got away!'); await wait(.8); return 'run'; }\n  if (CONSUMABLES[act])", """  if (act === 'run'){
    if (SPECIES[B.foes.at(-1).species].friendly || Math.random() < chanceToRun()){ say('You got away!'); await wait(.8); return 'run'; }
    B.tries = (B.tries || 0) + 1; Snd.play('miss'); say("You couldn't get away!"); await wait(.9); await useMove(them, theirTarget, reply);      // that was your turn
  } else if (CONSUMABLES[act])""")
r("async function round(){\n", "const chanceToRun = () => runChance(standing(team(true)).filter(f => !f.down), standing(B.foes), B.tries || 0);\nasync function round(){\n")
r("set(3, 'Run', 'run', true, '', 'var(--orange)');", "set(3, 'Run', 'run', true, SPECIES[B.foes.at(-1).species].friendly ? '' : Math.min(Math.round(chanceToRun()*100), 100) + '% chance', 'var(--orange)');")
r("const tired = worn().toyHeal ? B.my.filter(f => f.hp > 0 && f.hp < f.stats.hp) : [];", "const share = worn().toyHeal || 0, tired = B.my.filter(f => share + f.mends > 0 && f.hp > 0 && f.hp < f.stats.hp);")
r("Math.ceil(f.stats.hp*worn().toyHeal)", "Math.ceil(f.stats.hp*(share + f.mends))"); r("say('The music box plays for your toys.');", "say(share ? 'The music box plays for your toys.' : tired.length === 1 ? `Your ${tired[0].name} mends itself.` : 'Your toys mend themselves.');")
r("  setHp(t, t.hp - hit.dmg); Snd.play(!hit.dmg", "  const held = t.wind && t.hp > 0 && hit.dmg >= t.hp; if (held){ t.wind = false; popText(t.at.x, t.top + .35, t.at.z, 'Second wind!', '#80ff99'); }      // it had a second wind left\n  setHp(t, held ? 1 : t.hp - hit.dmg); Snd.play(!hit.dmg")
r("for (const f of B.my) if (addToyXP(f.toy, Math.round(gain*(worn().toyXp || 1)))) ups.push(`Your ${f.name} is now level ${f.toy.level}!`);", "for (const f of B.my) if (addToyXP(f.toy, Math.round(gain*(worn().toyXp || 1)))){\n      ups.push(`Your ${f.name} is now level ${f.toy.level}!`); if (milestoneDue(f.toy) && Math.floor(f.level/MILESTONE_EVERY) < Math.floor(f.toy.level/MILESTONE_EVERY)) ups.push(`A milestone! Pick a bonus for your ${f.name} in the Toy Box.`);\n    }")
# the Bag and the Toy Box
r("Luck ${Math.round(meStats().luck)}`)", "Luck ${Math.round(meStats().luck)}`), mk('p', '', `Charm ${Math.round(meStats().charm)}`)")
r("let apart = -1; ", "let sure = -1, later = false;                    // the milestone bonus that was tapped once; the milestone can wait\nlet apart = -1; ")
r("mk('small', '', 'Lv ' + o.level));\n  b.addEventListener('click', e => { toyPick = i; apart = -1;", "mk('small', '', 'Lv ' + o.level + (milestoneDue(o) ? ' \u2605' : '')));      // a star: a milestone waits\n  b.addEventListener('click', e => { toyPick = i; apart = sure = -1; later = false;")
r("toggleBench(false); } apart = -1; toyPick", "toggleBench(false); } apart = sure = -1; later = false; toyPick")
r("  two.append(b, x); const sp = mk('p', '', `\u2605 ${m.name}: ${m.note}`); $('toyCard').replaceChildren(", """  let sp = mk('p', '', `\u2605 ${m.name}: ${m.note}`); const due = milestoneDue(o), got = marksOf(o);
  if (due && !later){                                           // two bonuses to pick from, instead of the usual buttons. The first tap asks if you are sure, because it is for good
    sp = mk('p', '', `Level ${due} milestone! Pick one:`); two.classList.add('pick');
    two.append(...MILESTONES[due/MILESTONE_EVERY - 1].map((n, k) => { const e = mk('button', k ? 'two' : 'put'); e.append(sure === k ? 'Sure? ' + n.name : n.name, mk('small', '', sure === k ? 'This is for good' : n.note));
      e.addEventListener('click', v => { if (sure === k){ sure = -1; Snd.play('level'); pickMilestone(o, k); } else sure = k; showBox(); refocus(v, '#toyCard button', k); }); return e; }));
    const w = mk('button', 'out', 'Later'); w.addEventListener('click', v => { later = true; showBox(); refocus(v, '#toyCard button', 0); }); two.append(w);
  } else { two.append(b, x); if (got.length) sp.append(mk('small', '', got.map(n => n.name).join(', '))); }
  $('toyCard').replaceChildren(""")
r("#toyCard .own{font-weight:700}", "#toyCard .own{font-weight:700}#toyCard .six:not(#_){grid-template-columns:auto auto;justify-content:space-between}#toyCard .six span{white-space:nowrap}#toyCard p small{display:block;margin-top:5px;font-size:12.5px}#toyCard .pick small{display:block;font-size:12.5px;font-weight:500}#toyCard .two{--e:var(--blue)}#toyCard .pick .out{grid-column:1/-1}")
r("window.__game = {toyStats,", "window.__game = {toyStats, teamBoost, milestoneDue, marksOf, runChance, chanceToRun, land, spend, readyIn, endRound,")
# ---- the toys on the other side have milestones too: wild ones any, those with an owner the ones picked for them in layout.py
r("function pickMilestone(", """// nothing out of the ordinary about these but their milestones. picks = the bonuses the owner chose; wild ones have any
function foeToy(species, level, picks = []){
  const t = {species, level, quirk:STATS.map(() => 0), marks:[]};
  while (milestoneDue(t)){ const n = t.marks.length; let w = picks[n] ?? Math.floor(Math.random()*2); if (MILESTONES[n][w].team) w = 1 - w; t.marks.push(w); }      // types don't boost each other on that side
  return t;
}
const fit = (f, t) => Object.assign(f, {stats:toyStats(t), quick:perk(t, 'quick'), mends:perk(t, 'mends'), wind:perk(t, 'wind') > 0});      // what a toy brings into battle
function pickMilestone(""")
r("    this.party = party; this.followers", "    if (SPECIES[species].type !== 'owner') this.toy = foeToy(species, level);\n    this.party = party; this.followers")
r("VIL.orders.brings[g.i].map(species => ({species, level:lv}))", "VIL.orders.brings[g.i].map((s, i) => foeToy(s, lv, VIL.orders.picks[g.i][i]))"); r("d.brings.map(species => ({species, level:lv}))", "d.brings.map((s, i) => foeToy(s, lv, d.picks[i]))")
r("f.stats = toyStats(t); f.hp = t.hp >= 1", "fit(f, t); f.hp = t.hp >= 1"); r(" f.quick = perk(t, 'quick'); f.mends = perk(t, 'mends'); f.wind = perk(t, 'wind') > 0;", "")
r("wild.followers[n], TOYS_AT[n])));\n  B.foes.push(fighter(false, wild.species, wild.level, wild.root, wild.body, LEADER_AT));", "wild.followers[n], TOYS_AT[n])));\n  B.foes.push(fighter(false, wild.species, wild.level, wild.root, wild.body, LEADER_AT));\n  [...wild.party, wild.toy].forEach((t, n) => { if (t){ const f = fit(B.foes[n], t); f.hp = f.stats.hp; } });")
r("tired = B.my.filter(f => share + f.mends > 0 && f.hp > 0", "mends = f => (f.mends || 0) + (f.mine ? share : 0), tired = [...B.my, ...B.foes].filter(f => mends(f) > 0 && f.hp > 0"); r("f.stats.hp*(share + f.mends)", "f.stats.hp*mends(f)")
r("say(share ? 'The music box plays for your toys.' : tired.length === 1 ? `Your ${tired[0].name} mends itself.` : 'Your toys mend themselves.');", "say(share && tired[0].mine ? 'The music box plays for your toys.' : tired.length === 1 ? `${tired[0].mine ? 'Your ' : ''}${tired[0].name} mends itself.` : `${tired.at(-1).mine ? 'Your' : 'The'} toys mend themselves.`);")
r("window.__game = {toyStats,", "window.__game = {foeToy, toyStats,")
r('@gregg@', '10d86135a59d2c4cdca7bbc4d32a88df')
_s.copy(r'C:\BlenderAndAI\assets\models\gregg.glb', V2+r'\gregg.glb'); _s.copy(r'C:\BlenderAndAI\assets\models\tin.glb', V2+r'\tin.glb')
# ---- every path has its own levels, and so has every rat soldier (LEVELS and ORDERS in layout.py); only Marbles goes by yours
r("const wildLevel = () => Math.max(1, G_.level - Math.floor(Math.random()*2));", "const levelLikeYours = () => Math.max(1, G_.level - Math.floor(Math.random()*2));      // for friends you can battle again and again\nconst wildLevel = path => { const [a, b] = VIL.levels[path]; return a + Math.floor(Math.random()*(b - a + 1)); };")
r("function spawnWild(species, level = wildLevel(), party, path = 0){", "function spawnWild(species, level, party, path = 0){\n  level ??= wildLevel(path);")
r("const g = duel.g, lv = wildLevel(),", "const g = duel.g, lv = VIL.orders.levels[g.i],"); r("const lv = wildLevel(), w = play.wild", "const lv = levelLikeYours(), w = play.wild")
# ---- shadows that don't lag behind when he runs
r("!(turn++ % (coarse ? 3 : Q.level ? 2 : 1));", "!(turn++ % (Q.level ? 2 : coarse && !(player.moving && player.stride > 1.2) ? 3 : 1));")      # his shadow would trail behind him at a run
# ---- Tin's errand and the mountain pass (errand.js; mountain_pass.py makes the pieces, brass.py makes Brass)
for _f in ('slim\\pass_kit', 'brass'): _s.copy(r'C:\BlenderAndAI\assets\models'+'\\'+_f+'.glb', V2+'\\'+_f.split('\\')[-1]+'.glb')
r("color:'tin'},\n", "color:'tin'},\n                {url: LOCAL ? 'brass.glb' : '/_blob/0', color:'brass'},\n"); r("const SKATES = {url:", "const PASS = {url: LOCAL ? 'pass_kit.glb' : '/_blob/0'};\nconst SKATES = {url:")
r("SKATES, SHROOMS].map(", "SKATES, SHROOMS, PASS].map("); r("load(SHROOMS, CHARS.length + PICKUPS.length + MINIS.length + 9 + CREATURES.length)", "load(SHROOMS, CHARS.length + PICKUPS.length + MINIS.length + 9 + CREATURES.length), load(PASS, CHARS.length + PICKUPS.length + MINIS.length + 10 + CREATURES.length)")
r("skates, shrooms]) => {", "skates, shrooms, pass]) => {"); r("...shrooms.scene.children]) kit.scene.add(c);", "...shrooms.scene.children, ...pass.scene.children]) kit.scene.add(c);"); r("plainAll(house.scene);", "plainAll(house.scene); plainAll(pass.scene);"); r("buildVillage(kit); buildArenas(kit);", "buildVillage(kit); placeErrand(kit.scene); buildArenas(kit);")
r("function findSeat(){", open(BS+r'\errand.js', encoding='utf-8-sig').read().replace('\r\n', '\n')+"function findSeat(){")
# where you can walk up there, and how the ground rises
r("[VIL.bridge.reg, VIL.bridge.pass, VIL.lanes.woods, VIL.lanes.yard]", "[VIL.bridge.reg, VIL.bridge.pass, VIL.bridge.yard, VIL.lanes.woods, VIL.lanes.yard]", 2)
r("  const br = VIL.bridge; if (", "  const br = VIL.bridge; if (x > br.climb[0] && x < 200){ const k = Math.min(1, (x - br.climb[0])/(br.climb[1] - br.climb[0])); return br.climb[2]*k*k*(3 - 2*k); }      // up the mountain pass\n  if (")
r("rot: rot*Math.PI/180, side}))", "rot: rot*Math.PI/180, side, y})))".replace(')))', '))')); r("VIL.benches.flatMap(([x, z, rot]) =>", "VIL.benches.flatMap(([x, z, rot, y = 0]) =>"); r("s.x + s.side*c + out*n, y, s.z", "s.x + s.side*c + out*n, s.y + y, s.z"); r("Math.abs(p.y) < .6 && !chars.some(c => c.seat === s)", "Math.abs(p.y - s.y) < .6 && !chars.some(c => c.seat === s)")
r("Math.min(1, (d.front + .2 - z)/.4)) : 0, d.z", "Math.min(1, (d.front + .2 - z)/.4)) : d.trip ? 0 : d.y || 0, d.z")
# the wild toys on the road there, and the battle screen
r("...VIL.trail4], offPath", "...VIL.trail4, ...VIL.trail5], offPath"); r("who: ['windup_rat', 'cannon', 'swan'], n: 6}]", "who: ['windup_rat', 'cannon', 'swan'], n: 6}, {way: VIL.trail5, who: ['dove', 'goose', 'bear'], n: 5}]"); r("Ridge Line Road, the dark forest)", "Ridge Line Road, the dark forest, the mountain pass)")
r("x > INDOORS ? offPath(x, z) < .7 :", "x > INDOORS ? offPath(x, z) < .7 : x > 130 ? x > VIL.bridge.climb[0] + 1.5 && x < VIL.bridge.pass[1] - 3 && z > VIL.bridge.pass[2] + 1 :"); r("nor past the rat soldiers\n", "nor past the rat soldiers, down to the barrier or into Brass's place\n")
r("  if (inForest(player.root.position)) been[3] = true;", "  if (onPass(player.root.position)) been[4] = true; else if (been[4] && (x < 130 || x > INDOORS)) stockPath(4);      // back over the bridge\n  if (inForest(player.root.position)) been[3] = true;")
r("setStageVisible(false, onSecond(home) ?", "setStageVisible(false, onPass(home) ? 1e6 : onSecond(home) ?")
r("const w = new Wild(species, level, x, z, party); w.path = path;", "const w = new Wild(species, level, x, z, party); w.path = path; w.root.position.y = roadY(x, z);")
# doors, talking, saving
r("locked(doorTo) ? rattle(doorTo) : goThrough(doorTo)", "locked(doorTo) ? rattle(doorTo) : blocked(doorTo) ? stuckDoor() : goThrough(doorTo)"); r("locked(d) ? 'Locked' : 'Open door'", "locked(d) ? 'Locked' : blocked(d) ? 'Blocked' : 'Open door'")
r("  await wait(.1); await fade(0); if (!stairs) swingDoor(out, 0, .5);\n  doorRun = false;", "  await wait(.1); await fade(0); if (!stairs) swingDoor(out, 0, .5);\n  doorRun = false; if (G_.errand < 3 && d.in === ERR.clock.door) toast(ERR.squeeze);")
r("  return who.def.line;\n}", "  return errandAnswer(who) || who.def.line;\n}"); r("function talk(){ if (!talkTo) return false;", "function talk(){ if (!talkTo) return false; if (asked && lessonsOpen()) return true;")
r("  $('lessons').classList.toggle('show', open);", "  asked = null; $('lessons').classList.toggle('show', open);"); r("function showLessons(){\n", "function showLessons(){\n  if (!teacher.def.lessons){ $('lessons').querySelector('h2').textContent = teacher.def.name; const pic = picOf(teacher.def.name); if (pic) $('face').src = pic; else $('face').removeAttribute('src'); if (asked) showAsked(); return; }\n")
r("woundDay:0, orders:0,", "woundDay:0, errand:0, orders:0,"); r("woundDay:0, level:1", "woundDay:0, errand:0, level:1"); r("wound_day:G_.woundDay,", "wound_day:G_.woundDay, errand:G_.errand,"); r("G_.woundDay = d.wound_day|0;", "G_.woundDay = d.wound_day|0; G_.errand = clamp(d.errand|0, 0, 3);")
r("watchPath(); updateOrbs(dt);", "watchPath(); watchErrand(clock.value); updateOrbs(dt);")

# a toy's level stands next to its name on small screens too, and on the buttons that pick a toy
r('.fc:not(.lead) small{display:none}', '')
r("'in pieces' : B.my[i] ? typeName(", "'in pieces' : B.my[i] ? `Lv ${B.my[i].level}  ` + typeName(")
r('@media (max-width:600px){.fc:not(.lead) .ty{font-size:0}.fc:not(.lead) .ty::before{margin:0}}', '@media (max-width:600px) and (min-height:461px){.fc:not(.lead) .fh{flex-wrap:wrap;row-gap:0}.fc:not(.lead) .fh b{flex-basis:100%}}@media (max-width:600px) and (max-height:460px){.fc:not(.lead) .ty{font-size:0}.fc:not(.lead) .ty::before{margin:0}}')      # upright phones: name and level, and below them type and health

# ---- the rat soldier on the mountain road (pass_rat.js)
r('// Howard stands in the middle of the road and lets nobody by', open(BS+r'\pass_rat.js', encoding='utf-8-sig').read().replace('\r\n', '\n')+'// Howard stands in the middle of the road and lets nobody by')
r('x > VIL.bridge.climb[0] + 1.5 && x <', 'x > VIL.errand.rat.toys && x <'); r('(path !== 1 || z > VIL.orders.clear + 1) && isFree', '(path !== 1 || z > VIL.orders.clear + 1) && (path !== 4 || x > VIL.errand.rat.toys) && isFree')
r('setGuards(); setGate(); restock(true);', 'setGuards(); resetRat(); setGate(); restock(true);'); r('setGate(); setGuards(); showXP(false);', 'setGate(); setGuards(); resetRat(); showXP(false);')
r('watchGuards(h); if', 'watchGuards(h); watchRat(h); if'); r('duelOver(res, wild); playOver(res, wild);', 'duelOver(res, wild); ratOver(res, wild); playOver(res, wild);')
r("G_.hp = fullHp(); home = new THREE.Vector3(); homeH = 0; }", "G_.hp = fullHp(); const fire = ratRest(home); home = fire || new THREE.Vector3(); homeH = fire ? Math.PI : 0; }")
r('errand:0, orders:0,', 'errand:0, passRat:0, orders:0,'); r('errand:0, level:1', 'errand:0, passRat:0, level:1'); r('errand:G_.errand,', 'errand:G_.errand, pass_rat:G_.passRat,')
r('G_.errand = clamp(d.errand|0, 0, 3);', 'G_.errand = clamp(d.errand|0, 0, 3); G_.passRat = clamp(d.pass_rat ?? G_.errand - 1, 0, 2)|0;')      # (older saves: he was not there yet)

# ---- the mountain pass as a real climb (mountain_shape.py): the height of its ground is a table (VIL.ground), and a line runs round everything you can walk on (VIL.walls: x0, z0, x1, z1, with the ground on its right as you see it on a map)
r("const INDOORS = 200;", "const INDOORS = 260;")
r("  const br = VIL.bridge; if (x > br.climb[0] && x < 200){ const k = Math.min(1, (x - br.climb[0])/(br.climb[1] - br.climb[0])); return br.climb[2]*k*k*(3 - 2*k); }      // up the mountain pass", "  const br = VIL.bridge; if (x > br.foot && x < INDOORS) return passY(x, z);      // up the mountain pass")
r("function roadY(x, z){\n", """function passY(x, z){                                     // read off a table with a height for every metre, in centimetres
  const g = VIL.ground, u = x - g.x, v = z - g.z; if (u < 0 || v < 0 || u >= g.nx - 1 || v >= g.nz - 1) return 0;
  const i = Math.floor(u), j = Math.floor(v), k = j*g.nx + i, a = u - i, b = v - j; return ((g.h[k]*(1-a) + g.h[k+1]*a)*(1-b) + (g.h[k+g.nx]*(1-a) + g.h[k+g.nx+1]*a)*b)/100;
}
function holdIn(p, rad){                                   // nobody walks off the mountain
  for (const [ax, az, bx, bz] of VIL.walls){
    if (Math.min(ax, bx) > p.x + 1 || Math.max(ax, bx) < p.x - 1 || Math.min(az, bz) > p.z + 1 || Math.max(az, bz) < p.z - 1) continue;
    const ux = bx - ax, uz = bz - az, l = Math.hypot(ux, uz), t = ((p.x-ax)*ux + (p.z-az)*uz)/(l*l), side = ((p.z-az)*ux - (p.x-ax)*uz)/l;      // side = how far on the right side of it he is
    if (t >= 0 && t <= 1){ if (side < rad && side > -.9){ p.x -= uz/l*(rad - side); p.z += ux/l*(rad - side); } continue; }
    const cx = t < 0 ? ax : bx, cz = t < 0 ? az : bz, dx = p.x - cx, dz = p.z - cz, d = Math.hypot(dx, dz); if (d < rad && d > 1e-5 && side > 0){ p.x = cx + dx/d*rad; p.z = cz + dz/d*rad; }
  }
}
function roadY(x, z){
""")
r("const BOXES = VIL.boxes.map(([x, z, hx, hz, top]) => ({x, z, hx, hz, top}));", "const BOXES = VIL.boxes.map(([x, z, hx, hz, top, base = 0]) => ({x, z, hx, hz, top, house: top - base >= 6}));      // base = the height of the ground there; houses stop the camera")
r("for (const b of BOXES) if (b.top >= 6){", "for (const b of BOXES) if (b.house){"); r("for (const b of BOXES) if (b.top < 6 && ey", "for (const b of BOXES) if (!b.house && ey")
r("    [p.x, p.z] = keepIn(p.x, p.z, RAD);\n", "    [p.x, p.z] = keepIn(p.x, p.z, RAD); if (p.x > VIL.bridge.foot - 1 && p.x < INDOORS) holdIn(p, RAD);\n")
r("  const ex = t.x + ux*far, ez = t.z + uz*far, ey", "  if (onPass(t)) for (let k = .9; k < far; k += .3) if (passY(t.x + ux*k, t.z + uz*k) > cam.y - Math.sin(cam.pitch)*k - .25){ far = Math.max(.9, k - .3); break; }      // not into the mountainside either\n  const ex = t.x + ux*far, ez = t.z + uz*far, ey")
r("  const x = Math.round(p.x), z = Math.round(p.z); sun.target.position.set(x, 0, z); sun.position.set(x-30, 18, z+19.4); }", "  const x = Math.round(p.x), z = Math.round(p.z), y = onPass(p) ? Math.round(p.y) : 0; sun.target.position.set(x, y, z); sun.position.set(x-30, y+18, z+19.4); farther(p); }\nlet highUp = 0;\nfunction farther(p){                                       // phones see less far, except from high up: there is a view over the town from the ledge\n  const k = coarse && !Title.on && onPass(p) ? clamp((p.y - 7.4)/1.4, 0, 1) : 0; if (Math.abs(k - highUp) < .02 && (k !== 0 || !highUp)) return;\n  highUp = k; scene.fog.density = .025 - .013*k; camera.far = 56 + 44*k; camera.updateProjectionMatrix();\n}")
r("onPass = p => p.x > VIL.bridge.climb[0] && p.x < INDOORS;", "onPass = p => p.x > VIL.bridge.foot && p.x < INDOORS;")
r("x > VIL.errand.rat.toys && x < VIL.bridge.pass[1] - 3 && z > VIL.bridge.pass[2] + 1 :", "x > VIL.errand.rat.toys && offPath(x, z) < 2.2 :"); r("(path !== 4 || x > VIL.errand.rat.toys) && isFree", "(path !== 4 || forToys(x, z)) && isFree")
r("who: ['dove', 'goose', 'bear'], n: 5}", "who: ['dove', 'goose', 'bear'], n: 7}"); r("|platform|mountain|snow|ridge)$/", "|platform|mountain|snow|ice|ridge)$/")
# the treasure chest on the ledge stands out of doors: home = ''
r("roomOfChest = c => VIL.rooms.find(q => q.home === c.home).node;", "outdoors = new THREE.Group(), roomOfChest = c => c.home ? VIL.rooms.find(q => q.home === c.home).node : outdoors;")
r("seen = here?.home === c.home;", "seen = (here?.home ?? '') === c.home;"); r("doorHead.root.position.set(chestTo.x, 0, chestTo.z);", "doorHead.root.position.set(chestTo.x, chestTo.y || 0, chestTo.z);")
r("scene.add(gate, flame);\n", "scene.add(gate, flame, outdoors);\n  for (const c of VIL.chests) if (!c.home){ const box = kit.getObjectByName('Chest' + c.id).clone(true); box.position.set(c.x, c.y, c.z); box.rotation.y = c.rot*Math.PI/180; box.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; }); outdoors.add(box); }\n")
# lanterns and the fire high up on the pass are small lights: what counts is how high they hang above the ground
r("h.scale.setScalar(l[1] > 3 ? 1.7 : 1.1);", "h.scale.setScalar(hangs(l) > 3 ? 1.7 : 1.1);"); r("p.lamp[1] > 3 ? 26 : 5)", "hangs(p.lamp) > 3 ? 26 : 5)")
r("function passY(x, z){", "const hangs = l => l[1]-(l[0] > 165 && l[0] < 250 ? passY(l[0], l[2]) : 0);\nfunction passY(x, z){")
# the Block Golem lives on the pass now, the dove doesn't; named twice = twice the tickets
r("who: ['dove', 'goose', 'bear'], n: 7}", "who: ['goose', 'goose', 'bear', 'bear', 'golem'], n: 7}")
# ---- more life in Minute City: rooms for the market, the clock tower and the brown house (city_rooms.py), people who sit, and Peppercorn (peppercorn.py), who battles for fun
for _k in ('market', 'clocktower', 'hickory'): _s.copy(r'C:\BlenderAndAI\assets\models'+'\\'+_k+'_inside.glb', V2+'\\'+_k+'_inside.glb')
_s.copy(r'C:\BlenderAndAI\assets\models\peppercorn.glb', V2+r'\peppercorn.glb')
r("DarkForest: {url: LOCAL ?", "Market: {url: LOCAL ? 'market_inside.glb' : '/_blob/0'}, ClockTower: {url: LOCAL ? 'clocktower_inside.glb' : '/_blob/0'}, Hickory: {url: LOCAL ? 'hickory_inside.glb' : '/_blob/0'}, DarkForest: {url: LOCAL ?")
r("color:'friend'},\n", "color:'friend'},\n                {url: LOCAL ? 'peppercorn.glb' : '/_blob/0', color:'pepper'},\n")
r("MODELS.friend = looks[MINIS.findIndex(m => m.color === 'friend')];", "for (const k of ['friend', 'pepper']) MODELS[k] = looks[MINIS.findIndex(m => m.color === k)];")
r("  train: {name:'Toy Train',", """  pepper: {name:'Peppercorn', type:'owner', role:'Deep thinker', special:'big_sneeze', hp:24, atk:7, def:4, spd:5, luck:4, charm:4, up:{hp:3, atk:1.4, def:.8, spd:1, luck:.3, charm:.2},      // sneezes at everybody at once
    friendly:true, gold:10, xp:8, scale:7.6, cz:0, walk:.55, hitT:.34, top:1.6},
  train: {name:'Toy Train',""")
r("  lucky_marble: {name:", "  big_sneeze: {name:'Big Sneeze', note:'Hits all of them', power:.7, all:true, sure:true, rest:3},\n  lucky_marble: {name:")
r("if (!play || G_.inBattle) return; const g = play.g, d = g.def.duel;", "if (!play || G_.inBattle) return; const g = play.g, d = g.def.duel; if (!play.after){ g.look = player; g.wait = Math.max(g.wait, .5); }      // and no walking off now\n ")
# a denizen who sits there all day keeps that half of the bench, and stays as he is
r("\n// ---- treasure chests: the action key", "\nfor (const n of VIL.npcs) if (n.sits) for (const s of SEATS) if (Math.hypot(seatSpot(s, 0, .07).x-n.route[0][0], seatSpot(s, 0, .07).z-n.route[0][1]) < .3) s.kept = true;\n// ---- treasure chests: the action key")
r("Math.abs(p.y - s.y) < .6 && !chars", "Math.abs(p.y - s.y) < .6 && !s.kept && !chars"); r(".distanceTo(new THREE.Vector3(x, y, z)) < .3 && !chars", ".distanceTo(new THREE.Vector3(x, y, z)) < .3 && !s.kept && !chars")
r("    this.idle.play(); this.walk.play(); this.idle.time = Math.random()*2;\n  }\n  pick(", "    this.legs = this.def?.sits ? ['Leg_L','Leg_R'].map(n => this.model.getObjectByName(n)) : []; this.rest = this.legs.map(b => b.quaternion.clone().multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1,0,0), -1.5)));      // no knees: the legs stick straight out\n    this.idle.play(); this.walk.play(); this.idle.time = Math.random()*2;\n  }\n  pick(")
r("    if (this.root.visible) this.mixer.update(dt); this.model.rotation.y = this.heading;", "    if (this.root.visible) this.mixer.update(dt); this.legs?.forEach((b, i) => b.quaternion.copy(this.rest[i])); this.model.rotation.y = this.heading;")
r("  turnTo(x, z, step){\n    const p", "  turnTo(x, z, step){\n    if (this.def?.sits) return 0;\n    const p")
# ---- the ladder in the clock tower, the room at its top and the three floors of number 9 (tall_rooms.py)
for _k in ('clocktop', 'nine1', 'nine2', 'nine3'): _s.copy(r'C:\BlenderAndAI\assets\models'+'\\'+_k+'_inside.glb', V2+'\\'+_k+'_inside.glb')
r("Hickory: {url: LOCAL ?", "ClockLoft: {url: LOCAL ? 'clocktop_inside.glb' : '/_blob/0'}, Nine1: {url: LOCAL ? 'nine1_inside.glb' : '/_blob/0'}, Nine2: {url: LOCAL ? 'nine2_inside.glb' : '/_blob/0'}, Nine3: {url: LOCAL ? 'nine3_inside.glb' : '/_blob/0'}, Hickory: {url: LOCAL ?")
r("const doorSpot = (d, x, z) => { const c", "const LADDER = 1.3, HATCH = .4;                           // metres up a ladder for every step he would have walked, and how far over a hatch he goes first\nconst doorSpot = (d, x, z) => { let up = d.climb ? d.climb*Math.max(0, -z) : 0; if (d.ladder){ const over = d.climb > 0 ? 0 : HATCH; up = d.climb*Math.max(0, -z - over); z = Math.max(z, -over); } const c")
r("d.climb ? d.climb*Math.max(0, -z) : d.top ?", "d.climb ? up : d.top ?")
r("climb: STEEP*s.up,", "climb: (s.ladder ? LADDER : STEEP)*s.up, ladder: s.ladder,")
r("const doorWords = d => d.climb ?", "const doorWords = d => d.ladder ? d.climb > 0 ? 'Climb up' : 'Climb down' : d.climb ?")
r("h1 = Math.atan2(e.x-p.x, e.z-p.z);\n  me.guided", "h1 = d.ladder ? d.rot + Math.PI : Math.atan2(e.x-p.x, e.z-p.z);\n  me.guided")
r("doorTo ? doorTo.climb ? 'Stairs' :", "doorTo ? doorTo.ladder ? 'Climb' : doorTo.climb ? 'Stairs' :"); r("Stairs:'Take the stairs', ", "Stairs:'Take the stairs', Climb:'Climb the ladder', ")
r("guide(me, d, 0, stairs ? -1.2 :", "guide(me, d, 0, d.ladder ? -2.2 : stairs ? -1.2 :"); r("wait(stairs ? .75 : .55)", "wait(d.ladder ? 1.5 : stairs ? .75 : .55)")
import re as _re
# ---- Viola (viola.py), the third friendly toy owner; the Quests window (quests.js); Tin and Brass tell their story in a window with their picture
_s.copy(r'C:\BlenderAndAI\assets\models\viola.glb', V2+r'\viola.glb')
r("color:'pepper'},\n", "color:'pepper'},\n                {url: LOCAL ? 'viola.glb' : '/_blob/0', color:'viola'},\n"); r("for (const k of ['friend', 'pepper']) MODELS[k]", "for (const k of ['friend', 'pepper', 'viola']) MODELS[k]")
r("  train: {name:'Toy Train',", """  viola: {name:'Viola', type:'owner', role:'Bandleader', special:'downbeat', hp:20, atk:4, def:4, spd:6, luck:5, charm:6, up:{hp:2.5, atk:1, def:.8, spd:1, luck:.3, charm:.3},      // at her sign they all play at once
    friendly:true, gold:12, xp:8, scale:7.4, cz:0, walk:.55, hitT:.34, top:1.6},
  train: {name:'Toy Train',""")
r("  lucky_marble: {name:", "  downbeat: {name:'Downbeat', note:'Hits two, always on time', power:.8, two:true, first:true, sure:true, rest:3},\n  lucky_marble: {name:")
r("function findSeat(){", open(BS+r'\quests.js', encoding='utf-8-sig').read().replace('\r\n', '\n')+"function findSeat(){")
r("if (asked && lessonsOpen()) return true; if (talkTo.def.lessons)", "if (talkTo.def.lessons)"); r("function talk(){ if (!talkTo) return false;", "function talk(){ if (asked && lessonsOpen()){ if (asked.choices.length === 1) $('lessonRow').firstChild.click(); return true; } if (!talkTo) return false; if (errandTells(talkTo)){ showBeside(talkTo); updateTalk(); return true; }")
r("player.root.position.distanceTo(teacher.root.position) > 2.6){ toggleLessons(false); return; }", "player.root.position.distanceTo(teacher.root.position) > (asked ? leaveAt : 2.6)){ toggleLessons(false); return; }")
r("'inv', 'box', 'bench'].some(w => $(w).classList.contains('show')));", "'inv', 'box', 'bench', 'quests'].some(w => $(w).classList.contains('show')));")
r("!['KeyT', 'KeyC', 'KeyM',", "!['KeyT', 'KeyC', 'KeyJ', 'KeyM',"); r("  if (e.code === 'KeyM') toggleMenu();", "  if (e.code === 'KeyM') toggleMenu();\n  if (e.code === 'KeyJ') toggleQuests();"); r("if (e.code === 'Escape'){ toggleMenu(false);", "if (e.code === 'Escape'){ toggleQuests(false); toggleMenu(false);")
r("closest?.('#lessons,#shop,#inv,#box,#bench,#menuL')", "closest?.('#lessons,#shop,#inv,#box,#bench,#quests,#menuL')")
r("wasBattle = !!B?.on; showGoal();", "wasBattle = !!B?.on; showGoal(); watchFollow();")
r("G_.inBattle = true; toggleLessons(false);", "G_.inBattle = true; toggleQuests(false); toggleLessons(false);"); r("toggleShop(false); toggleLessons(false);\n  Object.assign(G_, {where:null,", "toggleShop(false); toggleLessons(false); toggleQuests(false);\n  Object.assign(G_, {where:null, follow:'',")
r("mail_day:G_.mailDay,", "mail_day:G_.mailDay, follow:G_.follow,"); r("window.__game = {foeToy,", "window.__game = {allQuests, toggleQuests, foeToy,")
r("G_.mailDay = d.mail_day|0;", "G_.mailDay = d.mail_day|0; G_.follow = VIL.quests.some(q => q.id === d.follow) ? d.follow : '';"); r("mail:'', mailDay:0, woundDay:0, errand:0, passRat:0, orders:0,", "mail:'', mailDay:0, follow:'', woundDay:0, errand:0, passRat:0, orders:0,")
_b = _re.search(r'<button id="benchB".*?</button>', t).group(0); r(_b, _b+_b.replace('benchB', 'questsB').replace('aria-controls="bench"', 'aria-controls="quests"').replace('Workbench<kbd>C</kbd>', 'Quests<kbd>J</kbd>'))
r("$('questsX').addEventListener(", "$('questsB').addEventListener('click', e => { toggleQuests(); if (e.detail) cv.focus({preventScroll:true}); });\n$('questsX').addEventListener(")
r("const q = m.root.position, d = Math.hypot(q.x-p.x, q.z-p.z);\n    if (d < best && Math.abs(q.y-p.y) < 0.6)", "const q = m.root.position, s = m.def.sits ? .5 : 0, f = (m.def.face||0)*Math.PI/180, d = Math.hypot(q.x-p.x+Math.sin(f)*s, q.z-p.z+Math.cos(f)*s);      // someone on a bench: from in front of it, as free seats are measured\n    if (d < best && Math.abs(q.y-p.y) < 0.6)")
# toys don't recover between battles, only your nutcracker does; and a little more XP for whoever did damage, a little less for the rest (same as game_state.gd)
r("REGEN = .05,", "REGEN = .05, XP_EDGE = .05,"); r("'Out of action, resting'", "'Out of action'")
r("  for (const t of G_.toys){ const f = toyStats(t).hp; t.hp = Math.min(f, t.hp + f*REGEN*dt); }", "  for (const t of G_.toys) fitHealth(t);")
r("function regen(dt){", """// how much a toy can take depends on who is in the party. One in perfect shape stays so; a hurt one gets nothing for free
function fitHealth(t){ const full = toyStats(t).hp; t.hp = t.hp >= (t.full ?? full) ? full : Math.min(t.hp, full); t.full = full; }
const xpShare = (n, didDamage) => didDamage ? n + Math.max(1, Math.floor(n*XP_EDGE + 1e-4)) : n - Math.max(1, Math.ceil(n*XP_EDGE - 1e-4));      // always at least 1 XP of difference
function regen(dt){""")
r("o.hp = ownStats(o).hp; return o; });", "o.hp = Number.isFinite(t.hp) ? Math.max(0, t.hp) : Infinity; return o; });      // (older saves: in perfect shape)")
r("i => G_.toys[i]).slice(0, PARTY_MAX);", "i => G_.toys[i]).slice(0, PARTY_MAX); for (const t of G_.toys){ t.full = toyStats(t).hp; t.hp = Math.min(t.hp, t.full); }")
r("quirk:t.quirk, marks:t.marks || []})", "quirk:t.quirk, marks:t.marks || [], hp:t.hp})")
r("  if (friendly && res !== 'run'){ G_.hp = fullHp(); for (const t of G_.toys) t.hp = toyStats(t).hp; }      // everybody is fixed up, and nobody is sent home", "  if (friendly) G_.hp = Math.max(1, G_.hp);      // nobody is sent home: back on your feet, but no better than that")
r("const gain = B.foes.reduce((s, f) => s + SPECIES[f.species].xp + 2*f.level, 0), ups = [];", "const gain = B.foes.reduce((s, f) => s + SPECIES[f.species].xp + 2*f.level, 0), mine = xpShare(gain, B.me.dealt), ups = [];")
r("You got ${gain} XP.", "You got ${mine} XP."); r("if (addXP(gain))", "if (addXP(mine))"); r("addToyXP(f.toy, Math.round(gain*(worn().toyXp || 1)))", "addToyXP(f.toy, xpShare(Math.round(gain*(worn().toyXp || 1)), f.dealt))")
r("canDodge); land(q, hit,", "canDodge); if (hit.dmg) a.dealt = true; land(q, hit,")
r("window.__game = {allQuests,", "window.__game = {xpShare, fitHealth, allQuests,")
# ---- the toy repair shop (repairs.js; menders.py makes the two who work there)
for _k in ('repair_inside', 'thimble', 'bodkin'): _s.copy(r'C:\BlenderAndAI\assets\models'+'\\'+_k+'.glb', V2+'\\'+_k+'.glb')
r("Hickory: {url: LOCAL ?", "RepairShop: {url: LOCAL ? 'repair_inside.glb' : '/_blob/0'}, Hickory: {url: LOCAL ?")
r("color:'viola'},\n", "color:'viola'},\n                {url: LOCAL ? 'thimble.glb' : '/_blob/0', color:'thimble'},\n                {url: LOCAL ? 'bodkin.glb' : '/_blob/0', color:'bodkin'},\n")
r("function findSeat(){", open(BS+r'\repairs.js', encoding='utf-8-sig').read().replace('\r\n', '\n')+"function findSeat(){")
r("if (errandTells(talkTo))", "if (errandTells(talkTo) || repairTells(talkTo))"); r("window.__game = {xpShare,", "window.__game = {hurtToys, mendToys, xpShare,")
# ---- the short cut from Ridge Line Road to the village's south road, with a repair shop of its own (shortcut.js)
r("RepairShop: {url: LOCAL ?", "RepairShop2: {url: LOCAL ? 'repair_inside.glb' : '/_blob/0'}, RepairShop3: {url: LOCAL ? 'repair_inside.glb' : '/_blob/0'}, RepairShop: {url: LOCAL ?")
r("function findSeat(){", open(BS+r'\shortcut.js', encoding='utf-8-sig').read().replace('\r\n', '\n')+"function findSeat(){")
r("placeErrand(kit.scene);", "placeErrand(kit.scene); placeShortcut(kit.scene);"); r("watchErrand(clock.value);", "watchErrand(clock.value); watchShortcut();")
r("VIL.bridge.yard, VIL.lanes.woods, VIL.lanes.yard]", "VIL.bridge.yard, VIL.lanes.woods, VIL.lanes.yard, VIL.short.reg]", 2)
# ---- the pond north of the village: a favour on the stepping stones and the first secret (pond.js)
r("function findSeat(){", open(BS+r'\pond.js', encoding='utf-8-sig').read().replace('\r\n', '\n')+"function findSeat(){")
r("placeShortcut(kit.scene);", "placeShortcut(kit.scene); placePond(kit.scene);"); r("watchShortcut(); updateOrbs", "watchShortcut(); watchPond(dt, clock.value); updateOrbs"); r("VIL.short.reg].map(v =>", "VIL.short.reg, ...VIL.pond.regs].map(v =>")
r("repairTells(talkTo))", "repairTells(talkTo) || pondTells(talkTo))"); r("snow|ice|ridge)$/", "snow|ice|ridge|pond_water)$/"); r("< CHEST_REACH) chestTo = c;\n", "< CHEST_REACH) chestTo = c;\n  if (boatNear(p)) chestTo = BOAT;                        // not a chest, but the same button does it\n")
r("const c = chestTo; if (!c || G_.inBattle) return false;\n", "const c = chestTo; if (!c || G_.inBattle) return false; if (c.push){ pushBoat(); return true; }\n")
r("TALK.label = canWind(chestTo) ?", "TALK.label = chestTo.push ? 'Push the boat' : canWind(chestTo) ?"); r("chestTo ? canWind(chestTo) ? 'Wind' :", "chestTo ? chestTo.push ? 'Push' : canWind(chestTo) ? 'Wind' :")
# Post's Paper Dove on his box (perch.js); its head and tail move, too
r("function findSeat(){", open(BS+r'\perch.js', encoding='utf-8-sig').read().replace('\r\n', '\n')+"function findSeat(){")
r("placePond(kit.scene);", "placePond(kit.scene); placePerch();"); r("watchPond(dt, clock.value);", "watchPond(dt, clock.value); watchPerch(dt);"); r("return [s.key, s.shot,", "return [...(k === 'dove' ? ['DoveBody', 'DoveHead', 'DoveTail'] : []), s.key, s.shot,")
r("window.__game = {hurtToys,", "minis.push(perched); window.__game = {hurtToys,"); r("talkTo.talk(player); Snd.play('talk'); showBeside(talkTo);", "talkTo.talk(player); Snd.play(talkTo.voice || 'talk'); showBeside(talkTo);")
# Howard's welcome and his tips at the shops (tips.js); he may also tell a story although he has lessons to pick from
r("function findSeat(){", open(BS+r'\tips.js', encoding='utf-8-sig').read().replace('\r\n', '\n')+"function findSeat(){"); r("watchPerch(dt);", "watchPerch(dt); watchTips(dt);")
r("somebody = n => minis.find(m => m.def.name === n);", "somebody = n => n.def ? n : minis.find(m => m.def.name === n);"); r("gateShut = g => heardOf(g)", "gateShut = g => !!g.def.block && heardOf(g)"); r("if (!teacher.def.lessons){", "if (asked || !teacher.def.lessons){"); r("lesson = -1; toggleShop(false);", "lesson = -1; asked = null; toggleShop(false);")
# Howard on the clock bridge, and at home afterwards (howard.js)
_s.copy(r'C:\BlenderAndAI\assets\models\howard_inside.glb', V2+r'\howard_inside.glb'); r("Hickory: {url: LOCAL ?", "Howard: {url: LOCAL ? 'howard_inside.glb' : '/_blob/0'}, Hickory: {url: LOCAL ?")
r("function findSeat(){", open(BS+r'\howard.js', encoding='utf-8-sig').read().replace('\r\n', '\n')+"function findSeat(){"); r("watchTips(dt);", "watchTips(dt); watchHoward(dt);"); r("|| pondTells(talkTo)", "|| pondTells(talkTo) || howardTells(talkTo)")
r("for (const m of minis) m.step(h);", "for (const m of minis) if (!m.away) m.step(h);")
# shadows: redrawn for every picture while he moves, or the shade on him trails behind and catches up in turns (that was the jitter on Medium and Low). A smaller shadow picture there makes up for it.
# And the light follows in whole steps of that picture's own dots, so the edges of the shadows stay put
r("!(turn++ % (Q.level ? 2 : coarse && !(player.moving && player.stride > 1.2) ? 3 : 1));", "!(turn++ % (player.moving || player.guided ? 1 : Q.level ? 2 : coarse ? 3 : 1)); mirrorPond();")
r("full*[1,.8,.64,.5][l])); }", "full*[1,.8,.64,.5][l])); const s = coarse || l > 1 ? 1024 : 2048; if (sun.shadow.mapSize.x !== s){ sun.shadow.mapSize.set(s, s); sun.shadow.map?.dispose(); sun.shadow.map = null; } sun.shadow.normalBias = s < 2048 ? 0.09 : 0.04; }")      # a coarser shadow map draws stripes on open snow without the extra distance
r("const x = Math.round(p.x), z = Math.round(p.z), y = onPass(p) ? Math.round(p.y) : 0; sun.target.position.set(x, y, z); sun.position.set(x-30, y+18, z+19.4); farther(p); }", "const s = 30/1024*32, y = onPass(p) ? p.y : 0, a = Math.round((p.x*SUNX.x + p.z*SUNX.z)/s)*s, b = Math.round((p.x*SUNY.x + y*SUNY.y + p.z*SUNY.z)/s)*s, c = Math.round(p.x*SUNZ.x + y*SUNZ.y + p.z*SUNZ.z), t = sun.target.position; t.set(0, 0, 0).addScaledVector(SUNX, a).addScaledVector(SUNY, b).addScaledVector(SUNZ, c); sun.position.copy(t).addScaledVector(SUNZ, 40.03); farther(p); }\nconst SUNZ = new THREE.Vector3(-30, 18, 19.4).normalize(), SUNX = new THREE.Vector3(0, 1, 0).cross(SUNZ).normalize(), SUNY = SUNZ.clone().cross(SUNX);      // the sun's own right, up and back")
# how much detail the water has, in Options (Godot: pond.gd, title.gd)
t = t.replace('#tLooks', ':is(#tLooks,#tWater)')
r('<div class="tRow"><span>Full screen</span>', '<div class="tRow"><span>Water</span><div id="tWater" role="group" aria-label="Water"><button value="0">Low</button><button value="1">Medium</button><button value="2">High</button></div></div><div class="tRow"><span>Full screen</span>')
r("im.matrixAutoUpdate = false; scene.add(im); if (isGrass)", "im.matrixAutoUpdate = false; scene.add(im); pondBed(im, kind, list); if (isGrass)")
r("im.castShadow = true; im.computeBoundingSphere(); im.matrixAutoUpdate = false; scene.add(im);", "im.castShadow = true; im.computeBoundingSphere(); im.matrixAutoUpdate = false; scene.add(im); pondBed(im, kind, list);")
r("else if (been[2] && x > 75) stockPath(2);      // across the square, or indoors", "else if (been[2] && (x > 75 || player.root.position.z < 25)) stockPath(2);      // across the square, back in the village, or indoors")
# its look, like the other windows
t = t.replace('#bench button,#shop button', '#bench button,#quests button,#shop button').replace(':is(.board,#inv,#box,#bench,#shop', ':is(.board,#inv,#box,#bench,#quests,#shop')
r("</style>", """#quests{display:none;position:fixed;z-index:4;left:50%;top:calc(env(safe-area-inset-top) + 16px);transform:translateX(-50%);width:min(660px,calc(100vw - 24px));max-height:calc(100dvh - 32px);overflow:auto;box-sizing:border-box;padding:14px 16px;--f:var(--orange);--e:var(--orange)}#quests.show{display:block}
#quests header{display:flex;justify-content:space-between;align-items:center;margin-bottom:10px}#quests h2{margin:0;font-size:24px}#quests button{min-height:44px;padding:4px 12px;font-size:15px}#questList{display:grid;gap:10px}#questList p{margin:2px 0 0;font-size:16px;line-height:1.35}#questList h3{margin:2px 0 -2px;padding-top:10px;border-top:3px solid var(--rule);font-size:17px}
.quest{display:grid;grid-template-columns:64px 1fr auto;gap:14px;align-items:center;padding:8px 10px;border-radius:12px;background:rgba(90,55,20,.09)}.quest img{width:60px;height:60px;border:2px solid var(--rule);border-radius:10px;background:#9ec2d6}.quest b{font-size:18px}#questList .over p{font-size:14px}#questList .over b{white-space:pre-wrap}
@media (max-width:560px){.quest{grid-template-columns:52px 1fr}.quest img{width:48px;height:48px;align-self:start}.quest button{grid-column:1/3}#questList p{font-size:15px}}
#follow{display:none;box-sizing:border-box;max-width:min(260px,calc(100vw - 24px));padding:5px 9px 6px;border:3px solid var(--orange);border-radius:10px;background:rgba(246,232,201,.92);color:var(--grain);font-size:12.5px;line-height:1.3;pointer-events:none}#follow.show{display:block}#follow b{display:block;font-weight:600}
body:has(:is(#menuL,#inv,#box,#bench,#shop,#lessons,#quests).show) #follow{display:none}body:has(#quests.show) :is(#help,#stick,#btns){display:none!important}
@media (max-height:460px){body:has(#say.show) #follow{display:none}}
</style>""")
r("#menu #optB{--e:var(--orange)}", "#menu #optB,#menu #questsB{--e:var(--orange)}")

# ---- the rat soldiers' hideout and the Mini-Zeppelin (hideout_rats.js, zeppelin.js, hideout_plan.py)
for _f in ['huthall_inside.glb', 'hutclocks_inside.glb', 'hutrocks_inside.glb', 'hutboss_inside.glb', 'mini_zeppelin.glb', 'rat_captain.glb']: _s.copy('C:\\BlenderAndAI\\assets\\models\\'+_f, V2+'\\'+_f)
_s.copy(_IC+'world_map.webp', V2+r'\world_map.webp')
r("Hickory: {url: LOCAL ?", ''.join("%s: {url: LOCAL ? '%s_inside.glb' : '/_blob/0'}, " % (k, k.lower()) for k in ('HutHall', 'HutClocks', 'HutRocks', 'HutBoss'))+"Hickory: {url: LOCAL ?")
r("function findSeat(){", open(BS+r'\zeppelin.js', encoding='utf-8-sig').read().replace('\r\n', '\n')+"function findSeat(){"); r('// Howard stands in the middle of the road and lets nobody by', open(BS+r'\hideout_rats.js', encoding='utf-8-sig').read().replace('\r\n', '\n')+'// Howard stands in the middle of the road and lets nobody by')
r("placePerch(); buildA", "placePerch(); placeHut(kit.scene); buildA"); r("watchHoward(dt);", "watchHoward(dt); watchHut(dt);", 1)
t = t.replace("resetRat(); setGate(); restock(true);", "resetRat(); resetHut(); setGate(); restock(true);").replace("resetRat(); showXP(false);", "resetRat(); resetHut(); showXP(false);"); assert t.count('resetHut();') == 2
r("ratOver(res, wild); playOver", "ratOver(res, wild); hutResult(res, wild); playOver"); r("const fire = ratRest(home);", "const fire = hutRest(home) || ratRest(home);")
r("if (errandTells(talkTo)", "if (hutTells(talkTo) || errandTells(talkTo)")
r("const blocked = d => G_.errand < 3 && d.out === ERR.clock.door;", "const blocked = d => G_.errand < 3 && d.out === ERR.clock.door || !!hutBlocks(d);"); r("function stuckDoor(){", "function stuckDoor(){ if (hutBlocks(doorTo)){ hutStuck(doorTo); return; }")
r("useShop() || useDoor() || openChest()", "useShop() || useHut() || useDoor() || openChest()", 2 if t.count("useShop() || useDoor() || openChest()") == 2 else 1)
r("  if (seatTo){ TALK.label = 'Sit';", "  if (talkTo || atStall) hutOffer = ''; if (hutOffer){ doorTo = seatTo = chestTo = null; TALK.label = hutWords(); hutHead.root.position.copy(hutPut(hutOffer)); }\n  if (seatTo){ TALK.label = 'Sit';")
r("  doorTo || seatTo || chestTo ? placeOver(", "  hutOffer ? placeOver($('talk'), hutHead, hutOffer === 'parts' ? 1.35 : 1.9, true) : doorTo || seatTo || chestTo ? placeOver(")
r("doing = talkTo ? 'Talk' :", "doing = talkTo ? 'Talk' : hutOffer ? hutOffer === 'parts' ? 'Take' : hutParts() ? 'Build' : 'Look' :"); r("Sit:'Sit on the bench', Unlock", "Sit:'Sit on the bench', Take:'Take the parts', Build:'Build the Mini-Zeppelin', Look:'Look at the ship', Unlock")
r("const UPGRADES = {", "const UPGRADES = {'Mini-Zeppelin':{note:'flies you to any place you know', parts:() => [ZEP.model]}, ")
r("if (this.mixer){ this.mixer.update(dt); return; }", "if (this.mixer){ this.mixer.update(dt); if (this.sit) this.bend(); return; }")
r("  free(){ scene.remove(this.root); bodies.delete(this);", "  bend(){ this.knees ??= ['Leg_L', 'Leg_R'].map(n => this.root.getObjectByName(n)).map(b => [b, MODELS[this.species].scene.getObjectByName(b.name).quaternion.clone().multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), -1.5))]); for (const [b, q] of this.knees) b.quaternion.copy(q); }      // sits down; it has no knees\n  free(){ scene.remove(this.root); bodies.delete(this);")
r("  friend: {name:'Marbles', type:'owner'", "  rat_captain: {name:'Lieutenant Rind', title:'Rat Lieutenant Rind', type:'owner', role:'Rat Lieutenant', special:'thrust', hp:24, atk:7, def:4, spd:6, luck:4, charm:5, up:{hp:3.2, atk:1.4, def:.9, spd:1, luck:.3, charm:.2},\n    chases:true, boss:true, gold:26, xp:12, scale:1.18, cz:0, walk:.4, hitT:.58, top:1.4},\n  friend: {name:'Marbles', type:'owner'")
r("say(SPECIES[wild.species].friendly ?", "say(SPECIES[wild.species].boss ? `${nm} attacks, with ${n} toys!` : SPECIES[wild.species].friendly ?")
# the pages and the parts in the Bag
r("supplies, () => Object.keys(SPECIES).filter(s => sheetsOf(s) > 0).map(plan), () => Object.keys(MATERIALS).map(pile)]", "supplies, () => [...hutPages().map(i => strip(HUT.pages[i], HUT.pagenote[i], 'airship_page')), ...Object.keys(SPECIES).filter(s => sheetsOf(s) > 0).map(plan)], () => [...hutParts() ? [strip(HUT.partsname, HUT.partsnote, 'airship_parts')] : [], ...Object.keys(MATERIALS).map(pile)]]")
r("  $('items').replaceChildren(...[() => items.map(", "  const strip = (name, note, pic) => { const li = mk('li'), im = mk('img'), s = mk('span', '', name); im.src = PICS[pic]; im.alt = ''; s.append(mk('small', '', note)); li.append(im, s); return li; };\n  $('items').replaceChildren(...[() => items.map(")
r("homeLoader.loadAsync(HOMES[k].url)", "Promise.all([homeLoader.loadAsync(HOMES[k].url), k === 'HutBoss' ? captainModel() : 0]).then(([g]) => g)")      # he comes with his room
# the map window: its look, the Menu's button and its key
_b = _re.search(r'<button id="questsB".*?</button>', t).group(0); r(_b, _b+_b.replace('questsB', 'zepB" hidden data-was="').replace('data-was="" aria-expanded="false" aria-controls="quests"', 'aria-haspopup="dialog"').replace('Quests<kbd>J</kbd>', 'Mini-Zeppelin<kbd>Z</kbd>'))
r("  if (e.code === 'KeyJ') toggleQuests();", "  if (e.code === 'KeyJ') toggleQuests(); if (e.code === 'KeyZ') toggleZep();"); r("'KeyJ', 'KeyM'", "'KeyJ', 'KeyZ', 'KeyM'")
r("['menuL', 'inv', 'box', 'bench', 'quests'].some(w => $(w).classList.contains('show')))", "['menuL', 'inv', 'box', 'bench', 'quests', ...zepAway ? [] : ['zep']].some(w => $(w).classList.contains('show')))")
t = t.replace('#quests button,#shop button', '#quests button,#zep button,#shop button').replace('#bench,#quests,#shop', '#bench,#quests,#zep,#shop').replace('#lessons,#quests).show)', '#lessons,#quests,#zep).show)').replace('body:has(#quests.show)', 'body:has(:is(#quests,#zep).show)')
r("#menu #mainB{--e:var(--wood)}", "#menu #zepB{--e:var(--blue)}#menu #zepB[hidden]{display:none!important}#menu #mainB{--e:var(--wood)}")
r("</style>", """#zep{display:none;position:fixed;z-index:4;left:50%;top:50%;transform:translate(-50%,-50%);width:min(860px,calc(100vw - 20px),calc((100dvh - 150px)*1.5));min-width:min(340px,calc(100vw - 20px));max-height:calc(100dvh - 16px);overflow:auto;box-sizing:border-box;padding:10px 12px;--f:var(--blue);--e:var(--blue)}#zep.show{display:block}
#zep header{display:flex;justify-content:space-between;align-items:center;margin-bottom:8px}#zep h2{margin:0;font-size:24px}#zep button{min-height:44px;padding:4px 12px;font-size:15px}#zepMap{position:relative;border:4px solid var(--rule);border-radius:10px;overflow:hidden;aspect-ratio:3/2;background:#4e512a}#zepMap>img:first-child{display:block;width:100%;height:100%}
#zepShip{position:absolute;width:64px;height:64px;margin:-52px 0 0 -32px;pointer-events:none;z-index:1}#zep .pin:not(#_#_#_){--e:var(--red);position:absolute;margin:8px 0 0;min-height:34px;padding:2px 9px;font-size:14px;white-space:nowrap;translate:-50% 0}#zep button:disabled{opacity:.75}#zepHint{margin:8px 0 2px;text-align:center;font-size:16px}#zepList{display:none}
@media (max-width:700px),(max-height:460px){#zep .pin:not(#_#_#_){width:16px;height:16px;min-height:0;min-width:0;padding:0;font-size:0;border-radius:50%;margin:0;translate:-50% -50%;pointer-events:none}#zepShip{width:44px;height:44px;margin:-38px 0 0 -22px}#zepList{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:6px}#zep h2{font-size:20px}}
@media (max-height:460px){#zep{width:min(700px,calc(100vw - 20px))}#zep.show{display:grid;grid-template-columns:1fr 1fr;gap:4px 12px}#zep header{grid-column:1/3;margin:0}#zepMap{grid-row:2/4}#zepList{grid-template-columns:1fr;align-content:start;gap:5px;margin:0}#zepHint{margin:0}#zepList button:not(#_#_#_){min-height:36px;font-size:14px}}
</style>""")
r("window.__game = {hurtToys,", "window.__game = {HUT, hutRats, get hutState(){ return hutState; }, get hutOffer(){ return hutOffer; }, get speaker(){ return speaker; }, useHut, toggleZep, flyTo, closeZep, zepOpen, goThrough, get ticker(){ return ticker; }, howardOf, Reward, hurtToys,")
r("const mushroomLight = k => k === 1 ?", "const mushroomLight = k => k === 3 ? srgb(1,.72,.42) : k === 1 ?")      # 3 = the lanterns in the hideout
# a shut chest closer by than the door wins, measured from its edge (same as doors.gd)
r("best = far; doorTo = d; } }", "best = far; doorTo = d; } }\n  if (doorTo && VIL.chests.some(c => !c.wind && !G_.chests.includes(c.id) && Math.hypot(c.x-p.x, c.z-p.z) < Math.min(best + .55, CHEST_REACH))){ doorTo = null; best = DOOR_REACH; }")
# ---- Starling, Robin and Oriole, the three with scarves and paper birds (scarf_ladies.py; light copies from slim_all.ps1)
for _k in ('scarf_purple', 'scarf_red', 'scarf_yellow'):
    _s.copy(r'C:\BlenderAndAI\assets\models\slim'+'\\'+_k+'.glb', V2+'\\'+_k+'.glb'); r("color:'bodkin'},\n", "color:'bodkin'},\n                {url: LOCAL ? '"+_k+".glb' : '/_blob/0', color:'"+_k+"'},\n")
# ---- Post's letters for Minute City (the same as in pointer.gd and orders.gd): the letter floats over the door while the one it is for is indoors, and it is handed over before any other talk
r("G_.mail ? p.x < 150 :", "G_.mail ? p.x < INDOORS || p.distanceTo(mailGoesTo(p, true)) < 15 :")
r("q = post && minis.find(m => m.def.name === (!story && G_.mail || o.from)).root.position;", "q = post && (!story && G_.mail ? mailGoesTo(p) : minis.find(m => m.def.name === o.from).root.position);")
r("function showGoal(){", """const mailGoesTo = (p, self) => { const d = !self && p.x < INDOORS && person(G_.mail)[4], door = d && DOORS.find(q => q.in === d); return door ? doorSpot(door, 0, door.stand) : minis.find(m => m.def.name === G_.mail).root.position; };
function showGoal(){""")
r("if (!talkTo) return false; if (hutTells(", "if (!talkTo) return false; if (!(G_.mail && talkTo.def.name === G_.mail) && talkTo !== speaker) if (hutTells(")
# ---- the Plush Yeti (yeti.py), found on the last stretch of the pass, close to the rat soldiers' hideout. Its Big Hug makes the next attack of whoever it holds miss (the same as in game_state.gd, toy_body.gd and battle.gd)
_s.copy(r'C:\BlenderAndAI\assets\models\slim\plush_yeti.glb', V2+r'\plush_yeti.glb')
r("  swan: {name:'Clockwork Swan',", """  yeti: {name:'Plush Yeti', type:'plush', role:'Gentle giant', special:'big_hug', hp:34, atk:7, def:4, spd:2, luck:3, charm:6, up:{hp:5.4, atk:1.4, def:.8, spd:.4, luck:.3, charm:.25},      // looks frightening and only wants a hug
    rarity:'Rare', cost:{plush:4, paper:1}, xp:6, scale:1.35, cz:0, walk:.35, hitT:.3, top:1.1, legs:['YetiLeg_L','YetiLeg_R'], hugs:['YetiArm_L','YetiArm_R'], shout:'Brrr-hug!'},
  swan: {name:'Clockwork Swan',""")
r("  swan_song: {name:'Swan Song',", "  big_hug: {name:'Big Hug', note:'Their next attack will miss', power:1.1, dizzy:1, hug:true, rest:3},\n  swan_song: {name:'Swan Song',")
r("{key:'swan', url: LOCAL", "{key:'yeti', url: LOCAL ? 'plush_yeti.glb' : '/_blob/0'}, {key:'swan', url: LOCAL")
r("'Dizzy!', '#c0b3ff')", "m.hug ? 'Hugged!' : 'Dizzy!', '#c0b3ff')"); r("f.dizzy && 'Dizzy, may miss'", "f.dizzy && (f.dizzy < 1 ? 'Dizzy, may miss' : 'Hugged, will miss')")
r("...VIL.trail5], offPath", "...VIL.trail5, ...VIL.hut_way], offPath"); r("'golem'], n: 7}]", "'golem'], n: 7}, {way: VIL.hut_way, who: ['goose', 'bear', 'yeti', 'yeti'], n: 5}]")
r("(path !== 4 || forToys(x, z))", "(path < 4 || forToys(x, z))"); r("(x < 130 || x > INDOORS)) stockPath(4);", "(x < 130 || x > INDOORS)){ stockPath(4); stockPath(5); }")
r("    this.legs = (info.legs || []).map(get);", """    this.hugs = (info.hugs || []).map((n, i) => { const s = 1 - 2*i, down = v([s*.43, -.9, .29]), q = a => new THREE.Quaternion().setFromUnitVectors(down, v(a)); return [get(n), q([-s*.3, .1, 1]), q([-s*.38, .6, .75])]; });      // left, right: [arm, its pose in a hug, its pose over the eyes]
    this.legs = (info.legs || []).map(get);""")
r("const MOVES = {Attack:", "const HUG = [[0,0],[.28,1],[.58,1],[.93,0]], SHY = [[0,0],[.12,1],[.57,1],[.87,0]];      // how far its arms close in a hug, and how far they hide its eyes when it is hit\nconst MOVES = {Attack:")
r("    this.at += dt; p.rotation.set(0,0,0);\n", "    this.at += dt; p.rotation.set(0,0,0); if (this.hugs.length){ this.cuddle(dt, walk, down); return; }\n")
r("  bend(){ this.knees", """  cuddle(dt, walk, down){                                  // the yeti: its arms swing against its legs, close in a hug or cover its eyes; out of action it sits down with a thump
    const p = this.pivot, ease = Math.min(1, this.at/.38);
    if (down){ for (const l of this.legs) l.rotation.x = -Math.PI/2*ease; p.position.y = -.1*this.info.scale*ease*ease; p.rotation.x = .1*ease; return; }
    const hug = this.act === 'Attack' ? kf(HUG, this.at) : 0, shy = this.act === 'Hit' ? kf(SHY, this.at) : 0; if (this.act && this.at > .95) this.act = null;
    this.t += dt*(walk ? 11 : 3); const s = Math.sin(this.t*.8); p.scale.y = 1 + Math.sin(this.t)*(walk ? .035 : .015); p.position.y = 0; p.rotation.set(.2*hug - .16*shy, 0, walk ? .06*s : 0);
    this.legs.forEach((l, i) => { l.rotation.x += ((walk ? (1-2*i)*.5*s : 0) - l.rotation.x)*Math.min(1, dt*14); });
    this.hugs.forEach(([a, q1, q2], i) => { a.rotation.set(walk ? (2*i-1)*.35*s : .05*Math.sin(this.t*.5), 0, 0); a.quaternion.slerp(q1, hug).slerp(q2, shy); });
  }
  bend(){ this.knees""")
# the battle screen of the place furthest along that you have reached, whatever order the places stand in (the pass had got the one of the cabin)
r("const show = arenas.filter(a => x >= a.from).at(-1),", "const show = arenas.filter(a => x >= a.from).reduce((a, b) => b.from > a.from ? b : a),")
# ---- the road north from the roadblock, which opens once the rat soldiers' captain is beaten (north_road.js), the toys who live there, and the Snow Globe from the chest in the yetis' hollow
r("function findSeat(){", open(BS+r'\north_road.js', encoding='utf-8-sig').read().replace('\r\n', '\n')+"function findSeat(){")
r("placeShortcut(kit.scene); placePond(kit.scene);", "placeShortcut(kit.scene); placeNorth(kit.scene); placePond(kit.scene);"); r("watchShortcut(); watchPond(dt, clock.value);", "watchShortcut(); watchNorth(); watchPond(dt, clock.value);")
r("...VIL.hut_way], offPath", "...VIL.hut_way, ...VIL.next_way, ...VIL.den_way], offPath")
r("'yeti', 'yeti'], n: 5}]", "'yeti', 'yeti'], n: 5}, {way: VIL.next_way, who: ['goose', 'goose', 'bear', 'bear', 'golem'], n: 5}, {way: VIL.den_way, who: ['bear', 'yeti', 'yeti', 'yeti', 'yeti'], n: 6}]")
r("{ stockPath(4); stockPath(5); }", "for (const i of [4, 5, 6, 7]) stockPath(i);")
r("gets a knocked-out toy up with 25% Health'}}, HOLD", "gets a knocked-out toy up with 25% Health'}, 'Snow Globe':{storm:3, note:'foes miss 70% for 3 rounds'}}, BLIZZARD = .7, HOLD")
r("gets it up with this share\n", "gets it up with this share; storm = shaken in battle: for so many rounds their attacks miss as often as BLIZZARD says\n")
r("canUse = (n, health, most, toy) => ", "canUse = (n, health, most, toy) => CONSUMABLES[n].storm ? false : ")
r("const li = row(n, CONSUMABLES[n].note, false, ['Use'],", "const li = CONSUMABLES[n].storm ? strip(n, CONSUMABLES[n].note + ', in battle', 'snow_globe') : row(n, CONSUMABLES[n].note, false, ['Use'],")
r("({late:0, open:0,", "({late:0, open:0, snow:0,"); r("['down', 'late', 'open']", "['down', 'late', 'open', 'snow']"); r("if (Math.random() < a.dizzy)", "if (Math.random() < Math.max(a.dizzy, a.snow ? BLIZZARD : 0))")
r("(f.late || f.open) && 'Slowed'", "f.snow && 'Blizzard, may miss', (f.late || f.open) && 'Slowed'")
r("else if (which === 'bag'){ move = act;", "else if (which === 'bag' && CONSUMABLES[act].storm) return [act, B.me];\n    else if (which === 'bag'){ move = act;")
r("{ await mend(act, mine); await useMove(", "{ await (CONSUMABLES[act].storm ? shakeGlobe(act) : mend(act, mine)); await useMove(")
r("endRound(f); fillCard(f); }\n", "endRound(f); fillCard(f); }\n  if (flakes && !snowing()) blizzard(false);\n")
r("holds(k) > 0, CONSUMABLES[k].note", "holds(k) > 0 && !(CONSUMABLES[k].storm && snowing()), CONSUMABLES[k].note")
r("await fade(1); player.root.rotation.set(0,0,0); setStageVisible(true);", "await fade(1); blizzard(false); player.root.rotation.set(0,0,0); setStageVisible(true);")
r("function battleStep(dt){                                      // the nutcracker's own motions while the battle moves him\n", "function battleStep(dt){                                      // the nutcracker's own motions while the battle moves him\n  blow(dt);\n")
# by the hideout and in the yetis' hollow the toys stay where they live (same as wild_toy.gd)
r("  const most = Math.max(2.6, offPath(p.x, p.z));", "  const own = (this.path === 5 || this.path === 7) && PATHS[this.path].way, off = (x, z) => own ? Math.min(...own.map(q => Math.hypot(q[0] - x, q[1] - z))) : offPath(x, z);      // by the hideout and in the yetis' hollow they stay where they live: no yetis anywhere else\n  const most = Math.max(2.6, off(p.x, p.z));")
r("forToys(x, z) && offPath(x, z) < most", "forToys(x, z) && off(x, z) < most"); r("w.path = path; w.root.position.y = roadY(x, z); wilds.push(w);", "w.path = path; w.root.position.y = roadY(x, z); w.pick(); wilds.push(w);")
# how much there is to load is known from the start (patch_web.py fills in the sizes): the sizes a server sends along can be those of the compressed files
r("function start(saved){\n", "const BYTES = {/*SIZES*/};      // the size of each model, by file name and by the id of its upload\nfunction start(saved){\n")
r("SHROOMS, PASS].map(() => ({l:0, t:0}));", "SHROOMS, PASS].map(d => ({l:0, t:BYTES[d.url.split('/').pop()] || 0}));"); r("prog[i].l = e.loaded; prog[i].t = e.total || 0; show();", "prog[i].l = Math.min(e.loaded, prog[i].t || e.loaded); show();")
r("SPECIES[wild.species].boss ? `${nm} attacks", "SPECIES[wild.species].boss ? `${SPECIES[wild.species].title} attacks")      # a boss goes into battle with his full title
# ---- the market in Minute City (market.js): birdseed, the Mystery Crate and the bundle of the day
r("function findSeat(){", open(BS+r'\market.js', encoding='utf-8-sig').read().replace('\r\n', '\n')+"function findSeat(){")
r("note:'foes miss 70% for 3 rounds'}}, BLIZZARD", "note:'foes miss 70% for 3 rounds'}, 'Pepper Spray':{price:10, shop:'market', spray:120, note:'wild toys walk away from you for 2 minutes'}, Birdseed:{price:12, shop:'market', seed:600, note:'rare toys show up more often for 10 minutes'}}, BLIZZARD")
r("=> CONSUMABLES[n].storm ? false :", "=> CONSUMABLES[n].storm || forTheRoad(n) ? false :"); r("storm = shaken in battle:", "seed = only from the Bag: for so many seconds rare toys are more likely on all roads, spray = the same, but wild toys walk away from you, shop = who sells it if it is not the market stall, storm = shaken in battle:")
r("const fits = Object.keys(CONSUMABLES).filter(", "const fits = battleGoods().filter("); r("goods = Object.keys(CONSUMABLES), n =", "goods = battleGoods(), n =")
r("['Use'], () => { using = n; showItems(); }, i)", "['Use'], () => { if (CONSUMABLES[n].seed) scatter(n); else if (CONSUMABLES[n].spray) spray(n); else { using = n; showItems(); } }, i)")
r("...(G_.mail ? [mk('p', '', 'Letter for: ' + G_.mail)] : [])", "...(G_.mail ? [mk('p', '', 'Letter for: ' + G_.mail)] : []), ...(G_.seed > 0 ? [mk('p', '', `Birdseed: ${seedMinutes()} min left`)] : []), ...(G_.spray > 0 ? [mk('p', '', `Pepper Spray: ${sprayMinutes()} min left`)] : [])")
r("woundDay:0, errand:0, passRat:0, orders:0, soldiers:[], pals:[], inBattle", "woundDay:0, bundleDay:0, seed:0, spray:0, errand:0, passRat:0, orders:0, soldiers:[], pals:[], inBattle"); r("mailDay:0, woundDay:0, errand:0, passRat:0, level:1", "mailDay:0, woundDay:0, bundleDay:0, seed:0, spray:0, errand:0, passRat:0, level:1")
r("G_.woundDay = d.wound_day|0;", "G_.woundDay = d.wound_day|0; G_.bundleDay = d.bundle_day|0; G_.seed = clamp(+d.seed || 0, 0, 5400); G_.spray = clamp(+d.spray || 0, 0, 5400);"); r("wound_day:G_.woundDay,", "wound_day:G_.woundDay, bundle_day:G_.bundleDay, seed:G_.seed, spray:G_.spray,")
r("Array(TICKETS[SPECIES[s].rarity] || 0)", "Array(SPECIES[s].rarity === 'Rare' && G_.seed > 0 ? SEED_TICKETS : TICKETS[SPECIES[s].rarity] || 0)")
r("regen(dt); watchPath();", "regen(dt); watchSeed(dt); watchSpray(dt); watchPath();")
r("const stallAt = p => Math.abs(p.x-VIL.stall2.x) < Math.abs(p.x-STALL.x) ? VIL.stall2 : STALL;      // or the counter in the keepsake shop", "const stallAt = p => [STALL, VIL.stall2, ...VIL.counters].reduce((a, s) => Math.abs(p.x-s.x) < Math.abs(p.x-a.x) ? s : a), fromStall = (s, p) => Math.hypot(Math.max(Math.abs(p.x-s.x)-s.hx, 0), Math.max(Math.abs(p.z-s.z)-s.hz, 0));      // or the counter in the keepsake shop, or Barley's, or Wick's")
r("const stallDist = p => { const s = stallAt(p); return Math.hypot(Math.max(Math.abs(p.x-s.x)-s.hx, 0), Math.max(Math.abs(p.z-s.z)-s.hz, 0)); };", "const stallDist = p => fromStall(stallAt(p), p);")
r("  const station = stallAt(player.root.position) !== STALL; $('shop').querySelector('h2').textContent = station ? 'Keepsake Shop' : 'Market Stall';", "  const at = stallAt(player.root.position), market = counterAt(), station = at === VIL.stall2; $('shop').querySelector('h2').textContent = station ? 'Keepsake Shop' : market ? market.title : 'Market Stall'; $('shop').querySelector('h2').prepend(...[!market && 'sign_gear', !station && 'sign_goods'].filter(Boolean).map(k => { const im = mk('img'); im.src = PICS[k]; im.alt = ''; return im; }));      /* the same symbols as on the signs outside */")
r("$('shopTabs').style.display = station ? 'none' : '';", "$('shop').classList.toggle('four', !!market?.daily); $('shopTabs').style.display = station || market ? 'none' : '';")
r("""  if (station){
    $('wares')""", """  const supply = (k, i) => { const c = CONSUMABLES[k], note = `${c.note}\\nYou have ${holds(k)}`; return holds(k) < HOLD ? offer(k, note, c.price, () => buyConsumable(k), i) : row(k, note, 'Bag is full', false); };
  if (market){ $('wares').replaceChildren(...counterGoods(market, row, offer, supply)); $('shopScrap').textContent = market.foot; return; }
  if (station){
    $('wares')""")
r("...Object.entries(CONSUMABLES).filter(([, c]) => c.price).map(([k, c], i) => { const note = `${c.note}\\nYou have ${holds(k)}`; return holds(k) < HOLD ? offer(k, note, c.price, () => buyConsumable(k), i + 1) : row(k, note, 'Bag is full', false); }));", "...Object.keys(CONSUMABLES).filter(k => CONSUMABLES[k].price && !CONSUMABLES[k].shop).map((k, i) => supply(k, i + 1)));")
r("G_.consumables[n] = holds(n) + 1; Snd.play('buy'); showItems(); saveGame(); showShop(); }", "G_.consumables[n] = holds(n) + 1; Snd.play('buy'); showItems(); saveGame(); showShop(); const c = counterAt(); if (c) keeperSays(c, c[n]); }")
r("  if (doorRun || doorDist < best || seatTo", "  const c = VIL.counters.find(s => fromStall(s, p) < SHOP_REACH); if (c) talkTo = G_.mail === c.keeper ? minis.find(m => m.def.name === c.keeper) : null;      // at Barley's or Wick's counter you shop, unless you have a letter for them\n  if (doorRun || doorDist < best || seatTo")
r("greeted = true; gregg('Welcome, welcome! Every keepsake on this counter has a story. Have a look!'); }", "greeted = true; if (counterAt()){ layOut(); keeperSays(counterAt(), counterAt().hello, 5); } else gregg('Welcome, welcome! Every keepsake on this counter has a story. Have a look!'); }")
r("HOMES[k].in = true; }, e =>", "HOMES[k].in = true; if (k === 'Market') layOut(); }, e =>")
# Pepper Spray: toys that smell it walk away (Wild.step), and four things fit on the market's shelf
r("    const chased = this.chasing; this.chasing = false;\n    if (!this.calm", "    const chased = this.chasing, sprayed = G_.spray > 0 && this.toy; this.chasing = false; if (sprayed) this.calm = Math.max(this.calm, 1);      // bumping into it starts nothing; bonking it still does\n    if (sprayed && d < FLEE){\n      this.wait = 0; this.fleeing = (this.fleeing || 0) - dt; if (this.fleeing <= 0){ this.fleeing = .35; wayOut(this, q); }\n      if (Math.hypot(this.tx-p.x, this.tz-p.z) > .1 && Math.abs(this.turnTo(this.tx, this.tz, 7*dt)) < 1) v = FLEE_SPEED;\n    } else if (!this.calm")
r("  if (!this.calm && level && d < TOUCH)", "  if (!this.calm && !(G_.spray > 0 && this.toy) && level && d < TOUCH)")
r("Wild.prototype.turnTo = Mini.prototype.turnTo;", "Wild.prototype.turnTo = Mini.prototype.turnTo;\nWild.prototype.off = function(x, z){ return this.path === 5 || this.path === 7 ? Math.min(...PATHS[this.path].way.map(q => Math.hypot(q[0] - x, q[1] - z))) : offPath(x, z); };      // how far this is from the path it must keep to: by the hideout and in the yetis' hollow they stay where they live, there are no yetis anywhere else")
r("  const own = (this.path === 5 || this.path === 7) && PATHS[this.path].way, off = (x, z) => own ? Math.min(...own.map(q => Math.hypot(q[0] - x, q[1] - z))) : offPath(x, z);      // by the hideout and in the yetis' hollow they stay where they live: no yetis anywhere else\n  const most = Math.max(2.6, off(p.x, p.z));", "  const most = Math.max(2.6, this.off(p.x, p.z));")
r("forToys(x, z) && off(x, z) < most", "forToys(x, z) && this.off(x, z) < most")
r("#shop.five #wares:not(#_){grid-template-columns:repeat(5,1fr)}", "#shop.five #wares:not(#_){grid-template-columns:repeat(5,1fr)}#shop.four:not(#_){width:min(620px,calc(100vw - 24px))}#shop.four #wares:not(#_){grid-template-columns:repeat(4,1fr)}"); r("#shop.five #wares:not(#_){grid-template-columns:repeat(3,1fr)}#wares img{width:66px", "#shop.five #wares:not(#_){grid-template-columns:repeat(3,1fr)}#shop.four #wares:not(#_){grid-template-columns:repeat(2,1fr)}#wares img{width:66px")
# ---- Lantern Village, over the mountain (lantern_village.py, layout.py): where you can walk, its lanterns (a 4th number in lamps: 5 = the great one, 4 = a small one), its tune and its evening (dusk.js)
r("[VIL.bridge.reg, VIL.bridge.pass, VIL.bridge.yard, VIL.lanes.woods, VIL.lanes.yard, VIL.short.reg, ...VIL.pond.regs]", "[VIL.bridge.reg, VIL.bridge.pass, VIL.bridge.yard, VIL.lanes.woods, VIL.lanes.yard, VIL.short.reg, VIL.bridge.village, ...VIL.pond.regs]")
r("if (p.x > VIL.bridge.foot - 1 && p.x < INDOORS) holdIn(p, RAD);", "if ((p.x > VIL.bridge.foot - 1 || inLanterns(p)) && p.x < INDOORS) holdIn(p, RAD);")
r("function keepIn(x, z, r){", "const inLanterns = p => { const v = VIL.bridge.village; return p.x > v[0] - 1 && p.x < v[1] + 1 && p.z > v[2] - 1 && p.z < v[3] + 1; };\nfunction keepIn(x, z, r){")
r("    if (!l[3]){ const h = new THREE.Sprite(halo); h.position.fromArray(l); h.scale.setScalar(hangs(l) > 3 ? 1.7 : 1.1); scene.add(h); }", "    if (!l[3] || l[3] > 3){ const h = new THREE.Sprite(halo); h.position.fromArray(l); h.scale.setScalar(l[3] === 5 ? 6.5 : hangs(l) > 3 ? 1.7 : 1.1); scene.add(h); }")
r("p.color.copy(l[3] ? mushroomLight(l[3]) : srgb(1,.84,.62));", "p.color.copy(l[3] > 3 ? srgb(1,.72,.40) : l[3] ? mushroomLight(l[3]) : srgb(1,.84,.62)); p.distance = l[3] === 5 ? 20 : 14;")
r("(p.lamp[3] ? 7 : hangs(p.lamp) > 3 ? 26 : 5)", "(p.lamp[3] === 5 ? 110 : p.lamp[3] === 4 ? 24 : p.lamp[3] ? 7 : hangs(p.lamp) > 3 ? 26 : 5)")
r("    if (p.z < -28 + give && Math.abs(p.x) < 20) return 'path';", "    const lv = VIL.bridge.village; if (p.x < lv[1] + 6 + give && p.x > lv[0] && p.z < lv[3] + 2) return 'town';      // Lantern Village\n    if (p.z < -28 + give && Math.abs(p.x) < 20) return 'path';")
r("function surroundings(){\n", open(BS+r'\dusk.js', encoding='utf-8-sig').read().replace('\r\n', '\n')+"function surroundings(){\n"); r("surroundings(); cull();", "surroundings(); nightfall(); cull();")
r("Math.hypot(l[0]-camera.position.x, l[2]-camera.position.z)", "lampFar(l)", 2); r("Math.hypot(p.lamp[0]-camera.position.x, p.lamp[2]-camera.position.z)", "lampFar(p.lamp)"); r("function lightLamps(){\n", "const lampFar = l => Math.hypot(l[0]-camera.position.x, l[2]-camera.position.z) - (l[3] === 5 ? 9 : 0);      // the great lantern gets its light before the small ones around it\nfunction lightLamps(){\n")

# ---- Violet and Forest on their bench in Lantern Village (sweethearts.js); 'lean' = how somebody who sits nestles up to another: bone, degrees forward, round, sideways
r("function findSeat(){", open(BS+r'\sweethearts.js', encoding='utf-8-sig').read().replace('\r\n', '\n')+"function findSeat(){"); r("watchHoward(dt);", "watchHoward(dt); watchSweets(dt);", 1); r("|| howardTells(talkTo)", "|| howardTells(talkTo) || sweetTells(talkTo)")
r("    this.idle.play(); this.walk.play(); this.idle.time = Math.random()*2;\n  }\n  pick(", "    this.lean = (this.def?.lean || []).map(([n, ...a]) => ({bone: this.model.getObjectByName(n), by: new THREE.Quaternion().setFromEuler(new THREE.Euler(...a.map(v => v*Math.PI/180), 'YXZ')), was: new THREE.Quaternion(), now: null}));\n    this.idle.play(); this.walk.play(); this.idle.time = Math.random()*2;\n  }\n  pick(")
r("this.legs?.forEach((b, i) => b.quaternion.copy(this.rest[i]));", "this.legs?.forEach((b, i) => b.quaternion.copy(this.rest[i])); this.lean?.forEach(l => { if (!l.now || !l.bone.quaternion.equals(l.now)) l.was.copy(l.bone.quaternion); l.now = (l.now || new THREE.Quaternion()).copy(l.bone.quaternion.copy(l.was).multiply(l.by)); });")      # (a bone the clip left alone since doesn't lean twice)
r("  placeOver($('say'), sayer,", "  if (coupleOf(talkTo)?.chat) $('talk').classList.remove('show');      // the couple is talking: E goes on to the next line\n  placeOver($('say'), sayer,")
# the stream there and its arched bridge: [x, z, half as long, half as wide, height]
r("  const hill = hillAt(x, z); if (hill) return hill;", "  for (const q of VIL.humps){ const u = (x - q[0])/q[2]; if (Math.abs(u) < 1 && Math.abs(z - q[1]) < q[3]) return q[4]*(1 - u*u); }\n  const hill = hillAt(x, z); if (hill) return hill;")
r("watchSweets(dt);", "watchSweets(dt); if (streamWater?.normalMap && waterLevel && Math.hypot(camera.position.x - VIL.humps[0][0], camera.position.z - VIL.humps[0][1]) < 45) streamWater.normalMap.offset.y = (streamWater.normalMap.offset.y + .16*dt) % 1;", 1)      # (phones' plain paint has no ripples)
# The Night Light, the shop in Lantern Village (night_room.py)
_s.copy(r'C:\BlenderAndAI\assets\models\nightshop_inside.glb', V2+r'\nightshop_inside.glb'); r("Hickory: {url: LOCAL ?", "NightShop: {url: LOCAL ? 'nightshop_inside.glb' : '/_blob/0'}, Hickory: {url: LOCAL ?")
# the shop symbols in the title of a shop's window
r("</style>", "#shop h2{display:flex;align-items:center;gap:7px}#shop h2 img{width:32px;height:32px}</style>")
# the old couple and Goddard, who guards the tower (old_couple.py, goddard.py)
for _k in ('old_lady', 'old_gentleman', 'goddard', 'dill'):
    _s.copy(r'C:\BlenderAndAI\assets\models'+'\\'+_k+'.glb', V2+'\\'+_k+'.glb'); r("color:'bodkin'},\n", "color:'bodkin'},\n                {url: LOCAL ? '"+_k+".glb' : '/_blob/0', color:'"+_k+"'},\n")
# the wood around Lantern Village, where wild toys live (same as village_map.gd, wild_toy.gd, sound.gd and battle.gd): beyond the fence, and they stay out there
r("const inLanterns = p => { const v = VIL.bridge.village; return p.x > v[0] - 1", "const byLanterns = (x, z) => Math.hypot(x - VIL.wood.at[0], z - VIL.wood.at[1]) < VIL.wood.edge, inWood = (x, z) => { const w = VIL.bridge.wood; return x > w[0] && x < w[1] && z > w[2] && z < w[3] && !byLanterns(x, z); };      // inside the village's fence, or outside it\nconst inLanterns = p => { const v = VIL.bridge.village; return inWood(p.x, p.z) || p.x > v[0] - 1")
r("VIL.bridge.village, ...VIL.pond.regs]", "VIL.bridge.village, VIL.bridge.wood, ...VIL.pond.regs]")
r("...VIL.den_way], offPath", "...VIL.den_way, ...VIL.wood_way], offPath"); r("'yeti', 'yeti', 'yeti', 'yeti'], n: 6}]", "'yeti', 'yeti', 'yeti', 'yeti'], n: 6}, {way: VIL.wood_way, who: ['windup_rat', 'dove', 'yeti', 'yeti'], n: 8}]")
r("this.path === 5 || this.path === 7 ?", "[5, 7, 8].includes(this.path) ?"); r("by the hideout and in the yetis' hollow they stay where they live, there are no yetis anywhere else", "by the hideout, in the yetis' hollow and in the wood around Lantern Village they stay where they live")
r("offPath(x, z) < .7 : x > 130 ?", "offPath(x, z) < .7 : inWood(x, z) ? Math.min(...VIL.wood_way.map(q => Math.hypot(q[0] - x, q[1] - z))) < 1.3 : byLanterns(x, z) ? false : x > 130 ?")
r("&& level && info.chases && d < SEE &&", "&& level && info.chases && d < SEE && !byLanterns(q.x, q.z) &&")
r("i > 4 ? 4 : i", "i > 4 && i < 8 ? 4 : i")
r("  if (onSecond(player.root.position)) been[1] = true;", "  if (inWood(x, player.root.position.z)) been[8] = true; else if (been[8] && (x > INDOORS || Math.hypot(x - VIL.wood.at[0], player.root.position.z - VIL.wood.at[1]) < 11 || x > 170 || player.root.position.z > 60 || x < 97)) stockPath(8);      // back at the great lantern, indoors, or gone from the village\n  if (onSecond(player.root.position)) been[1] = true;")
r("    const lv = VIL.bridge.village; if (p.x <", "    const wd = VIL.bridge.wood; if (p.x < wd[1] && p.x > wd[0] && p.z > wd[2] && p.z < wd[3]) return Math.hypot(p.x - VIL.wood.at[0], p.z - VIL.wood.at[1]) > VIL.wood.edge + 1.5 - give ? 'path' : 'town';      // the wood around Lantern Village, and the village itself\n    const lv = VIL.bridge.village; if (p.x <")
r("setStageVisible(false, onPass(home) ? 1e6 :", "setStageVisible(false, inWood(home.x, home.z) ? 2e6 : onPass(home) ? 1e6 :")      # a wood at dusk, with a lantern
# ---- the Paper Lantern (paper_lantern.py), from the wood around Lantern Village: its Drifting Embers hit a whole side, make it dizzy and go on hurting for three rounds (the same as in game_state.gd, toy_body.gd and battle.gd)
_s.copy(r'C:\BlenderAndAI\assets\models\paper_lantern.glb', V2+r'\paper_lantern.glb')
r("  yeti: {name:'Plush Yeti',", """  lantern: {name:'Paper Lantern', type:'paper', role:'Spreads embers', special:'embers', hp:22, atk:7, def:3, spd:5, luck:4, charm:5, up:{hp:3.7, atk:1.4, def:.8, spd:.8, luck:.4, charm:.2},      // hangs in the air and has no face; folds = out of action it folds up flat
    rarity:'Uncommon', cost:{paper:3, wood:1}, xp:6, scale:1.15, cz:0, walk:.4, hitT:.25, top:1.05, hover:.2, pace:.6, folds:true, shout:'Fwoosh!',
    drum:[['LanternTassel', [-.22,-1,.12], [.28,-1,-.12], 1, .6]]},
  yeti: {name:'Plush Yeti',""")
r("  big_hug: {name:'Big Hug',", "  embers: {name:'Drifting Embers', note:'All smolder and get dizzy', power:.3, all:true, sure:true, burn:3, dizzy:.25, rest:4},      // burn = whoever it hits smolders for this many rounds (see SMOLDER)\n  big_hug: {name:'Big Hug',")
r("{key:'yeti', url: LOCAL", "{key:'lantern', url: LOCAL ? 'paper_lantern.glb' : '/_blob/0'}, {key:'yeti', url: LOCAL")
r("who: ['windup_rat', 'dove', 'yeti', 'yeti'], n: 8}", "who: ['windup_rat', 'dove', 'lantern', 'yeti', 'yeti'], n: 8}")
r("const battleState = () => ({late:0,", "const SMOLDER = .04, smolderHit = f => Math.max(1, Math.round(f.stats.hp*SMOLDER));      // share of full health that someone smoldering loses at the end of each round\nconst battleState = () => ({burn:0, late:0,")
r("['down', 'late', 'open', 'snow']", "['down', 'late', 'open', 'snow', 'burn']")
r("  if (foeCheck()) return 'win';\n  for (const f of everyone()){ endRound(f);", """  if (foeCheck()) return 'win';
  const hot = everyone().filter(f => f.burn && f.hp > 0);      // the embers on everyone who smolders do their work
  if (hot.length){ say('The embers go on smoldering.'); for (const f of hot) land(f, {dmg:smolderHit(f), big:false}, new THREE.Vector3(0, 0, .3)); await wait(.8); await wornOut(hot); if (B.me.hp <= 0) return 'lose'; if (foeCheck()) return 'win'; }
  for (const f of everyone()){ endRound(f);""")
r("  for (const q of targets) if (q.hp <= 0 && !q.leader){ say(`${q.mine ? 'Your ' : ''}${q.name} is worn out!`); await wait(.8); }\n", "  await wornOut(targets);\n")
r("async function shoot(a, t){", "async function wornOut(those){ for (const q of those) if (q.hp <= 0 && !q.leader){ say(`${q.mine ? 'Your ' : ''}${q.name} is worn out!`); await wait(.8); } }      // says which of them are out of action now\nasync function shoot(a, t){")
r("guard:false, dizzy:0, down:0}); f.body.play(", "guard:false, dizzy:0, down:0, late:0, open:0, burn:0}); f.body.play(")
r("  let dazed = null;\n", "  const dazed = [];\n"); r("{ q.dizzy = m.dizzy; dazed = q; }", "{ q.dizzy = Math.max(q.dizzy, m.dizzy); q.burn = Math.max(q.burn, m.burn || 0); dazed.push(q); }")
r("  if (dazed){ await wait(.4); Snd.play('dizzy'); popText(dazed.at.x, dazed.top, dazed.at.z, m.hug ? 'Hugged!' : 'Dizzy!', '#c0b3ff'); fillCard(dazed); }", "  if (dazed.length){ await wait(.4); Snd.play('dizzy'); for (const q of dazed){ popText(q.at.x, q.top, q.at.z, m.burn ? 'Sizzle!' : m.hug ? 'Hugged!' : 'Dizzy!', m.burn ? '#ffb359' : '#c0b3ff'); fillCard(q); } }")
r("(f.late || f.open) && 'Slowed',", "(f.late || f.open) && 'Slowed', f.burn && 'Smoldering',")
r("  blow(dt);", "  blow(dt); glimmer();")
r("function blow(dt){", """let sparks = null; const SPARKS = 16;                          // little embers rise from everyone who smolders
function glimmer(){
  const hot = B?.me ? everyone().filter(f => f.burn && f.hp > 0) : []; if (!hot.length){ if (sparks) sparks.visible = false; return; }
  if (!sparks){ sparks = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array(SPARKS*8*3), 3)), new THREE.PointsMaterial({color:0xff8c26, size:.055, map:flakeDot(), alphaTest:.3, fog:false})); sparks.frustumCulled = false; scene.add(sparks); }
  const a = sparks.geometry.attributes.position; sparks.visible = true; sparks.geometry.setDrawRange(0, hot.length*SPARKS);
  hot.forEach((f, k) => { for (let i = 0; i < SPARKS; i++){ const u = (clock.value*(.6 + (i % 5)*.07) + i*.37) % 1, w = i*2.4 + .8*u; a.setXYZ(k*SPARKS + i, f.at.x + .27*Math.cos(w), f.at.y + f.top*.15 + u*f.top*.9, f.at.z + .27*Math.sin(w)); } }); a.needsUpdate = true;
}
function blow(dt){""")
r("    if (down){ p.position.y = h + (.14-h)*Math.min(1, this.at/.6); return; }", "    if (down && this.info.folds){ const k = Math.min(1, this.at/.5); p.rotation.set(0, 0, 0); p.position.y = h*(1 - k); p.scale.y = 1 - .76*k*k; return; }      // sinks down and folds up flat\n    if (down){ p.position.y = h + (.14-h)*Math.min(1, this.at/.6); return; }")
# ---- the Wooden Reindeer (reindeer.py), a rare find in the same wood: its Mending Bells heal one of its own side, who then takes half damage (the same as in game_state.gd and battle.gd)
_s.copy(r'C:\BlenderAndAI\assets\models\wooden_reindeer.glb', V2+r'\wooden_reindeer.glb')
r("  yeti: {name:'Plush Yeti',", """  reindeer: {name:'Wooden Reindeer', type:'wood', role:'Kind protector', special:'mending_bells', hp:30, atk:6, def:6, spd:4, luck:3, charm:6, up:{hp:4.6, atk:1.3, def:1.2, spd:.6, luck:.3, charm:.25},      // stands by its friends; legs: those across from each other go together
    rarity:'Rare', cost:{wood:4, tin:1}, xp:6, scale:1.25, cz:0, walk:.45, hitT:.25, top:1.15, legs:['ReindeerLeg_FL','ReindeerLeg_FR','ReindeerLeg_BR','ReindeerLeg_BL'], pace:.35, shout:'Jingle!',
    drum:[['ReindeerNeck', [0,1,.1], [0,.95,.42], 1, .25]]},
  yeti: {name:'Plush Yeti',""")
r("  big_hug: {name:'Big Hug',", "  mending_bells: {name:'Mending Bells', note:'Heals one, who takes half', mend:.4, first:true, rest:3},      // mend = one of its own side gets back this share of full health, and takes half damage for the rest of the round\n  big_hug: {name:'Big Hug',")
r("{key:'yeti', url: LOCAL", "{key:'reindeer', url: LOCAL ? 'wooden_reindeer.glb' : '/_blob/0'}, {key:'yeti', url: LOCAL")
r("'lantern', 'yeti', 'yeti'], n: 8}", "'lantern', 'yeti', 'yeti', 'reindeer'], n: 8}")
r("canUse = (n, health, most, toy) => ", "canUse = (n, health, most, toy) => BATTLE_MOVES[n] ? health > 0 : ")
r("function pickMove(f){", "const HURT = .7, mostHurt = side => side.filter(f => f.hp > 0).reduce((a, b) => b.hp/b.stats.hp < a.hp/a.stats.hp ? b : a);      // whoever can mend does so once somebody has less than this share of health left\nfunction pickMove(f, side = []){")
r("if (!readyIn(f, s) && Math.random() < .5) return s;", "const hurt = BATTLE_MOVES[s].mend && side.length && mostHurt(side); if (!readyIn(f, s) && !(hurt && hurt.hp > HURT*hurt.stats.hp) && Math.random() < .5) return s;")
r("  for (const f of yours) f.aimed = f === at;\n  return {who, move:pickMove(who), at};", "  const move = pickMove(who, theirs), helps = !!BATTLE_MOVES[move].mend;\n  for (const f of yours) f.aimed = f === at && !helps;\n  return {who, move, at:helps ? mostHurt(theirs) : at};")
r(": !m.power ? `${who.name} is about to brace itself.`", ": m.mend ? `${who.name} is about to use ${m.name} on ${B.plan.at === who ? 'itself' : B.plan.at.name}.` : !m.power ? `${who.name} is about to brace itself.`")
r("`Use a ${move} on whom?`", "`Use ${BATTLE_MOVES[move]?.name || 'a ' + move} on whom?`")
r("which === 'patients' ? 'bag' : 'main';", "which === 'patients' ? (BATTLE_MOVES[move] ? 'moves' : 'bag') : 'main';")
r("else if (which === 'patients') return [move, team(true)[+act]];", "else if (which === 'patients') return BATTLE_MOVES[move] ? [move, who, team(true)[+act]] : [move, team(true)[+act]];")
r("const m = BATTLE_MOVES[move], up = standing(B.foes); if (", "const m = BATTLE_MOVES[move], up = standing(B.foes); if (m.mend){ which = 'patients'; continue; } if (")
r("await strike(a, t, id); else await brace(a);", "await strike(a, t, id); else if (BATTLE_MOVES[id].mend) await nurse(a, t.hp > 0 ? t : a, id); else await brace(a);")
r("async function brace(a){", """async function nurse(a, t, id){                               // mends one of its own side, and protects it for the rest of the round
  if (t !== a) face(a, Math.atan2(t.at.x - a.at.x, t.at.z - a.at.z)); Snd.play('whistle'); await perform(a, id); await wait(.3);
  const n = Math.min(Math.ceil(t.stats.hp*BATTLE_MOVES[id].mend), t.stats.hp - t.hp); t.guard = true;
  if (n > 0){ a.dealt = true; setHp(t, t.hp + n); popText(t.at.x, t.top, t.at.z, '+' + Math.ceil(n), '#80ff99'); } else popText(t.at.x, t.top, t.at.z, 'Protected!', '#b3f2ff');
  Snd.play('heal'); a.charged = false; fillCard(t); fillCard(a); await wait(.8); face(a, a.mine ? Math.PI/2 : -Math.PI/2);
}
async function brace(a){""")
r("((walk ? (1-2*i)*.5*Math.sin(this.t*.8) : 0)", "((walk ? (1-2*(i%2))*.5*Math.sin(this.t*.8) : 0)")

# ---- blueprints have levels (workbench.gd, game_state.gd): one below the toy that left it, a toy is built at its blueprint's level, and scrap raises it
r("START_LEVELS = [1, 3]", "OLD_SHEET = 3")
r("sheetsOf = s => G_.sheets[s] || 0;", """sheetsOf = s => G_.sheets[s]?.length || 0;      // G_.sheets: species -> the levels of its blueprints, best first
const addSheet = (s, lv) => { (G_.sheets[s] ||= []).push(lv); G_.sheets[s].sort((a, b) => b - a); };
const sheetMost = () => Math.max(1, G_.level - 1);          // how far you can raise a blueprint yourself: to one level below your own
const mainOf = s => Object.keys(SPECIES[s].cost)[0], raiseCost = s => 2 + Math.floor(G_.sheets[s][0]/10);      // one more level takes scrap of the toy's main material, more for high levels
const canRaise = s => sheetsOf(s) > 0 && G_.sheets[s][0] < sheetMost() && have(mainOf(s)) >= raiseCost(s);
function raiseSheet(s){ if (!canRaise(s)) return; addScrap({[mainOf(s)]:-raiseCost(s)}); G_.sheets[s][0]++; Snd.play('level'); saveGame(); showBench(); }""")
r("G_.sheets = counts(d.sheets, SPECIES);", "G_.sheets = {}; for (const s in d.sheets || {}) if (SPECIES[s]) for (const lv of Array.isArray(d.sheets[s]) ? d.sheets[s] : Array(clamp(d.sheets[s]|0, 0, 999)).fill(OLD_SHEET)) addSheet(s, clamp(lv|0, 1, LEVEL_MAX));      // (older saves only counted them)\n ")
r("if (got.sheet) G_.sheets[got.sheet] = sheetsOf(got.sheet) + 1;", "if (got.sheet) addSheet(got.sheet, got.level = sheetMost());      // (nobody dropped it, so it suits you)\n ")
r("`A rare blueprint: ${SPECIES[got.sheet].name}!", "`A rare level ${got.level} blueprint: ${SPECIES[got.sheet].name}!")
r("function takeLoot(list){ ", "function takeLoot(list, levels){ "); r("  for (const s of list){\n    Object.keys(SPECIES[s].cost)", "  for (const [n, s] of list.entries()){\n    Object.keys(SPECIES[s].cost)")
r("got.sheets.push(s); G_.sheets[s] = sheetsOf(s) + 1; }", "const lv = Math.max(1, levels[n] - 1); got.sheets.push([s, lv]); addSheet(s, lv); }")
r("takeLoot(B.foes.map(f => f.species))", "takeLoot(B.foes.map(f => f.species), B.foes.map(f => f.level))")
r("for (const s of loot.sheets){ Snd.play('item'); say(`You found a blueprint: ${SPECIES[s].name}!", "for (const [s, lv] of loot.sheets){ Snd.play('item'); say(`You found a level ${lv} blueprint: ${SPECIES[s].name}!")
r("// uses up one sheet and the scrap; the new toy starts at level 1 to 3", "// uses up the best sheet and the scrap; the new toy has the level of its blueprint")
r("G_.sheets[s]--; addScrap(SPECIES[s].cost, -1); addToy(s, START_LEVELS[0] + Math.floor(Math.random()*(START_LEVELS[1] - START_LEVELS[0] + 1)));", "addScrap(SPECIES[s].cost, -1); addToy(s, G_.sheets[s].shift());")
r("G_.sheets[s]--; addScrap({[Object", "G_.sheets[s].pop(); addScrap({[Object")
r("d.append(h, needs, mk('div', 'nums', `Blueprints: ${sheetsOf(s)}`));", "const own = G_.sheets[s], top = own[0] >= sheetMost(); d.append(h, needs, mk('div', 'nums', `Blueprint level ${own[0]}` + (own[1] ? `   (spare: ${own.slice(1).join(', ')})` : '')));")
r("    b.disabled = !canBuild(s); b.setAttribute('aria-label', 'Build '", "    { const u = mk('button', 'up', top ? 'Top level' : 'Level up'); u.append(mk('small', '', top ? 'for now' : `-${raiseCost(s)} ${MATERIALS[mainOf(s)].name}`)); u.disabled = !canRaise(s); u.addEventListener('click', e => { raiseSheet(s); refocus(e, '#recipes .go', i); }); li.append(u); }\n    b.disabled = !canBuild(s); b.setAttribute('aria-label', 'Build '")
r("`${o.name}  x${sheetsOf(s)}`", "`${o.name}  Lv ${G_.sheets[s].join(', ')}`")

# ---- two in five wild toys are fierce (wild_toy.gd): they run at you when they see you
r("let wilds = [];", "let wilds = [];\nconst FIERCE = .4, FIERCE_SEE = 5, FIERCE_LOSE = 7.5, FIERCE_SPEED = 1.5, FIERCE_TIME = 6, BREATH = 5;      // how many are, metres at which they see you and give up, m/s (faster than you walk, slower than you run), seconds until they are out of breath and until they have it back")
r("this.toy = foeToy(species, level);", "{ this.toy = foeToy(species, level); this.fierce = Math.random() < FIERCE; }")
r("    } else if (this.wait > 0){\n      this.wait -= dt; const o = this.partner;", """    } else if (this.fierce && this.runsAt(q, d, chased, dt)){
      this.wait = 0; this.chasing = true; this.tx = q.x; this.tz = q.z; if (Math.abs(this.turnTo(q.x, q.z, 6*dt)) < .9) v = FIERCE_SPEED;
    } else if (this.wait > 0){
      this.wait -= dt; const o = this.partner;""")
r("Wild.prototype.turnTo = Mini.prototype.turnTo;", """Wild.prototype.turnTo = Mini.prototype.turnTo;
Wild.prototype.runsAt = function(q, d, already, dt){       // it stays where toys may go, leaves you alone while you talk, look at a window or walk through a door, and has to catch its breath
  this.breath = Math.max(0, (this.breath || 0) - dt);
  if (this.calm || this.breath || player.guided || doorRun || seatRun || Title.on || speaker || WINDOWS.some(id => $(id).classList.contains('show')) || Math.abs(q.y - this.root.position.y) > 1.5 || d > (already ? FIERCE_LOSE : FIERCE_SEE) || !forToys(q.x, q.z) || !this.clear(q.x, q.z)) return false;
  if (!already){ this.charge = 0; const p = this.root.position; popText(p.x, p.y + (SPECIES[this.species].top || .7) + .35, p.z, '!', '#ff7a3d'); Snd.play('bonk'); }
  this.charge += dt; if (this.charge > FIERCE_TIME) this.breath = BREATH; return true;
};
const WINDOWS = ['lessons', 'shop', 'inv', 'box', 'bench', 'quests', 'menuL', 'zep'].filter(id => $(id));""")
r("`A wild ${nm} wants to play!`", "wild.chasing && !firstHit ? `A wild ${nm} charges at you!` : `A wild ${nm} wants to play!`")
r("wild.lineUp(); wild.calm = 5; }", "wild.lineUp(); wild.calm = 5; wild.fierce = false; }      // leaves you alone for a moment, and has had its fun\n ")

# ---- after losing a battle you wake up at the last place of interest you came by (havens in the map)
r("where:null, follow:'', upgrades", "where:null, haven:'', follow:'', upgrades")
r("pals:G_.pals, where:G_.where,", "pals:G_.pals, haven:G_.haven, where:G_.where,")
r("G_.follow = VIL.quests.some(", "G_.haven = typeof d.haven === 'string' ? d.haven : ''; G_.follow = VIL.quests.some(")
r("function hutRest(at){ if (!(at.x", "function hutRest(at){ if (G_.upgrades.includes(HUT.upgrade) || (G_.haven === 'Lantern Village' && at.x < INDOORS) || !(at.x")
r("const fire = hutRest(home) || ratRest(home); home = fire || new THREE.Vector3(); homeH = fire ? Math.PI : 0; }", """const fire = hutRest(home) || ratRest(home); homeH = Math.PI;
    if (fire) home = fire; else { const h = havenOf(G_.haven, home); home = clearSpot(player, new THREE.Vector3(h.at[0], roadY(...h.at), h.at[1]), 1, 0); home.y = roadY(home.x, home.z); homeH = h.face*Math.PI/180; toast(h.woke, 4.5); } }""")
r("async function finish(res, home, homeH, foeHome){", """const within = (b, p) => p.x > b[0] && p.x < b[1] && p.z > b[2] && p.z < b[3];
const havenAt = p => VIL.havens.find(h => within(h.area, p) && (!h.need || G_.upgrades.includes(h.need)))?.name || '';      // the rats' hideout is no place to rest before it is yours
const havenOf = (n, p) => VIL.havens.find(h => h.name === n) || (p.x < INDOORS && VIL.havens.find(h => h.guess && within(h.guess, p))) || VIL.havens[inForest(p) ? 3 : 0];      // older saves don't know where you came by last
async function finish(res, home, homeH, foeHome){""")
r("p = player.root.position; G_.where = [active,", "p = player.root.position; G_.haven = havenAt(p) || G_.haven; G_.where = [active,")
r("#recipes button:not(.go),#toys .rem{--e:var(--orange)}", "#recipes button:not(.go),#toys .rem{--e:var(--orange)}#recipes button.up:not(.go){--e:var(--blue)}")
r("#scrap{gap:7px}", "#scrap{gap:7px}#recipes li:not(#_){flex-wrap:wrap;justify-content:flex-end}#recipes li .st:not(#_#_){flex:1 1 calc(100% - 60px)}#recipes button:not(#_){min-width:82px;padding:6px 9px}")      # the words on one line, the three buttons below them
r("mk('button', '', 'Recycle one')", "mk('button', '', 'Recycle')")

# ---- the Mini-Zeppelin lands in the middle of each place, and in Lantern Village once you have been there on foot
r("G_.haven = havenAt(p) || G_.haven;", "{ const near = havenAt(p), to = near && FLY.places.find(q => q[0] === near); if (near) G_.haven = near; if (to?.[4] && !G_.heard.includes(to[4])){ G_.heard.push(to[4]); if (zepOwned()) toast(FLY.new.replace('{}', near), 4); } }")
r("#zepList{display:none}", "#zepList{display:none}#zep button[hidden]{display:none}")

# ---- Bertram and Toot: at the station they mend toys a little, later they sit in Toy Repair (bertram.js, menders.py)
_s.copy(r'C:\BlenderAndAI\assets\models\bertram.glb', V2+r'\bertram.glb'); r("color:'bodkin'},\n", "color:'bodkin'},\n                {url: LOCAL ? 'bertram.glb' : '/_blob/0', color:'bertram'},\n")
r("function findSeat(){", open(BS+r'\bertram.js', encoding='utf-8-sig').read().replace('\r\n', '\n')+"function findSeat(){")
r("watchHoward(dt); watchSweets", "watchHoward(dt); watchBertram(dt); watchSweets"); r("|| repairTells(talkTo)", "|| bertramTells(talkTo) || repairTells(talkTo)")
r("  talk(to){ this.talkLeft = 2.2; this.look = to; this.wait = this.talkLeft + .4; this.body.play('Attack'); }\n  animate(){ this.body.play(this.wait", "  get voice(){ return this.def.worries ? 'toot' : undefined; }\n  talk(to){ this.look = to; if (this.def.worries){ this.talkLeft = this.worry = 2.6; this.worryT = 0; this.wait = 3; return; } this.talkLeft = 2.2; this.wait = this.talkLeft + .4; this.body.play('Attack'); }\n  animate(){ this.body.play(this.wait")

# ---- Dill's favour: a yeti toy of yours moves in with him and Wheat (farm.js), and his house (dill_room.py)
_s.copy(r'C:\BlenderAndAI\assets\models\dill_inside.glb', V2+r'\dill_inside.glb'); r("Hickory: {url: LOCAL ?", "DillHome: {url: LOCAL ? 'dill_inside.glb' : '/_blob/0'}, Hickory: {url: LOCAL ?")
for _k, _f in (('OldHome', 'heather_inside'), ('QuietHome', 'thistle_inside')): _s.copy(r'C:\BlenderAndAI\assets\models'+'\\'+_f+'.glb', V2+'\\'+_f+'.glb'); r("Hickory: {url: LOCAL ?", "%s: {url: LOCAL ? '%s.glb' : '/_blob/0'}, Hickory: {url: LOCAL ?" % (_k, _f))      # Heather and Sage's, and Thistle's
_f = open(BS+r'\farm.js', encoding='utf-8-sig').read().replace('\r\n', '\n'); _i, _j = _f.index("class Follower "), _f.index("const together ")
r("function findSeat(){", _f[:_i]+_f[_j:]+"function findSeat(){"); r("class Guard {", _f[_i:_j]+"class Guard {")      # (Yam's class comes after the one it is made from)
r("watchBertram(dt);", "watchBertram(dt); watchFarm();"); r("if (hutTells(talkTo) ||", "if (farmTells(talkTo) || hutTells(talkTo) ||")
r("if (n.pet) return new Pet(", "if (n.pet) return new (n.follows ? Follower : Pet)(")
r("if (o === this || Math.abs(o.root.position.y - p.y) > 0.8) continue;", "if (o === this || Math.abs(o.root.position.y - p.y) > 0.8 || together(this, o)) continue;")
r("if (first || Math.random() < SHEET_CHANCE)", "if (first || Math.random() < sheetChance(s))")
r("function takeApart(i){", "function partWith(i){ G_.toys.splice(i, 1); G_.party = G_.party.filter(k => k !== i).map(k => k > i ? k - 1 : k); }      // a toy leaves you for good\nfunction takeApart(i){")
r("due = milestoneDue(o), got = marksOf(o);", "due = giving ? 0 : milestoneDue(o), got = marksOf(o);")
r("else { two.append(b, x); if (got", "else { if (giving) two.append(giveCard(i)); else two.append(b, x); if (got")
r("toyPick = i; apart = sure = -1; later = false; showBox();", "toyPick = i; apart = sure = gave = -1; later = false; showBox();")
r("apart = sure = -1; later = false; toyPick = G_.party[0] || 0; showBox();", "apart = sure = gave = -1; giving = null; later = false; toyPick = G_.party[0] || 0; showBox();")
r("toyPick = Math.min(toyPick, n-1); toyCard(toyPick); const rest = G_.toys.map((_, i) => i).filter(i => !G_.party.includes(i))", "toyPick = Math.min(toyPick, n-1); toyCard(toyPick); const rest = giving ? favSpare() : G_.toys.map((_, i) => i).filter(i => !G_.party.includes(i))")
r("$('restT').textContent = `In the box  ${rest.length}`;", "$('restT').textContent = `${giving ? giving.list : 'In the box'}  ${rest.length}`; $('box').classList.toggle('give', !!giving); $('box').querySelector('h2').textContent = giving ? giving.title : 'Toy Box'; $('giveT').textContent = giving ? giving.note : '';")
r('<div id="toys" class="tiles"></div>', '<div id="toys" class="tiles"></div><p id="giveT"></p>'); r("#teamT:empty{display:none}", "#teamT:empty,#giveT:empty,#box.give :is(#partyT,#party,#teamT):not(#_){display:none}#giveT{margin:9px 0 0;font-size:13px}#box.give #restT:not(#_#_){margin-top:0;padding-top:0;border-top:0}")

# ---- the Patchwork Rooster (rooster.py), the toy Dill has the blueprint of: its Rallying Crow makes its whole side hit harder, this round and the next (the same as in game_state.gd, battle.gd and toy_body.gd)
_s.copy(r'C:\BlenderAndAI\assets\models\slim\patchwork_rooster.glb', V2+r'\patchwork_rooster.glb')
r("  yeti: {name:'Plush Yeti',", """  rooster: {name:'Patchwork Rooster', type:'plush', role:'Rouses the team', special:'crow', hp:30, atk:5, def:6, spd:5, luck:4, charm:7, up:{hp:5, atk:1.1, def:1.2, spd:.7, luck:.35, charm:.3},      // crows = the neck and the beak's lower half, for when it throws its head back
    rarity:'Rare', cost:{plush:4, wood:1}, xp:6, scale:1.05, cz:0, walk:.45, hitT:.25, top:1, legs:['RoosterLeg_L','RoosterLeg_R'], pace:.5, crows:['RoosterNeck','RoosterJaw'], shout:'Doodle-doo!',
    drum:[['RoosterNeck', [0,1,.25], [0,.72,.8], 1, .1], ['RoosterWing_L', [0,-.1,-1], [.85,.35,-.5], 1, .06], ['RoosterWing_R', [0,-.1,-1], [-.85,.35,-.5], 1, .06]]},
  yeti: {name:'Plush Yeti',""")
r("  big_hug: {name:'Big Hug',", "  crow: {name:'Rallying Crow', note:'Your side +50%, foes hit half', rouse:3, rattle:2, first:true, rest:2},      // rouse = everyone on its own side hits harder for this many rounds, this one included (see ROUSED), and the other side less hard for `rattle` rounds (see RATTLED)\n  big_hug: {name:'Big Hug',")
r("{key:'yeti', url: LOCAL", "{key:'rooster', url: LOCAL ? 'patchwork_rooster.glb' : '/_blob/0'}, {key:'yeti', url: LOCAL")
r("const battleState = () => ({burn:0,", "const ROUSED = 1.5, RATTLED = .5, rouse = (side, others, id) => { for (const f of side) if (f.hp > 0) f.rouse = BATTLE_MOVES[id].rouse; for (const f of others) if (f.hp > 0) f.rattle = BATTLE_MOVES[id].rattle; };      // every hit while a Rallying Crow rings in your ears, and every hit of those it was crowed at\nconst battleState = () => ({rouse:0, rattle:0, burn:0,")
r("*(a.charged ? CHARGED : 1)*", "*(a.charged ? CHARGED : 1)*(a.rouse ? ROUSED : 1)*(a.rattle ? RATTLED : 1)*"); r("'snow', 'burn']) f[k]", "'snow', 'burn', 'rouse', 'rattle']) f[k]"); r("open:0, burn:0}); f.body.play", "open:0, burn:0, rouse:0, rattle:0}); f.body.play")
r("if (!readyIn(f, s) && !(hurt", "if (!readyIn(f, s) && !(BATTLE_MOVES[s].rouse && side.filter(q => q.hp > 0).length === 1) && !(hurt")      # nobody left to rouse
r("at:helps ? mostHurt(theirs) : at};", "at:BATTLE_MOVES[move].rouse ? who : helps ? mostHurt(theirs) : at};")
r(": m.mend ? `${who.name} is about", ": m.rouse ? `${who.name} is about to use ${m.name} to rouse its side and rattle yours!` : m.mend ? `${who.name} is about")
r("await nurse(a, t.hp > 0 ? t : a, id); else", "await nurse(a, t.hp > 0 ? t : a, id); else if (BATTLE_MOVES[id].rouse) await crowing(a, id); else")
r("a.body.play(m.falls ? 'Collapse' : 'Attack');", "a.body.play(m.falls ? 'Collapse' : m.rouse ? 'Crow' : 'Attack');")
r("async function nurse(a, t, id){", """async function crowing(a, id){                                // a crow that makes its whole side hit harder for a while, and the other side less hard
  Snd.play('crow'); await perform(a, id); await wait(.5); const side = standing(team(a.mine)), others = standing(team(!a.mine)); rouse(side, others, id); a.dealt = true; a.charged = false;
  for (const f of side){ popText(f.at.x, f.top, f.at.z, 'Fired up!', '#ffcc59'); fillCard(f); }
  for (const f of others){ popText(f.at.x, f.top, f.at.z, 'Rattled!', '#b8ccff'); fillCard(f); } await wait(.9);
}
async function nurse(a, t, id){""")
r("f.burn && 'Smoldering',", "f.rouse && 'Fired up, +50%', f.rattle && 'Rattled, -50%', f.burn && 'Smoldering',")
r("    this.legs = (info.legs || []).map(get);", "    this.crows = (info.crows || []).map(get); this.legs = (info.legs || []).map(get);")
r("Hit:[[0,0],[.09,.3]", "Crow:[[0,0],[.25,-.2],[1.1,-.2],[1.4,0]], Hit:[[0,0],[.09,.3]")
r("if (n === 'Attack'){ this.roll = .8; this.beat = 0; }", "if (n === 'Attack' || n === 'Crow'){ this.roll = n === 'Crow' ? 1.35 : .8; this.beat = 0; }")
r("    if (n === 'Attack' || n === 'Hit' ||", "    if (n === 'Attack' || n === 'Hit' || n === 'Crow' ||")
r("p.rotation[this.act === 'Attack' ? 'x'", "p.rotation[this.act === 'Attack' || this.act === 'Crow' ? 'x'"); r("this.at > (this.act === 'Slash' ? .9 : .5)", "this.at > (this.act === 'Slash' ? .9 : this.act === 'Crow' ? 1.4 : .5)")
r("    this.wings.forEach((w, i) => { w.rotation.y", """    if (this.crows.length){                                  // the head goes back and the beak opens when it crows
      const c = this.act === 'Crow' ? kf(CROW, this.at) : 0; this.crows[0].quaternion.slerp(CROWN, c); this.crows[1].rotation.x = .55*c;
    }
    this.wings.forEach((w, i) => { w.rotation.y""")
r("const MOVES = {Attack:", "const CROW = [[0,0],[.25,1],[1.1,1],[1.4,0]], CROWN = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), -.5);\nconst MOVES = {Attack:")
r("role:'Gentle giant', special:'big_hug', hp:34, atk:7,", "role:'Gentle giant', special:'big_hug', hp:34, atk:6,"); r("up:{hp:5.4, atk:1.4, def:.8", "up:{hp:5.4, atk:1.3, def:.8")      # the yeti, a little weaker now that it is Uncommon
r(".fc.aim{outline:3px solid #ff8c73;outline-offset:1px}", ".fc.aim{outline:3px solid #ff8c73;outline-offset:1px}@media (max-width:600px){.fc.lead .fh b:not(#_){font-size:min(15px,3.55vw)}}")      # long names stay on the card on a phone
# ---- birdseed: Uncommon toys, too, and one toy more on the road where you scatter it (the same as in battle.gd; roadAt and seedGuest are in market.js)
r("Array(SPECIES[s].rarity === 'Rare' && G_.seed > 0 ? SEED_TICKETS : TICKETS[SPECIES[s].rarity] || 0)", "Array((G_.seed > 0 ? SEED_TICKETS : TICKETS)[SPECIES[s].rarity] || 0)")
r("note:'rare toys show up more often for 10 minutes'", "note:'10 min: rarer toys, and one more on your road'")
r("for (let i = 0; i < PATHS[path].n; i++) spawnWild(", "for (let i = PATHS[path].n + seedGuest(path); i > 0; i--) spawnWild("); r("function spawnWild(species, level, party, path = 0){", "function spawnWild(species, level, party, path = 0, far = 6){"); r("(o === player ? 6 : 2.5)", "(o === player ? far : 2.5)")
r("G_.seed = clamp(+d.seed || 0, 0, 5400);", "G_.seed = clamp(+d.seed || 0, 0, 5400); G_.seedRoad = clamp(d.seed_road ?? -1, -1, PATHS.length - 1);"); r("seed:G_.seed,", "seed:G_.seed, seed_road:G_.seedRoad,"); r("bundleDay:0, seed:0, spray:0, errand:0, passRat:0, orders:0", "bundleDay:0, seed:0, seedRoad:-1, spray:0, errand:0, passRat:0, orders:0"); r("bundleDay:0, seed:0, spray:0, errand:0, passRat:0, level:1", "bundleDay:0, seed:0, seedRoad:-1, spray:0, errand:0, passRat:0, level:1"); r("restock, toggleShop,", "restock, roadAt, scatter, toggleShop,")
# ---- rarities, put in order on 2027-01-02 so that nearly every material has a Common, an Uncommon and a Rare toy
for _k, _o, _n in (("plush:2, wood:1}", "Uncommon", "Common"), ("glass:3, tin:1}", "Uncommon", "Common"), ("wood:4, paper:1}", "Rare", "Uncommon"), ("plush:4, paper:1}", "Rare", "Uncommon")): r(f"rarity:'{_o}', cost:{{{_k}", f"rarity:'{_n}', cost:{{{_k}")      # Teddy Drummer, Glass Goose, Block Golem, Plush Yeti
