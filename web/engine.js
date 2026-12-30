// Draws the film frame by frame. Every picture depends only on its time, so any frame can be drawn on its own, in any order.
import * as THREE from "three";
import {RoomEnvironment} from "three/addons/environments/RoomEnvironment.js";
import {RoundedBoxGeometry} from "three/addons/geometries/RoundedBoxGeometry.js";
export {THREE};
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k, TAU = Math.PI * 2;
export const mixv = (a, b, k) => a.map((x, i) => lerp(x, b[i], k));
export const smooth = x => { x = clamp(x); return x * x * (3 - 2 * x); }, out = x => 1 - (1 - clamp(x)) ** 3;
export const go = (t, a, b) => smooth((t - a) / Math.max(1e-6, b - a)), rush = (t, a, b) => out((t - a) / Math.max(1e-6, b - a));
export const pop = (t, a, d = .35) => { const k = clamp((t - a) / d); return k <= 0 ? 0 : 1 + 2.7 * (k - 1) ** 3 + 1.7 * (k - 1) ** 2; };   // overshoots, then settles
export const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let x = Math.imul(s ^ s >>> 15, 1 | s); x = x + Math.imul(x ^ x >>> 7, 61 | x) ^ x; return ((x ^ x >>> 14) >>> 0) / 4294967296; };
export const wob = (t, s = 0) => Math.sin(t * 1.7 + s) * .5 + Math.sin(t * 2.9 + s * 2.3) * .3 + Math.sin(t * 5.3 + s * 4.1) * .2;

