// Sambungan ke pelayan: kiraan pemain tanpa nama, persetujuan, dan rekod kutipan untuk carta.
// Kunci di bawah kunci awam (publishable): hanya boleh panggil fungsi yang dibuka, tak boleh baca jadual.
export const SB = 'https://lvpaeoxxkgcohlwqoxjc.supabase.co', KUNCI = 'sb_publishable_kLCEu-G26vzwOEtHV69yqw_gcbwPAIq';
const ASAS = SB + '/rest/v1/rpc/', KEY = 'akurider_id';
export const rasmi = location.hostname === 'lubokmaju.github.io' && !navigator.webdriver; // salinan ujian tak dikira
export const ingat = { baca(k) { try { return localStorage.getItem(k); } catch { return null; } }, tulis(k, v) { try { v === null ? localStorage.removeItem(k) : localStorage.setItem(k, v); return true; } catch { return false; } } };
export let id = rasmi ? (() => { let i = ingat.baca(KEY); if (!/^[0-9a-f-]{36}$/.test(i || '')) i = ingat.tulis(KEY, i = crypto.randomUUID()) ? i : null; return i; })() : null;
/** akaun: guna id pemain milik akaun itu */
export const tukarId = i => { id = i; ingat.tulis(KEY, i); };
export const alat = matchMedia('(pointer:coarse)').matches ? 'telefon' : 'komputer';
/** panggil fungsi pelayan; pulangkan {ok, isi}. Tiada internet: ok palsu dan game tetap jalan */
export async function panggil(nama, isi = {}, keepalive = false) {
  if (window.__ujiPelayan) return window.__ujiPelayan(nama, isi); if (!id) return { ok: false };
  try { const r = await fetch(ASAS + nama, { method: 'POST', keepalive, headers: { apikey: KUNCI, 'Content-Type': 'application/json' }, body: JSON.stringify({ p_pemain: id, ...isi }) }); return { ok: r.ok, isi: r.ok && r.status !== 204 ? await r.json() : null }; } catch { return { ok: false }; }
}
const hud = document.querySelector('#hud'), hantarRekod = k => { const s = window.AR?.s; if (s?.main && s.hantar > 0) return panggil('rekod', { p_nama: ingat.baca('akurider_nama'), p_wang: Math.round(s.wang * 100) / 100, p_hantar: s.hantar }, k); };
const denyut = () => { if (document.hidden) return; panggil('denyut', { p_main: !hud.hidden, p_alat: alat }).then(() => hantarRekod()); };
if (id) { denyut(); setInterval(denyut, 60000); let main = false; new MutationObserver(() => { if (!hud.hidden && !main) { main = true; denyut(); } }).observe(hud, { attributes: true, attributeFilter: ['hidden'] }); document.addEventListener('visibilitychange', () => { if (document.hidden) hantarRekod(true); }); }
/** hantar rekod terkini sekarang, contohnya sebelum buka carta */
export const kemasRekod = () => Promise.resolve(hantarRekod());
