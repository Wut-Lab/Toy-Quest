import sys, os, shutil
SP = os.path.dirname(os.path.abspath(__file__)); V1 = r'C:\BlenderAndAI\game_versions\v1\web'; V2 = r'C:\BlenderAndAI\game_versions\v2\web'; M = r'C:\BlenderAndAI\assets\models'
os.makedirs(V2, exist_ok=True)
for f in os.listdir(V1):
    if f.endswith('.glb') and not os.path.exists(V2+'\\'+f): shutil.copy2(V1+'\\'+f, V2)
for f in ('rat_soldier.glb', 'windup_mouse.glb', 'windup_fairy.glb'): shutil.copy2(M+'\\'+f, V2)
t = open(V1+r'\index.html', encoding='utf-8').read().replace('\r\n', '\n')
def r(a, b, n=1):
    global t
    assert t.count(a) == n, (a[:90], t.count(a)); t = t.replace(a, b)
r('content="A small 3D game where you walk, run, jump and bonk things as a wooden nutcracker in a glowing grid room with two boxes to jump on and five glowing XP orbs to collect. Pick up',
  'content="A small 3D toy-collecting RPG. Walk, run, jump and bonk things as a wooden nutcracker in a glowing grid room, fight turn-based battles against wild toys and rat soldiers, collect scrap and instruction sheets, and build your own party of three toys at the workbench. Collect XP orbs to level up. Progress is saved. Pick up')