const mats = new Map(), geos = new Map();
export const mat = (color, o = {}) => { const k = color + JSON.stringify(o); if (!mats.has(k)) { const {lines, ...p} = o, m = new THREE.MeshStandardMaterial({color, roughness: .5, metalness: 0, ...p}); if (lines) striped(m, lines); mats.set(k, m); } return mats.get(k); };
// Fine rings round a thing, like the layers of a real print
export function striped(m, per = 14) { m.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying float vLay;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvLay=position.y;");
  s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nvarying float vLay;").replace("#include <color_fragment>", `#include <color_fragment>\ndiffuseColor.rgb*=.86+.14*smoothstep(-.6,.5,sin(vLay*${(per * TAU).toFixed(2)}));`); }; m.customProgramCacheKey = () => "lay" + per; return m; }
const geo = (k, f) => { if (!geos.has(k)) geos.set(k, f()); return geos.get(k); };
const mesh = (g, m, x = 0, y = 0, z = 0) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; return o; };
const M = c => c && c.isMaterial ? c : mat(c);
export const box = (w, h, d, c, x, y, z, r = .08) => mesh(geo(`b${w},${h},${d},${r}`, () => r ? new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w / 2.01, h / 2.01, d / 2.01)) : new THREE.BoxGeometry(w, h, d)), M(c), x, y, z);
export const cyl = (r1, r2, h, c, x, y, z, n = 28) => mesh(geo(`c${r1},${r2},${h},${n}`, () => new THREE.CylinderGeometry(r1, r2, h, n)), M(c), x, y, z);
export const ball = (r, c, x, y, z) => mesh(geo(`s${r}`, () => new THREE.SphereGeometry(r, 28, 20)), M(c), x, y, z);
export const torus = (r, w, c, x, y, z) => mesh(geo(`t${r},${w}`, () => new THREE.TorusGeometry(r, w, 12, 40)), M(c), x, y, z);
export const group = (...kids) => { const g = new THREE.Group(); g.add(...kids.filter(Boolean)); return g; };
export const put = (o, x = 0, y = 0, z = 0, ry = 0, s = 1) => { o.position.set(x, y, z); o.rotation.y = ry; o.scale.setScalar(s); return o; };
export function paint(w, h, draw) { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
export const ROUND = '"Arial Rounded MT Bold","Arial Black",sans-serif';
// Canadian Filaments' own emblem, traced from the photo: a maple leaf with a printer nozzle in it. LEAF is its outline
const half = [[0, 1.04], [.2, .67], [.4, .79], [.32, .2], [.56, .48], [.64, .32], [.955, .38], [.86, .02], [1, -.07], [.5, -.51], [.567, -.745], [.122, -.65], [.122, -.98]]; export const LEAF = [...half, ...half.slice(1).reverse().map(([x, y]) => [-x, y])];
const nozzle = (c, X, Y, s) => { const l = (...p) => { c.beginPath(); p.forEach(([x, y], i) => c[i ? "lineTo" : "moveTo"](X + x * s, Y - y * s)); c.stroke(); }; for (let i = 0; i < 4; i++) { const y = .17 - i * .07; l([-.2, y], [.2, y - .02]); } l([-.2, .17], [-.2, -.06], [-.23, -.12], [-.28, -.17], [-.28, -.38], [-.03, -.58], [.28, -.38], [.28, -.17], [.23, -.12], [.2, -.06], [.2, .17]); l([-.23, -.12], [.23, -.12]); l([-.28, -.38], [.28, -.38]); l([-.12, -.15], [-.12, -.38]); l([.13, -.15], [.13, -.38]); };
export function emblem(c, x, y, s, color, lw) { c.save(); c.strokeStyle = color; c.lineWidth = lw; c.lineJoin = c.lineCap = "round"; const p = [[-.03, -.58], [-.03, -.98], [-.122, -.98], ...LEAF.slice(14).map(q => q), ...LEAF.slice(0, 13)]; c.beginPath(); p.forEach(([a, b], i) => c[i ? "lineTo" : "moveTo"](x + a * s, y - b * s)); c.stroke(); nozzle(c, x, y, s); c.restore(); }
// the same, filled in, with the nozzle cut out of it: for shirts and small things
export function crest(c, x, y, s, color) { c.save(); c.fillStyle = color; c.beginPath(); LEAF.forEach(([a, b], i) => c[i ? "lineTo" : "moveTo"](x + a * s, y - b * s)); c.closePath(); c.fill(); c.globalCompositeOperation = "destination-out"; c.strokeStyle = "#000"; c.lineWidth = s * .055; c.lineJoin = c.lineCap = "round"; nozzle(c, x, y, s); c.beginPath(); c.moveTo(x - .03 * s, y + .58 * s); c.lineTo(x - .03 * s, y + 1.0 * s); c.stroke(); c.restore(); }
export const FONT = '"Arial Black","Segoe UI Black",Arial,sans-serif';
export function leaf(c, x, y, s, color) {                   // our own simple maple leaf
  const p = [[0, -1], [.17, -.62], [.42, -.74], [.36, -.28], [.62, -.5], [.68, -.36], [.98, -.4], [.86, -.12], [1, 0], [.55, .32], [.6, .5], [.07, .42], [.09, .95]]; c.beginPath(); p.forEach(([a, b], i) => c[i ? "lineTo" : "moveTo"](x + a * s, y + b * s)); [...p].reverse().forEach(([a, b]) => c.lineTo(x - a * s, y + b * s)); c.closePath(); c.fillStyle = color; c.fill(); }
export function fit(c, text, x, y, wide, size, color, edge, weight = "") { c.font = `${weight} ${size}px ${FONT}`; const w = c.measureText(text).width; if (w > wide) { size *= wide / w; c.font = `${weight} ${size}px ${FONT}`; } c.textAlign = "center"; c.textBaseline = "middle"; c.lineJoin = "round"; if (edge) { c.strokeStyle = edge; c.lineWidth = size * .22; c.strokeText(text, x, y); } c.fillStyle = color; c.fillText(text, x, y); return size; }
export function sign(w, h, draw, o = {}) { const t = paint(Math.round(w * (o.res || 128)), Math.round(h * (o.res || 128)), draw), m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), o.lit ? new THREE.MeshBasicMaterial({map: t, transparent: !!o.clear, toneMapped: false}) : new THREE.MeshStandardMaterial({map: t, roughness: .7, transparent: !!o.clear})); m.receiveShadow = !o.lit; return m; }
export const glow = (color, size, k = 1) => { const m = new THREE.Sprite(new THREE.SpriteMaterial({map: glow.map ||= paint(128, 128, (c, w) => { const g = c.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, "rgba(255,255,255,1)"); g.addColorStop(.35, "rgba(255,255,255,.42)"); g.addColorStop(1, "rgba(255,255,255,0)"); c.fillStyle = g; c.fillRect(0, 0, w, w); }), color, opacity: k, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false})); m.scale.setScalar(size); return m; };

