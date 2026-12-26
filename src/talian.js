// Talian antara pemain. Pelayan cuma temukan pemain (bilik, nama, isyarat sambungan); gerakan dihantar terus telefon ke telefon.
// Kalau nanti tukar ke pelayan permainan sendiri, ganti fail ini sahaja: masuk, keluar, siar, gerak dan panggilan `d` kekal.
import { kota } from './kota.js';
import { SB, KUNCI, panggil } from './kira.js';
const ICE = [{ urls: ['stun:stun.l.google.com:19302', 'stun:stun.cloudflare.com:3478'] }], CUBA = 3, HAD = 7;
export class Talian {
  /** d: { ahli(), masuk(k), keluar(k), gerak(k, Float32Array), pesan(k, objek), putus(sebab), sedia(), sekat('penuh' | 'internet'), suara(k, track, penerima) } */
  constructor(d) { this.d = d; this.kawan = new Map(); this.sid = this.bilik = this.kod = null; this.tok = 0; }
  get hidup() { return !!this.sid; }
  async masuk(cara, kod) {
    this.keluar(true); this.genap = 0; this.tidur = false; const tok = ++this.tok, r = await panggil('bilik_masuk', { p_cara: cara, p_kod: kod || null, p_bandar: kota.id });
    if (tok !== this.tok) { if (r.isi?.sid) panggil('bilik_keluar', { p_sid: r.isi.sid }); return 'batal'; } if (!r.ok || !r.isi) return 'internet'; if (r.isi.ralat) { this.bandarLain = r.isi.bandar; return r.isi.ralat; }
    this.cara = cara === 'baru' ? 'kod' : cara; this.sid = r.isi.sid; this.bilik = r.isi.bilik; this.kod = r.isi.kod; this.senarai(r.isi.ahli); this.buka(tok); this.jam = [setInterval(() => this.denyut(), 40000), setInterval(() => this.semak(), 4000)]; return '';
  }
  keluar(tukar) {
    const sid = this.sid; this.tok++; this.tunggu = null; this.jam?.forEach(clearInterval); this.jam = null; this.sid = this.bilik = null; if (!tukar) this.kod = null; const w = this.ws; this.ws = null; w?.close(); clearTimeout(this.ulang); clearInterval(this.nadi);
    for (const k of [...this.kawan.values()]) this.buang(k); if (sid && !tukar) panggil('bilik_keluar', { p_sid: sid }, true);
  }
  senarai(l) {
    const ada = new Set(); for (const a of l.slice(0, HAD + 1)) { if (a.sid === this.sid) continue; ada.add(a.sid); const k = this.kawan.get(a.sid); if (k) k.nama = a.nama; else this.kawan.set(a.sid, { sid: a.sid, nama: a.nama, cuba: 0, akhir: -1e9, buka: false }); }
    for (const k of [...this.kawan.values()]) if (!ada.has(k.sid)) this.buang(k); if (this.kawan.size < HAD) this.jaga(); this.d.ahli();
  }
  /** bilik cukup 8 dan semua dah bersambung: isyarat tak perlu lagi, jadi pulangkan sambungan Supabase untuk orang lain */
  rehat() { this.tidur = true; const w = this.ws; this.ws = null; clearInterval(this.nadi); clearTimeout(this.ulang); w?.close(); }
  /** ada yang keluar atau terputus: buka semula isyarat */
  jaga() { this.genap = 0; if (!this.tidur || !this.sid) return; this.tidur = false; this.buka(this.tok); }
  denyut() {
    if (this.tunggu) return this.tunggu; const tok = this.tok, t = this.tunggu = panggil('bilik_denyut', { p_sid: this.sid }).then(async r => {
      if (this.tunggu === t) this.tunggu = null; if (tok !== this.tok || !r.ok || !r.isi) return; if (r.isi.ralat || r.isi.gabung) { const s = await this.masuk(this.cara, this.kod); if (s && s !== 'batal') this.d.putus(s); return; } this.senarai(r.isi.ahli);
    }); return t;
  }
  // ---------- isyarat melalui Supabase Realtime (protokol Phoenix)
  buka(tok, kali = 0) {
    const w = this.ws = new WebSocket(SB.replace('https', 'wss') + '/realtime/v1/websocket?vsn=1.0.0&apikey=' + KUNCI), T = 'realtime:bilik:' + this.bilik; let n = 1, sebab = 'internet';
    const h = (topic, event, payload) => { if (w.readyState === 1) w.send(JSON.stringify({ topic, event, payload, ref: String(n++), join_ref: '1' })); };
    this.isyarat = isi => h(T, 'broadcast', { type: 'broadcast', event: 'i', payload: { dari: this.sid, ...isi } });
    w.onopen = () => { h(T, 'phx_join', { config: { broadcast: { self: false, ack: false }, presence: { key: '', enabled: false }, postgres_changes: [], private: false } }); clearInterval(this.nadi); this.nadi = setInterval(() => h('phoenix', 'heartbeat', {}), 25000); };
    w.onmessage = e => { let m; try { m = JSON.parse(e.data); } catch { return; } if (m.topic !== T) return; if (m.event === 'phx_reply' && m.ref === '1') { if (m.payload?.status === 'ok') { kali = 0; this.d.sedia(); this.isyarat({ j: 'hai' }); } else { sebab = /too_many_connections|ConnectionRateLimit/i.test(JSON.stringify(m.payload)) ? 'penuh' : 'internet'; w.close(); } } else if (m.event === 'broadcast' && m.payload?.event === 'i') this.terima(m.payload.payload).catch(() => { }); else if (m.event === 'phx_error' || m.event === 'phx_close') w.close(); };
    w.onclose = () => { if (this.ws !== w || tok !== this.tok) return; clearInterval(this.nadi); if ((sebab === 'penuh' || kali >= 3) && ![...this.kawan.values()].some(k => k.buka)) return this.d.sekat(sebab); /* yang dah bersambung terus main */ this.ulang = setTimeout(() => { if (tok === this.tok) this.buka(tok, kali + 1); }, Math.min(30000, 1500 * 2 ** kali)); };
  }
  async terima(m) {
    if (!m || typeof m.dari !== 'string' || m.dari === this.sid || (m.ke && m.ke !== this.sid)) return; const tok = this.tok; let k = this.kawan.get(m.dari);
    if (!k) { if (!this.tunggu && performance.now() < (this.larang || 0)) return; this.larang = performance.now() + 1500; await this.denyut(); k = this.kawan.get(m.dari); if (!k || tok !== this.tok) return; } // hanya orang yang pelayan sahkan ada dalam bilik
    if (m.j === 'hai') { if (!k.buka && performance.now() - k.akhir > 3000) { k.cuba = Math.min(k.cuba, CUBA - 1); this.usaha(k); } }
    else if (m.j === 'tawar' && typeof m.sdp === 'string' && m.sdp.length < 9000 && m.dari > this.sid) { const pc = this.pasang(k); k.cuba++; k.akhir = performance.now(); await pc.setRemoteDescription({ type: 'offer', sdp: m.sdp }); const tx = pc.getTransceivers()[0]; if (tx) { tx.direction = 'sendrecv'; this.pasangMik(k, tx); } await pc.setLocalDescription(); await this.kumpul(pc); if (k.pc === pc) this.isyarat({ j: 'jawab', ke: k.sid, n: m.n, sdp: pc.localDescription.sdp }); }
    else if (m.j === 'jawab' && typeof m.sdp === 'string' && m.sdp.length < 9000 && k.pc?.signalingState === 'have-local-offer' && m.n === k.n) await k.pc.setRemoteDescription({ type: 'answer', sdp: m.sdp });
  }
  /** satu pihak sahaja yang tawar (sid lebih besar), supaya tawaran tak bertembung */
  async usaha(k) {
    k.akhir = performance.now(); k.cuba++; if (this.sid < k.sid) return this.isyarat?.({ j: 'hai', ke: k.sid });
    try { const pc = this.pasang(k), n = k.n = Math.floor(Math.random() * 1e9); this.pasangMik(k, pc.addTransceiver('audio', { direction: 'sendrecv' })); await pc.setLocalDescription(); await this.kumpul(pc); if (k.pc === pc) this.isyarat({ j: 'tawar', ke: k.sid, n, sdp: pc.localDescription.sdp }); } catch { /* semak() akan cuba lagi */ }
  }
  semak() { const t = performance.now(); for (const k of this.kawan.values()) if (!k.buka && t - k.akhir > 12000) { if (k.cuba < CUBA) this.usaha(k); else if (!k.gagal) { k.gagal = true; this.tutup(k); this.d.ahli(); } }
    if (!this.tidur && this.ws?.readyState === 1 && this.kawan.size === HAD && [...this.kawan.values()].every(k => k.buka || k.gagal)) { if (++this.genap >= 3) this.rehat(); } else this.genap = 0; }
  kumpul(pc) { return pc.iceGatheringState === 'complete' ? Promise.resolve() : new Promise(r => { const t = setTimeout(r, 1500); pc.addEventListener('icegatheringstatechange', () => { if (pc.iceGatheringState === 'complete') { clearTimeout(t); r(); } }); }); }
  pasang(k) {
    if (k.buka) { this.tutup(k); this.d.keluar(k); } else this.tutup(k); const pc = k.pc = new RTCPeerConnection({ iceServers: ICE, bundlePolicy: 'max-bundle' }), a = pc.createDataChannel('gerak', { negotiated: true, id: 0, ordered: false, maxRetransmits: 0 }), b = pc.createDataChannel('pesan', { negotiated: true, id: 1 }); a.binaryType = b.binaryType = 'arraybuffer';
    pc.ontrack = e => { if (k.pc === pc && e.track.kind === 'audio') this.d.suara?.(k, e.track, e.receiver); };
    b.onopen = () => { if (k.pc !== pc) return; k.gerak = a; k.pesan = b; k.buka = true; k.gagal = false; k.cuba = 0; this.d.masuk(k); this.d.ahli(); };
    a.onmessage = e => { const t = performance.now(); if (k.pc !== pc || !(e.data instanceof ArrayBuffer) || e.data.byteLength !== 40) return; if (t - (k.tg || 0) > 1000) { k.tg = t; k.ng = 0; } if (++k.ng > 25) return; const f = new Float32Array(e.data); if (f.every(Number.isFinite)) this.d.gerak(k, f); };
    b.onmessage = e => { const t = performance.now(); if (k.pc !== pc || typeof e.data !== 'string' || e.data.length > 200) return; if (t - (k.tp || 0) > 1000) { k.tp = t; k.np = 0; } if (++k.np > 6) return; let m; try { m = JSON.parse(e.data); } catch { return; } if (m && typeof m === 'object') this.d.pesan(k, m); };
    const putus = () => { if (k.pc !== pc) return; const d = k.buka; this.tutup(k); if (d) { k.akhir = performance.now() - 9000; this.d.keluar(k); this.jaga(); } this.d.ahli(); };
    pc.onconnectionstatechange = () => { const c = pc.connectionState; clearTimeout(k.jp); if (c === 'failed' || c === 'closed') putus(); else if (c === 'disconnected') k.jp = setTimeout(putus, 6000); }; b.onclose = putus; return pc;
  }
  /** mik sendiri: talian suara dah siap dari awal, jadi buka dan tutup mik cuma tukar isi */
  mik(track) { this.trek = track; for (const k of this.kawan.values()) if (k.tx) this.pasangMik(k, k.tx); }
  pasangMik(k, tx) { k.tx = tx; tx.sender.replaceTrack(this.trek && !this.sekatMik?.(k.sid) ? this.trek : null).catch(() => { }); }
  tutup(k) { const pc = k.pc; clearTimeout(k.jp); k.pc = k.gerak = k.pesan = k.tx = null; k.buka = false; pc?.close(); }
  buang(k) { const d = k.buka; this.tutup(k); this.kawan.delete(k.sid); if (d) this.d.keluar(k); }
  gerak(f) { for (const k of this.kawan.values()) if (k.gerak?.readyState === 'open' && k.gerak.bufferedAmount < 4000) k.gerak.send(f); }
  siar(m, k) { const t = JSON.stringify(m); for (const q of k ? [k] : this.kawan.values()) if (q.pesan?.readyState === 'open') q.pesan.send(t); }
}
