// Acara dalam bilik: konvoi dan lumba hantar. Tiada pelayan; yang mengajak beri isyarat mula, setiap peranti ukur rider sendiri.
// Tiada duit untuk acara ini: keputusan datang dari peranti pemain, jadi tak boleh campur dengan carta dan pertandingan.
const $ = q => document.querySelector(q), TUNGGU = 25, KIRA = 4, RAPAT = 80, jenisN = { lumba: 'Lumba hantar', konvoi: 'Konvoi' };
export const masaTeks = ms => { const t = Math.max(0, ms / 1000); return Math.floor(t / 60) + ':' + String(Math.floor(t % 60)).padStart(2, '0') + '.' + Math.floor(t * 10 % 10); };
export class Acara {
  /** o: { s, pm, kerja, talian, lain, kad, tutupKad, cakap, bunyi, jarak, sedia(), tunda(), balik() } */
  constructor(o) { Object.assign(this, o); this.a = null; $('#ajYa').onclick = () => this.tekanYa(); $('#ajTak').onclick = () => this.tolak(); setInterval(() => this.detik(), 250); }
  get aktif() { return !!this.a && this.a.fasa !== 'ajak'; }
  get saya() { return this.talian.sid; }
  /** sebab tak boleh mula atau ikut, kosong kalau boleh */
  halang() { const p = this.pm; return !this.s.main ? 'Mula kerja dulu.' : p.jatuh > 0 || p.tolak ? 'Naik motor dulu.' : p.pancit ? 'Baiki tayar dulu.' : ''; }
  // ---------- ajak
  ajak(j) {
    const h = this.halang(); if (h) return this.cakap(h, 'buruk'); if (this.a) return this.cakap(this.a.fasa === 'ajak' ? 'Ada ajakan yang belum mula.' : 'Habiskan yang ini dulu.', 'buruk'); if (![...this.talian.kawan.values()].some(k => k.buka)) return this.cakap('Belum ada rider lain untuk diajak.', 'buruk'); if (performance.now() < (this.lagi || 0)) return this.cakap('Tunggu sekejap sebelum ajak lagi.', 'buruk');
    const q = this.pilih(j); if (!q) return this.cakap('Tak jumpa laluan sesuai dari sini. Gerak sikit dan cuba lagi.', 'buruk'); this.lagi = performance.now() + 12000;
    this.a = { id: 1 + Math.floor(Math.random() * 2e9), j, hos: null, ...q, fasa: 'ajak', tm: performance.now() + TUNGGU * 1000, ikut: new Map(), sah: true }; this.siar({ j: 'acara', k: j, A: [q.A.x, q.A.z].map(v => +v.toFixed(1)), D: [q.D.x, q.D.z].map(v => +v.toFixed(1)) }); this.lukis();
  }
  siar(m) { this.talian.siar({ ...m, id: this.a.id }); }
  laluan(A, D) { const L = this.kerja.laluan(A.x, A.z, 0, D, 10, 0); return L && L.L > 500 && L.L < 2600 && L.p.length > 8 ? L : null; }
  pilih(j) { const T = this.kerja.tempat, p = this.pm.p, R = Math.random, mn = j === 'lumba' ? 900 : 1000, mx = j === 'lumba' ? 1700 : 2100; for (let g = 0; g < 160; g++) { const A = T[Math.floor(R() * T.length)], D = T[Math.floor(R() * T.length)]; if (!A.ruas.n || !D.ruas.n || A.n === D.n || A.ruas.L < 24 || A.ruas.u || Math.hypot(A.x - p.x, A.z - p.z) > (g < 90 ? 450 : 900) || Math.hypot(A.x - D.x, A.z - D.z) < 420) continue; const L = this.laluan(A, D); if (L && L.L > mn && L.L < mx) return { A, D, L }; } return null; }
  tekanYa() {
    const a = this.a; if (!a || a.fasa !== 'ajak') return; if (!a.hos) { if (a.ikut.size) this.mulaSemua(); return; } if (a.sah) return; const h = this.halang(); if (h) return this.cakap(h, 'buruk'); a.sah = true; this.siar({ j: 'ikut' }); this.lukis();
  }
  tolak() { const a = this.a; if (!a || a.fasa !== 'ajak') return; this.siar({ j: a.hos ? 'takikut' : 'batal' }); this.a = null; this.lukis(); }
  mulaSemua() { this.siar({ j: 'mula' }); this.mula(); }
  // ---------- pesanan rider lain
  pesan(k, m) {
    const a = this.a, t = performance.now(), id = m.id; if (!Number.isInteger(id)) return;
    if (m.j === 'acara') {
      if (typeof m.k !== 'string' || !Object.hasOwn(jenisN, m.k) || !this.s.main || t < (k.ajT || 0)) return; k.ajT = t + 8000; if (a && (a.fasa !== 'ajak' || a.hos || a.ikut.size || k.sid > this.saya)) return; // dua orang ajak serentak: satu sahaja kekal
      const cari = q => Array.isArray(q) && q.every(Number.isFinite) && this.kerja.tempat.find(b => Math.hypot(b.x - q[0], b.z - q[1]) < 1), A = cari(m.A), D = cari(m.D), L = A && D && this.laluan(A, D); if (!L) return; if (a) { this.siar({ j: 'batal' }); this.a = null; }
      this.a = { id, j: m.k, hos: k.sid, A, D, L, fasa: 'ajak', tm: t + (TUNGGU + 4) * 1000, ikut: new Map([[k.sid, { nama: k.nama }]]), sah: false }; this.bunyi.job(); return this.lukis();
    }
    if (!a || a.id !== id) return; const r = a.ikut.get(k.sid);
    if (m.j === 'ikut' && a.fasa === 'ajak' && !r) a.ikut.set(k.sid, { nama: k.nama }); else if (m.j === 'takikut' && a.fasa === 'ajak') a.ikut.delete(k.sid);
    else if (m.j === 'batal' && a.fasa === 'ajak' && a.hos === k.sid) { this.a = null; if (a.sah) this.cakap(`${k.nama} batalkan ajakan.`); } else if (m.j === 'mula' && a.fasa === 'ajak' && a.hos === k.sid) { if (a.sah && !this.halang()) this.mula(); else { if (a.sah) this.siar({ j: 'henti' }); this.a = null; } }
    else if (r && a.fasa !== 'ajak') { if (m.j === 'baki' && Number.isFinite(m.b)) r.baki = Math.max(0, Math.min(9999, m.b)); else if (m.j === 'tamat' && !r.t && Number.isFinite(m.t) && m.t > a.L.L / 45 * 1000 && m.t < 36e5) { r.t = m.t; r.baki = 0; if (a.fasa === 'lari') this.cakap(a.j === 'lumba' ? `${r.nama} dah sampai, ${masaTeks(r.t)}` : `${r.nama} dah sampai`); this.semakHabis(); } else if (m.j === 'henti') this.keluar(k); }
    this.lukis(); if (a.fasa === 'siap') this.keputusan();
  }
  /** rider terputus atau berhenti */
  keluar(k) { const a = this.a, r = a?.ikut.get(k.sid); if (!r) return; if (a.fasa === 'ajak') { if (a.hos === k.sid) { this.a = null; if (a.sah) this.cakap(`${k.nama} dah keluar. Ajakan dibatalkan.`); } else a.ikut.delete(k.sid); } else if (!r.t) { r.putus = true; this.semakHabis(); if (a.fasa === 'siap') this.keputusan(); } this.lukis(); }
  // ---------- jalan
  mula() {
    const a = this.a, { pm, kerja, s } = this; this.simpanan = { c: kerja.semasa, sg: kerja.singgah, p: [pm.p.x, pm.p.z, pm.h, pm.p.y] }; this.sedia(); kerja.buangHalangan(); kerja.semasa = kerja.singgah = null;
    const n = [this.saya, ...a.ikut.keys()].sort().indexOf(this.saya), d = 13 - Math.floor(n / 2) * 3.4, L = a.L; let k = 1; while (k < L.s.length - 1 && L.s[k] < d) k++; const p = L.p[k - 1], q = L.p[k], l = Math.hypot(q[0] - p[0], q[2] - p[2]) || 1, u = Math.min(1, (d - L.s[k - 1]) / l), dx = (q[0] - p[0]) / l, dz = (q[2] - p[2]) / l, sisi = n % 2 ? .95 : -.95;
    pm.letak(p[0] + (q[0] - p[0]) * u - dz * sisi, p[2] + (q[2] - p[2]) * u + dx * sisi, Math.atan2(-dx, -dz), p[1]); pm.kunci = true; pm.kam = null; pm.kh = undefined; a.fasa = 'kira'; a.t0 = performance.now() + KIRA * 1000; a.had = a.t0 + Math.max(240, L.L / 4) * 1000; a.rapat = a.saat = 0; a.t = 0; a.tahan = 0; a.baki = L.L; for (const r of a.ikut.values()) r.baki = L.L; this.hala(L); this.kosongkan(); this.lukis();
  }
  hala(L) { const { kerja, a } = this; if (!L) return; kerja.L = L; kerja.ik = 0; kerja.lukis(L); kerja.tanda.position.set(a.D.x, .02, a.D.z); kerja.tanda.visible = true; kerja.tanda.material.uniforms.w.value.set(a.j === 'lumba' ? '#ff7a2f' : '#39d07a'); }
  /** dipanggil setiap langkah menggantikan gelung job biasa */
  langkah(dt) {
    const a = this.a, { pm, s, kerja } = this, v = Math.abs(pm.v), t = performance.now(); if (pm.tunggu && pm.jatuh < 1.9) { pm.bangun(false); this.cakap('Bangun cepat, sambung!'); } if (pm.tolak) pm.tolak = false; if (a.fasa !== 'lari') { s.g = null; return; }
    s.g = kerja.panduan(pm); if (s.g?.sesat && t > (a.reT || 0)) { a.reT = t + 1600; this.hala(kerja.laluan(pm.p.x, pm.p.z, pm.p.y, a.D, 10, 0, pm.v > 2 ? { x: -Math.sin(pm.h), z: -Math.cos(pm.h) } : null)); } if (a.t) { s.g = null; return; } if (s.g) a.baki = s.g.baki;
    if (Math.hypot(a.D.x - pm.p.x, a.D.z - pm.p.z) < 7.5 && Math.abs(pm.p.y) < 1) { if (v < 1.6) { if ((a.tahan += dt) > .35) this.sampai(); } else if (!a.kata) { a.kata = 1; this.cakap('Dah sampai. Berhenti dalam bulatan.'); } } else a.tahan = 0;
  }
  sampai() { const a = this.a; a.t = Math.round(performance.now() - a.t0); a.baki = 0; this.siar({ j: 'tamat', t: a.t }); this.bunyi.duit(); this.kerja.kosong(); if (a.j === 'lumba') { a.fasa = 'siap'; this.keputusan(); } else if (![...a.ikut.values()].every(r => r.t || r.putus)) this.cakap('Kau dah sampai. Tunggu kawan yang lain.', 'baik'); this.semakHabis(); }
  semakHabis() { const a = this.a; if (a.fasa !== 'lari' && a.fasa !== 'kira') return; const r = [...a.ikut.values()]; if (r.every(q => q.putus)) { this.cakap('Rider lain dah keluar. Acara tamat.'); return this.balikKerja(); } if (a.j === 'konvoi' && a.t && r.every(q => q.t || q.putus)) { a.fasa = 'siap'; this.keputusan(); } }
  detik() {
    const a = this.a; if (!a) return; const t = performance.now(); if (!this.talian.hidup) return this.tamatPaksa();
    if (a.fasa === 'ajak') { if (t > a.tm) { if (!a.hos && a.ikut.size) this.mulaSemua(); else { const h = !a.hos, y = a.sah; if (h) this.siar({ j: 'batal' }); this.a = null; if (h) this.cakap('Tiada yang ikut kali ini.'); else if (y) this.cakap('Ajakan dah tamat.'); } } return this.lukis(); }
    if (a.fasa === 'kira') { const n = Math.ceil((a.t0 - t) / 1000), e = $('#kira'); if (n > 0) { const w = n > 3 ? 'Sedia' : String(n); if (e.textContent !== w) { e.textContent = w; this.bunyi.ambil(); } e.hidden = false; } else { a.fasa = 'lari'; this.pm.kunci = false; e.textContent = 'Jalan!'; this.bunyi.job(); setTimeout(() => { e.hidden = true; }, 900); } return; }
    if (t > (a.sT || 0)) { a.sT = t + 1000; if (!a.t) this.siar({ j: 'baki', b: Math.round(a.baki) }); if (a.fasa === 'lari' && a.j === 'konvoi') this.ukurRapat(); }
    if (t > a.had && a.fasa === 'lari') { this.cakap('Masa dah tamat.'); a.fasa = 'siap'; this.keputusan(); } else if (t > a.had && !a.tutup) { a.tutup = true; this.keputusan(); }
  }
  /** konvoi rapat kalau semua rider bersambung dalam satu rantai, jarak antara rider tak lebih RAPAT meter */
  ukurRapat() { const a = this.a, l = [[this.pm.p.x, this.pm.p.z]]; let jauh = null; for (const [sid, r] of a.ikut) { if (r.putus) continue; const q = this.lain.a.get(sid); if (!q?.nampak) continue; l.push([q.x, q.z]); const d = Math.hypot(q.x - this.pm.p.x, q.z - this.pm.p.z); if (!a.t && r.baki > a.baki + 60 && d > 150 && (!jauh || d > jauh[1])) jauh = [r.nama, d]; } const g = [l.pop()]; for (let i = 0; i < g.length; i++) for (let k = l.length - 1; k >= 0; k--) if (Math.hypot(l[k][0] - g[i][0], l[k][1] - g[i][1]) < RAPAT) g.push(...l.splice(k, 1)); a.saat++; a.kini = !l.length; if (a.kini) a.rapat++; const t = performance.now(); if (jauh && t > (a.jT || 0)) { a.jT = t + 14000; this.cakap(`${jauh[0]} tertinggal ${this.jarak(jauh[1])}. Tunggu dia.`); } }
  get peratus() { const a = this.a; return a.saat ? Math.round(a.rapat / a.saat * 100) : 100; }
  /** panel kiri: tempat semasa, masa dan kemajuan */
  papan() { const a = this.a; if (!a || a.fasa === 'ajak') return null; const o = [...a.ikut.values()], ada = o.filter(r => !r.putus).length + 1, no = 1 + o.filter(r => !r.putus && (r.t ? !a.t || r.t < a.t : !a.t && r.baki < a.baki - 1)).length, ms = a.fasa === 'kira' ? 0 : a.t || performance.now() - a.t0; return { tajuk: a.j === 'lumba' ? `Lumba: tempat ${no}/${ada}` : `Konvoi ${ada} rider`, isi: a.t ? 'Dah sampai' : 'Hantar ke ' + a.D.n, bar: (1 - a.baki / a.L.L) * 100, masa: masaTeks(ms).slice(0, -2), kanan: a.j === 'lumba' ? this.jarak(a.baki) : a.kini === false ? 'Berpecah' : `Rapat ${this.peratus}%`, amaran: a.j === 'konvoi' && a.kini === false, ke: a.D.n }; }
  keputusan() {
    const a = this.a, b = this.balikKerja.bind(this); if (a.j === 'konvoi') { const n = [...a.ikut.values()].filter(r => r.t).length + (a.t ? 1 : 0), p = this.peratus; return this.kad(a.t ? 'Konvoi sampai!' : 'Konvoi tamat', [p >= 80 ? 'Kemas. Konvoi rapat dari mula sampai habis.' : p >= 50 ? 'Sampai juga, tetapi ada masa konvoi berpecah.' : 'Banyak berpecah. Lain kali tunggu yang belakang.', [['Sampai', `${n} daripada ${a.ikut.size + 1} rider`], ...(a.t ? [['Masa kau', masaTeks(a.t)]] : []), ['Konvoi rapat', p + '%']]], [['Balik kerja', b, 1]]); }
    const l = [{ nama: 'Kau', t: a.t, saya: 1 }, ...a.ikut.values()].sort((x, y) => (x.t || 1e12) - (y.t || 1e12)), baki = l.some(r => !r.t && !r.putus) && !a.tutup && a.t, no = l.findIndex(r => r.saya) + 1; let k = 0;
    this.kad(!a.t ? 'Lumba tamat' : no === 1 ? 'Kau menang!' : `Kau tempat ${no}`, [l.map(r => [r.t ? `${++k}. ${r.nama}` : r.nama, r.t ? masaTeks(r.t) : r.putus ? 'Keluar' : baki ? 'Masih di jalan' : 'Tak sempat']), ...(baki ? ['Senarai ini berubah bila rider lain sampai.'] : [])], [['Balik kerja', b, 1]]);
  }
  /** pulang ke tempat dan job sebelum acara */
  balikKerja() { const w = this.a, q = this.simpanan; this.a = this.simpanan = null; $('#kira').hidden = true; this.pm.kunci = false; if (w?.fasa === 'siap') this.tutupKad(); if (q) { this.pm.letak(...q.p); this.pm.kam = null; this.pm.kh = undefined; this.kerja.kosong(); this.kerja.semasa = q.c; this.kerja.singgah = q.sg; this.balik(); } this.lukis(); }
  /** pemain sendiri berhenti separuh jalan */
  tinggal() { if (!this.a) return; if (this.a.fasa === 'ajak') return this.tolak(); if (!this.a.t) this.siar({ j: 'henti' }); this.balikKerja(); }
  tamatPaksa() { if (!this.a) return; if (this.a.fasa === 'ajak') this.a = null; else { if (this.a.fasa === 'siap') return; this.cakap('Bilik terputus. Acara tamat.', 'buruk'); this.balikKerja(); } this.lukis(); }
  tempatSimpan() { return this.simpanan?.p; }
  // ---------- kad ajakan
  lukis() {
    const a = this.a, e = $('#ajak'), b = !!a && a.fasa === 'ajak' && this.s.main; if (e.hidden === b) e.hidden = !b; if (!b) return; const T = (q, t) => { const n = $(q); if (n.textContent !== t) n.textContent = t; }, n = [...a.ikut.values()].map(r => r.nama), sk = Math.max(0, Math.ceil((a.tm - performance.now()) / 1000) - (a.hos ? 4 : 0));
    T('#ajT', a.hos ? `${n[0]} ajak ${jenisN[a.j].toLowerCase()}` : jenisN[a.j]); T('#ajK', `${a.A.n} ke ${a.D.n}, ${this.jarak(a.L.L)}. ` + (a.j === 'lumba' ? 'Siapa sampai dulu menang.' : 'Jalan sama-sama, jangan berpecah.')); const sb = a.hos ? n.length + (a.sah ? 1 : 0) : n.length + 1; T('#ajS', (a.hos ? a.sah ? 'Kau ikut. ' : '' : n.length ? 'Ikut: ' + n.join(', ') + '. ' : 'Menunggu rider lain. ') + `${sb} rider, mula dalam ${sk} saat`);
    const y = $('#ajYa'); y.hidden = a.hos ? a.sah : !n.length; T('#ajYa', a.hos ? 'Ikut' : 'Mula sekarang'); T('#ajTak', a.hos ? a.sah ? 'Tak jadi ikut' : 'Tak nak' : 'Batal'); $('#sapa').hidden = true;
  }
  kosongkan() { $('#ajak').hidden = true; $('#telefon').hidden = true; this.s.adaJob = 0; }
}
