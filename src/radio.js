// Radio langsung. Alamat siaran awam setiap stesen; kalau alamat mati, cari yang baru dalam direktori Radio Browser.
import { RADIO } from './stesen.js';
const DIR = ['https://de1.api.radio-browser.info', 'https://de2.api.radio-browser.info', 'https://fi1.api.radio-browser.info'];
export class Radio {
  constructor(simpan, d = {}) { this.simpan = simpan; this.id = d.id || null; this.kuat = d.kuat ?? .6; this.hidup = false; this.keadaan = ''; this.ubah = () => { }; this.no = 0; addEventListener('securitypolicyviolation', e => { if (/media|connect|default/.test(e.effectiveDirective) && this.hidup) this.sekat = true; }); }
  get kini() { return RADIO.find(r => r.id === this.id) || null; }
  set(k, t) { this.keadaan = k; this.teks = t; this.ubah(); }
  /** mesti dipanggil daripada sentuhan atau klik */
  pasang(id) {
    this.id = id; this.hidup = true; this.sekat = false; const r = this.kini, no = ++this.no; if (!r) return this.tutup(); this.simpan({ id, kuat: this.kuat }); const a = this.a ||= Object.assign(new Audio(), { preload: 'none' }); this.aras(); this.set('sambung', 'Menyambung…');
    const cuba = (l, i, cari) => { if (no !== this.no) return; if (i >= l.length) { if (cari && !this.sekat) return this.direktori(r).then(b => cuba(b, 0, false)); return this.gagal(); } let siap = 0; const maju = () => { if (siap || no !== this.no) return; siap = 1; clearTimeout(tm); cuba(l, i + 1, cari); }, tm = setTimeout(maju, 11000); a.onplaying = () => { if (no !== this.no) return; siap = 1; clearTimeout(tm); this.set('main', 'Siaran langsung'); }; a.onerror = maju; a.onstalled = null; a.src = l[i]; const p = a.play(); p?.catch(e => { if (e.name === 'NotAllowedError') { siap = 1; clearTimeout(tm); if (no === this.no) this.set('gagal', 'Tekan sekali lagi untuk mula.'); } else if (e.name !== 'AbortError') maju(); }); };
    cuba(r.url.filter(u => u.startsWith('https:')), 0, true);
  }
  async direktori(r) { for (const d of DIR) { try { const q = await fetch(`${d}/json/stations/search?countrycode=MY&hidebroken=true&is_https=true&order=votes&reverse=true&limit=4&name=${encodeURIComponent(r.cari || r.nama)}`, { signal: AbortSignal.timeout(6000) }); if (q.ok) return (await q.json()).map(x => x.url_resolved || x.url).filter(u => typeof u === 'string' && u.startsWith('https:')); } catch { } if (this.sekat) break; } return []; }
  gagal() { this.hidup = false; this.set('gagal', this.sekat ? 'Paparan ini menyekat siaran dari internet. Radio hidup bila game dibuka di laman webnya sendiri.' : 'Tak dapat disambung sekarang. Cuba stesen lain.'); }
  tutup() { this.no++; this.hidup = false; if (this.a) { this.a.pause(); this.a.removeAttribute('src'); this.a.load(); } this.set('', ''); }
  lompat(d) { const i = RADIO.findIndex(r => r.id === this.id); this.pasang(RADIO[(i + d + RADIO.length) % RADIO.length].id); }
  volum(v) { this.kuat = v; this.aras(); this.simpan({ id: this.id, kuat: v }); }
  senyap(d) { this.diam = d; this.aras(); }
  /** ada kawan bercakap: radio turun sekejap */
  perlahan(d) { this.duk = d; this.aras(); }
  aras() { if (this.a) this.a.volume = this.diam ? 0 : this.kuat * (this.duk ? .25 : 1); }
}
