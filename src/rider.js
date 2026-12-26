// Rider pemain: satu badan berkulit dengan tulang. Setiap tulang diletak terus dalam ruang kumpulan (tiada induk), jadi pose dikira sekali jalan.
import * as THREE from 'three';
import { tampal } from './bahan.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Q = () => new THREE.Quaternion(), E = (x, y = 0, z = 0) => Q().setFromEuler(new THREE.Euler(x, y, z, 'YXZ'));
/** putaran daripada dua arah: a = arah utama, b = arah kedua */
const m1 = new THREE.Matrix4(), dasar = (a, b) => { const x = a.clone().normalize(), z = V().crossVectors(x, b).normalize(), y = V().crossVectors(z, x); return Q().setFromRotationMatrix(m1.makeBasis(x, y, z)); };
const putar = (a0, b0, a1, b1) => dasar(a1, b1).multiply(dasar(a0, b0).invert());
export const JARI = { arah: V(-.4251, -.4782, -.7685), tapak: V(.7493, -.6622, -.0024) }; // tangan kiri semasa rehat: arah buku jari, arah tapak tangan
// kain: kedutan ikut badan (bukan ikut dunia), tenunan halus, warna luntur dan habuk
export const KAIN = { kunci: 'kain', vkepala: `varying vec3 vR;`, vbadan: `vR=position;`,
  kepala: `varying vec3 vR; float kedut(vec3 p){ vec2 q=vec2(p.x+p.z*.8,p.y); float a=texture2D(uBising,q*vec2(1.1,1.9)+.13).r,b=texture2D(uBising,q.yx*vec2(2.6,1.4)+.37).g,c=texture2D(uBising,q*vec2(3.1,5.7)).r; return a*.60+b*.28+c*.12; }
    vec3 benjol(vec3 n,float h,float k){ vec3 P=-vViewPosition,sx=dFdx(P),sy=dFdy(P),r1=cross(sy,n),r2=cross(n,sx); float d=dot(sx,r1); vec3 g=sign(d)*(dFdx(h)*r1+dFdy(h)*r2)*k; return normalize(abs(d)*n-g); }`,
  warna: `float kD=kedut(vR); { float t=texture2D(uBising,vec2(vR.x+vR.z,vR.y)*19.).b; diffuseColor.rgb*=(.66+.62*kD)*(.90+.20*t); float l=dot(diffuseColor.rgb,vec3(.3,.6,.1)); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(l)*vec3(1.05,1.,.93),.16); }`,
  normal: `normal=benjol(normal,kD,.055);`, kasar: `roughnessFactor=mix(roughnessFactor,min(1.,roughnessFactor+.18),step(.4,roughnessFactor));` };
