// Akaun Google (pilihan): simpan game di akaun dan sambung di telefon lain. Tanpa akaun, game jalan macam biasa.
import { panggil, ingat, alat, id, tukarId, rasmi, SB, KUNCI } from './kira.js';
import { bukaT, tutupT } from './tetingkap.js';
const $ = q => document.querySelector(q), KS = 'akurider_sesi', KA = 'akurider_awan', rm = v => 'RM' + Number(v || 0).toFixed(2), uji = window.__ujiAkaun, b = $('#bAkaun'), el = $('#akaun'), kata = t => { $('#akPesan').textContent = t || ''; };
const J = k => { try { return JSON.parse(ingat.baca(k)); } catch { return null; } }, T = (k, v) => ingat.tulis(k, v === null ? null : JSON.stringify(v));
let sesi = J(KS), profil = null, sibuk = false;
const pos = (u, isi, token, keepalive) => fetch(SB + u, { method: 'POST', keepalive, headers: { apikey: KUNCI, 'Content-Type': 'application/json', ...(token && { Authorization: 'Bearer ' + token }) }, body: JSON.stringify(isi) });
const terima = j => { sesi = { a: j.access_token, r: j.refresh_token, t: Date.now() + j.expires_in * 1000 }; T(KS, sesi); };
let segar = null; async function token() { if (!sesi) return null; if (sesi.t > Date.now() + 6e4) return sesi.a; segar ??= (async () => { try { const r = await pos('/auth/v1/token?grant_type=refresh_token', { refresh_token: sesi.r }); if (r.ok) terima(await r.json()); else if (r.status < 500 && r.status !== 429) { sesi = null; T(KS, null); profil = null; lukis(); } } finally { segar = null; } })(); await segar; return sesi && sesi.t > Date.now() ? sesi.a : null; }
async function rpc(nama, isi = {}, ka) { if (uji) return uji(nama, isi); const t = await token(); if (!t) throw new Error('sesi'); const r = await pos('/rest/v1/rpc/' + nama, isi, t, ka); if (!r.ok) throw new Error(r.status); return r.status === 204 ? null : r.json(); }
// ---- simpanan awan ----
const tempatan = () => J('akurider1')?.kerja || null, sama = (x, y) => JSON.stringify(x) === JSON.stringify(y), cap = k => k ? JSON.stringify(k) : '';
const susun = o => o && Object.fromEntries(Object.keys(o).sort().map(k => [k, o[k]])); // pelayan menyusun semula kunci
const tanda = (k, masa) => T(KA, { masa, cap: cap(susun(k)) }), berubah = () => (J(KA)?.cap ?? '') !== cap(susun(tempatan()));
function pasang(k) { const o = J('akurider1') || {}; if (k) o.kerja = k; else delete o.kerja; T('akurider1', o); dispatchEvent(new Event('akurider:simpanan')); }
async function hantar(ka) { const k = tempatan(); if (!profil || !k || sibuk || !berubah()) return; try { tanda(k, await rpc('akaun_simpan', { p_simpanan: k }, ka)); } catch { /* cuba lagi minit depan */ } }
const ringkas = k => k ? `${rm(k.wang)}, ${k.hantar || 0} hantaran` : 'kosong';
function pilih(awan, sini) { return new Promise(ok => { $('#akPilih').hidden = false; $('#akBiasa').hidden = true; $('#akAwan').textContent = `Di akaun: ${ringkas(awan)}`; $('#akSini').textContent = `Di peranti ini: ${ringkas(sini)}`; const siap = v => { $('#akPilih').hidden = true; $('#akBiasa').hidden = false; ok(v); }; $('#akAwan').onclick = () => siap('awan'); $('#akSini').onclick = () => siap('sini'); el.dataset.wajib = 1; bukaT(el); }); }
async function masuk(baruLogin) {
  const p = await rpc('akaun_masuk', { p_pemain: id, p_alat: alat }); profil = p; if (p.pemain !== id) tukarId(p.pemain); dispatchEvent(new Event('akurider:id')); if (p.rider && !/^Rider \d{4}$/.test(p.rider)) ingat.tulis('akurider_nama', p.rider);
  const l = tempatan(), a = p.simpanan, awan = J(KA); lukis(); if (window.AR?.s?.main) return; // jangan tukar di tengah permainan
  if (!a) { if (l) await hantar(); } else if (!l || sama(susun(l), susun(a))) { if (!l) pasang(a); tanda(a, p.masa); }
  else if (awan && awan.masa === p.masa) await hantar(); else if (awan && !berubah()) { pasang(a); tanda(a, p.masa); }
  else { sibuk = true; const v = await pilih(a, l); sibuk = false; delete el.dataset.wajib; if (window.AR?.s?.main) return; if (v === 'awan') { pasang(a); tanda(a, p.masa); } else { T(KA, null); await hantar(); } }
  if (baruLogin) { kata(p.baru ? 'Akaun dah dibuka. Game kau disimpan di sini.' : 'Selamat kembali. Game kau dah disambung.'); bukaT(el); }
}
// ---- log masuk (PKCE) ----
const b64 = u => btoa(String.fromCharCode(...new Uint8Array(u))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''), laman = () => location.origin + location.pathname.replace(/index\.html$/, '');
async function pergi() { if (/; wv\)|FBAN|FBAV|Instagram|Line\/|TikTok|musical_ly/i.test(navigator.userAgent)) return kata('Google tak benarkan log masuk dari dalam aplikasi ini. Buka game dalam Chrome atau Safari dulu.'); const v = b64(crypto.getRandomValues(new Uint8Array(48))); if (!ingat.tulis('akurider_pkce', v)) return kata('Browser ini tak benarkan simpanan. Tutup mod peribadi dan cuba lagi.'); const c = b64(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(v))); location.href = `${SB}/auth/v1/authorize?provider=google&redirect_to=${encodeURIComponent(laman())}&code_challenge=${c}&code_challenge_method=s256&prompt=select_account`; }
async function balik() {
  const q = new URLSearchParams(location.search), kod = q.get('code'), ralat = q.get('error_description') || q.get('error') || new URLSearchParams(location.hash.slice(1)).get('error'); if (!kod && !ralat) return false; history.replaceState(null, '', laman()); const v = ingat.baca('akurider_pkce'); ingat.tulis('akurider_pkce', null);
  if (kod && v) { const r = await pos('/auth/v1/token?grant_type=pkce', { auth_code: kod, code_verifier: v }).catch(() => null); if (r?.ok) { terima(await r.json()); return true; } } gagal = true; return false;
}
let gagal = false;
async function keluar() { kata('Menyimpan game.'); await hantar(); if (berubah() && tempatan()) return kata('Game belum sempat disimpan ke akaun. Semak internet dan cuba lagi.'); const t = sesi?.a; bersih(); if (!uji) pos('/auth/v1/logout?scope=local', {}, t).catch(() => { }); lukis(); kata('Dah log keluar. Game kau selamat dalam akaun.'); }
function bersih() { sesi = profil = null; for (const k of [KS, KA, 'akurider_nama']) ingat.tulis(k, null); pasang(null); tukarId(crypto.randomUUID()); dispatchEvent(new Event('akurider:id')); }
/** dipanggil oleh Tarik balik: padam akaun sekali kalau ada */
export async function padamAkaun() { if (!sesi) return null; try { await rpc('akaun_padam'); sesi = null; T(KS, null); T(KA, null); return true; } catch { return false; } }
function lukis() { const ada = !!profil; b.querySelector('span').textContent = ada ? `Akaun: ${profil.nama || profil.email}` : 'Masuk dengan Google'; b.classList.toggle('ada', ada); $('#akTajuk').textContent = ada ? 'Akaun kau' : 'Masuk dengan Google'; $('#akLuar').hidden = ada; $('#akDalam').hidden = !ada; if (ada) { $('#akNama').textContent = profil.nama || 'Akaun Google'; $('#akEmail').textContent = profil.email; for (const [q, v] of [['#tdNama', profil.nama], ['#tdEmail', profil.email], ['#hbNama', profil.nama], ['#hbHubung', profil.email]]) if (!$(q).value) $(q).value = v || ''; } }
b.onclick = () => { kata(''); lukis(); bukaT(el); }; $('#akPergi').onclick = pergi; $('#akKeluar').onclick = keluar;
(async () => {
  await 0; if (!rasmi && !uji) return; const baru = uji ? false : await balik(); lukis();
  if (sesi || uji?.sesi) { b.hidden = false; const cuba = async () => { try { await masuk(baru); } catch (e) { if (sesi) setTimeout(() => { if (!profil) cuba(); }, 60000); } }; if (window.dahSetuju) cuba(); else addEventListener('akurider:setuju', cuba, { once: true }); }
  else { try { const r = uji ? { external: { google: true } } : await (await fetch(SB + '/auth/v1/settings', { headers: { apikey: KUNCI } })).json(); b.hidden = !r.external?.google; } catch { } if (gagal && !b.hidden) { const t = () => { lukis(); kata('Log masuk tak berjaya atau dibatalkan. Cuba sekali lagi.'); bukaT(el); }; if (window.dahSetuju) t(); else addEventListener('akurider:setuju', t, { once: true }); } }
  setInterval(() => { if (!document.hidden) hantar(); }, 45000); document.addEventListener('visibilitychange', () => { if (document.hidden) setTimeout(() => hantar(true), 0); });
})();
