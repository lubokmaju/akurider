// Rider pemain lain dalam bandar: licinkan gerakan, model penuh untuk yang dekat, satu jejaring ringan untuk yang jauh.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { K, piawai } from './bahan.js';
import { Pemain } from './pemain.js';
import { MOTOR, PLATFORM, PAKAIAN } from './tetapan.js';
const had = (v, a, b) => Math.max(a, Math.min(b, v)), LEWAT = 170, DEKAT = 55, NAMPAK = 420, MAKS = 7, Z = new THREE.Matrix4().makeScale(0, 0, 0), M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), P3 = new THREE.Vector3(), S1 = new THREE.Vector3(1, 1, 1), W = new THREE.Color();
export const BIT = { brek: 1, hon: 2, tolak: 4, pancit: 8, hujan: 16, jeda: 32 };
export class RiderLain {
  /** o: { G, B, adegan, T, pm, kam, bunyi, model(id), arah(c), bekas } */
  constructor(o) {
    Object.assign(this, o); this.a = new Map(); this.kolam = []; this.maksDekat = { rendah: 1, sederhana: 2, tinggi: 5 }[this.T.id] || 2;
    const b = new THREE.BoxGeometry(.44, .42, .44).toNonIndexed(), n = b.attributes.position.count; b.translate(0, 1.06, .83); b.deleteAttribute('uv'); b.setAttribute('color', new THREE.BufferAttribute(new Float32Array(n * 3).fill(1), 3)); b.setAttribute('jns', new THREE.BufferAttribute(new Float32Array(n).fill(2), 1));
    const mat = piawai({ vertexColors: true, roughness: .55 }, { kunci: 'ramai', vkepala: `attribute vec3 cat; attribute vec3 baj; attribute float lamp; attribute float jns; varying vec3 vCat; varying vec3 vBaj; varying float vL; varying float vJ;`, vbadan: `vCat=cat; vBaj=baj; vL=lamp; vJ=jns;`, kepala: `varying vec3 vCat; varying vec3 vBaj; varying float vL; varying float vJ;`, warna: `if(vJ>.5&&vJ<1.5) diffuseColor.rgb=vCat; if(vJ>1.5&&vJ<2.5) diffuseColor.rgb=vBaj;`, pancar: `if(vJ>2.5&&vJ<3.5) totalEmissiveRadiance+=vec3(1.,.95,.84)*(.2+uMalam*5.); if(vJ>3.5) totalEmissiveRadiance+=vec3(1.,.03,.02)*(.05+uMalam*1.2+vL*3.);` });
    const im = this.im = new THREE.InstancedMesh(mergeGeometries([this.G.motorRingan, b]), mat, MAKS), at = (k, s) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(MAKS * s), s); im.geometry.setAttribute(k, a); return a; }; this.cat = at('cat', 3); this.baj = at('baj', 3); this.lamp = at('lamp', 1); im.castShadow = true; im.frustumCulled = false; im.visible = false; for (let i = 0; i < MAKS; i++) im.setMatrixAt(i, Z); this.adegan.add(im);
    const by = this.by = new THREE.InstancedMesh(im.geometry, new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false }), MAKS); by.castShadow = true; by.frustumCulled = false; by.visible = false; this.adegan.add(by); // bayang rider dekat: satu jejaring ringan ganti puluhan bahagian
  }
  tambah(k) { if (this.a.has(k.sid)) return; const e = document.createElement('p'), t = document.createElement('b'), n = document.createElement('span'); e.hidden = t.hidden = true; e.append(t, n); this.bekas.append(e); this.a.set(k.sid, { k, e, t, n, buf: [], info: { pf: PLATFORM[0], gaya: PAKAIAN[0].id, M: MOTOR[0], wm: 0 }, versi: 0, x: 0, y: 0, z: 0, h: 0, v: 0, lean: 0, st: 0, pit: 0, bit: 0, jt: 0, nampak: false, jauh: 1e9 }); }
  buang(k) { const r = this.a.get(k.sid); if (!r) return; if (r.P) this.lepas(r); r.e.remove(); this.a.delete(k.sid); }
  info(k, m) { const r = this.a.get(k.sid); if (!r) return; const M = MOTOR.find(x => x.id === m.mt) || MOTOR[0]; r.info = { pf: PLATFORM.find(x => x.id === m.pf) || PLATFORM[0], gaya: PAKAIAN.find(x => x.id === m.gy)?.id || PAKAIAN[0].id, M, wm: had(m.wm | 0, 0, M.warna.length - 1) }; r.versi++; }
  /** f: masa, x, y, z, hala, laju, condong, stereng, bit, jatuh(tanda = sisi) */
  gerak(k, f) {
    const r = this.a.get(k.sid); if (!r) return; const kini = performance.now(), t = f[0], beza = kini - t, l = r.buf.at(-1); if (r.beza === undefined || Math.abs(beza - r.beza) > 3000) { r.beza = beza; r.buf.length = 0; } else { if (l && t <= l.t) return; r.beza = beza < r.beza ? beza : r.beza + Math.min(1, (beza - r.beza) * .01); }
    const q = { t, x: had(f[1], -760, 700), y: had(f[2], -5, 40), z: had(f[3], -1010, 1010), h: had(f[4], -1e4, 1e4), v: had(f[5], -4, 45), lean: had(f[6], -1, 1), st: had(f[7], -1.5, 1.5), bit: f[8] | 0, jt: had(f[9], -3.4, 3.4) }; if (l && Math.hypot(q.x - l.x, q.z - l.z) > 60) r.buf.length = 0; r.buf.push(q); if (r.buf.length > 24) r.buf.shift(); r.tiba = kini;
    if (q.bit & BIT.hon && !(r.bitAkhir & BIT.hon) && kini > (r.honT || 0) && !this.sorok.has(k.sid)) { r.honT = kini + 700; const d = Math.hypot(q.x - this.pm.p.x, q.z - this.pm.p.z); if (d < 120) this.bunyi.hon(r.info.M.id, d, this.arah(q)); } r.bitAkhir = q.bit;
  }
  sorok = new Set();
  licin(r, kini, dt) {
    const b = r.buf, rt = kini - r.beza - LEWAT; while (b.length > 2 && b[1].t <= rt) b.shift(); const A = b[0], C = b[1]; let u = 0, x, z, y, h, v = A.v, D = A;
    if (C && rt >= A.t) { u = had((rt - A.t) / (C.t - A.t), 0, 1); const L = (p, q) => p + (q - p) * u; x = L(A.x, C.x); y = L(A.y, C.y); z = L(A.z, C.z); h = A.h + Math.atan2(Math.sin(C.h - A.h), Math.cos(C.h - A.h)) * u; v = L(A.v, C.v); r.lean = L(A.lean, C.lean); r.st = L(A.st, C.st); if (u > .5) D = C; } else { ({ x, y, z, h } = A); r.lean = A.lean; r.st = A.st; }
    const lebih = C ? rt - C.t : rt - A.t; if (lebih > 0) { const w = Math.min(.35, lebih / 1000); x -= Math.sin(h) * v * w; z -= Math.cos(h) * v * w; if (lebih > 900) v = 0; }
    const jl = Math.hypot(x - r.x, z - r.z); if (dt > 0) { r.w = -Math.atan2(Math.sin(h - r.h), Math.cos(h - r.h)) / dt; if (jl > .05 && jl < 5) r.pit += (had(Math.atan((y - r.y) / jl) * Math.sign(v || 1), -.35, .35) - r.pit) * Math.min(1, dt * 6); r.a = (v - r.v) / dt; } if (Math.abs(v) < .2) r.pit *= .95; r.x = x; r.y = y; r.z = z; r.h = h; r.v = v; r.bit = D.bit; r.jt = D.jt;
  }
  ambil(r) { const P = this.kolam.pop() || new Pemain(this.G, this.B, this.adegan, true); r.P = P; r.vP = -1; P.akar.visible = true; r.vP = -1; P.akar.traverse(o => { if (o.isMesh) o.castShadow = false; }); P.a = P.turun = P.wt = P.lh = P.kg = 0; }
  lepas(r) { const P = r.P; r.P = null; P.akar.visible = false; this.kolam.push(P); }
  async pakai(r) { const P = r.P, i = r.info, v = r.vP = r.versi; r.siap = false; r.hujanP = !!(r.bit & BIT.hujan); try { const d = await this.model(i.M.id); if (r.P !== P || r.vP !== v) return; for (const m of Object.values(P.bm)) m.dispose(); P.pasang(i.M, d, i.wm); } catch { /* model asal kekal */ } if (r.P !== P || r.vP !== v) return; P.bajuHujan = r.hujanP; P.warna(i.pf, i.gaya); P.akar.traverse(o => { if (o.isMesh) o.castShadow = false; }); r.siap = true; }
  kemas(dt, aktif) {
    const kini = performance.now(), p = this.kam.position, l = []; for (const r of this.a.values()) { r.nampak = aktif && r.buf.length > 0 && kini - r.tiba < 9000 && !this.sorok.has(r.k.sid); if (r.nampak) { this.licin(r, kini, dt); r.jauh = Math.hypot(r.x - p.x, r.y - p.y, r.z - p.z); l.push(r); } else { if (r.P) this.lepas(r); r.e.hidden = true; } }
    l.sort((a, b) => a.jauh - (a.P ? 6 : 0) - b.jauh + (b.P ? 6 : 0)); l.forEach((r, i) => { const mahu = i < this.maksDekat && r.jauh < DEKAT + (r.P ? 8 : 0); if (!mahu && r.P) this.lepas(r); r.mahu = mahu; });
    let n = 0, nb = 0; for (const r of l) {
      Q.setFromEuler(E.set(r.pit, r.h, -r.lean + (r.jt ? Math.sign(r.jt) * 1.3 : 0), 'YXZ')); M4.compose(P3.set(r.x, r.y, r.z), Q, S1);
      if (r.mahu && !r.P) this.ambil(r); const P = r.P; if (P) {
        if (r.vP !== r.versi || !!(r.bit & BIT.hujan) !== r.hujanP) this.pakai(r); P.p.set(r.x, r.y, r.z); P.h = r.h; P.v = r.v; P.st = r.st; P.lean = r.lean; P.pit = r.pit; P.a += (had(r.a || 0, -8, 6) - P.a) * Math.min(1, dt * 8); P.tolak = !!(r.bit & BIT.tolak); P.pancit = !!(r.bit & BIT.pancit); const j = Math.abs(r.jt); if (j > 0 && !P.jatuh) P.jv = Math.max(3, Math.abs(r.v)); P.jatuh = j; P.sisi = r.jt < 0 ? -1 : 1; P.km += Math.abs(r.v) * dt; P.akar.visible = !!r.siap; if (dt > 0) P.rupa(dt, r.bit & BIT.brek, had(r.w || 0, -2, 2)); if (r.siap) { this.by.setMatrixAt(nb++, M4); continue; } }
      if (r.jauh > NAMPAK || n >= MAKS) continue; this.im.setMatrixAt(n, M4); W.set(r.info.M.warna[r.info.wm]).toArray(this.cat.array, n * 3); W.set(r.info.pf.warna).toArray(this.baj.array, n * 3); this.lamp.array[n++] = r.bit & BIT.brek ? 1 : 0; }
    this.by.count = nb; this.by.visible = nb > 0; if (nb) this.by.instanceMatrix.needsUpdate = true; this.im.count = n; this.im.visible = n > 0; if (n) { this.im.instanceMatrix.needsUpdate = this.cat.needsUpdate = this.baj.needsUpdate = this.lamp.needsUpdate = true; }
    this.nama(l, kini);
  }
  nama(l, kini) { // yang dekat dapat tempat dulu; nama yang bertindih dinaikkan, yang dah penuh disorok
    const ada = [];
    for (const r of l) {
      P3.set(r.x, r.y + 2.05, r.z).project(this.kam); const ck = kini < (r.sapaT || 0), ok = P3.z < 1 && Math.abs(P3.x) < 1 && Math.abs(P3.y) < 1 && r.jauh < (ck ? 130 : 75) && r.jauh > 1.2; r.e.hidden = !ok; r.t.hidden = !ck; if (!ok) continue; if (r.n.textContent !== r.k.nama) r.n.textContent = r.k.nama; const x = (P3.x + 1) / 2 * innerWidth, lb = r.lebar ||= r.k.nama.length * 8 + 24, tg = ck ? 62 : 24; let y = Math.max(74, (1 - P3.y) / 2 * innerHeight), c = 0, t; while ((t = ada.find(a => Math.abs(a[0] - x) < (a[2] + lb) / 2 && y > a[1] - a[3] && y - tg < a[1])) && c++ < 4) y = t[1] - t[3] - 1; if (t || y < 60) { r.e.hidden = true; continue; } ada.push([x, y, lb, tg]); r.e.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) translate(-50%,-100%)`; r.e.style.opacity = ck ? 1 : had((78 - r.jauh) / 25, .35, 1); r.e.style.setProperty('--w', r.info.pf.warna); r.e.classList.toggle('suara', !!this.suara?.has(r.k.sid));
    }
  }
  sapa(k, teks) { const r = this.a.get(k.sid); if (!r || this.sorok.has(k.sid)) return false; r.t.textContent = teks; r.sapaT = performance.now() + 5000; return r.nampak && !r.e.hidden; }
  /** tanda di peta kecil: titik warna platform, yang jauh melekat di tepi */
  peta(x, w, z, h) { const C = Math.cos(h), S = Math.sin(h), m = w / 2 - 16; x.lineWidth = 4; for (const r of this.a.values()) { if (!r.nampak) continue; const dx = r.x - this.pm.p.x, dz = r.z - this.pm.p.z; let a = (dx * C - dz * S) * z, b = (dx * S + dz * C) * z + w * .1; const d = Math.hypot(a, b), tepi = d > m; if (tepi) { a *= m / d; b *= m / d; } if (b > m * .62 && Math.abs(a) < m * .75) b = m * .62; /* jangan terlindung di bawah butang Sapa */ x.fillStyle = r.info.pf.warna; x.strokeStyle = '#fff'; x.beginPath(); x.arc(w / 2 + a, w / 2 + b, tepi ? 9 : 12, 0, 7); x.fill(); x.stroke(); } }
}
