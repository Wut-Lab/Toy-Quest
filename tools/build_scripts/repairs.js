// ---- the toy repair shops: one in Minute City, one on the short cut to the village (same as repairs.gd; the words are in layout.py). Toys don't get better by themselves; whoever
// ---- is behind the desk has all of yours mended, for nothing: the hurt ones and those that are out of action, in the party or not. The other one, at the table, does the hammering.
let MENDERS = VIL.repairs;                                // the words both shops share, and those of the shop you are in
const hurtToys = (share = 1) => G_.toys.filter(t => t.hp < toyStats(t).hp*share - .01);      // share = how much of their health whoever mends them can give back: all of it in the shops, a part at Bertram's (bertram.js)
function repairTells(who){                                // false when it is somebody else
  const shop = VIL.repairs.shops.find(q => q.desk === who.def?.name); if (!shop) return false; MENDERS = {...VIL.repairs, ...shop};
  if (G_.heard.includes(MENDERS.id)) lookOver(); else { G_.heard.push(MENDERS.id); saveGame(); story(MENDERS.desk, MENDERS.hello, lookOver, 'Next'); }
  return true;
}
function lookOver(){
  const n = hurtToys(MENDERS.share).length; if (!n){ story(MENDERS.desk, [G_.toys.length ? MENDERS.fine : MENDERS.none]); return; }
  somebody(MENDERS.desk).talkLeft = 0;                  // no speech bubble: the words are in the window
  ask(MENDERS.desk, n === 1 ? MENDERS.one : MENDERS.many.replace('%d', n), [[MENDERS.yes, mendToys], [MENDERS.no, () => story(MENDERS.desk, [MENDERS.later])]]);
}
async function mendToys(){
  for (const t of G_.toys){ t.full = toyStats(t).hp; t.hp = Math.max(t.hp, t.full*(MENDERS.share ?? 1)); } saveGame(); personSays(somebody(MENDERS.bench), MENDERS.bench + ': ' + MENDERS.tap, 1.6);
  for (let i = 0; i < 3; i++){ Snd.play('bonk'); await wait(.4); }
  Snd.play('upgrade'); toast(MENDERS.toast, 4); if ((here?.home || '') === MENDERS.room && !lessonsOpen()) story(MENDERS.desk, [MENDERS.done]);      // (somebody in a hurry may have left)
}