# ---- css
css = '''
/* RPG */
#xp{flex-direction:column;align-items:flex-end;gap:0;padding:6px 16px;border-radius:16px;font-size:15px;line-height:1.3;letter-spacing:0;font-variant-numeric:tabular-nums}
#xp b{font-size:inherit;min-width:0}
#hud{max-width:calc(100vw - 170px)}
#toysB,#benchB,#box .x,#bench .x{display:flex;align-items:center;gap:8px;min-height:44px;padding:8px 14px 8px 11px;border:1px solid rgba(79,214,255,.7);border-radius:999px;background:var(--glass);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);font-weight:600}
#toysB[aria-expanded=true],#benchB[aria-expanded=true]{background:#bff0ff}
#toysB kbd,#benchB kbd{font:inherit;font-size:13px;padding:1px 7px;border-radius:6px;background:var(--deep);color:#fff}
.touch #toysB kbd,.touch #benchB kbd{display:none}
#box,#bench{position:fixed;left:50%;top:calc(env(safe-area-inset-top) + 68px);transform:translateX(-50%);z-index:3;display:none;width:min(460px,calc(100vw - 24px));
  max-height:calc(100dvh - 84px);overflow:auto;touch-action:pan-y;padding:14px;border-radius:16px;border:2px solid var(--line);background:rgba(244,249,252,.95);box-shadow:0 0 18px rgba(79,214,255,.5)}
#box.show,#bench.show{display:block;animation:cardIn .15s ease-out}
#box header,#bench header{display:flex;align-items:center;gap:10px;margin-bottom:10px}
#box h2,#bench h2{font-size:20px;line-height:1.2;margin:0;font-weight:600;flex:1}#box h2 span{font-size:15px;font-weight:500;margin-left:8px}
#box .x,#bench .x{border-radius:10px;background:#fff;padding:6px 14px}
#boxMe{padding:0 0 10px}#boxEmpty{margin:4px 0}
#toys,#recipes{list-style:none;margin:0;padding:0;display:grid;gap:8px}
#toys li,#recipes li{display:flex;align-items:center;gap:10px;padding:8px 8px 8px 12px;border-radius:10px;background:rgba(11,38,51,.07)}
.st{flex:1}.st>b{font-weight:600}.st small{font-size:13px;font-weight:500;margin-left:8px;opacity:.8}
.nums{display:flex;flex-wrap:wrap;gap:0 10px;font-size:13px}.nums b{font-weight:600}
#toys button,#recipes button{min-height:44px;min-width:84px;padding:6px 10px;border-radius:10px;border:2px solid var(--line);background:#fff;font-weight:600}
#toys button:disabled,#recipes button:disabled,#acts button:disabled{opacity:.5;cursor:default}
#toys button.apart,#recipes button:not(.go){min-width:0;font-size:13px;font-weight:500;border-width:1px}
#toys button small,#recipes button small{display:block;font-size:12px;line-height:1.2}
#recipes .st small{margin-left:6px}
#scrap{display:grid;grid-template-columns:repeat(5,1fr);gap:6px}
#scrap button{min-height:52px;padding:4px 2px;border-radius:10px;border:1px solid rgba(11,38,51,.25);border-bottom-width:6px;background:#fff;color:inherit;font-size:13px;font-weight:500;touch-action:manipulation}
#scrap b{display:block;font-size:17px;font-weight:600;line-height:1.2}#scrap button.on{background:#bff0ff}
.ty{display:inline-block;margin-left:7px;font-size:12px;font-weight:500;line-height:1.3;white-space:nowrap}.fh .ty{font-size:12px;margin:0 auto 0 0}
.ty::before{content:'';display:inline-block;width:9px;height:9px;margin-right:4px;border-radius:50%;background:var(--c);border:1px solid rgba(11,38,51,.45)}
body:has(#bench.show,#box.show) #toast{top:auto;bottom:calc(env(safe-area-inset-bottom) + 64px)}
@media (max-width:600px){.fc:not(.lead) .ty{font-size:0}.fc:not(.lead) .ty::before{margin:0}}
@media (max-height:460px){.fc .ty{font-size:0}.fc .ty::before{margin:0}.fh{flex-wrap:nowrap;gap:6px}.fh b{white-space:nowrap}}
#tradeT{margin:8px 0 12px;font-size:13px;line-height:1.35}
@media (max-width:600px){#recipes li,#toys li{flex-wrap:wrap;justify-content:flex-end}#toys .st,#recipes li:has(button+button) .st{flex-basis:100%}}
#reset{display:block;margin:12px 0 0 auto;min-height:44px;padding:4px 10px;border:0;background:none;font-size:14px;text-decoration:underline}
#fade{position:fixed;inset:0;background:#e6f7ff;opacity:0;transition:opacity .25s;pointer-events:none;z-index:7}
#battle{display:none;position:fixed;inset:0;z-index:4;pointer-events:none}
.battle #battle{display:block}
.battle #hud,.battle #xp,.battle #help,.battle #stick,.battle #btns,.battle #card,.battle #talk,.battle #say,.battle #toast,.battle #inv,.battle #box,.battle #bench{display:none!important}
.fcs{position:absolute;top:calc(env(safe-area-inset-top) + 12px);width:min(250px,calc(50vw - 16px));display:grid;gap:6px}
#cardsL{left:calc(env(safe-area-inset-left) + 12px)}#cardsR{right:calc(env(safe-area-inset-right) + 12px)}
.fc{padding:5px 10px 7px;border-radius:10px;border:2px solid var(--line);background:rgba(246,252,255,.93);font-size:13px}
.fc.lead{padding:8px 12px 10px;font-size:16px;border-radius:12px}
.fh{display:flex;justify-content:space-between;gap:8px;align-items:baseline;flex-wrap:wrap}.fh b{font-weight:600}.fh small{font-weight:500;font-size:.85em}.fh span{font-size:13px;font-variant-numeric:tabular-nums;white-space:nowrap}
.hb{height:7px;margin-top:4px;border-radius:7px;background:rgba(11,38,51,.16);overflow:hidden}.lead .hb{height:11px}
.hb i{display:block;height:100%;border-radius:7px;background:#36bd66;transition:width .3s}
#cmd{position:absolute;left:50%;bottom:calc(env(safe-area-inset-bottom) + 12px);transform:translateX(-50%);width:min(760px,calc(100vw - 24px));padding:12px;border-radius:14px;
  border:2px solid var(--line);background:rgba(246,252,255,.95);pointer-events:auto}
#msg{margin:0 0 10px;text-align:center;font-weight:600;font-size:19px;line-height:1.3}
#acts{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}
#acts button{min-height:48px;padding:6px;border-radius:10px;border:2px solid var(--line);background:#fff;font-weight:600;font-size:16px;touch-action:manipulation}
#acts button:not(:disabled):active{background:#bff0ff}
#acts kbd{font:inherit;font-size:13px;padding:1px 7px;margin-right:7px;border-radius:6px;background:var(--deep);color:#fff}.touch #acts kbd{display:none}
#acts.three{grid-template-columns:repeat(3,1fr)}#acts button[hidden]{display:none}#acts.off{display:none}#acts small{display:block;font-size:13px;font-weight:500;line-height:1.25}#acts small:empty{display:none}
.fc em{display:block;font-style:normal;font-size:12px;font-weight:500;margin-top:2px}.fc em[hidden]{display:none}
@media (max-width:600px){.fc{padding:3px 8px 5px;font-size:12px}.fc:not(.lead) small{display:none}.fc.lead{padding:6px 10px 8px;font-size:15px}.fh{flex-wrap:nowrap}.lead .fh{flex-wrap:wrap}.fh b{white-space:nowrap}.fh span{font-size:12px}.fcs{gap:4px}#acts:not(.three){grid-template-columns:1fr 1fr}#msg{font-size:17px;min-height:2.6em;display:grid;place-items:center}}
@media (max-height:460px){.fc{padding:3px 8px 5px;font-size:12px}.fc.lead{padding:4px 10px 6px;font-size:14px}.lead .hb{height:7px}.fcs{gap:4px;width:200px}
  #cmd{padding:8px;width:min(620px,calc(100vw - 24px))}#msg{font-size:15px;margin-bottom:6px}#acts button{min-height:44px;font-size:14px}#box,#bench{top:calc(env(safe-area-inset-top) + 8px);max-height:calc(100dvh - 16px)}}
</style>'''
r('</style>', css.lstrip('\n'))
# ---- html
r('Bag<kbd>I</kbd></button></div>', 'Bag<kbd>I</kbd></button><button id="toysB" aria-expanded="false" aria-controls="box"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="M3 10h18v10H3z"/><path d="M3 10l3-5h12l3 5M10 14h4"/></svg>Toys<kbd>T</kbd></button><button id="benchB" aria-expanded="false" aria-controls="bench"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="M4 4h10l3 3v3H4z"/><path d="M8 10v11h4V10"/></svg>Craft<kbd>C</kbd></button></div>\n<section id="bench" aria-label="Workbench"><header><h2>Workbench</h2><button id="benchX" class="x">Close</button></header><div id="scrap"></div><p id="tradeT"></p><ul id="recipes"></ul></section>\n<section id="box" aria-label="Toy Box"><header><h2>Toy Box<span id="boxT"></span></h2><button id="boxX" class="x">Close</button></header><div id="boxMe"></div><p id="boxEmpty">No toys yet. Beat one to find its instructions, then build it with Craft.</p><ul id="toys"></ul><button id="reset">Start over</button></section>')
r('<div id="xp" role="status" aria-label="XP collected"><i></i>XP <b id="xpN">0</b></div>', '<div id="xp"><b id="xpN"></b><span id="hpN"></span></div>\n<div id="battle"><div id="cardsL" class="fcs"></div><div id="cardsR" class="fcs"></div><div id="cmd"><p id="msg" role="status"></p><div id="acts">'+''.join(f'<button><kbd>{i}</kbd><span></span><small></small></button>' for i in range(1, 5))+'</div></div></div>\n<div id="fade"></div>')
r('· <b>I</b> inventory · drag', '· <b>I</b> bag · <b>T</b> toys · <b>C</b> craft · drag')
# ---- script
r("import {RoomEnvironment}", "import {clone as cloneSkinned} from 'three/addons/utils/SkeletonUtils.js';\nimport {RoomEnvironment}")
r("const MINI_RAD = 0.22,", '''// creatures that roam the room (the wild train is the display train's model again)
const CREATURES = [{key:'rat', url: LOCAL ? 'rat_soldier.glb' : '/_blob/592edd60ecad520ed5865d363c9718ae'}, {key:'windup_rat', url: LOCAL ? 'windup_mouse.glb' : '/_blob/d309cdb9d6077ad18a186b9615f8a66b'}, {key:'fairy', url: LOCAL ? 'windup_fairy.glb' : '/_blob/ccc1ec09956bc27e3517f3e31bd1f6e2'}, {key:'bear', url: LOCAL ? 'teddy_drummer.glb' : '/_blob/6091f57274f3b3c349b57482cc965cc8'}, {key:'goose', url: LOCAL ? 'glass_goose.glb' : '/_blob/1763ff661dd8939b08b8ec9bd262a360'}];
const MINI_RAD = 0.22,''')
r('let orbs = [], xp = 0;', 'let orbs = [];'); r('o.pop = 0; xp++; showXP(true); break;', 'o.pop = 0; addXP(ORB_XP); break;')
r("$('xpN').textContent = xp;", "$('xpN').textContent = `Lv ${G_.level}   ${G_.level === LEVEL_MAX ? 'Top level' : `XP ${G_.xp} / ${xpNeeded(G_.level)}`}`;")
r("items.push(it); showItems(); toast(", "items.push(it); showItems(); saveGame(); toast(")
i = t.index('const bonkTex = (() => {'); j = t.index('let pops = []'); t = t[:i]+'''const texts = new Map();
function textTex(text, col){                                  // comic lettering, one texture per wording
  const id = text + col; if (texts.has(id)) return texts.get(id);
  const c = document.createElement("canvas"), g = c.getContext("2d"), font = "600 104px 'Space Grotesk',system-ui,sans-serif"; g.font = font;
  c.width = Math.max(384, Math.ceil(g.measureText(text).width) + 60); c.height = 160;
  g.font = font; g.textAlign = "center"; g.textBaseline = "middle"; g.lineJoin = "round"; g.lineWidth = 22; g.strokeStyle = "#0b2633";
  g.strokeText(text, c.width/2, 82); g.fillStyle = col; g.fillText(text, c.width/2, 82);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; texts.set(id, t); return t;
}
'''+t[j:]
r('function popText(x, y, z){', 'function popText(x, y, z, text = "Bonk!", col = "#ffd140"){'); r('map: bonkTex, depthTest', 'map: textTex(text, col), depthTest')
r('o.s.scale.set(w, w*160/384, 1)', 'o.s.scale.set(w*o.s.material.map.image.width/384, w*160/384, 1)')
r('    for (const o of others){\n      const q = o.root.position;\n      if (Math.hypot(q.x-x, q.z-z) < RAD + r', '''    if (this === player) for (const w of wilds){
      const q = w.root.position;
      if (Math.hypot(q.x-x, q.z-z) < 0.25 + r && y < q.y + 0.8 + r && y > q.y - r){ popText(q.x, q.y + 1.2, q.z); startBattle(w, true); return; }
    }
    for (const o of others){
      const q = o.root.position;
      if (Math.hypot(q.x-x, q.z-z) < RAD + r''')
