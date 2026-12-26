// Iring phone: bila stereng skrin sudah ditolak, sengetkan phone ke arah sama untuk belok lebih tajam. Senget saja tanpa stereng tak buat apa-apa.
const D = Math.PI / 180, DARI = 5, PENUH = 20;
export const IRING = [[0, 'Tutup'], [1, 'Biasa'], [2, 'Kuat']];
export const iring = {
  senget: null, asas: null, kuat: 0,
  /** mula dengar penderia. iPhone mesti minta izin semasa sentuhan; pulangkan false jika ditolak atau tiada */
  async mula() {
    const E = globalThis.DeviceOrientationEvent; if (!E) return false;
    if (!this.pasang) { this.pasang = 1; addEventListener('deviceorientation', e => this.baca(e)); const semula = () => { this.asas = null; }; screen.orientation?.addEventListener?.('change', semula); addEventListener('orientationchange', semula); }
    if (E.requestPermission) { try { if (await E.requestPermission() === 'denied') return false; } catch { /* bukan semasa sentuhan: cuba lagi bila pemain tekan */ } }
    return true;
  },
  /** berapa darjah sebelah kanan skrin turun, dikira daripada arah graviti: sama untuk phone tegak, baring atau melintang */
  baca(e) { if (e.beta === null || e.gamma === null) return; const b = e.beta * D, g = e.gamma * D, a = (screen.orientation?.angle ?? globalThis.orientation ?? 0) * D; this.senget = Math.asin(Math.max(-1, Math.min(1, Math.cos(b) * Math.sin(g) * Math.cos(a) + Math.sin(b) * Math.sin(a)))) / D; },
  /** 0..1 tambahan belok. Cara biasa pegang phone dipelajari semasa stereng dilepas */
  nilai(belok, dt) {
    if (this.senget === null) return 0; if (this.asas === null) this.asas = this.senget;
    let t = 0; if (Math.abs(belok) < .05) this.asas += (this.senget - this.asas) * Math.min(1, dt * 1.5); else t = Math.max(0, Math.min(1, ((this.senget - this.asas) * Math.sign(belok) - DARI) / (PENUH - DARI)));
    this.kuat += (t - this.kuat) * Math.min(1, dt * 14); return this.kuat;
  },
};
