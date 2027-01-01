// ---- Howard in the middle of the clock bridge (same as howard.gd; words and places are in layout.py). Nobody passes until he has told them how to get ready for the mountain. At the end he mentions
// ---- the rat soldiers he saw, and walks off. From then on (his id is in G_.heard) every other Howard is gone as well, and he is at home in his gray house.
const HOW = VIL.howard, BRIDGE_Z = VIL.bridge.z; let howGone = null, howWay = [], howLeaving = false, howReady = true, howBanged = false, howQuiet = 0;
const howardOf = part => minis.find(m => m.def.part === part);
function putHoward(m, here){ m.away = !here; m.root.visible = here; m.talkLeft = 0; m.spot ??= [...m.def.route[0]]; if (here){ m.def.route = [[...m.spot]]; m.root.position.set(m.spot[0], m.def.y ?? roadY(...m.spot), m.spot[1]); m.heading = m.face; m.pick(); } else if (sayer === m) sayer = null; }
function watchHoward(dt){
  const gone = G_.heard.includes(HUT.ids.lesson) ? 2 : G_.heard.includes(HOW.id) ? 1 : 0, g = howardOf('bridge'), p = player.root.position;
  if (gone !== howGone){                                  // he has just told you, or a game was loaded
    howGone = gone; if (!gone) howLeaving = false; for (const m of minis) if (m.def.name === 'Howard' && m.def.part !== 'hideout' && !(m === g && howLeaving)) putHoward(m, m.def.part === 'home' ? gone === 1 : !gone); setGate();
  }
  for (const m of minis) if (m.away) m.root.position.y = -60;
  if (G_.inBattle || Title.on) return; const far = g.root.position.distanceTo(p);
  if (howLeaving){
    const [x, z] = g.def.route[0]; if (howWay.length && Math.hypot(x-g.root.position.x, z-g.root.position.z) < .4){ g.def.route = [howWay.shift()]; g.pick(); }
    if (g.talkLeft <= 0){ g.speed = 1.3; g.wait = 0; g.walk.timeScale = 1.9; } if (far > 16){ howLeaving = false; putHoward(g, false); } return;
  }
  if (gone) return; howQuiet -= dt; if (far < 13 && !howBanged){ howBanged = true; Snd.play('cannon'); } if (far > 4) howReady = true;
  const over = p.x - HOW.line; if (over > 0 && over < 1.5 && Math.abs(p.z - BRIDGE_Z) < 3){ p.x = HOW.line; if (howQuiet < 0) howReady = true; }      // (whoever comes from the other side is let through)
  if (lessonsOpen()) howQuiet = 3; else if (howReady && far < 2.6 && !player.guided && !doorRun){ howardTells(g); showBeside(g); }
}
function howardTells(who){                                // what he has to say on the bridge; false when it is somebody else
  if (who.def?.part !== 'bridge' || howLeaving) return false; howReady = false;
  story(who, HOW.pages, () => {
    howLeaving = true; howWay = HOW.home.map(q => [...q]); G_.heard.push(HOW.id); saveGame(); Snd.play('item'); toast(HOW.got, 4); personSays(who, 'Howard: ' + HOW.bye, 2.5);
    who.def.route = [howWay.shift()]; who.pick(); who.wait = 2.9;
  }, HOW.last); return true;
}