r('    for (const o of minis){\n      const q = o.root.position, dx = p.x-q.x, dz = p.z-q.z, d = Math.hypot(dx,dz), R = RAD + MINI_RAD;', '    for (const o of [...minis, ...wilds]){\n      const q = o.root.position, dx = p.x-q.x, dz = p.z-q.z, d = Math.hypot(dx,dz), R = RAD + MINI_RAD;')
r("  if (!player) return;\n  if (e.code === 'Space')", "  if (!player) return;\n  if (G_.inBattle){ const n = ['1','2','3','4'].indexOf(e.key); if (n >= 0) press(n); return; }\n  if (e.code === 'KeyT') toggleBox();\n  if (e.code === 'KeyC') toggleBench();\n  if (e.code === 'Space')")
r("if (e.code === 'Escape') toggleInv(false);", "if (e.code === 'Escape'){ toggleInv(false); toggleBox(false); toggleBench(false); }")
r("name.textContent = it.name;", "name.textContent = it.name; name.append(mk('small', '', WEAPONS[it.name].note));")
r("    it.holder = player; player.hold(it);\n  }\n  showItems();", "    it.holder = player; player.hold(it);\n  }\n  showItems(); saveGame();")
r("  $('inv').classList.toggle('show', open);", "  if (open && $('box').classList.contains('show')) toggleBox(false);\n  if (open && $('bench').classList.contains('show')) toggleBench(false);\n  $('inv').classList.toggle('show', open);")
r('\nshowItems();\n\n// ---- third-person', '\n\n// ---- third-person')
r('// ---- game ----\nlet chars = [], minis = [], active = 0, player = null;', '// ---- game ----\nlet chars = [], minis = [], active = 0, player = null, speed = 1;\n'+open(SP+r'\rpg.js', encoding='utf-8').read().replace('\r\n', '\n')+'// ---- switching nutcrackers ----')
r("camera.fov = camera.aspect < 1 ? 62 : 55;\n  camera.updateProjectionMatrix();", "setLens();"); r('function resize(){', 'function setLens(){ camera.fov = camera.aspect < 1 ? 62 : 55; camera.updateProjectionMatrix(); }\nfunction resize(){')
i = t.index('  const dt = Math.min(0.05, (now - last)/1000); last = now;'); j = t.index('function start(saved){'); t = t[:i]+'''  const real = Math.min(0.05, (now - last)/1000); last = now;
  for (let i = 0; i < speed; i++) tick(real);                 // speed is 1 except in tests
  if (B?.on) battleCamera(); else { if (wasBattle) setLens(); placeCamera(real); updateCard(); updateTalk(); }
  wasBattle = !!B?.on;
  renderer.render(scene, camera);
}
let wasBattle = false;
function tick(dt){
  clock.value += dt; updateTimers(dt);
  if (B) battleStep(dt);
  else {
    const inp = readInput(); acc += dt;
    while (acc >= 1/60 && !B){
      for (const c of chars) c.step(1/60, c === player ? inp : NEUTRAL, chars.filter(o => o !== c));
      for (const m of minis) m.step(1/60);
      for (const w of [...wilds]) if (!B) w.step(1/60);
      acc -= 1/60;
    }
    regen(dt); updateRespawns(dt); updateOrbs(dt); updatePickups(dt);
  }
  for (const c of chars) c.animate(dt);
  for (const m of minis) m.animate(dt);
  for (const b of bodies) b.update(dt);
  updateBonks(dt);
}

'''+t[j:]
r('[...CHARS, ...PICKUPS, ...MINIS, TRAIN].map', '[...CHARS, ...PICKUPS, ...MINIS, TRAIN, ...CREATURES].map')
r("load(TRAIN, CHARS.length + PICKUPS.length + MINIS.length)])\n  .then(([list, found, little, train]) => {", "load(TRAIN, CHARS.length + PICKUPS.length + MINIS.length),\n               Promise.all(CREATURES.map((def, i) => load(def, CHARS.length + PICKUPS.length + MINIS.length + 1 + i))), loadSave()])\n  .then(([list, found, little, train, beasts]) => {\n    beasts.forEach((g, i) => { MODELS[CREATURES[i].key] = g; }); MODELS.train = {scene: train.scene.clone(true), animations: []};")
r("    // fresh orbs and a zero tally every time the game is opened (nothing about XP is saved)\n    spawnOrbs(); showXP(false);", '''    for (const b of G_.bag){                                  // what was in the bag, and in whose hand
      const it = pickups.find(p => p.name === b.name); if (!it) continue;
      pickups = pickups.filter(o => o !== it); scene.remove(it.wrap); it.wrap.remove(it.model); items.push(it);
      const who = chars[b.holder]; if (who && !items.some(o => o.holder === who)){ it.holder = who; who.hold(it); }
    }
    showItems(); spawnOrbs(); showXP(false);                  // fresh orbs every time; level, XP and toys are kept
    for (const s of WILD) spawnWild(s);
    if (!Save.ok) toast("Couldn't reach your save, so progress won't be kept this time");''')
