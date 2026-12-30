// The people (and one blob). Our own blocky figures: big soft heads, painted faces.
import {THREE, box, cyl, ball, torus, group, mat, paint, crest, fit, sign, clamp, rng, wob, striped, lerp} from "/web/engine.js";
const made = new Map(), TA = Math.PI * 2;
export const RED = "#e01b2c", GOO = "#e6bf4a";
const FACES = { happy: ["dot", "", "smile"], grin: ["dot", "", "grin"], joy: ["arc", "high", "open"], smug: ["half", "one", "smirk"], sad: ["dot", "sad", "frown"], cry: ["big", "sad", "wail"], shock: ["wide", "high", "o"], dead: ["half", "flat", "flat"], angry: ["dot", "mad", "teeth"],
  star: ["star", "high", "grin"], pray: ["shut", "sad", "wobble"], cool: ["shades", "", "smirk"], rizz: ["half", "one", "smirk"], flat: ["dot", "flat", "flat"], mew: ["half", "mad", "none"], blink: ["shut", "", "smile"], scream: ["shut", "mad", "wail"], awe: ["big", "high", "o"] };
export function faceMap(name, talk = 0, blink = false, col = "#15131a") { const key = name + talk + blink + col; if (made.has(key)) return made.get(key); let [eye, brow, mouth] = FACES[name]; if (blink && /dot|wide|half|big/.test(eye)) eye = "shut"; if (talk && !/wail/.test(mouth)) mouth = "talk" + talk;
  const t = paint(320, 288, c => { c.lineCap = c.lineJoin = "round"; c.strokeStyle = c.fillStyle = col; const L = 92, R = 228, Y = 112, oval = (x, y, a, b) => { c.beginPath(); c.ellipse(x, y, a, b, 0, 0, TA); c.fill(); };
    for (const x of [L, R]) { const s = x === L ? -1 : 1; c.fillStyle = c.strokeStyle = col; c.lineWidth = 13;
      if (eye === "dot") { oval(x, Y, 22, 33); c.fillStyle = "#fff"; oval(x + 7, Y - 13, 8, 10); }
      if (eye === "big") { oval(x, Y, 34, 42); c.fillStyle = "#fff"; oval(x + 10, Y - 16, 13, 15); oval(x - 10, Y + 14, 8, 9); }
      if (eye === "wide") { c.fillStyle = "#fff"; oval(x, Y, 40, 44); c.lineWidth = 7; c.stroke(); c.fillStyle = col; oval(x, Y + 2, 12, 14); }
      if (eye === "half") { oval(x, Y + 4, 25, 30); c.fillStyle = "#fff"; oval(x + 7, Y + 6, 7, 8); c.globalCompositeOperation = "destination-out"; c.fillRect(x - 40, Y - 45, 80, 42); c.globalCompositeOperation = "source-over"; c.strokeStyle = col; c.beginPath(); c.moveTo(x - 31, Y - 3); c.lineTo(x + 31, Y - 3); c.stroke(); }
      if (eye === "arc") { c.lineWidth = 15; c.beginPath(); c.arc(x, Y + 16, 28, Math.PI * 1.12, Math.PI * 1.88); c.stroke(); }
      if (eye === "shut") { c.beginPath(); c.arc(x, Y - 8, 28, Math.PI * .15, Math.PI * .85); c.stroke(); }
      if (eye === "star") { c.fillStyle = "#ffc400"; c.beginPath(); for (let i = 0; i < 10; i++) { const r = i % 2 ? 19 : 44, a = i * Math.PI / 5 - Math.PI / 2; c.lineTo(x + r * Math.cos(a), Y + r * Math.sin(a)); } c.closePath(); c.fill(); c.lineWidth = 6; c.stroke(); }
      if (brow && eye !== "shades") { c.lineWidth = 14; const y = Y - 58, q = {high: [-14, -14], sad: [8, -14], mad: [-12, 12], flat: [2, 2], one: s < 0 ? [2, 2] : [-22, -14]}[brow]; if (q) { c.beginPath(); c.moveTo(x + s * 32, y + q[0]); c.lineTo(x - s * 24, y + q[1]); c.stroke(); } } }
    if (eye === "shades") { c.fillStyle = "#0b0b10"; c.beginPath(); c.roundRect(34, 78, 112, 66, [8, 8, 34, 34]); c.roundRect(174, 78, 112, 66, [8, 8, 34, 34]); c.fill(); c.fillRect(20, 78, 280, 15); c.fillStyle = "#ffffff70"; c.save(); c.transform(1, 0, -.5, 1, 0, 0); c.fillRect(118, 90, 14, 40); c.fillRect(258, 90, 14, 40); c.restore(); }
    c.strokeStyle = c.fillStyle = col; c.lineWidth = 13; const X = 160, V = 210;
    const hole = (a, b, y = V) => { c.fillStyle = "#5a1020"; c.beginPath(); c.ellipse(X, y, a, b, 0, 0, TA); c.fill(); c.lineWidth = 9; c.stroke(); c.save(); c.clip(); c.fillStyle = "#ff7d8c"; c.beginPath(); c.ellipse(X, y + b * .85, a * .8, b * .6, 0, 0, TA); c.fill(); c.restore(); };
    if (mouth === "smile") { c.beginPath(); c.arc(X, V - 34, 46, Math.PI * .18, Math.PI * .82); c.stroke(); } if (mouth === "frown") { c.beginPath(); c.arc(X, V + 42, 42, Math.PI * 1.2, Math.PI * 1.8); c.stroke(); } if (mouth === "flat") { c.beginPath(); c.moveTo(X - 38, V); c.lineTo(X + 38, V); c.stroke(); }
    if (mouth === "smirk") { c.beginPath(); c.moveTo(X - 34, V + 4); c.quadraticCurveTo(X + 20, V + 16, X + 46, V - 20); c.stroke(); } if (mouth === "wobble") { c.beginPath(); for (let i = 0; i <= 24; i++) c.lineTo(X - 42 + i * 3.5, V + 7 * Math.sin(i * 1.05)); c.stroke(); }
    if (mouth === "grin" || mouth === "open") { c.beginPath(); c.moveTo(X - 56, V - 22); c.lineTo(X + 56, V - 22); c.quadraticCurveTo(X + 50, V + 42, X, V + 42); c.quadraticCurveTo(X - 50, V + 42, X - 56, V - 22); c.closePath(); c.fillStyle = mouth === "grin" ? "#fff" : "#5a1020"; c.fill(); if (mouth === "open") { c.save(); c.clip(); c.fillStyle = "#ff7d8c"; oval(X, V + 40, 40, 24); c.fillStyle = "#fff"; c.fillRect(X - 60, V - 24, 120, 16); c.restore(); } c.lineWidth = 9; c.stroke(); }
    if (mouth === "teeth") { c.fillStyle = "#fff"; c.beginPath(); c.roundRect(X - 52, V - 20, 104, 44, 14); c.fill(); c.lineWidth = 9; c.stroke(); c.lineWidth = 5; for (let i = -1; i < 2; i++) { c.beginPath(); c.moveTo(X + i * 26, V - 18); c.lineTo(X + i * 26, V + 22); c.stroke(); } c.beginPath(); c.moveTo(X - 50, V + 2); c.lineTo(X + 50, V + 2); c.stroke(); }
    if (mouth === "o") hole(20, 27); if (mouth === "wail") hole(56, 46, V + 6); if (mouth === "talk1") hole(30, 11); if (mouth === "talk2") hole(34, 22); if (mouth === "talk3") hole(38, 34); });
  made.set(key, t); return t; }
