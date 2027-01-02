// ---- the Quests window (same as quests.gd; names and words are in layout.py): what you have said yes to, what comes next, and what is done.
// ---- Nothing is saved for it but the quest you want to keep on screen (G_.follow): how far a quest is follows from the story itself
const questStage = {                                     // which of its steps it is at: -1 = you don't know of it (yet), past the last one = done
  letter: () => G_.orders - 1,
  parcel: () => G_.upgrades.includes(VIL.orders.parcel.upgrade) ? 3 : G_.parcel ? 2 : G_.orders < 3 ? -1 : G_.soldiers.includes(2) ? 1 : 0,
  rounds: () => G_.mail ? 0 : -1,                         // a new one every day, so it is never done for good
  clock: () => G_.errand - 1,
  rats: () => !G_.heard.includes(VIL.howard.id) ? -1 : Math.max(G_.errand ? 1 : 0, hutDid('lesson') ? 7 : hutBuilt() ? 6 : hutDid('parts') ? 5 : hutDid('boss') ? 4 : !hutDid('door') ? 0 : hutDid('clocks') && hutDid('rocks') ? 3 : 2),
  yam: () => favStage(),
  boat: () => ['asked', 'free', 'done'].findLastIndex(pondHeard),
};
function allQuests(){                                     // {id, name, from, step (what to do now), done (what came of it)}; one of the two is ''
  return VIL.quests.map(q => { const at = questStage[q.id](), over = at >= q.steps.length; return at < 0 ? null : {...q, step: over ? '' : q.steps[at].replace('{}', q.id === 'rounds' ? G_.mail : G_.soldiers.length), done: over ? q.done : ''}; }).filter(Boolean);
}
const questsEl = document.createElement('section'); questsEl.id = 'quests'; questsEl.setAttribute('aria-label', 'Quests');
questsEl.innerHTML = '<header><h2>Quests</h2><button id="questsX" class="x">Close</button></header><div id="questList"></div>'; $('bench').after(questsEl);
const questLine = document.createElement('div'); questLine.id = 'follow'; questLine.append(document.createElement('b'), document.createElement('span')); $('hud').append(questLine);
function showQuests(){
  const all = allQuests(), now = all.filter(q => !q.done), over = all.filter(q => q.done);
  $('questList').replaceChildren(...now.map((q, i) => {
    const li = mk('div', 'quest'), im = mk('img'), d = mk('div'), on = G_.follow === q.id, b = mk('button', '', on ? 'On screen' : 'Show on screen'); im.src = picOf(q.from); im.alt = ''; d.append(mk('b', '', q.name), mk('p', '', q.step));
    b.setAttribute('aria-pressed', on); b.setAttribute('aria-label', (on ? 'Take off the screen: ' : 'Show on screen: ') + q.name); b.addEventListener('click', e => { G_.follow = on ? '' : q.id; saveGame(); showQuests(); refocus(e, '#questList button', i); }); li.append(im, d, b); return li;
  }));
  if (!now.length) $('questList').append(mk('p', '', 'Nothing to do right now. Talk to people, somebody may need a hand.'));
  if (over.length) $('questList').append(mk('h3', '', 'Done'), ...over.map(q => { const d = mk('div', 'over'); d.append(mk('b', '', '\u2713  ' + q.name), mk('p', '', q.done)); return d; }));
}
function toggleQuests(open = !questsEl.classList.contains('show')){
  if (open){ for (const f of [toggleLessons, toggleShop, toggleMenu, toggleInv, toggleBox, toggleBench]) f(false); keys.clear(); showQuests(); }
  questsEl.classList.toggle('show', open); $('questsB').setAttribute('aria-expanded', open);
}
// whatever else opens closes it
new MutationObserver(() => { if (['menuL', 'inv', 'box', 'bench', 'shop', 'lessons'].some(w => $(w).classList.contains('show'))) toggleQuests(false); }).observe(document.body, {subtree:true, attributes:true, attributeFilter:['class']});
$('questsX').addEventListener('click', e => { toggleQuests(false); if (e.detail) cv.focus({preventScroll:true}); });
let followed = '';
function watchFollow(){                                   // the page is only touched when something changes
  const q = G_.follow && !Title.on ? allQuests().find(q => q.id === G_.follow && q.step) : null, now = q ? q.name + '|' + q.step : ''; if (now === followed) return;
  followed = now; questLine.classList.toggle('show', !!q); if (q){ questLine.firstChild.textContent = q.name; questLine.lastChild.textContent = q.step; }
}