r('get xp(){ return xp; }, updateOrbs,', 'state: G_, Save, SPECIES, get wilds(){ return wilds; }, get B(){ return B; }, startBattle, spawnWild, press, addToy, addXP, toggleParty, toggleBox, toggleBench, takeLoot, build, trade, salvageSheet, takeApart, startOver, rollHit, battleState, BATTLE_MOVES, readyIn, actions, statsOf, dodgeChance, bigChance, set speed(v){ speed = v; }, updateOrbs,')
exec(open(r'C:\BlenderAndAI\tools\build_scripts\village_web.py', encoding='utf-8-sig').read())      # the village replaces the grid room
# ---- the models: packed tightly, and on the private page each one is an uploaded file (web_assets.json: name -> [its id, the bytes that were uploaded])
import os, re, sys, json, hashlib; sys.path.insert(0, r'C:\BlenderAndAI\tools\build_scripts'); import light_web
light_web.light_all(V2); _up = json.load(open(r'C:\BlenderAndAI\tools\build_scripts\web_assets.json'))
for _f, (_id, _sha) in _up.items():
    t, _n = re.subn(r"('"+re.escape(_f)+r"' *: *'/_blob/)[0-9a-f]+'", r"\g<1>"+_id+"'", t); assert _n, _f
    if hashlib.sha256(open(V2+'\\'+_f, 'rb').read()).hexdigest() != _sha: print('changed since it was uploaded:', _f)
_all = {k: os.path.getsize(V2+'\\'+f) for f, i in re.findall(r"'(\w+\.glb)' *: *'/_blob/([0-9a-f]+)'", t) if os.path.exists(V2+'\\'+f) for k in (f, i)}; assert t.count('/*SIZES*/') == 1; t = t.replace('/*SIZES*/', ', '.join(f"'{k}':{n}" for k, n in _all.items()))
open(V2+r'\index.html', 'w', encoding='utf-8', newline='\n').write(t); print('ok', len(t))
lj = r'C:\BlenderAndAI\.claude\launch.json'; s = open(lj, encoding='utf-8').read(); s = s.replace('v1\\\\web', 'v2\\\\web'); open(lj, 'w', encoding='utf-8').write(s)