export class Stage {
  constructor(job) { Object.assign(this, job); const {w, h} = job, r = this.r = new THREE.WebGLRenderer({antialias: true, preserveDrawingBuffer: true, powerPreference: "high-performance"}); r.setPixelRatio(1); r.setSize(w, h, false); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.toneMapping = THREE.NeutralToneMapping; r.localClippingEnabled = true; r.autoClear = false; document.body.append(r.domElement);
    this.cam = new THREE.PerspectiveCamera(40, w / h, .1, 400); this.env = new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment(), .04).texture;
    const c = this.over = document.createElement("canvas"); c.width = w; c.height = h; this.ink = c.getContext("2d"); this.tex = new THREE.CanvasTexture(c); this.tex.colorSpace = THREE.SRGBColorSpace; this.tex.generateMipmaps = false; this.tex.minFilter = THREE.LinearFilter;
    this.top = new THREE.Scene(); this.top.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.MeshBasicMaterial({map: this.tex, transparent: true, depthTest: false, toneMapped: false, premultipliedAlpha: false}))); this.flat = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); this.sounds = []; this.px = new Uint8Array(w * h * 4); }
  line(n) { const l = this.lines.find(l => l.name === n); if (!l) throw Error("no line " + n); return l; }
  // when a word of a line starts (or ends)
  word(line, word, end) { const k = s => s.toLowerCase().replace(/[^a-z0-9]/g, ""), f = this.words.find(x => x.line === line && k(x.w) === k(word)); if (!f) throw Error(`line ${line} has no word ${word}`); return end ? f.end : f.start; }
  mouth(t, who) { const l = this.lines.find(l => t >= l.start && t < l.end); return l && l.who === who ? (this.env30[Math.floor(t * 30)] || 0) : 0; }
  scene(sky, o = {}) { const s = new THREE.Scene(); s.background = Array.isArray(sky) ? paint(8, 512, (c, w, h) => { const g = c.createLinearGradient(0, 0, 0, h); sky.forEach((q, i) => g.addColorStop(i / (sky.length - 1), q)); c.fillStyle = g; c.fillRect(0, 0, w, h); }) : new THREE.Color(sky); s.environment = this.env; s.environmentIntensity = o.env ?? .35;
    if (o.fog) s.fog = new THREE.Fog(o.fog[0], o.fog[1], o.fog[2]); s.add(new THREE.HemisphereLight(o.up || "#dff1ff", o.down || "#b9a98c", o.fill ?? 1.35)); const l = s.sun = new THREE.DirectionalLight(o.sun || "#fff1d6", o.power ?? 2.6); l.position.set(...(o.from || [14, 26, 18])); l.castShadow = true; l.shadow.mapSize.set(2048, 2048); l.shadow.radius = 3; l.shadow.bias = -.0004; l.shadow.normalBias = .04; const c = l.shadow.camera, R = o.reach || 22; c.left = c.bottom = -R; c.right = c.top = R; c.near = 1; c.far = 120; l.userData.from = o.from || [14, 26, 18]; s.add(l, l.target); return s; }
  draw(t) { const {r, cam, w, h, ink} = this, i = Math.max(0, this.film.shots.findLastIndex(s => t >= s.from - 1e-4)), s = this.film.shots[i], u = t - s.from, k = clamp(u / (s.to - s.from)); ink.setTransform(1, 0, 0, 1, 0, 0); ink.clearRect(0, 0, w, h); ink.setTransform(w / 1080, 0, 0, w / 1080, 0, 0); ink.globalAlpha = 1;
    const v = s.draw(t, k, u) || {}, sh = v.shake || 0; cam.fov = v.fov || 40; cam.near = v.near || .1; cam.position.set(...v.pos); cam.position.x += sh * wob(t * 9, 1) + .03 * wob(t * .6, 3); cam.position.y += sh * wob(t * 9, 7) + .03 * wob(t * .6, 9); cam.up.set(Math.sin(v.roll || 0), Math.cos(v.roll || 0), 0); cam.lookAt(...v.to); cam.updateProjectionMatrix();
    const S = s.scene, sun = S.sun; if (sun) { const q = v.focus || v.to; sun.target.position.set(...q); sun.position.set(q[0] + sun.userData.from[0], q[1] + sun.userData.from[1], q[2] + sun.userData.from[2]); }
    r.clear(); r.render(S, cam); if (s.over) s.over(ink, t, k, u); this.film.over(ink, t); this.tex.needsUpdate = true; r.clearDepth(); r.render(this.top, this.flat);
    const g = r.getContext(); g.readPixels(0, 0, w, h, g.RGBA, g.UNSIGNED_BYTE, this.px); return this.px; }
  sfx(t, name, db = 0, o = {}) { this.sounds.push([+t.toFixed(3), name, db, o]); }
}
export async function run() {
  const job = await (await fetch("/job")).json(), S = new Stage(job); S.film = await (await import("/web/film.js")).default(S); const a = S.film.shots; a.forEach((s, i) => { s.to = i + 1 < a.length ? a[i + 1].from : S.total; if (s.to <= s.from) throw Error(`shot ${s.name} at ${s.from} has no length`); });
  const g = S.r.getContext(), q = g.getExtension("WEBGL_debug_renderer_info"); await fetch("/ready", {method: "POST", body: JSON.stringify({gpu: q ? g.getParameter(q.UNMASKED_RENDERER_WEBGL) : "?", sounds: S.sounds, shots: a.map(s => [s.name, s.from, s.to])})});
  let sending = Promise.resolve(); for (const f of job.frames) { const p = S.draw(f / job.fps).slice(); await sending; sending = fetch("/frame/" + f, {method: "POST", body: p}); } await sending; await fetch("/done", {method: "POST"});
}
