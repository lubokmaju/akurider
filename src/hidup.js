// Hidup macam betul: lapar, dahaga, tandas dan penat. Setiap satu kena pergi ke tempatnya.
import { JUADAH, MINUMAN, SUSUT, SAMBUNG, TANGKI } from './tetapan.js';
const had = (v, a, b) => Math.max(a, Math.min(b, v)), PENUH = { perut: 100, air: 100, lega: 100 };
const NAMA = { perut: 'Perut', air: 'Air', lega: 'Tandas', tenaga: 'Tenaga' };
export class Hidup {
  /** k: { s, pm, kerja, langit, bunyi, kad, tutupKad, cakap, rm, jarakTeks, simpan, waktuSolat, kadSolat, tunda, hud } */
  constructor(k) { Object.assign(this, k); this.mula(); }
  /** main baru: badan dan tangki penuh. Sambung: badan ditambah SAMBUNG% percuma, minyak ikut simpanan. Pulangkan true kalau bonus terasa */
  mula(d) { const s = this.s, k = ['perut', 'air', 'lega', 'tenaga'], kurang = !!d && k.some(n => (d[n] ?? 100) < 99.5); Object.assign(s, PENUH); if (d) for (const n of k) s[n] = had((d[n] ?? 100) + SAMBUNG, 0, 100); s.minyak = d?.minyak ?? 100; this.pm.habis = this.s.minyak <= 0; this.ingat = {}; this.kataT = 0; return kurang; }
  ambil() { const { perut, air, lega, minyak } = this.s; return { perut, air, lega, minyak }; }
  tambah(o) { for (const k in o) this.s[k] = had(this.s[k] + o[k], 0, 100); }
  /** masa berlalu tanpa menunggang (makan, solat, rehat) */
  minit(m) { this.s.jam += m / 60; this.langit.jam = this.s.jam; this.tambah({ perut: -m * .12, air: -m * .15, lega: -m * .08 }); }
  langkah(dt, laju) {
    const s = this.s, panas = s.jam > 11 && s.jam < 17 && this.langit.hujan < .1 ? 1.4 : 1; this.tambah({ perut: -SUSUT.perut * dt, air: -SUSUT.air * panas * dt, lega: -SUSUT.lega * dt });
    const k = (s.perut < 20 ? .6 : 0) + (s.air < 20 ? .6 : 0) + (s.lega < 12 ? .5 : 0); if (k) s.tenaga = Math.max(0, s.tenaga - (laju * .0058 + .012 + (s.perut <= 0 || s.air <= 0 || s.lega <= 0 ? .06 : 0)) * k * dt);
    const g = this.ingat; for (const [n, had1, f] of [['perut', 35, () => this.kadMakan(1)], ['air', 30, () => this.kadMinum(1)], ['lega', 28, () => this.kadTandas(1)]]) { if (s[n] > had1 + 20) g[n] = 0; else if (s[n] < had1 && !g[n] && !this.kerja.singgah) { g[n] = 1; this.bunyi.amaran(); this.tunda(f); return; } }
    if ((this.kataT -= dt) < 0) { const t = s.lega < 10 ? 'Tak tahan dah ni. Cari tandas cepat.' : s.perut < 12 ? 'Perut dah berkeroncong. Cari kedai makan.' : s.air < 12 ? 'Tekak kering sangat. Cari air.' : ''; this.kataT = t ? 26 : 4; if (t) this.cakap(t, 'buruk'); }
  }
  // ---------- minyak (motor elektrik: bateri)
  get elektrik() { return !!this.pm.M.bunyi.elektrik; }
  get bahan() { return this.elektrik ? 'Bateri' : 'Minyak'; }
  /** guna minyak ikut jarak: tangki penuh tahan lebih kurang 18 km */
  gunaMinyak(jarak) { const s = this.s, pm = this.pm; if (s.minyak <= 0) return; s.minyak = Math.max(0, s.minyak - jarak / TANGKI * (pm.M.laju > 33 ? 1.2 : pm.M.laju < 24 ? .85 : 1)); const g = this.ingat; if (s.minyak > 40) g.minyak = 0; if (s.minyak < 25 && !g.minyak && !this.kerja.singgah) { g.minyak = 1; this.bunyi.amaran(); this.tunda(() => this.kadMinyak(1)); } if (s.minyak <= 0) { pm.habis = true; this.bunyi.amaran(); this.tunda(() => this.kadHabis()); } }
  kadMinyak(auto) { const d = this.cari(this.kerja.minyak), t = this.bahan; this.kad(auto ? `${t} nak habis` : 'Cari stesen minyak', [`${t} tinggal ${Math.round(this.s.minyak)}%.` + (auto ? ' Kalau habis, kau kena tolak motor.' : ''), ...this.bawa()], [...(d ? [[`Cari stesen: ${d.b.nama}, ${this.jarakTeks(d.L)}`, () => this.pergi(d.b), 1]] : []), [auto ? 'Nanti dulu' : 'Tak jadi', () => this.tutupKad()]], 1); }
  kadHabis() { const s = this.s, d = this.cari(this.kerja.minyak), t = this.bahan, isi = (kos, n, teks) => () => { this.tutupKad(); s.wang = Math.max(0, s.wang - kos); this.minit(10); this.guna(15); this.pm.habis = this.pm.tolak = false; s.minyak = n; this.ingat.minyak = 1; this.bunyi.ambil(); this.cakap(teks, 'baik'); this.hud(); this.simpan(); };
    this.kad(`${t} habis`, ['Motor mati tepi jalan. Nak buat apa?', ...this.bawa()], [...(d ? [[`Tolak motor ke ${d.b.nama}, ${this.jarakTeks(d.L)}`, () => { this.pm.tolak = true; s.tepi = 1; this.pergi(d.b); }, 1]] : []), [this.elektrik ? 'Sewa bateri kecil, RM5' : 'Minta orang belikan sebotol, RM5', isi(5, 14, 'Cukup untuk sampai ke stesen.'), 0, s.wang < 5], ...(s.wang < 5 ? [['Tumpang kawan rider, percuma', isi(0, 8, 'Kawan rider tolong. Terus pergi isi minyak.')]] : [])], 1); }
  /** di stesen: pilih banyak mana, klip angkat nozzle, kemudian tangki naik */
  sampaiMinyak(b) { const s = this.s, el = this.elektrik, kurang = 100 - s.minyak, penuh = Math.max(1, Math.round(kurang * .08 * 2) / 2), R = k => this.rm(k).replace('.00', ''), isi = (kos, n) => () => { this.tutupKad(); this.klip.main('minyak', { t: b, kos, elektrik: el, kapsyen: b.nama }, () => { s.wang = Math.max(0, s.wang - kos); s.minyak = Math.min(100, s.minyak + n); this.pm.habis = this.pm.tolak = false; this.minit(5); this.guna(5); this.selesai(el ? 'Bateri dah bertukar.' : s.minyak > 97 ? 'Tangki penuh.' : 'Minyak dah masuk.'); }); };
    if (kurang < 6) { this.selesai(`${this.bahan} masih penuh.`); return; } const l = el ? [] : [2, 5].filter(k => k < penuh); this.kad(b.nama, [`${this.bahan} tinggal ${Math.round(s.minyak)}%. Duit ada ${this.rm(s.wang)}.`, ...this.bawa()], [[el ? `Tukar bateri penuh, ${R(penuh)}` : `Isi penuh, ${R(penuh)}`, isi(penuh, 100), 1, s.wang < penuh], ...l.map(k => [`Isi ${R(k)}`, isi(k, k / .08), 0, s.wang < k]), ...(s.wang < 2 ? [['Duit tak cukup, minta isi RM2 dulu', isi(0, 25)]] : []), ['Tak jadi', () => this.tutupKad()]], 1); }
  /** keperluan paling mendesak, untuk butang di tepi */
  teruk() { const s = this.s; let b = 'tenaga'; for (const k of ['perut', 'air', 'lega']) if (s[k] < s[b]) b = k; return { k: b, v: s[b], teks: s[b] > 60 ? 'Badan' : { perut: 'Lapar', air: 'Dahaga', lega: 'Tandas', tenaga: 'Penat' }[b] }; }
  pergi(b, t) { this.tutupKad(); this.kerja.singgahKe(b, this.pm, this.s.jam, this.langit.hujan); this.tiba = 0; this.cakap(`Ikut garisan biru ke ${b.nama}.` + (this.kerja.semasa ? ' Lepas tu sambung job.' : '')); this.hud(); }
  cari(l) { return this.kerja.dekat(l, this.pm, this.s.jam, this.langit.hujan); }
  bawa() { return this.kerja.semasa?.fasa ? ['Kau tengah bawa pesanan. Masa pelanggan tetap berjalan.'] : []; }
  kadMakan(auto) { const l = JUADAH.map(j => [j, this.cari(this.kerja.makan.filter(b => b.juadah === j.id))]).filter(x => x[1]).sort((a, b) => a[1].L - b[1].L);
    this.kad(auto ? 'Perut dah lapar' : 'Lapar', ['Nak makan apa? Saya cari kedai terdekat.', ...this.bawa()], [...l.map(([j, d]) => [`${j.nama}\n${this.rm(j.kos).replace('.00', '')}, ${this.jarakTeks(d.L)}`, () => this.pergi(d.b)]), ['Kerja dulu', () => this.tutupKad(), 1]], 2); }
  kadMinum(auto) { const d = this.cari(this.kerja.minum); this.kad(auto ? 'Tekak dah kering' : 'Dahaga', ['Singgah kedai runcit beli air.', ...this.bawa()], [...(d ? [[`Cari kedai: ${d.b.nama}, ${this.jarakTeks(d.L)}`, () => this.pergi(d.b), 1]] : []), ['Kerja dulu', () => this.tutupKad()]], 1); }
  kadTandas(auto) { const d = this.cari(this.kerja.tandas); this.kad(auto ? 'Nak terkencing' : 'Cari tandas', ['Tandas ada di stesen minyak, surau dan tandas awam.', ...this.bawa()], [...(d ? [[`Cari tandas: ${d.b.nama}, ${this.jarakTeks(d.L)}`, () => this.pergi(d.b), 1]] : []), ['Tahan dulu', () => this.tutupKad()]], 1); }
  /** keadaan badan dan semua pilihan */
  kadBadan() {
    const s = this.s, el = document.createElement('div'); el.className = 'badan'; for (const k of ['perut', 'air', 'lega', 'tenaga']) { const r = document.createElement('div'); r.className = s[k] < 20 ? 'teruk' : s[k] < 45 ? 'sikit' : ''; const a = document.createElement('span'), i = document.createElement('i'), u = document.createElement('u'); a.textContent = NAMA[k]; u.style.width = s[k] + '%'; i.append(u); r.append(a, i); el.append(r); }
    { const r = document.createElement('div'), a = document.createElement('span'), i = document.createElement('i'), u = document.createElement('u'); r.className = s.minyak < 12 ? 'teruk' : s.minyak < 25 ? 'sikit' : ''; a.textContent = this.bahan; u.style.width = s.minyak + '%'; i.append(u); r.append(a, i); el.append(r); }
    const w = this.waktuSolat(), diam = Math.abs(this.pm.v) < 1, sg = this.kerja.singgah;
    this.kad('Keadaan badan', [el, ...(sg ? [`Sekarang menuju ke ${sg.nama}.`] : [])], [['Cari makan', () => this.kadMakan()], ['Cari air', () => this.kadMinum()], ['Cari tandas', () => this.kadTandas()], ['Cari stesen minyak', () => this.kadMinyak()], ...(w ? [[`Solat ${w[0]}`, () => this.kadSolat()]] : []), [diam ? 'Rehat 20 minit' : 'Berhenti dulu untuk rehat', () => this.rehat(), 0, !diam], ...(sg?.jenis ? [['Batal singgah', () => { this.kerja.singgahKe(null, this.pm, s.jam, this.langit.hujan); this.tutupKad(); this.hud(); }]] : []), ['Sambung kerja', () => this.tutupKad(), 1]], 2);
  }
  rehat() { this.tutupKad(); this.klip.main('rehat', { kapsyen: 'Rehat sekejap' }, () => this.rehatSiap()); }
  rehatSiap() { const s = this.s, lemah = s.perut < 20 || s.air < 20; this.minit(20); this.guna(12); s.tenaga = Math.min(100, s.tenaga + (lemah ? 8 : 26)); this.tutupKad(); this.cakap(lemah ? 'Dah rehat, tapi badan masih lemah. Kena makan dan minum.' : 'Badan segar sikit.', lemah ? 'buruk' : 'baik'); this.hud(); }
  guna(saat) { const c = this.kerja.semasa; if (c?.fasa) c.masa -= saat; }
  selesai(t) { const k = this.kerja; if (k.singgah?.jenis) k.singgahKe(null, this.pm, this.s.jam, this.langit.hujan); this.tutupKad(); this.bunyi.ambil(); this.cakap(t + (k.semasa ? ' Sambung job tadi.' : ''), 'baik'); this.hud(1); this.simpan(); }
  /** kad bila dah berhenti di tempatnya */
  sampai(b) {
    const s = this.s, bayar = (kos, minit, saat, o, t) => () => { this.tutupKad(); const siap = () => { s.wang = Math.max(0, s.wang - kos); this.minit(minit); this.guna(saat); this.tambah(o); this.selesai(t); }; b.jenis === 'makan' && kos || b.jenis === 'minum' ? this.klip.main(b.jenis, { t: b, kapsyen: b.nama }, siap) : siap(); };
    if (b.jenis === 'minyak') return this.sampaiMinyak(b);
    if (b.jenis === 'makan') { const j = JUADAH.find(x => x.id === b.juadah), k = j.kos, o = { perut: j.kenyang, tenaga: 20, lega: -6 }; this.kad(b.nama, [`Duit ada ${this.rm(s.wang)}.` + (s.wang < k ? ' Tak cukup untuk makan. Siapkan job dulu.' : ''), ...this.bawa()], [[`${j.nama} dan teh ais, ${this.rm(k + 3).replace('.00', '')}`, bayar(k + 3, j.minit, j.minit, { ...o, air: 50, lega: -16 }, `Kenyang. Sedap ${j.nama.toLowerCase()} tadi.`), 1, s.wang < k + 3], [`${j.nama} saja, ${this.rm(k).replace('.00', '')}`, bayar(k, j.minit, j.minit, o, 'Kenyang.'), 0, s.wang < k], ['Air suam, percuma', bayar(0, 3, 4, { air: 25, lega: -8 }, 'Lega tekak.')], ['Tak jadi', () => this.tutupKad()]], 1); }
    else if (b.jenis === 'minum') this.kad(b.nama, [`Duit ada ${this.rm(s.wang)}.`, ...this.bawa()], [...MINUMAN.map(([t, kos, air, m, tg, pr = 0], i) => [t, bayar(kos, m, m + 2, { air, perut: pr, tenaga: tg, lega: -14 }, 'Lega tekak.'), i === 0, s.wang < kos]), ['Tak jadi', () => this.tutupKad()]], 2);
    else { const kos = b.bayar && s.wang >= .5 ? .5 : 0; this.kad(b.nama, [kos ? 'Masuk 50 sen.' : 'Masuk percuma.', ...this.bawa()], [['Masuk tandas, 5 minit', bayar(kos, 5, 6, { lega: 100, tenaga: 3 }, 'Lega.'), 1], ['Tak jadi', () => this.tutupKad()]], 1); }
  }
  /** semak kalau motor berhenti di mana-mana tempat singgah; pulangkan tindakan butang */
  semak(v) {
    const { kerja, pm } = this, sg = kerja.singgah; if (pm.jatuh > 0 || Math.abs(pm.p.y) > 1) return null; const dkt = b => Math.hypot(b.x - pm.p.x, b.z - pm.p.z) < 7.5;
    if (sg && ['makan', 'minum', 'tandas', 'minyak'].includes(sg.jenis)) { if (dkt(sg)) { if (v < 1.6) { if (!this.tiba) { this.tiba = 1; this.sampai(sg); return 1; } return ['singgah', 'Singgah sini', () => this.sampai(sg)]; } if (!sg.k) { sg.k = 1; this.cakap(`Dah sampai ${sg.nama}. Berhenti dalam bulatan.`); } } else sg.k = this.tiba = 0; return null; }
    if (v > 1.6 || pm.pancit) return null; const s = this.s, pj = s.minyak < 92 && kerja.minyak.find(dkt); if (pj) return ['minyak', this.elektrik ? 'Tukar bateri' : 'Isi minyak', () => this.sampaiMinyak(pj)]; if (pm.tolak) return null; const b = (s.lega < 70 && kerja.tandas.find(dkt)) || (s.perut < 85 && kerja.makan.find(dkt)) || (s.air < 85 && kerja.minum.find(dkt)); return b ? ['singgah', b.jenis === 'tandas' ? 'Guna tandas' : 'Singgah ' + (b.jenis === 'makan' ? 'makan' : 'beli air'), () => this.sampai(b)] : null;
  }
}