const facePlane = (w, h) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({transparent: true, map: faceMap("happy"), toneMapped: false, polygonOffset: true, polygonOffsetFactor: -2})); m.renderOrder = 2; return m; };

const HAIR = {
  none: () => null,
  mess: c => group(box(1.86, .5, 1.72, c, 0, .82, -.04, .2), box(1.84, 1.0, .5, c, 0, .3, -.72, .18), ...[[-.6, 1.08, .5, .5], [-.1, 1.16, .55, -.3], [.45, 1.1, .5, .4], [-.35, 1.2, -.1, -.6], [.35, 1.2, -.3, .7]].map(([x, y, z, r]) => { const b = box(.62, .42, .62, c, x, y, z, .14); b.rotation.set(.3, r, r * .7); return b; }), box(.42, .5, .3, c, -.55, .58, .74, .12), box(.5, .4, .3, c, .1, .66, .76, .12)),
  swoosh: c => { const top = box(1.7, .8, 1.5, c, 0, 1.1, .12, .3), tip = box(1.5, .62, .8, c, 0, 1.36, .62, .28); top.rotation.x = -.16; tip.rotation.x = -.5; return group(top, tip, box(1.86, .7, 1.4, c, 0, .62, -.22, .2), box(1.84, 1, .5, c, 0, .3, -.72, .18)); },
  bun: c => group(box(1.88, .56, 1.74, c, 0, .78, -.05, .24), box(1.86, 1.1, .5, c, 0, .26, -.7, .2), ball(.52, c, 0, 1.36, -.35)),
  bob: c => group(box(1.94, .55, 1.76, c, 0, .8, -.02, .24), box(1.94, 1.6, .6, c, 0, .02, -.66, .22), box(.34, 1.5, 1.2, c, -.88, .02, -.2, .14), box(.34, 1.5, 1.2, c, .88, .02, -.2, .14), box(1.5, .34, .3, c, 0, .62, .76, .12)),
  short: c => group(box(1.84, .46, 1.7, c, 0, .84, -.05, .2), box(1.84, .8, .5, c, 0, .4, -.72, .18)),
  spike: c => group(box(1.84, .4, 1.7, c, 0, .8, -.05, .18), ...[-.6, -.2, .2, .6].flatMap(x => [.4, -.2].map(z => { const m = cyl(.02, .26, .75, c, x, 1.25, z, 6); m.rotation.z = -x * .5; return m; }))),
  tophat: c => group(cyl(1.35, 1.35, .14, "#1b1b22", 0, .82, 0), cyl(.9, .95, 1.25, "#1b1b22", 0, 1.45, 0), cyl(.97, .97, .26, RED, 0, 1.02, 0), box(1.84, .7, .5, c, 0, .4, -.72, .18)),
  toque: c => group(box(1.9, .8, 1.78, c, 0, .82, -.02, .34), box(1.98, .36, 1.86, "#f5f5f5", 0, .56, -.02, .14), ball(.32, "#f5f5f5", 0, 1.42, 0)),
  hood: c => group(box(2.1, 1.0, 1.9, c, 0, .75, -.12, .4), box(2.1, 1.8, .7, c, 0, 0, -.7, .3), box(.34, 1.7, 1.5, c, -.94, 0, -.1, .15), box(.34, 1.7, 1.5, c, .94, 0, -.1, .15)),
  chef: c => group(cyl(.92, .88, .6, "#fff", 0, .95, 0), ball(.62, "#fff", -.45, 1.5, .1), ball(.62, "#fff", .45, 1.5, .1), ball(.66, "#fff", 0, 1.65, -.2)) };

