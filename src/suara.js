// Suara bilik: mik terus antara peranti melalui sambungan yang sama dengan gerakan. Mik sentiasa tertutup sampai pemain sendiri buka.
export const SUARA = [['Tutup', 'Tutup'], ['Dengar', 'Dengar'], ['Mik', 'Mik terbuka']];
export class Suara {
  /** o: { talian, ubah(), cakap(teks, jenis), radio, bisu(sid) } */
  constructor(o) {
    this.o = o; this.mod = 0; this.a = new Map(); this.senyap = new Set(); this.kini = new Set(); this.cubaMain = () => { for (const q of this.a.values()) if (!q.e.muted && q.e.paused) q.e.play().catch(() => { }); };
    addEventListener('pointerdown', this.cubaMain); setInterval(() => this.ukur(), 200);
    document.addEventListener('visibilitychange', () => this.jaga()); addEventListener('pagehide', () => this.tutup());
  }
  static get ada() { return !!navigator.mediaDevices?.getUserMedia; }
  get mik() { return this.mod === 2; }
  jaga() { if (this.tr) this.tr.enabled = !document.hidden; }
  /** 0 tutup, 1 dengar sahaja, 2 mik terbuka. Mik mesti daripada sentuhan pemain. */
  async set(m) {
    if (m === 2) {
      if (this.mod === 2 || this.minta) return; if (!Suara.ada) return this.o.cakap('Pelayar ini tak boleh guna mik.', 'buruk'); const no = this.no = (this.no || 0) + 1; this.minta = true; this.o.ubah(); let s, r;
      try { s = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true, channelCount: 1 } }); } catch (e) { r = e.name; } this.minta = false;
      if (no !== this.no) { s?.getTracks().forEach(t => t.stop()); return this.o.ubah(); }
      if (!s) { this.o.cakap(r === 'NotAllowedError' ? 'Mik tak dibenarkan. Benarkan mik untuk laman ini dalam tetapan pelayar.' : r === 'NotFoundError' ? 'Tiada mik pada peranti ini.' : 'Mik tak dapat dibuka. Mungkin app lain sedang guna.', 'buruk'); return this.o.ubah(); }
      this.tr = s.getAudioTracks()[0]; this.tr.onended = () => { this.set(1); this.o.cakap('Mik terputus.', 'buruk'); }; this.jaga();
    } else { this.no = (this.no || 0) + 1; this.minta = false; this.lepas(); }
    this.mod = m; this.o.talian.mik(this.tr || null); this.kemas(); this.cubaMain(); this.o.talian.siar({ j: 'mik', h: +this.mik }); this.o.ubah();
  }
  lepas() { if (this.tr) { this.tr.onended = null; this.tr.stop(); this.tr = null; } }
  /** keluar bilik: mik mesti mati */
  tutup() { this.no = (this.no || 0) + 1; this.minta = false; this.lepas(); this.mod = 0; this.o.talian.mik(null); for (const k of [...this.a.keys()]) this.buang(k); this.senyap.clear(); this.duk(false); }
  tambah(k, track, rx) { this.buang(k.sid); const e = new Audio(); e.autoplay = true; e.playsInline = true; e.srcObject = new MediaStream([track]); this.a.set(k.sid, { e, rx }); this.kemas(); if (!e.muted) e.play().catch(() => { }); }
  buang(sid) { const q = this.a.get(sid); if (!q) return; q.e.pause(); q.e.srcObject = null; this.a.delete(sid); this.kini.delete(sid); }
  kemas() { for (const [sid, q] of this.a) q.e.muted = !this.mod || this.senyap.has(sid) || this.o.bisu(sid); }
  /** siapa sedang bercakap; radio diperlahankan supaya suara kawan jelas */
  ukur() { this.kini.clear(); if (!this.mod) return this.duk(false); for (const [sid, q] of this.a) if (!q.e.muted) { const s = q.rx.getSynchronizationSources?.()[0]; if (s && s.audioLevel > .015 && s.timestamp !== q.l) q.t = performance.now(); q.l = s?.timestamp; if (performance.now() - (q.t || -1e4) < 500) this.kini.add(sid); } this.duk(this.kini.size > 0); }
  duk(b) { if (b) this.dT = performance.now() + 900; const d = performance.now() < (this.dT || 0); if (d !== this.d) { this.d = d; this.o.radio(d); } }
}
