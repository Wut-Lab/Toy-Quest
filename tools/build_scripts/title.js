// ---- title screen and main menu (Godot: title.gd): Play, New Game, Options, Credits, Quit, over the empty village.
// Play and New Game show the three save files.
// It is up while the village loads. The credits come from credits.py.
const CREDITS = /*CREDITS*/;
const Title = {
  on:true, over:false, page:'start', loaded:false, t:0, anew:false, drawn:0,
  init(){
    const el = $('title'), can = document.fullscreenEnabled || document.webkitFullscreenEnabled, touch = document.body.classList.contains('touch');
    this.keysText = touch ? [['Round pad', 'Walk and turn; push far up to run'], ['Jump', 'Jump'], ['Bonk', 'Bonk what is in front of you'], ['Cards', 'Tap Talk, Open, Sit or Switch when they show'], ['Swap', 'Next nutcracker'], ['Drag', 'Look around; pinch to zoom']]
      : [['W A S D', 'Walk and turn'], ['Shift', 'Run'], ['Space', 'Jump'], ['E', 'Bonk, talk, open, sit'], ['F', 'Switch to a nutcracker beside you'], ['Tab', 'Next nutcracker'], ['M', 'Menu'], ['J', 'Quests'], ['Mouse', 'Drag to look, wheel to zoom'], ['1 2 3 4', 'Choose in battles']];
    const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
    $('tKeys').innerHTML = this.keysText.map(([a, b]) => `<dt>${a}</dt><dd>${b}</dd>`).join('');
    $('tCred').innerHTML = CREDITS.sections.map((s, i) => `<h3>${i+1}. ${esc(s.title)}</h3>` + s.items.map((e, k) => `<section><h4>${i+1}.${k+1} ${esc(e.head)}</h4>${e.lines.map(l => `<p>${esc(l)}</p>`).join('')}${e.url ? `<p><a href="https://${e.url}" target="_blank" rel="noopener">${e.url}</a></p>` : ''}</section>`).join('')).join('')
      + `<h3>${CREDITS.sections.length+1}. License Texts</h3>` + CREDITS.licenses.map(l => `<details><summary>${esc(l.head)}</summary><p>${esc(l.text)}</p></details>`).join('');
    el.addEventListener('click', e => {
      const b = e.target.closest('[data-go]'); if (b){ const g = b.dataset.go; return g === 'play' ? this.choose(false) : g === 'new' ? this.choose(true) : g === 'quit' ? this.quit() : this.go(g); }
      if (this.page === 'start' && this.loaded){ Snd.play('click'); this.go('menu'); }
    });
    addEventListener('keydown', e => {                    // nothing gets through to the game underneath
      if (!this.on && !this.over) return; e.stopPropagation(); if (e.repeat || !this.loaded || ['Shift', 'Control', 'Alt', 'Meta'].includes(e.key)) return;
      if (this.page === 'start'){ e.preventDefault(); this.go('menu'); }
      else if (e.key === 'Escape') this.go({menu:'start', sure:'files'}[this.page] || 'menu');
      else if (['menu', 'files'].includes(this.page) && ['ArrowUp', 'ArrowDown'].includes(e.key)){ e.preventDefault(); const all = [...$('title').querySelectorAll(this.page === 'menu' ? '#tMenu button' : '#tSlots button:enabled')], at = all.indexOf(document.activeElement); all[(at + (e.key === 'ArrowDown' ? 1 : -1) + all.length) % all.length].focus(); }
    }, true);
    for (const [id, k] of [['tMusic', 'music'], ['tSounds', 'sounds']]) $(id).addEventListener('input', () => { Snd.setVolume(k, $(id).value/100); this.levels(); if (k === 'sounds') Snd.play('gold'); });
    $('tLooks').addEventListener('click', e => { const b = e.target.closest('button'); if (b){ chooseLooks(+b.value); this.levels(); } }); $('tWater').addEventListener('click', e => { const b = e.target.closest('button'); if (b){ chooseWater(+b.value); this.levels(); } });
    const full = $('tFull'); full.parentElement.hidden = !can;
    full.addEventListener('click', () => { const d = document, r = d.documentElement; if (d.fullscreenElement || d.webkitFullscreenElement) (d.exitFullscreen || d.webkitExitFullscreen).call(d); else Promise.resolve((r.requestFullscreen || r.webkitRequestFullscreen).call(r)).catch(() => {}); });
    for (const e of ['fullscreenchange', 'webkitfullscreenchange']) document.addEventListener(e, () => { full.textContent = document.fullscreenElement || document.webkitFullscreenElement ? 'On' : 'Off'; });
    const b = document.createElement('button'); b.id = 'mainB'; b.innerHTML = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="M4 11l8-7 8 7v9h-5v-6H9v6H4z"/></svg><span>Main menu</span>';
    b.addEventListener('click', () => this.open());
    const o = document.createElement('button'); o.id = 'optB'; o.innerHTML = '<svg></svg><span>Options</span>'; o.addEventListener('click', () => this.options());
    const sv = document.createElement('button'); sv.id = 'saveB'; sv.innerHTML = '<svg></svg><span>Save</span>';
    sv.addEventListener('click', async () => { saveHere(); const t = sv.lastElementChild; t.textContent = 'Saving…'; await Save.run; t.textContent = Save.ok && !Save.bad ? 'Saved!' : "Couldn't save"; });
    const list = mk('div', 'board'), side = mk('div', 'board'); side.id = 'menuS'; list.append(...$('menuL').children, sv, o, b); $('menuL').append(list, side);
    addEventListener('resize', () => { this.drawn = 0; }); document.body.classList.add('titled'); this.go('start');
  },
  levels(){ const now = [2, 1, 1, 0][Q.level]; for (const b of $('tLooks').children) b.setAttribute('aria-pressed', +b.value === now); for (const b of $('tWater').children) b.setAttribute('aria-pressed', +b.value === waterLevel);
    for (const [id, k] of [['tMusic', 'music'], ['tSounds', 'sounds']]){ const v = Math.round(Snd.volume(k)*100); $(id).value = v; $(id).nextElementSibling.textContent = v + '%'; } },
  options(){ this.over = true; document.body.classList.add('over'); this.go('options'); document.querySelector('#tOptions [data-go]').focus({preventScroll:true, focusVisible:false}); },      // from the game's own menu, over the paused game
  go(p){ if (this.over && p !== 'options'){ this.over = false; document.body.classList.remove('over'); $('optB').focus({preventScroll:true, focusVisible:false}); return; }
    this.page = p; $('title').dataset.page = p; if (p === 'options') this.levels(); if (p === 'menu') $('tMenu').firstElementChild.focus({preventScroll:true, focusVisible:false}); $('tCred').parentElement.scrollTop = 0; },
  choose(anew){                                          // the three save files, to play one or to begin anew in it
    this.anew = anew; const list = $('tSlots'), put = (text, small, what, off) => { const b = mk('button', '', text); if (small) b.append(mk('small', '', small)); b.disabled = !!off; b.addEventListener('click', what); list.append(b); };
    list.replaceChildren(); $('tFilesH').textContent = anew ? 'New Game' : 'Pick a file';
    if (!Save.ok){                                       // nothing may be written over saves that could not be read
      $('tFilesH').textContent = "Couldn't reach your saves";
      put('Try again', '', async e => { e.currentTarget.disabled = true; e.currentTarget.textContent = 'Trying…'; await loadSave(); if (this.page === 'files') this.choose(anew); }); put('Play without saving', "This game won't be kept", () => this.begin(0, true)); return this.go('files');
    }
    if (Save.files.every(f => !f)) return this.begin(0, true);      // nothing saved yet, so there is nothing to choose
    Save.files.forEach((f, n) => { const i = f ? fileInfo(f) : null; put('File ' + (n+1), i ? i.text : 'Empty', () => !i ? this.begin(n, true) : anew ? this.ask(n, i.text) : this.begin(n, false), !anew && i && !i.ok); });
    this.go('files');
  },
  ask(n, text){ $('tSureH').textContent = `Erase File ${n+1} and start over?`; $('tSureT').textContent = text; $('tErase').onclick = () => this.begin(n, true); this.go('sure'); },
  begin(n, anew){ if (anew || n !== Save.file) openFile(n, anew); else resumeHere(); this.play(); },
  async quit(){                                          // most browsers only let a page close itself when it opened itself
    this.go('quit'); $('tQuitT').textContent = 'Saving…'; await Promise.race([Save.run, new Promise(ok => setTimeout(ok, 4000))]);
    const lost = !Save.ok || Save.bad || Save.run; $('tQuitT').textContent = lost ? "Your last changes couldn't be saved. Check your connection before you close this page." : 'Your game is saved. You can close this page now.';
    if (this.page !== 'quit') return; if (document.fullscreenElement) document.exitFullscreen().catch(() => {}); Snd.ctx?.suspend(); if (!lost) window.close();
  },
  ready(skip, file){                                           // the village is there
    this.loaded = true; $('title').classList.add('loaded'); $('lt').textContent = document.body.classList.contains('touch') ? 'Tap to start' : 'Press any key'; if (skip && Save.ok){ openFile(file, false); this.play(); }
  },
  play(){ if (!this.loaded) return; this.on = false; document.body.classList.remove('titled'); keys.clear(); cam.y = null; cam.now = undefined; setLens(); cv.focus({preventScroll:true}); },
  open(){                                                // from the game's menu: everybody back to where a game begins
    if (G_.inBattle || doorRun || seatRun) return; toggleMenu(false); saveHere();
    atStart(); updateWho();
    this.on = true; this.drawn = 0; document.body.classList.add('titled'); this.go('menu');
  },
  get still(){ return this.on && this.drawn > 3 && this.page !== 'start' && this.page !== 'menu'; },      // a page covers the view: nothing to draw
  camera(dt){                                            // a slow drift over the crossing, with nobody about
    this.t += dt; this.drawn++; const x = Math.sin(this.t*.16)*1.1, tall = camera.aspect < 1; camera.fov = tall ? 60 : 50; camera.updateProjectionMatrix();
    camera.position.set(-9, 3.2 + .12*Math.sin(this.t*.11), .6 + x*.5); camera.lookAt(4, 1.9, -.8 + x*.2); aimSun(player.root.position);
  }
};
