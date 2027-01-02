// ---- Dill's favour (same as farm.gd and yam.gd; words and places are in layout.py): Wheat needs a friend to help tend the fields, so Dill asks for a yeti toy of yours, one that is not in your party. You pick it
// ---- in the Toy Box (giving). Dill calls him Yam, and from then on he follows Wheat around the farm. In return you get the blueprint of a toy found nowhere else ("reward", '' = none yet).
// ---- While you look for a yeti they leave their blueprints more often (sheetChance). How far it is: ids in G_.heard.
const FAV = VIL.farm, favHas = k => G_.heard.includes(FAV.ids[k]), favMark = k => { if (!favHas(k)) G_.heard.push(FAV.ids[k]); saveGame(); };
const favSpare = () => G_.toys.map((_, i) => i).filter(i => G_.toys[i].species === FAV.species && !G_.party.includes(i));      // your yetis outside the party
const favStage = () => !favHas('went') ? -1 : favHas('given') ? 3 : G_.toys.some(t => t.species === FAV.species) ? 2 : sheetsOf(FAV.species) ? 1 : 0;      // -1 = he has not asked you, 0 = find a blueprint, 1 = build, 2 = bring him one, 3 = done
const sheetChance = s => favHas('went') && !favHas('given') && s === FAV.species && !sheetsOf(s) ? FAV.chance : SHEET_CHANCE;
let yamThere = -1, wheatWas = null, yamSign = null;      // yamSign = the little board with his name, over the door
function farmSign(kit){                                   // the names over the door of their house
  for (const k of ['dill_sign', 'dill_sign_yam']){ yamSign = kit.getObjectByName(k).clone(); yamSign.position.set(...FAV.sign.slice(0, 3)); yamSign.rotation.set(0, FAV.sign[3]*Math.PI/180, 0); scene.add(yamSign); }
  yamSign.visible = favHas('given');
}
function watchFarm(){
  const now = +favHas('given'); if (now === yamThere) return; const yam = somebody(FAV.new), wheat = somebody(FAV.friend); if (!yam || !wheat) return;
  yamThere = now; wheatWas ??= {roam: wheat.def.roam, route: wheat.def.route};      // you have just given him one, or a game was loaded
  if (yamSign) yamSign.visible = !!now;
  yam.away = !now; yam.root.visible = !!now; yam.talkLeft = 0; if (now) yam.root.position.set(yam.def.route[0][0], 0, yam.def.route[0][1]);
  wheat.def.roam = now ? null : wheatWas.roam; wheat.def.route = now ? FAV.round : wheatWas.route; wheat.leg = 0; wheat.way = 1; if (now) [wheat.tx, wheat.tz] = FAV.round[0]; else wheat.pick();      // with two of them there is time for a walk round the farm
}
class Follower extends Pet {                              // def.follows = whose heels he is on; he steps out of the way when his friend turns round
  turnTo(x, z, step){ return super.turnTo(x, z, step*2.8); }
  pick(){ this.tx = this.root.position.x; this.tz = this.root.position.z; }
  step(dt){
    const f = somebody(this.def.follows), p = this.root.position;
    if (f && this.talkLeft <= 0 && (!this.look || this.wait <= .3)){
      const dx = f.root.position.x - p.x, dz = f.root.position.z - p.z, far = Math.hypot(dx, dz), go = (x, z) => { this.tx = x; this.tz = z; this.wait = 0; this.look = null; };
      const meets = f.wait <= 0 && far < 1.7 && Math.sin(f.heading)*dx + Math.cos(f.heading)*dz < -.4*far; this.coming = !meets && far > (this.coming ? 1.15 : 1.45);
      if (this.coming) go(f.root.position.x, f.root.position.z);
      else if (meets){ const x = Math.cos(f.heading), z = -Math.sin(f.heading), s = x*dx + z*dz > 0 ? -1 : 1; go(p.x + x*s, p.z + z*s); }      // to the side that he is already on
      else if (this.wait <= 0){ this.wait = .5; this.look = f; }
    }
    super.step(dt);
  }
}
const together = (a, b) => (a.def?.follows && a.def.follows === b.def?.name) || (b.def?.follows && b.def.follows === a.def?.name);      // they walk right through each other rather than getting stuck
function farmTells(who){                                  // false when it is somebody else, or when all is done
  if (who.def?.name !== FAV.from || (favHas('given') && (favHas('paid') || !FAV.reward))) return false; const n = FAV.from;
  if (favHas('given')) favPay();
  else if (!favHas('went')){ const again = favHas('asked'); if (!again) favMark('asked'); story(n, again ? [FAV.again] : FAV.ask, favAsk, 'Next'); }
  else if (!favSpare().length) story(n, [[FAV.none, FAV.sheet, FAV.team][favStage()]]);
  else ask(n, FAV.have, [[FAV.pick, () => offerToy({...FAV, then: favGive})], [FAV.wait, null]]);
  return true;
}
const favAsk = () => ask(FAV.from, FAV.please, [[FAV.yes, () => { favMark('went'); Snd.play('item'); story(FAV.from, FAV.go); }], [FAV.no, () => story(FAV.from, [FAV.later])]]);
function favGive(i){
  if (favHas('given') || !favSpare().includes(i)) return; partWith(i); favMark('given'); Snd.play('upgrade');
  story(FAV.from, FAV.thanks, FAV.reward ? favPay : null, FAV.reward ? 'Next' : 'Bye');
}
const favPay = () => story(FAV.from, FAV.gift, () => {
  if (favHas('paid')) return; const lv = sheetMost(); addSheet(FAV.reward, lv); favMark('paid'); Snd.play('item'); toast(FAV.got.replace('{}', lv).replace('{}', SPECIES[FAV.reward].name), 5);
}, FAV.take);
// somebody would like one of your toys: the Toy Box shows only those that are for giving away
let giving = null, gave = -1;                             // giving = {species, title, list, note, offer, sure, then (what happens with the one you pick)}, gave = the one that was offered once
function offerToy(what){ toggleBox(true); giving = what; toyPick = favSpare()[0]; showBox(); }
function giveCard(i){
  const sure = gave === i, d = mk('div', 'giveAsk'), b = mk('button', 'put', sure ? giving.sure_yes : giving.offer); if (sure) d.append(mk('p', '', giving.sure)); d.append(b);
  if (sure){ const no = mk('button', 'apart', giving.sure_no); no.addEventListener('click', e => { gave = -1; showBox(); refocus(e, '#toyCard button', 0); }); d.append(no); }
  b.addEventListener('click', e => {
    if (gave !== i){ gave = i; showBox(); refocus(e, '#toyCard button', 0); return; } const then = giving.then; toggleBox(false); cv.focus({preventScroll:true}); then(i); }); return d;
}
