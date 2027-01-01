// ---- It is always dusk in Lantern Village (same as village/dusk.gd): the further you come down from the mountain pass, the more the sky and the sun fade; lamps and lanterns keep their light
const DUSK = {shade: srgb(.42,.50,.86), low: srgb(.24,.24,.36), mist: srgb(.10,.10,.17), moon: srgb(.60,.70,1)}, step01 = (a, b, v) => { const t = clamp((v - a)/(b - a), 0, 1); return t*t*(3 - 2*t); }; let duskNow = 0;
function duskAt(p){ const v = VIL.bridge.village, x = p.x - (v[0] + v[1])/2; return p.x > INDOORS ? 0 : 1 - step01(26, 58, Math.hypot(x > 0 ? x : x > -34 ? x*.75 : -25.5 + (x + 34)*3.5, p.z - (v[2] + v[3])/2)); }
function nightfall(){
  if (B || indoors) return; const t = Title.on ? 0 : duskAt(camera.position), o = OUTDOORS, mix = (a, b) => a + (b - a)*t; if (t === duskNow && !t) return; duskNow = t;
  scene.backgroundIntensity = mix(1, .2); scene.environmentIntensity = mix(o.env, o.env*.10); sun.intensity = mix(o.sunI, .3); sun.color.copy(o.sun).lerp(DUSK.moon, t);
  hemi.intensity = mix(o.hemiI, .62); hemi.color.copy(o.up).lerp(DUSK.shade, t); hemi.groundColor.copy(o.down).lerp(DUSK.low, t); scene.fog.color.copy(o.haze).lerp(DUSK.mist, t); if (!coarse) scene.fog.density = mix(o.fog, .016);
}
