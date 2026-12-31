// ---- A rat soldier on the mountain road (same as pass_rat.gd; places and words: ERRAND's 'rat' in layout.py). A short way past the barrier he lets nobody up: he has
// ---- his orders. Once beaten he runs into the trees. When you come back with Brass's note he is there again and lets nobody down into town: he wants a rematch.
// ---- G_.passRat: how often he has been beaten (0, 1, 2)
class PassRat extends Guard { step(dt){ super.step(dt); this.root.position.y = roadY(this.root.position.x, this.root.position.z); } }
const PR = ERR.rat; let prat = null, ratTurn = -1, ratTold = false, ratQuiet = 0, ratBeaten = false, ratLeaving = false, ratWild = null;      // ratTurn = which of his two battles is up (0, 1), -1 = neither, he is away
const ratWanted = () => G_.errand >= 1 && G_.passRat === 0 ? 0 : G_.errand === 2 && G_.passRat === 1 ? 1 : -1, farFromRat = () => prat.root.position.distanceTo(player.root.position);
function parkRat(){ if (prat){ if (speaker === prat){ speaker = null; andThen = null; } dismiss([prat]); prat = null; } }
function putRat(at, looks){ prat = new PassRat(at, 9); prat.heading = prat.face = looks; prat.root.position.y = roadY(...at); minis.push(prat); }
function resetRat(){ parkRat(); ratTurn = -1; ratBeaten = ratLeaving = false; ratWild = null; }
function ratWords(){ const all = ratTold ? [PR.again[ratTurn]] : PR.first[ratTurn]; ratTold = true; ratQuiet = 5; return all; }      // what he has to say before the battle
const ratAnswer = () => ratLeaving || prat.path.length ? RAT + PR.hide : tell(prat, ratWords(), ratFight);
function watchRat(dt){
  if (G_.inBattle) return; ratQuiet -= dt; const p = player.root.position;
  if (ratBeaten){ ratBeaten = false; ratLeaving = true; Snd.play('flee'); guardSays(prat, RAT + PR.lost[ratTurn], 3); toast(PR.open[ratTurn], 4); prat.path = PR.flee.map(q => [...q]); }
  if (ratLeaving){ if (!prat.path.length){ parkRat(); ratLeaving = false; ratTurn = -1; } return; }
  if (ratTurn !== ratWanted()){ parkRat(); ratTurn = ratWanted(); ratTold = false; if (ratTurn === 0) putRat(PR.at, -Math.PI/2); }
  if (ratTurn < 0) return;
  if (!prat){                                             // out of the trees he comes
    if (!onPass(p) || p.x < PR.lines[1] - 1.5 || p.x > PR.near) return;
    const back = [...PR.flee].reverse(); putRat(back[0], Math.PI); prat.face = Math.PI/2; prat.path = [...back.slice(1), PR.at].map(q => [...q]);
  }
  const line = PR.lines[ratTurn], over = ratTurn ? line - p.x : p.x - line; if (over > 0 && over < 1.5) p.x = line;      // nobody gets by. (Whoever is already far beyond him was there before he was)
  if (ratQuiet <= 0 && !prat.path.length && !speaker && farFromRat() < 3.4) speak(prat, ratWords(), ratFight);
}
function ratFight(){                                      // a wild rat soldier takes his place for the battle
  ratQuiet = 5; if (!prat || ratTurn < 0 || ratLeaving || farFromRat() > 4.5) return;
  const g = prat, lv = PR.levels[ratTurn], w = ratWild = new Wild('rat', lv, g.root.position.x, g.root.position.z, PR.brings.map((s, i) => foeToy(s, lv, PR.picks[i])));
  w.path = 4; w.heading = w.root.rotation.y = g.heading; w.root.position.y = g.root.position.y; w.lineUp(); wilds.push(w);
  startBattle(w, false); if (G_.inBattle) g.talkLeft = 0; else { w.free(); ratWild = null; }      // not if you sat down, or went through a door
}
function ratOver(res, wild){                              // while the screen is still dark
  if (!ratWild || ratWild !== wild) return; if (res === 'win'){ G_.passRat = ratTurn + 1; ratBeaten = true; } else wild.free(); ratWild = null; ratQuiet = 5;
}
// Whoever loses a battle up there with the note, and with him still in the way, rests at Brass's fire instead of in the village
function ratRest(at){ if (G_.errand !== 2 || G_.passRat !== 1 || !onPass(at)) return null; toast(PR.woke, 4); return new THREE.Vector3(PR.rest[0], roadY(...PR.rest), PR.rest[1]); }
