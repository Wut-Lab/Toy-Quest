// ---- music and sound effects (Godot: sound.gd). The notes come from music.py; the browser's own oscillators play them,
// a bar at a time, so there are no recordings to load and the loop has no seam. Each kind of place has its own tune.
const MUS = /*NOTES*/;
function synth(ctx){                                     // plays into any audio context
  const waves = {}, b36 = c => parseInt(c, 36), hz = n => 440*2**((n - 69)/12);
  for (const [w, d] of [['p12', .125], ['p25', .25], ['p50', .5]]){
    const re = new Float32Array(33), im = new Float32Array(33); for (let k = 1; k < 33; k++) re[k] = 2/(k*Math.PI)*Math.sin(k*Math.PI*d);
    waves[w] = ctx.createPeriodicWave(re, im, {disableNormalization:true});
  }
  const RATE = 32000, noise = {}, KINDS = {s:[900,7000,.05,1.1], h:[6000,14000,.014,.55], c:[500,2600,.022,.5], C:[350,2600,.042,1], t:[150,1100,.014,1.6], w:[900,3500,.05,.9]};
  function drum(c){                                      // short bursts of filtered noise; the kick is a falling tone
    if (noise[c]) return noise[c];
    const [lo, hi, tau, v] = KINDS[c] || [0, 0, .16/6, 0], n = Math.floor(tau*6*RATE), buf = ctx.createBuffer(1, n, RATE), o = buf.getChannelData(0);
    if (c === 'k') for (let i = 0; i < n; i++){ const t = i/RATE; o[i] = Math.sin(2*Math.PI*(45*t + 105*.035*(1 - Math.exp(-t/.035))))*Math.exp(-t/.05)*1.3; }
    else for (let i = 0, x = 7, a = 0, b = 0, ka = 1 - Math.exp(-2*Math.PI*hi/RATE), kb = 1 - Math.exp(-2*Math.PI*lo/RATE); i < n; i++){
      x = x*16807 % 2147483647; a += ka*(x/1073741823.5 - 1 - a); b += kb*(a - b); o[i] = (a - b)*Math.exp(-i/RATE/tau)*v*(c === 'w' ? Math.min(1, i/(.012*RATE)) : 1);
    }
    return noise[c] = buf;
  }
  function hit(c, t, v, to){ const s = ctx.createBufferSource(), g = ctx.createGain(); s.buffer = drum(c); g.gain.value = v; s.connect(g).connect(to); s.start(t); }
  function tone(w, f0, f1, t, len, v, e, to, wobble){
    const o = ctx.createOscillator(), g = ctx.createGain(), end = t + len; if (w === 'tri') o.type = 'triangle'; else o.setPeriodicWave(waves[w]);
    o.frequency.setValueAtTime(f0, t); if (f1 !== f0) o.frequency.exponentialRampToValueAtTime(f1, end); wobble?.connect(o.detune);
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + Math.min(e.a, len)); g.gain.setTargetAtTime(v*e.s, t + Math.min(e.a, len), e.d); g.gain.setTargetAtTime(0, end, e.r/4);
    o.connect(g).connect(to); o.start(t); o.stop(end + e.r); if (wobble) o.onended = () => { try { wobble.disconnect(o.detune); } catch {} };
  }
  const FXE = {a:.003, d:.25, s:.5, r:.06};
  const fx = (name, to, t = ctx.currentTime + .005) => { for (const e of MUS.fx[name]) e.length === 3 ? hit(e[0], t + e[1], e[2], to) : tone(e[0], e[1], e[2], t + e[3], e[4], e[5], FXE, to); };
  function song(name, to, bar = 0){                      // tick(until) writes out the bars that start before then
    const S = MUS.songs[name], len = 240/S.bpm, out = ctx.createGain(), sw = S.swing, parts = []; let next = null; out.connect(to);
    const when = s => { const q = s >> 2, r = s % 4; return (q + (r <= 2 ? r/2*sw : sw + (r - 2)/2*(1 - sw)))*60/S.bpm; };
    for (const c of S.ch){
      const g = ctx.createGain(); g.gain.value = c.v*S.gain; g.connect(out); let head = g, wobble = null;
      if (c.echo){ const d = ctx.createDelay(1), back = ctx.createGain(), wet = ctx.createGain(); d.delayTime.value = 3*len/16; back.gain.value = .45; wet.gain.value = c.echo; head = ctx.createGain(); head.connect(g); head.connect(d); d.connect(back).connect(d); d.connect(wet).connect(g); }
      if (c.lp){ const f = ctx.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = c.lp; f.Q.value = -3.01; f.connect(head); head = f; }
      if (c.vib){ const o = ctx.createOscillator(); wobble = ctx.createGain(); o.frequency.value = 5.5; wobble.gain.value = c.vib; o.connect(wobble); o.start(); parts.push(o); }
      c.notes ??= c.bar.map(b => (b.match(/..../g) || []).map(x => [b36(x[0]), b36(x[1]), b36(x[2])*36 + b36(x[3])])); parts.push({c, head, wobble});
    }
    return {out, get bar(){ return bar; }, tick(until){
      if (next === null || next < ctx.currentTime - .02) next = ctx.currentTime + .06;       // just starting, or the page was held up
      for (; next < until; next += len, bar = (bar + 1) % S.bars) for (const p of parts) if (p.c) for (const [s, l, n] of p.c.notes[p.c.at[bar]]){
        const t = next + when(s); if (p.c.w === 'drum') hit('kshcC'[n], t, 1, p.head); else tone(p.c.w, hz(n), hz(n), t, when(s + l) - when(s) - .01, 1, p.c, p.head, l >= 6 ? p.wobble : null);
      }
    }, stop(after){ setTimeout(() => { for (const p of parts) if (!p.c) p.stop(); out.disconnect(); }, after*1000); }};
  }
  return {fx, song};
}
const Snd = {
  music:true, sounds:true, musicV:1, soundsV:1, now:'', hush:false, at:{}, step:0, air:0, x:0, z:0, me:null, whistle:0, played:[],
  init(){
    try { const d = JSON.parse(localStorage.getItem('nutcracker-sound') || '{}'); this.music = d.music !== false; this.sounds = d.sounds !== false; this.musicV = d.musicV || 1; this.soundsV = d.soundsV || 1; } catch {}
    const wake = () => {                                  // browsers only allow sound after the first tap or key
      const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return;
      if (!this.ctx){ this.ctx = new AC(); this.syn = synth(this.ctx); this.mBus = this.ctx.createGain(); this.mBus.gain.value = .5*this.musicV; this.mBus.connect(this.ctx.destination); this.fBus = this.ctx.createGain(); this.fBus.gain.value = .8*this.soundsV; this.fBus.connect(this.ctx.destination); setInterval(() => this.write(), 250); }
      if (this.ctx.state !== 'running' && !document.hidden) this.ctx.resume();
    };
    for (const e of ['pointerup', 'touchend', 'click', 'keydown']) addEventListener(e, wake, true);
    document.addEventListener('visibilitychange', () => { if (this.ctx) document.hidden ? this.ctx.suspend() : this.ctx.resume(); });
    addEventListener('click', e => { if (e.target.closest?.('button')) this.play('click'); }, true);
    const b = i => $('menuL').children[i], [m, s] = [0, 1].map(i => { const el = document.createElement('button'); el.id = i ? 'soundsB' : 'musicB'; el.innerHTML = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true">' + (i ? '<path d="M4 9v6h4l5 4V5L8 9z"/><path d="M17 9a4 4 0 0 1 0 6"/>' : '<circle cx="7" cy="18" r="2.5"/><circle cx="17" cy="16" r="2.5"/><path d="M9.500 18V6l10-2v12"/>') + '</svg><span></span>'; $('menuL').append(el); return el; });
    const show = this.show = () => { m.lastChild.textContent = 'Music ' + (this.music ? 'on' : 'off'); s.lastChild.textContent = 'Sounds ' + (this.sounds ? 'on' : 'off'); m.setAttribute('aria-pressed', this.music); s.setAttribute('aria-pressed', this.sounds); };
    const flip = k => () => { this[k] = !this[k]; show(); this.keep(); };
    m.addEventListener('click', flip('music')); s.addEventListener('click', flip('sounds')); show();
  },
  keep(){ try { localStorage.setItem('nutcracker-sound', JSON.stringify({music:this.music, sounds:this.sounds, musicV:this.musicV, soundsV:this.soundsV})); } catch {} },
  volume(k){ return this[k] ? this[k + 'V'] : 0; },      // set in Options; nothing at all is the same as switched off
  setVolume(k, v){ this[k] = v > 0; if (v > 0) this[k + 'V'] = v; if (this.ctx){ this.mBus.gain.value = .5*this.musicV; this.fBus.gain.value = .8*this.soundsV; } this.show(); this.keep(); },
  play(n){ if (this.sounds && this.ctx?.state === 'running'){ this.syn.fx(n, this.fBus); this.played.push(n); if (this.played.length > 60) this.played.shift(); } },
  finale(n){ this.hush = true; this.play(n); },          // the battle is decided: the music makes room for a short tune
  place(p){                                              // the borders have some give, so it doesn't flip back and forth; indoors keeps the last one
    if (p.x > 100 && this.now) return this.now === 'battle' ? 'station' : this.now;
    const give = this.now === 'path' ? 1.5 : -1.5, st = VIL.arenas.at(-1).from;
    if (p.x > VIL.end - give && p.x < st + give || p.x > st && p.z > VIL.south.z0 - give) return 'path';
    return p.x < st - 10 ? 'town' : 'station';
  },
  write(){                                               // keeps the right tune going, a little ahead of time
    const want = this.music && !this.hush ? this.now : '', t = this.ctx.currentTime; if (this.ctx.state !== 'running') return;
    if (this.on?.name !== (want || undefined)){
      const quick = G_.inBattle ? .12 : .35;
      if (this.on){ const o = this.on; this.at[o.name] = o.song.bar; o.song.out.gain.cancelScheduledValues(t); o.song.out.gain.setTargetAtTime(0, t, quick); o.song.stop(quick*8); this.on = null; }
      if (want){ const s = this.syn.song(want, this.mBus, want === 'battle' ? 0 : this.at[want] || 0); s.out.gain.setValueAtTime(0, t); s.out.gain.setTargetAtTime(1, t, quick); this.on = {name:want, song:s}; }
    }
    this.on?.song.tick(t + .9);
  },
  tick(dt){                                              // every frame: where are you, and what are your feet doing
    const c = player, p = c.root.position; if (!G_.inBattle) this.hush = false;
    const at = Title.on ? 'path' : G_.inBattle ? 'battle' : this.place(p);
    if (at !== this.now){ if (at === 'battle') this.play('start'); else if (at === 'station') this.whistle = this.now === 'path' ? 1.5 : 40; this.now = at; if (this.ctx) this.write(); }
    if (at === 'station' && (this.whistle -= dt) <= 0){ this.whistle = 45 + Math.random()*35; this.play('whistle'); }
    const d = Math.hypot(p.x - this.x, p.z - this.z); this.x = p.x; this.z = p.z;
    if (c !== this.me || G_.inBattle || c.guided || d > .5){ this.me = c; this.air = 0; return; }
    if (c.onFloor){
      if (this.air > .2){ this.play('land'); this.step = 0; } this.air = 0;
      if (!c.moving) this.step = .28; else if ((this.step += d) > .47){ this.step = 0; this.play('step'); }
    } else { if (!this.air && c.vy > 3) this.play('jump'); this.air += dt; }
  }
};