export class Guy {
  constructor(o) { this.o = o; const {skin = "#f2b88f", shirt = "#3aa0ff", pants = "#31405e", shoes = "#22222a", hair = "short", tone = "#4a2c1c", sleeve = shirt, print} = o; this.seed = o.seed || 0;
    this.g = new THREE.Group(); this.hips = group(); this.hips.position.y = 1.55; this.g.add(this.hips); this.torso = box(1.75, 1.75, 1.0, o.shirtMat || shirt, 0, .88, 0, .16); this.hips.add(this.torso);
    if (print) { const s = sign(1.45, 1.3, print, {clear: true, res: 160}); s.position.set(0, .98, .512); this.hips.add(s); }
    const limb = (w, h, top, end, eh) => group(box(w, h, w, top, 0, -h / 2 + .12, 0, .13), box(w + .03, eh, w + .03, end, 0, -h + .12 + eh / 2 - .02, 0, .13));
    this.L = limb(.68, 1.62, sleeve, skin, .44); this.L.position.set(-1.23, 1.6, 0); this.R = limb(.68, 1.62, sleeve, skin, .44); this.R.position.set(1.23, 1.6, 0); this.lL = limb(.8, 1.62, pants, shoes, .4); this.lL.position.set(-.45, 0, 0); this.lR = limb(.8, 1.62, pants, shoes, .4); this.lR.position.set(.45, 0, 0);
    this.neck = new THREE.Group(); this.neck.position.y = 1.78; this.head = group(box(1.75, 1.55, 1.55, o.skinMat || skin, 0, .05, 0, .42)); this.head.position.y = .76; this.neck.add(this.head); this.face = facePlane(1.62, 1.46); this.face.position.set(0, -.02, .79); this.head.add(this.face); const hr = HAIR[hair](tone); if (hr) this.head.add(hr); this.hair = hr; this.hips.add(this.L, this.R, this.lL, this.lR, this.neck);
    this.hL = new THREE.Group(); this.hL.position.y = -1.5; this.L.add(this.hL); this.hR = new THREE.Group(); this.hR.position.y = -1.5; this.R.add(this.hR); if (o.beard) this.head.add(box(1.6, .5, .3, o.beard, 0, -.62, .7, .14)); if (o.chain) { const q = torus(.52, .07, mat("#ffcb2e", {metalness: .9, roughness: .25}), 0, 1.5, .42); q.rotation.x = -.35; this.hips.add(q); this.chain = q; } if (o.trim) for (const l of [this.lL, this.lR]) l.add(box(.86, .13, .86, '#ffffff', 0, -1.43, 0, .04), box(.5, .16, .08, '#ffcb2e', 0, -1.22, .42, .03));
    if (o.glasses) for (const x of [-.36, .36]) this.head.add(torus(.27, .045, "#2b2b33", x, .1, .84)); }
  // L and R are the arms: [how far forward and up, how far out to the side]
  pose(t, p = {}) { const {at = [0, 0, 0], ry = 0, L = [0, .08], R = [0, .08], legs = [0, 0], head = [0, 0, 0], lean = 0, tilt = 0, face = "happy", talk = 0, sq = 0, s = 1, breathe = 1, still} = p, q = this.seed; this.g.position.set(...at); this.g.rotation.set(0, ry, tilt); const b = 1 + sq + breathe * .008 * Math.sin(t * 3 + q); this.g.scale.set(s * (2 - b) ** .5, s * b, s * (2 - b) ** .5);
    this.hips.rotation.x = lean; this.L.rotation.set(-L[0], 0, -L[1]); this.R.rotation.set(-R[0], 0, R[1]); this.hL.quaternion.copy(this.L.quaternion).invert(); this.hR.quaternion.copy(this.R.quaternion).invert(); this.lL.rotation.x = -legs[0] - lean; this.lR.rotation.x = -legs[1] - lean; this.head.rotation.set(head[0] + .02 * Math.sin(t * 2 + q), head[1], head[2] || 0);
    const blink = !still && (t * .37 + q * .619) % 1 < .045, m = talk > .75 ? 3 : talk > .4 ? 2 : talk > .12 ? 1 : 0; this.face.material.map = faceMap(face, m, blink); return this; }
  give(hand, thing, x = 0, y = 0, z = 0) { (hand === "L" ? this.hL : this.hR).add(thing); thing.position.set(x, y, z); return thing; }
  empty() { this.hL.clear(); this.hR.clear(); return this; }
}
export const walk = (t, sp = 9, a = .75) => { const s = Math.sin(t * sp); return {L: [s * a, .08], R: [-s * a, .08], legs: [-s * a, s * a], sq: .03 * Math.abs(Math.cos(t * sp)) - .015}; };
export const cheer = (t, q = 0) => { const s = Math.abs(Math.sin(t * 7 + q)); return {hop: s * .55, L: [2.75 + .25 * Math.sin(t * 13 + q), .35], R: [2.75 - .25 * Math.sin(t * 13 + q), .35], sq: s * .05 - .02}; };

