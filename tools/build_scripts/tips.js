// ---- Howard where he doesn't block the road (same as tips.gd): at the house he welcomes a new player by himself, and near the shops he calls out once, as long as you have heard none of his tips there.
let welcomeIn = 1;
function watchTips(dt){
  if (Title.on || G_.inBattle || player.guided || doorRun || lessonsOpen()) return;
  for (const g of minis){
    const tips = g.def.tips; if (!tips || g.root.position.distanceTo(player.root.position) > 5.5) continue;
    if (tips.welcome){
      if (G_.heard.length || (welcomeIn -= dt) > 0) continue;
      welcomeIn = 1; G_.heard.push(...g.def.lessons.map(l => l.id)); saveGame(); story(g, g.def.lessons.map(l => l.text), null, "Let's go!"); showBeside(g); return;
    }
    if (!g.called && !heardOf(g)){ g.called = true; howardSays(g, 'Howard: ' + tips.call); g.talkLeft = 5; g.wait = 5.4; }
  }
}