/** salinan kerangka penuh: jejaring kongsi geometri, tulang sendiri */
export function klonRangka(asal) { const peta = new Map(), b = asal.clone(true), jalan = (x, y) => { peta.set(x, y); x.children.forEach((c, i) => jalan(c, y.children[i])); }; jalan(asal, b); asal.traverse(o => { if (!o.isSkinnedMesh) return; const q = peta.get(o); q.skeleton = o.skeleton.clone(); q.bindMatrix.copy(o.bindMatrix); q.skeleton.bones = o.skeleton.bones.map(t => peta.get(t)); q.bind(q.skeleton, q.bindMatrix); }); return b; }
const LOGO = {};
export class RiderManusia {
  constructor(gltf) {
    this.g = new THREE.Group(); this.m = {}; this.t = {}; this.r = {}; const B = {}; gltf.scene.updateMatrixWorld(true);
    gltf.scene.traverse(o => { const n = o.name.replace(/_\d+$/, ''); if (o.isBone) { this.t[n] = o; this.r[n] = o.position.clone(); } else if (o.isMesh) { const k = o.parent.isGroup && o.parent.name && !/rangka|scene/i.test(o.parent.name) ? o.parent.name.replace(/_\d+$/, '') : n, lg = k === 'lengan' || k === 'lengan_t', id = o.material.name + (lg && /^baju/.test(o.material.name) ? '_lengan' : ''); o.material = this.m[id] ||= tampal(Object.assign(o.material.clone(), { envMapIntensity: /^(baju|seluar)/.test(o.material.name) ? .35 : .7, vertexColors: true }), /^(baju|seluar)/.test(o.material.name) ? KAIN : { kunci: 'org' }); const ge = o.geometry; if (!ge.attributes.color) ge.setAttribute('color', new THREE.BufferAttribute(new Float32Array(ge.attributes.position.count * 3).fill(1), 3)); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; (B[k] ||= []).push(o); } });
    this.g.add(gltf.scene); this.B = B; const kumpul = (...n) => { const l = n.flatMap(k => B[k] || []); return { set visible(v) { l.forEach(o => o.visible = v); }, get visible() { return !!l[0]?.visible; } }; };
    this.kepala = kumpul('kepala', 'mata'); this.topi = kumpul('topi', 'visor'); this.badan = kumpul('badan', 'logo'); this.lp = kumpul('lengan'); this.lt = kumpul('lengan_t', 'tangan_k'); this.lt.visible = false;
    const v = this.m.visor; if (v) { v.transparent = true; v.opacity = .42; v.depthWrite = false; v.envMapIntensity = 1.4; v.side = THREE.DoubleSide; } B.visor?.forEach(o => o.castShadow = false);
    const r = this.r; this.pj = [['paha', 'betis', 'kaki'], ['lengan', 'hasta', 'tangan']].map(l => [r[l[1] + '_L'].distanceTo(r[l[0] + '_L']), r[l[2] + '_L'].distanceTo(r[l[1] + '_L'])]);
  }
  logo(p) { const siap = LOGO[p.id]; if (siap) { this.m.logo.map = siap; this.m.logo.needsUpdate = true; return; } const c = document.createElement('canvas'); c.width = 256; c.height = 112; const x = c.getContext('2d'); x.fillStyle = p.warna; x.fillRect(0, 0, 256, 112); x.fillStyle = '#fff'; x.font = '900 70px Rubik, Arial, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(p.nama, 128, 60, 236); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.flipY = false; if (document.fonts.check('900 70px Rubik')) LOGO[p.id] = t; this.m.logo.map = t; this.m.logo.needsUpdate = true; }
  pakai(p, gaya, hujan) {
    const m = this.m, w = new THREE.Color(p.warna), C = (k, c, r) => { m[k].color.set(c); if (r) m[k].roughness = r; }, pendek = gaya === 'tshirt' && !hujan, rompi = gaya === 'rompi' && !hujan; if (this.pl !== p.id) { this.pl = p.id; this.logo(p); }
    const b = hujan ? w.clone().lerp(new THREE.Color(0xfff2b0), .38) : w; C('baju', b, hujan ? .2 : pendek ? .85 : .66); C('baju_lengan', rompi ? '#15171b' : b, hujan ? .2 : .72); C('baju_gelap', rompi ? '#c9d62f' : hujan ? b : pendek ? p.gelap : '#101114', hujan ? .2 : .75); C('baju_gelap_lengan', hujan ? b : '#101114', hujan ? .2 : .75); C('jalur', rompi ? '#eef2f3' : pendek ? w : '#cfd4d6', pendek ? .85 : .3); m.jalur.metalness = pendek ? 0 : .2; C('zip', pendek ? w : '#767a80'); m.zip.metalness = pendek ? 0 : .8; C('seluar', hujan ? p.gelap : '#1a2030', hujan ? .22 : .88); m.helmet.color.copy(w).lerp(new THREE.Color(0xffffff), .06); this.lp.visible = !pendek; this.lt.visible = pendek;
  }
  dua(a, b, c, A, C, pj, kutub, n0) { // sendi dua tulang: paha-betis, lengan-hasta
    const r = this.r, T = this.t, d = V().subVectors(C, A), l = Math.min(d.length(), (pj[0] + pj[1]) * .995), x = (pj[0] ** 2 - pj[1] ** 2 + l * l) / (2 * l), h = Math.sqrt(Math.max(0, pj[0] ** 2 - x * x)); d.normalize(); const k = kutub.clone().addScaledVector(d, -kutub.dot(d)).normalize(), S = A.clone().addScaledVector(d, x).addScaledVector(k, h), H = A.clone().addScaledVector(d, l), n1 = V().crossVectors(d, k).negate(), u0 = V().subVectors(r[b], r[a]), f0 = V().subVectors(r[c], r[b]), u1 = V().subVectors(S, A), f1 = V().subVectors(H, S); T[a].position.copy(A); T[a].quaternion.copy(putar(u0, n0, u1, n1)); T[b].position.copy(S); T[b].quaternion.copy(putar(f0, n0, f1, n1)); T[c].position.copy(H); return f1.normalize();
  }
  /** o: { H, cond, toleh, tunduk, goyang, tangan:[{p,a,t}], kaki:[{p,q,k}] } semua dalam ruang kumpulan. tangan.p = tengah genggaman, a = arah jari, t = arah tapak */
  pose(o) {
    const r = this.r, T = this.t, g = o.goyang || 0, let1 = (n, p, q, d) => { T[n].position.copy(d ? V().subVectors(r[n], r[d]).applyQuaternion(T[d].quaternion).add(T[d].position) : p); T[n].quaternion.copy(q); }, c = o.cond;
    let1('pinggul', o.H, E(.10 - c * .55, 0, g * .4)); let1('perut', 0, E(.02 - c * .95, 0, g * .7), 'pinggul'); let1('dada', 0, E(-.09 - c * 1.12, o.toleh * .12, g), 'perut'); let1('leher', 0, E(-.05 - c * .75, o.toleh * .45, g * .7), 'dada'); let1('kepala', 0, E((o.tunduk || 0) - c * .12, o.toleh, g * .4), 'leher');
    for (let i = 0; i < 2; i++) {
      const s = i ? 1 : -1, S = i ? '_R' : '_L', cer = v => V(-v.x * s, v.y, v.z), a0 = cer(JARI.arah), t0 = cer(JARI.tapak), h = o.tangan[i], bahu = V().subVectors(r['lengan' + S], r.dada).applyQuaternion(T.dada.quaternion).add(T.dada.position), n0 = V().crossVectors(V().subVectors(r['hasta' + S], r['lengan' + S]), V().subVectors(r['tangan' + S], r['hasta' + S])).normalize();
      const qh = putar(a0, t0, h.a, h.t), perg = h.p.clone().sub(a0.clone().multiplyScalar(.083).addScaledVector(t0, .030).applyQuaternion(qh)); const f = this.dua('lengan' + S, 'hasta' + S, 'tangan' + S, bahu, perg, this.pj[1], h.k || V(s * .75, -.85, .45), n0); T['tangan' + S].quaternion.copy(qh);
      const he = T['hasta' + S].quaternion, rl = qh.clone().multiply(he.clone().invert()), d = rl.x * f.x + rl.y * f.y + rl.z * f.z, pw = new THREE.Quaternion(f.x * d, f.y * d, f.z * d, rl.w); if (pw.w < 0) pw.set(-pw.x, -pw.y, -pw.z, -pw.w); pw.normalize(); T['pusing' + S].position.copy(T['hasta' + S].position); T['pusing' + S].quaternion.copy(Q().slerp(pw, .6).multiply(he));
      const k = o.kaki[i], P = V().subVectors(r['paha' + S], r.pinggul).applyQuaternion(T.pinggul.quaternion).add(T.pinggul.position); this.dua('paha' + S, 'betis' + S, 'kaki' + S, P, k.p, this.pj[0], k.k || V(s * .3, .3, -1), V(-1, 0, 0)); T['kaki' + S].quaternion.copy(k.q);
    }
  }
}
/** campur dua pose */
export function campur(A, B, t) {
  if (t <= 0) return A; if (t >= 1) return B; const v = (a, b) => a.clone().lerp(b, t), n = (a, b) => a + (b - a) * t;
  return { pos: v(A.pos, B.pos), quat: A.quat.clone().slerp(B.quat, t), H: v(A.H, B.H), cond: n(A.cond, B.cond), toleh: n(A.toleh, B.toleh), tunduk: n(A.tunduk, B.tunduk), goyang: n(A.goyang, B.goyang), tangan: A.tangan.map((h, i) => ({ p: v(h.p, B.tangan[i].p), a: v(h.a, B.tangan[i].a), t: v(h.t, B.tangan[i].t), k: v(h.k, B.tangan[i].k) })), kaki: A.kaki.map((k, i) => ({ p: v(k.p, B.kaki[i].p), q: k.q.clone().slerp(B.kaki[i].q, t), k: v(k.k, B.kaki[i].k) })) };
}
export { V, E };
