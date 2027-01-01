// ---- the pond north of the village (same as pond.gd; places and words are in layout.py): a toy boat that is stuck in the reeds, stepping stones to it, and what happens when you miss
// ---- one. There is no wall round the water: whoever falls in is set down again where he last stood dry. How far the favour is = which ids are in G_.heard.
const POND = VIL.pond, BOAT = {push: true, x: POND.boat[0], y: 0, z: POND.boat[1]}, SAIL = .75, UNDER = .6, pondHeard = k => G_.heard.includes(POND.ids[k]);
let boatObj = null, pondWater = null, pondRings = null, sailed = -1, dryAt = null, dryWho = null, wetWho = null, wetLeft = 0;      // sailed = metres since it was pushed; -1 = not on its way
const pondKeep = k => { if (!pondHeard(k)) G_.heard.push(POND.ids[k]); saveGame(); };
function pondWet(x, z){                                   // how deep in the pond a place is: below 1 = in the water (the same sum as in pond_shape.py)
  const u = (x - POND.at[0])/POND.r[0], v = (z - POND.at[1])/POND.r[1], a = Math.atan2(v, u); return Math.hypot(u, v)/POND.wave.reduce((s, w) => s + w[0]*Math.sin(w[1]*a + w[2]), 1);
}
const PLANTS = {reeds: [.3, .55, 1], lily: [0, .5, 1]}, pondBeds = []; let streamWater = null, waterLevel = 2, waterPicked = false, waterMesh = null;      // share of the plants that is drawn with the water on low, medium and high (Options); pondBeds = their batches: [batch, kind, how many always stay]
try { const n = localStorage.getItem('nutcracker-water'); if (['0', '1', '2'].includes(n)) waterLevel = +n, waterPicked = true; } catch {}
function pondBed(im, kind, list){                         // the village tells us about each batch it makes
  if (kind === 'village_stream' && im.material.name === 'StreamWater') streamWater = im.material;      // the stream by Lantern Village: its waves run along it (stream.gd)
  if (kind === 'pond_water') waterMesh = im; else if (PLANTS[kind]) pondBeds.push([im, kind, kind === 'reeds' ? list.filter(q => VIL.put.reeds.indexOf(q) < POND.keep).length : 0, list.length]);      // those that hold the boat and hide the gap come first
}
// the water itself (the same as water.gdshader): light and clear at the shore, deep in the middle, a soft edge of foam that laps at the shore and round the stones, ripples, and on High a true
// reflection: the scene is drawn once more, half as fine, by a camera that hangs mirrored below the water. That picture is upside down, so it is read upside down.
const MIRROR = {cam: new THREE.PerspectiveCamera(), at: null, y: .045, ball: new THREE.Sphere(new THREE.Vector3(POND.at[0], 0, POND.at[1]), POND.r[0] + 1), x: new THREE.Vector3(), up: new THREE.Vector3(), z: new THREE.Vector3(), m: new THREE.Matrix4()}; MIRROR.cam.matrixAutoUpdate = false;
function makeWater(waves){
  waves.wrapS = waves.wrapT = THREE.RepeatWrapping;
  return new THREE.ShaderMaterial({transparent: true, fog: true, uniforms: {...THREE.UniformsUtils.clone(THREE.UniformsLib.fog), waves: {value: waves}, mirror: {value: null}, detail: {value: 2}, t: {value: 0}, screen: {value: new THREE.Vector2()},
    middle: {value: new THREE.Vector2(...POND.at)}, size: {value: new THREE.Vector2(...POND.r)}, stones: {value: VIL.put.step_stone.map(s => new THREE.Vector3(s[0], s[1], .53*s[3]))}},
  vertexShader: `varying vec3 world;
#include <fog_pars_vertex>
void main(){ vec4 w = vec4(position, 1.);
#ifdef USE_INSTANCING
  w = instanceMatrix*w;
#endif
  w = modelMatrix*w; world = w.xyz; vec4 mvPosition = viewMatrix*w; gl_Position = projectionMatrix*mvPosition;
#include <fog_vertex>
}`,
  fragmentShader: `uniform sampler2D waves, mirror; uniform int detail; uniform float t; uniform vec2 middle, size, screen; uniform vec3 stones[${VIL.put.step_stone.length}]; varying vec3 world;
#include <fog_pars_fragment>
void main(){
  vec2 p = world.xz, u = (p - middle)/size; vec3 v = normalize(cameraPosition - world); float a = atan(u.y, u.x);
  float d = (1. - length(u)/(1. + .06*sin(3.*a + .8) + .035*sin(5.*a + 2.1)))*8.;
  float slow = texture2D(waves, p/6. + vec2(.004, -.003)*t).x - .5;
  vec2 n = vec2(0.); if (detail > 0) n = texture2D(waves, p/3.1 + vec2(.012, .007)*t).xy + texture2D(waves, p.yx/1.7 + vec2(-.017, .011)*t).xy - 1.;
  vec3 up = normalize(vec3(n.x*.30, 1., n.y*.30));
  vec3 c = mix(vec3(.075, .150, .115), vec3(.010, .050, .070), smoothstep(.1, 3.6, d + slow*1.5));
  if (detail == 2) c += vec3(.11, .12, .06)*(1. - smoothstep(0., .10, abs(n.x + n.y*.6)))*(1. - smoothstep(.2, 2.4, d));
  vec3 r = reflect(-v, up);
  vec3 sky = mix(vec3(.030, .055, .040), mix(vec3(.46, .27, .25), vec3(.11, .12, .27), smoothstep(.25, .9, r.y)), smoothstep(.16, .42, r.y + slow*.25));
  if (detail == 2){ vec2 s = gl_FragCoord.xy/screen; sky = texture2D(mirror, clamp(vec2(s.x, 1. - s.y) + n*vec2(.030, -.045), .002, .998)).rgb; }
  c = mix(c, sky, .10 + .78*pow(1. - max(dot(up, v), 0.), 2.6));
  if (detail > 0) c += vec3(1., .72, .45)*pow(max(dot(r, vec3(-.750, .450, .485)), 0.), 260.)*1.3;
  float lap = .17 + .07*sin(t*.9 + slow*14.), foam = .7 - .7*smoothstep(lap*.35, lap, d + slow*.10), band = fract(d*1.1 + t*.10 + slow*.9);
  foam += (1. - smoothstep(0., .09, abs(band - .5)))*(1. - smoothstep(.3, 1.5, d))*.45;
  for (int i = 0; i < ${VIL.put.step_stone.length}; i++){
    float e = length(p - stones[i].xy) - stones[i].z + slow*.08, ring = fract(t*.22 + float(i)*.37);
    foam += (1. - smoothstep(0., .07, abs(e - .03)))*.55 + (1. - smoothstep(0., .035, abs(e - .05 - ring*.55)))*(1. - ring)*.40;
  }
  foam = clamp(foam, 0., 1.)*.55; gl_FragColor = vec4(mix(c, vec3(.62, .62, .60), foam), clamp(mix(.62, 1., smoothstep(0., 1.1, d)) + foam, 0., 1.));
#include <tonemapping_fragment>
#include <colorspace_fragment>
#include <fog_fragment>
}`});
}
function mirrorPond(){                                    // just before the picture is drawn, and only when the pond is in it
  if (pondWater && !waterPicked && waterLevel !== (coarse || Q.level === 3 ? 1 : 2)) chooseWater(coarse || Q.level === 3 ? 1 : 2, false);      // without a choice in Options: no true reflection on phones or the lowest graphics
  if (!pondWater || waterLevel < 2 || G_.inBattle || camera.position.distanceTo(MIRROR.ball.center) > 32 || !view.intersectsSphere(MIRROR.ball)) return;
  const M = MIRROR, size = renderer.getDrawingBufferSize(pondWater.uniforms.screen.value), w = Math.ceil(size.x/2), h = Math.ceil(size.y/2);
  if (!M.at) pondWater.uniforms.mirror.value = (M.at = new THREE.WebGLRenderTarget(w, h, {type: THREE.HalfFloatType})).texture; else if (M.at.width !== w || M.at.height !== h) M.at.setSize(w, h);
  camera.updateMatrixWorld(); camera.matrixWorld.extractBasis(M.x, M.up, M.z); M.up.set(-M.up.x, M.up.y, -M.up.z); M.z.y *= -1; M.x.y *= -1;
  M.cam.matrix.makeBasis(M.x, M.up, M.z).setPosition(camera.position.x, 2*M.y - camera.position.y, camera.position.z); M.cam.projectionMatrix.copy(camera.projectionMatrix); M.cam.projectionMatrixInverse.copy(camera.projectionMatrixInverse); M.cam.updateMatrixWorld(true);
  if (!M.flat){                                           // from below the ground would hide everything, so whatever lies flat on it is left out
    M.flat = [waterMesh]; const b = new THREE.Box3(); scene.traverse(o => { if (o.isMesh && !o.isSkinnedMesh && o !== waterMesh && o.material !== shadeMat && b.setFromObject(o).max.y < .08 && !b.isEmpty() && (b.max.x - b.min.x)*(b.max.z - b.min.z) > .5) M.flat.push(o); });
  }
  const s = renderer.shadowMap.needsUpdate, shown = M.flat.filter(o => o.visible); renderer.shadowMap.needsUpdate = false; for (const o of shown) o.visible = false; renderer.setRenderTarget(M.at); renderer.render(scene, M.cam); renderer.setRenderTarget(null); for (const o of shown) o.visible = true; renderer.shadowMap.needsUpdate = s;
}
function chooseWater(n, keep = true){                     // for slower computers: plain water without any shine, still water and fewer plants, or all of it
  waterLevel = n; if (keep) waterPicked = true; if (keep) try { localStorage.setItem('nutcracker-water', n); } catch {}
  if (pondWater){ pondWater.uniforms.detail.value = n; waterMesh.material = pondWater; }
  for (const [im, kind, stay, all] of pondBeds) im.count = Math.max(stay, Math.ceil(all*PLANTS[kind][n]));
}
function placePond(kit){
  boatObj = kit.getObjectByName('toy_boat').clone(true); boatObj.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; }); boatObj.rotation.order = 'YXZ'; scene.add(boatObj);
  waterMesh.renderOrder = 2; { let paint = waterMesh.material; for (const [m, p] of plainOf) if (p === paint) paint = m; pondWater = makeWater(paint.normalMap); }      // (phones' plain paint has lost the ripples)
  chooseWater(waterLevel, false); pondRings = new THREE.Group(); const g = new THREE.TorusGeometry(.66, .04, 6, 28).rotateX(Math.PI/2), m = new THREE.MeshBasicMaterial({color: srgb(.86, .94, .95), transparent: true, opacity: .65});
  for (let i = 0; i < 3; i++) pondRings.add(new THREE.Mesh(g, m)); pondRings.visible = false; scene.add(pondRings);
}
const boatNear = p => !pondHeard('free') && Math.hypot(p.x - BOAT.x, p.z - BOAT.z) < POND.reach;
function pushBoat(){ pondKeep('free'); sailed = 0; chestTo = null; Snd.play('item'); toast(POND.pushed, 3); }
function pondTells(who){                                  // false when it is somebody else
  if (who.def?.name !== POND.who) return false;
  if (pondHeard('done')) story(POND.who, pondHeard('secret') ? POND.knows : POND.after);
  else if (pondHeard('free')) story(POND.who, POND.back, boatThanks, 'Thank you!');
  else if (pondHeard('asked')) story(POND.who, POND.wait);
  else { pondKeep('asked'); story(POND.who, POND.ask, null, "I'll try!"); }
  return true;
}
function boatThanks(){
  if (pondHeard('done')) return; const fits = holds(POND.item) < HOLD, gold = POND.gold + (fits ? 0 : POND.more);      // no room for the kit: a little more gold instead
  if (fits) G_.consumables[POND.item] = holds(POND.item) + 1; G_.gold += gold; pondKeep('done'); showItems(); showXP(false); Snd.play('gold'); toast((fits ? POND.gave : POND.gave_gold).replace('%d', gold), 4);
}
function watchPond(dt, t){
  if (!boatObj) return; const p = player.root.position, c = POND.cove; moveBoat(dt, t); swim(dt);
  if (pondWater && waterLevel) pondWater.uniforms.t.value = t;
  if (!pondHeard('secret') && !G_.inBattle && p.x > c[0] && p.x < c[1] && p.z > c[2] && p.z < -51){ pondKeep('secret'); Snd.play('upgrade'); toast(POND.found, 4.5); }
}
function moveBoat(dt, t){                                 // in the reeds, on its way along "way", or back at the dock
  let [x, z, rot] = POND.boat; rot *= Math.PI/180;
  if (!pondHeard('free')) sailed = -1;
  else {
    if (sailed >= 0) sailed += SAIL*dt; let left = sailed >= 0 ? sailed : Infinity;
    for (let i = 0; i + 1 < POND.way.length && left > 0 || !i; i++){ const [ax, az] = POND.way[i], [bx, bz] = POND.way[i+1], d = Math.hypot(bx-ax, bz-az), k = Math.min(1, left/d); x = ax + (bx-ax)*k; z = az + (bz-az)*k; rot = Math.atan2(az-bz, bx-ax); left -= d; }
    if (left > 0) sailed = -1;                            // she is there
  }
  boatObj.position.set(x, .02 + .012*Math.sin(t*1.7), z); boatObj.rotation.set(.05*Math.sin(t*1.3), turnTo(boatObj.rotation.y, rot, Math.min(1, dt*2)), .03*Math.sin(t*1.9));
}
function swim(dt){
  if (wetWho){
    wetLeft -= dt; const k = 1 - wetLeft/UNDER; pondRings.children.forEach((r, i) => r.scale.setScalar(Math.max(.01, (k - .22*i)*1.5))); if (wetLeft > 0) return;
    pondRings.visible = false; wetWho.root.position.copy(dryAt); Object.assign(wetWho, {guided: null, vy: 0, windup: -1, airT: -1, kx: 0, kz: 0, onFloor: true}); wetWho.root.visible = true; wetWho = null; return;
  }
  const me = player, p = me.root.position; if (me !== dryWho){ dryWho = me; dryAt = null; }
  if (Math.abs(p.x) > 16 || p.z > -30 || p.z < -60 || me.guided || G_.inBattle || Title.on) return; const deep = pondWet(p.x, p.z);
  if (deep < .97 && p.y < POND.dry){
    dryAt ??= new THREE.Vector3(3.6, 0, -32.6);           // (a saved game that ends in the water)
    wetWho = me; wetLeft = UNDER; Object.assign(me, {guided: 'stand', vy: 0, windup: -1, airT: -1, kx: 0, kz: 0}); me.root.visible = false; pondRings.position.set(p.x, .06, p.z); pondRings.visible = true; Snd.play('splash');
  } else if (me.onFloor && (deep > 1.02 || p.y > POND.dry + .08)){ const s = VIL.put.step_stone.find(q => Math.hypot(p.x - q[0], p.z - q[1]) < .75); dryAt = s ? new THREE.Vector3(s[0], p.y, s[1]) : p.clone(); }      // the middle of the stone, not its edge
}