const tee = c => (x, w, h) => { crest(x, w / 2, h * .46, h * .36, c); };
export const words = (a, col = "#fff", b) => (c, w, h) => { fit(c, a, w / 2, b ? h * .34 : h * .5, w * .96, h * .36, col); if (b) fit(c, b, w / 2, h * .7, w * .96, h * .3, col); };
export function people() { const P = {
    me: new Guy({shirt: "#f28a1e", pants: "#4b5a77", hair: "mess", tone: "#5b3620", print: words("0%", "#fff", "INFILL"), seed: 1}),
    brayden: new Guy({shirt: "#ffffff", pants: "#ffffff", shoes: RED, trim: true, hair: "swoosh", tone: "#ffd34d", skin: "#e9ab7c", chain: true, seed: 2, print: words("W", "#e01b2c")}),
    mayor: new Guy({shirt: "#2b3350", pants: "#2b3350", hair: "tophat", tone: "#d8d8de", skin: "#eab190", seed: 3, print: (c, w, h) => { c.fillStyle = "#fff"; c.beginPath(); c.moveTo(w * .34, 0); c.lineTo(w * .66, 0); c.lineTo(w * .5, h * .7); c.fill(); c.fillStyle = RED; c.fillRect(w * .465, h * .04, w * .07, h * .55); }}),
    grandma: new Guy({shirt: "#b58be0", pants: "#7b5aa8", hair: "bun", tone: "#e6e6ec", skin: "#f0c3a2", glasses: true, seed: 4, print: tee("#fff")}),
    dealer: new Guy({shirt: "#2a2a35", pants: "#1c1c25", hair: "hood", tone: "#2a2a35", skin: "#e9ab7c", shoes: RED, trim: true, chain: true, seed: 5}),
    gold: new Guy({shirtMat: mat("#ffc21f", {metalness: .85, roughness: .28}), sleeve: mat("#ffc21f", {metalness: .85, roughness: .28}), pants: mat("#ffc21f", {metalness: .85, roughness: .28}), shoes: mat("#ffc21f", {metalness: .85, roughness: .28}), skin: mat("#ffcf45", {metalness: .8, roughness: .3}), skinMat: mat("#ffcf45", {metalness: .8, roughness: .3}), hair: "short", tone: mat("#ffb300", {metalness: .85, roughness: .3}), seed: 6}) };
  const S = ["#f2b88f", "#8d5a3a", "#c98a5e", "#f5cfae", "#6b4028", "#e0a274"], H = ["bob", "spike", "short", "toque", "mess", "bun", "short", "bob"], C = ["#d33", "#fff", "#2f7ddb", "#fff", "#e24a8d", "#23a36b", "#fff", "#7a4fd0"], T = ["#2a1a12", "#7a3a16", "#1b1b22", RED, "#c9872e", "#111", "#8a5a2c", "#a3341f"], r = rng(5);
  P.town = [...Array(14)].map((_, i) => new Guy({skin: S[(i * 5 + 1) % 6], shirt: C[i % 8], pants: ["#33415f", "#5a4a3a", "#2c2c38", "#6b7a92"][i % 4], hair: H[(i * 3) % 8], tone: H[(i * 3) % 8] === "toque" ? RED : T[(i * 3) % 8], seed: 10 + i * 1.37, print: tee(C[i % 8] === "#fff" ? RED : "#fff"), glasses: i % 5 === 2})); return P; }

