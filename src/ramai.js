// Main bersama: pilihan bilik, sapaan siap, senarai rider. Tutup secara asal; pemain sendiri yang hidupkan.
import { Talian } from './talian.js';
import { RiderLain, BIT } from './riderlain.js';
import { id, ingat } from './kira.js';
import { bukaT, tutupT } from './tetingkap.js';
import { kota, KOTA, pindah } from './kota.js';
import { Suara, SUARA } from './suara.js';
import { Acara } from './acara.js';
const $ = q => document.querySelector(q), KEY = 'akurider_ramai', SAPA = ['Jom!', 'Hati-hati', 'Jalan jem', 'Ikut aku', 'Tunggu aku', 'Terima kasih'], had = (v, a, b) => Math.max(a, Math.min(b, v));
const RALAT = { internet: 'Tak dapat sambung ke pelayan. Cuba lagi sekejap lagi.', tiada: 'Kod itu tak jumpa. Semak semula dengan kawan kau, atau buat bilik baru.', penuh: 'Bilik itu dah penuh, 8 rider.', tak_boleh: 'Persetujuan kau belum sampai ke pelayan. Muat semula game dan cuba lagi.', had: 'Main bersama tengah penuh. Kau main sendiri dulu, kami cuba semula setiap minit.', talian: 'Main bersama tak dapat disambung. Kau main sendiri dulu, kami cuba semula setiap minit.', sibuk: 'Terlalu banyak bilik sekarang. Cuba lagi sekejap lagi.' };
export class Ramai {
  /** o: { s, pm, cakap, jeda, ...untuk RiderLain } */
  constructor(o) {
    this.o = o; this.s = o.s; this.pm = o.pm; this.L = new RiderLain({ ...o, bekas: $('#namaRider') }); this.cara = null; this.kod = null; this.boleh = !!(id || window.__ujiPelayan) && typeof RTCPeerConnection === 'function' && typeof WebSocket === 'function'; if (!this.boleh) return;
    this.T = new Talian({ ahli: () => this.lukis(), masuk: k => { this.L.tambah(k); this.T.siar(this.info(), k); if (this.V.mik) this.T.siar({ j: 'mik', h: 1 }, k); if (this.s.main) o.cakap(`${k.nama} masuk`); }, keluar: k => { k.mik = 0; this.V.buang(k.sid); this.C.keluar(k); this.L.buang(k); if (this.s.main) o.cakap(`${k.nama} dah keluar`); }, gerak: (k, f) => this.L.gerak(k, f), pesan: (k, m) => this.pesan(k, m), putus: r => { this.henti(RALAT[r] || RALAT.internet); }, sedia: () => { this.menunggu = ''; if (this.umum) { this.umum = false; this.pesanT(''); if (this.s.main) o.cakap(this.T.kawan.size ? `Main bersama: ${this.T.kawan.size} rider lain dalam bilik` : 'Main bersama hidup. Belum ada rider lain.'); } this.lukis(); }, sekat: r => this.tunggu(r), suara: (k, t, r) => this.V.tambah(k, t, r) });
    this.V = new Suara({ talian: this.T, ubah: () => this.lukis(), cakap: o.cakap, radio: o.perlahan, bisu: s => this.L.sorok.has(s) }); this.T.sekatMik = s => this.L.sorok.has(s); this.L.suara = this.V.kini;
    this.C = new Acara({ ...o.acara, s: o.s, pm: o.pm, talian: this.T, lain: this.L, cakap: o.cakap, bunyi: o.bunyi });
    { const k = this.T.keluar.bind(this.T); this.T.keluar = t => { if (!t) { this.V.tutup(); this.mulaV = 0; } k(t); if (!t) this.C.tamatPaksa(); }; } // keluar bilik: mik mati, acara tamat
    try { const m = JSON.parse(ingat.baca(KEY)); if (m?.cara === 'rawak') this.cara = 'rawak'; else if (m?.cara === 'kod' && /^[A-Z0-9]{5}$/.test(m.kod)) { this.cara = 'kod'; this.kod = m.kod; } } catch { }
    this.ui(); this.f = new Float32Array(10); setInterval(() => this.hantar(), 90); setInterval(() => this.detik(), 1000); addEventListener('pagehide', () => this.T.keluar()); addEventListener('pageshow', e => { if (e.persisted && this.s.main) this.mula(); }); this.lukis();
    const u = (new URLSearchParams(location.search).get('bilik') || '').toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 5); if (u.length === 5) addEventListener('akurider:sedia', () => { const st = $('#setuju'), buka = () => { this.buka(); $('#rmKod').value = u; this.pilih('kod'); this.pesanT('Kawan kau ajak main. Tekan Masuk bilik untuk sambung.'); }; if (st.hidden) buka(); else { const m = new MutationObserver(() => { if (st.hidden) { m.disconnect(); buka(); } }); m.observe(st, { attributes: true, attributeFilter: ['hidden'] }); } }, { once: true });
  }
  get hidup() { return !!this.T?.hidup; }
  simpan() { ingat.tulis(KEY, this.cara ? JSON.stringify({ cara: this.cara, kod: this.kod }) : null); }
  info() { const s = this.s; return { j: 'info', pf: s.pf, gy: s.gaya, mt: s.motor, wm: s.wm }; }
  pesan(k, m) { if (m.j === 'mik') { k.mik = m.h ? 1 : 0; if (k.mik && !this.V.mod && this.s.main && !this.L.sorok.has(k.sid) && !this.kataMik) { this.kataMik = 1; this.o.cakap(`${k.nama} buka mik. Hidupkan suara di Sapa untuk dengar.`); } return this.lukis(); } if (/^(acara|ikut|takikut|batal|mula|baki|tamat|henti)$/.test(m.j)) { if (!this.L.sorok.has(k.sid) || m.j !== 'acara') this.C.pesan(k, m); return; } if (m.j === 'info') this.L.info(k, m); else if (m.j === 'sapa' && SAPA[m.i] && !this.L.sorok.has(k.sid) && performance.now() > (k.sapaT || 0)) { k.sapaT = performance.now() + 1200; if (!this.L.sapa(k, SAPA[m.i]) && this.s.main) this.o.cakap(`${k.nama}: ${SAPA[m.i]}`); } }
  /** panggil bila mula kerja */
  async mula() { if (this.cubaT && this.s.main) this.o.cakap(this.menunggu); if (this.cubaT || !this.boleh || !this.cara || this.hidup || this.sibuk) return; await this.sambung(this.cara, this.kod); }
  async sambung(cara, kod) {
    this.sibuk = true; this.cubaT = 0; this.umum = true; if (!this.menunggu) this.pesanT('Menyambung…'); this.lukis(); const r = await this.T.masuk(cara, kod); this.sibuk = false; if (r === 'batal') return r; if (r) { if (this.menunggu && r === 'internet') { this.cubaT = performance.now() + 60000; return r; } this.menunggu = ''; if (r === 'bandar') return this.lainBandar(kod); if (r === 'tiada' && cara === 'kod' && this.kod === kod) { this.cara = this.kod = null; this.simpan(); } this.pesanT(RALAT[r] || RALAT.internet); if (this.s.main) this.o.cakap(r === 'tiada' ? 'Bilik kawan dah tutup. Kau main sendiri.' : 'Main bersama: ' + (RALAT[r] || RALAT.internet)); }
    else { this.cara = this.T.cara; this.kod = this.T.kod; this.simpan(); if (this.cara === 'kod' && !this.mulaV) { this.mulaV = 1; if (!this.V.mod) this.V.set(1); } } this.lukis(); return r;
  }
  /** bilik kawan di bandar lain: tawarkan pindah */
  lainBandar(kod) { const k = KOTA[this.T.bandarLain]; this.lukis(); this.pesanT(k ? `Bilik ${kod} ada di ${k.nama}. Kau sekarang di ${kota.nama}. ` : RALAT.tiada); if (this.s.main) this.o.cakap(k ? `Bilik kawan ada di ${k.nama}. Kau main sendiri dulu.` : RALAT.tiada); if (this.cara === 'kod') { this.cara = this.kod = null; this.simpan(); } if (k) { const b = document.createElement('button'); b.type = 'button'; b.className = 'hijau'; b.textContent = `Pergi ke ${k.nama}`; b.onclick = () => pindah(k.id, kod); $('#rmPesan').append(b); requestAnimationFrame(() => b.scrollIntoView({ block: 'nearest' })); } this.papar = 'kod'; this.lukis(); return 'bandar'; }
  /** sebelum tukar bandar: bilik kawan tinggal di bandar lama, bilik rawak ikut bandar baru */
  tukarBandar() { if (!this.boleh) return; this.T.keluar(); if (this.cara === 'kod') { this.cara = this.kod = null; this.simpan(); } }
  /** pelayan penuh atau talian isyarat gagal: lepaskan tempat dalam bilik, main sendiri, cuba semula kemudian */
  tunggu(r) { const t = r === 'penuh' ? RALAT.had : RALAT.talian, baru = this.menunggu !== t; this.menunggu = t; this.T.keluar(); this.cubaT = performance.now() + 50000 + Math.random() * 20000; this.pesanT(t); if (baru && this.s.main) this.o.cakap(t); this.lukis(); }
  henti(t = '') { this.cubaT = 0; this.menunggu = ''; this.T.keluar(); this.cara = this.kod = null; this.simpan(); this.pesanT(t); if (t && this.s.main) this.o.cakap('Main bersama: ' + t); this.lukis(); }
  detik() { if (this.cubaT && this.cara && !this.hidup && !this.sibuk && !document.hidden && performance.now() > this.cubaT) { if (this.s.main || this.cara === 'kod') this.sambung(this.cara, this.kod); else { this.cubaT = 0; this.menunggu = ''; } } if (this.hidup && this.cara === 'rawak' && !this.s.main) { this.T.keluar(); this.lukis(); } const i = JSON.stringify(this.info()); if (i !== this.infoL) { this.infoL = i; this.T.siar(this.info()); } if (!$('#ramai').hidden) this.lukis(); }
  hantar() {
    if (!this.hidup || !this.s.main || !this.T.kawan.size) return; const p = this.pm, t = performance.now(), v = Math.abs(p.v), f = this.f, hon = this.o.bunyi.hk ? BIT.hon : 0, bit = (p.brekKini ? BIT.brek : 0) | hon | (p.tolak ? BIT.tolak : 0) | (p.pancit ? BIT.pancit : 0) | (p.bajuHujan ? BIT.hujan : 0) | (this.s.jeda || document.hidden ? BIT.jeda : 0);
    if (v < .02 && p.jatuh <= 0 && bit === this.bitL && t - (this.tL || 0) < 450) return; this.tL = t; this.bitL = bit; f[0] = t % 8e6; f[1] = p.p.x; f[2] = p.p.y; f[3] = p.p.z; f[4] = Math.atan2(Math.sin(p.h), Math.cos(p.h)); f[5] = this.s.jeda ? 0 : p.v; f[6] = p.lean; f[7] = p.st; f[8] = bit; f[9] = p.jatuh > 0 ? p.jatuh * (p.sisi || 1) : 0; this.T.gerak(f);
  }
  /** acara sedang berjalan: gelung job biasa berhenti */
  get acara() { return this.C?.aktif ? this.C : null; }
  kemas(dt) { if (this.L.a.size || this.L.im.visible || this.L.by.visible) this.L.kemas(dt, this.s.main); }
  peta(...a) { if (this.L.a.size) this.L.peta(...a); }
  // ---------- skrin
  ui() {
    $('#bRamai').hidden = false; $('#bRamai').onclick = () => this.buka(); $('#bSapa').onclick = () => this.sapaan($('#sapa').hidden); $('#sapaTutup').onclick = () => this.sapaan(false); $('#sapaSiapa').onclick = () => { this.sapaan(false); this.o.jeda(); this.buka(); };
    $('#sapaL').replaceChildren(...SAPA.map((t, i) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = t; b.onclick = () => { this.sapaan(false); if (performance.now() < (this.sT || 0)) return; this.sT = performance.now() + 1300; this.T.siar({ j: 'sapa', i }); this.o.cakap('Kau: ' + t); }; return b; }));
    for (const b of document.querySelectorAll('#rmCara button')) b.onclick = () => this.pilih(b.dataset.c); $('#rmBaru').onclick = () => this.sambung('baru'); $('#rmMasuk').onsubmit = e => { e.preventDefault(); const k = $('#rmKod').value.toUpperCase().replace(/[^A-Z0-9]/g, ''); if (k.length !== 5) return this.pesanT('Kod bilik ada 5 huruf atau nombor.'); this.sambung('kod', k); };
    $('#rmKongsi').onclick = async () => { const u = new URL('./', location.href); u.searchParams.set('bilik', this.kod); u.searchParams.set('bandar', kota.id); const d = { title: 'Aku Rider', text: `Jom main Aku Rider dengan aku di ${kota.nama}. Kod bilik: ${this.kod}`, url: u.href }; try { if (navigator.share) await navigator.share(d); else { await navigator.clipboard.writeText(`${d.text} ${d.url}`); this.pesanT('Pautan dah disalin. Tampal di WhatsApp kawan kau.'); } } catch (e) { if (e.name !== 'AbortError') this.pesanT(`Beri kod ini kepada kawan kau: ${this.kod}`); } };
    $('#sapaKonvoi').onclick = () => { this.sapaan(false); this.C.ajak('konvoi'); }; $('#sapaLumba').onclick = () => { this.sapaan(false); this.C.ajak('lumba'); }; $('#bMik').onclick = () => { if (this.V.mik) this.V.set(1); else if (this.cara === 'rawak' && !this.tahuMik) { this.o.jeda(); this.buka(); requestAnimationFrame(() => $('#rmSuara').scrollIntoView({ block: 'center' })); } else this.V.set(2); };
    $('#rmSuaraL').replaceChildren(...SUARA.map(([, t], i) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = t; b.onclick = () => { if (i === 2) this.tahuMik = 1; this.V.set(i); }; return b; }));
    new MutationObserver(() => { if (!$('#telefon').hidden) this.sapaan(false); }).observe($('#telefon'), { attributes: true, attributeFilter: ['hidden'] }); // tawaran job perlukan ruang yang sama
    addEventListener('keydown', e => { if (e.code === 'KeyT' && this.s.main && !this.s.jeda && this.hidup && !e.repeat && !e.ctrlKey && !e.metaKey) this.sapaan($('#sapa').hidden); });
  }
  sapaan(b) { $('#sapa').hidden = !b; $('#bSapa').setAttribute('aria-expanded', b); }
  buka() { this.papar = this.cara || 'sendiri'; if (!this.sibuk) this.pesanT(this.menunggu || ''); this.lukis(); bukaT($('#ramai')); }
  pilih(c) {
    this.pesanT(''); if (c === 'sendiri') { this.papar = c; this.henti(); } else if (c === 'rawak') { this.papar = c; if (this.cara !== 'rawak') { this.cubaT = 0; this.menunggu = ''; this.T.keluar(); this.cara = 'rawak'; this.kod = null; this.simpan(); if (this.s.main) this.sambung('rawak'); } } else this.papar = 'kod'; this.lukis();
  }
  pesanT(t) { $('#rmPesan').textContent = t; }
  lukis() {
    if (!this.boleh) return; const T = this.T, c = this.papar || this.cara || 'sendiri', n = [...T.kawan.values()], buka = n.filter(k => k.buka).length;
    $('#bRamai em').textContent = this.menunggu && !this.hidup ? 'Menunggu tempat' : this.cara === 'rawak' ? 'Bilik rawak' : this.cara === 'kod' ? `Bilik kawan ${this.kod || ''}` : 'Sendiri'; $('#bSapa').hidden = !this.hidup; $('#bSapa span').textContent = buka ? `Sapa ${buka}` : 'Tiada lain'; $('#bSapa').setAttribute('aria-label', `Sapa rider lain, ${buka} dalam bilik`); if (!this.hidup) this.sapaan(false);
    for (const b of document.querySelectorAll('#rmCara button')) b.setAttribute('aria-pressed', b.dataset.c === c); const dlm = this.hidup && this.cara === 'kod'; $('#rmKawan').hidden = c !== 'kod' || dlm; $('#rmDalam').hidden = c !== 'kod' || !dlm; $('#rmDalam b').textContent = this.kod || ''; $('#rmBaru').disabled = $('#rmMasuk button').disabled = !!this.sibuk;
    $('#rmNota').textContent = c === 'sendiri' ? 'Hanya kau dan trafik biasa. Tiada sambungan dengan pemain lain.' : c === 'rawak' ? 'Kau masuk bilik dengan sampai 7 rider lain di ' + kota.nama + '. Sambungan bermula bila kau mula kerja.' : dlm ? 'Beri kod ini kepada kawan. Sampai 8 rider dalam satu bilik.' : 'Buat bilik dan beri kodnya kepada kawan, atau isi kod yang kawan kau beri.';
    const ul = $('#rmSenarai'), ada = this.hidup ? n : [], tulis = (e, t) => { if (e.textContent !== t) e.textContent = t; }; for (const li of [...ul.children]) if (!ada.some(k => k.sid === li.dataset.s)) li.remove();
    for (const k of ada) {
      let li = [...ul.children].find(q => q.dataset.s === k.sid); if (!li) { li = document.createElement('li'); li.dataset.s = k.sid; const t = document.createElement('button'); t.type = 'button'; t.onclick = () => { const S = this.L.sorok; S.has(k.sid) ? S.delete(k.sid) : S.add(k.sid); this.V.kemas(); this.T.mik(this.T.trek || null); this.lukis(); }; const q = document.createElement('button'); q.type = 'button'; q.className = 'bisu'; q.onclick = () => { const S = this.V.senyap; S.has(k.sid) ? S.delete(k.sid) : S.add(k.sid); this.V.kemas(); this.lukis(); }; li.append(document.createElement('span'), document.createElement('small'), t, q); ul.append(li); }
      const [a, b, t, q] = li.children, bs = this.V.senyap.has(k.sid), r = this.L.a.get(k.sid), so = this.L.sorok.has(k.sid), d = r?.nampak ? Math.hypot(r.x - this.pm.p.x, r.z - this.pm.p.z) : 0; tulis(a, k.nama); q.hidden = !k.mik || so || !this.V.mod; tulis(q, bs ? 'Dengar' : 'Senyap'); q.setAttribute('aria-label', `${q.textContent} suara ${k.nama}`); tulis(t, so ? 'Tunjuk' : 'Sorok'); t.setAttribute('aria-label', `${t.textContent} ${k.nama}`);
      tulis(b, so ? 'Disorok' : k.gagal ? 'Talian tak dapat sambung' : !k.buka ? 'Menyambung…' : !r?.nampak ? 'Di menu' : !this.s.main ? 'Tengah main' : (d > 950 ? (d / 1000).toFixed(1) + ' km' : Math.round(d / 10) * 10 + ' m') + (r.bit & BIT.jeda ? ', berhenti rehat' : '') + (k.mik ? bs ? ', disenyapkan' : ', mik terbuka' : ''));
    }
    { const V = this.V, m = $('#bMik'); $('#rmSuara').hidden = !this.hidup; [...$('#rmSuaraL').children].forEach((b, i) => { b.setAttribute('aria-pressed', V.mod === i); b.disabled = V.minta && i === 2; }); m.hidden = !this.hidup; m.setAttribute('aria-pressed', V.mik); m.setAttribute('aria-label', V.mik ? 'Mik terbuka. Tekan untuk tutup' : 'Mik tertutup. Tekan untuk buka'); $('#bMik span').textContent = V.minta ? 'Tunggu' : V.mik ? 'Mik' : 'Senyap'; }
    $('#rmTiada').hidden = !this.hidup || n.length > 0;
  }
}
