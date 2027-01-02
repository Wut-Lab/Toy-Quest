// ---- Bertram, who taught the menders their trade, and Toot, his Trumpet Fairy (same as bertram.gd and toot.gd; words and places are in layout.py). They sit at the station until you reach Minute City for
// ---- the first time, and he mends toys there as far as "share" goes (repairs.js). From then on they sit in Toy Repair, and he talks about his pupils. Toot bends down to you and tilts its head, worried.
const BERT = VIL.bertram; let bertThere = -1, bertSaid = 0;
function putBertram(m, [x, z, rot], i){
  m.talkLeft = 0; if (sayer === m) sayer = null; m.def.route = [[x, z]]; m.def.face = rot; m.face = m.heading = rot*Math.PI/180; m.root.position.set(x, m.def.y || 0, z); m.pick();
  if (m.def.sits) for (const s of SEATS) for (const [j, q] of BERT.spots[m.def.name].entries()) if (Math.hypot(seatSpot(s, 0, .07).x - q[0], seatSpot(s, 0, .07).z - q[1]) < .3) s.kept = i === j;
}
function watchBertram(dt){
  for (const m of minis) if (m.def?.worries){ m.worry = Math.max(0, (m.worry || 0) - dt); m.bent = Math.min(1, Math.max(0, (m.bent || 0) + (m.worry ? 4 : -4)*dt)); m.worryT = (m.worryT || 0) + dt; m.model.rotation.x = .16*m.bent; m.model.rotation.z = .26*m.bent*Math.cos(m.worryT*2.6); }
  if (G_.inBattle) return; const p = player.root.position; let moved = G_.heard.includes(BERT.id);
  if (!moved && !Title.on && (BERT.been.some(i => G_.heard.includes(i)) || within(BERT.city, p))){ moved = true; G_.heard.push(BERT.id); }
  if (+moved !== bertThere){ bertThere = +moved; for (const n in BERT.spots) putBertram(somebody(n), BERT.spots[n][bertThere], bertThere); }      // you have just arrived, or a game was loaded
}
function bertramTells(who){                               // false when it is somebody else, or when he is still at the station
  if (who.def?.name !== BERT.name || bertThere !== 1) return false; const first = !G_.heard.includes(BERT.met);
  if (first){ G_.heard.push(BERT.met); saveGame(); } story(who, first ? BERT.there : [BERT.pupils[bertSaid++ % BERT.pupils.length]]); return true;
}