// Kevin. Half melted, fully confident.
export class Kevin {
  constructor() { const g = new THREE.SphereGeometry(1, 64, 48), p = g.attributes.position, v = new THREE.Vector3(); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const n = Math.sin(v.x * 4.1 + 1) * Math.sin(v.y * 3.7) * Math.sin(v.z * 4.3 + 2), low = clamp(-v.y); v.multiplyScalar(1 + .13 * n); const drip = low * (.42 + .2 * Math.sin(Math.atan2(v.z, v.x) * 5)); v.x *= 1.12 + drip; v.z *= 1.0 + drip; v.y = Math.max(v.y * 1.02, -.72); p.setXYZ(i, v.x, v.y + .72, v.z); } g.computeVertexNormals();
    this.m = striped(new THREE.MeshStandardMaterial({color: GOO, roughness: .38}), 9); this.body = new THREE.Mesh(g, this.m); this.body.castShadow = this.body.receiveShadow = true; this.g = new THREE.Group(); this.g.add(this.body); this.face = facePlane(1.5, 1.35); this.face.position.set(0, .86, 1.12); this.face.rotation.x = -.06; this.g.add(this.face);
    const r = rng(9); for (let i = 0; i < 9; i++) { const a = r() * TA, k = .25 + r() * .35, q = new THREE.CatmullRomCurve3([[.2, 1.6], [.4, 2.0 + r() * .3], [.9, 2.1 + r() * .3], [1.2, 1.5 + r() * .5]].map(([d, y]) => new THREE.Vector3(Math.cos(a) * d * k * 1.7, y, Math.sin(a) * d * k * 1.7))), h = new THREE.Mesh(new THREE.TubeGeometry(q, 20, .045, 6), this.m); h.castShadow = true; this.g.add(h); }
    this.hat = new Guy({hair: "toque", tone: RED}).hair; this.hat.scale.setScalar(.8); this.hat.position.set(0, 1.12, 0); this.hat.visible = false; this.g.add(this.hat); }
  pose(t, {at = [0, 0, 0], ry = 0, s = 1, face = "smug", talk = 0, sq = 0, hat = false, tilt = 0, still} = {}) { const b = 1 + sq + .03 * Math.sin(t * 4) + talk * .09; this.g.position.set(...at); this.g.rotation.set(0, ry, tilt); this.g.scale.set(s / Math.sqrt(b), s * b, s / Math.sqrt(b)); const m = talk > .7 ? 3 : talk > .35 ? 2 : talk > .1 ? 1 : 0; this.face.material.map = faceMap(face, m, !still && (t * .31) % 1 < .04); this.hat.visible = hat; return this; } }
