// Kiraan pemain tanpa nama: id rawak dalam peranti dan isyarat setiap minit. Tiada nama, email atau lokasi dihantar.
// Kunci di bawah kunci awam (publishable): hanya boleh panggil denyut(), tak boleh baca atau ubah data.
const URL_ = 'https://lvpaeoxxkgcohlwqoxjc.supabase.co/rest/v1/rpc/denyut', KUNCI = 'sb_publishable_kLCEu-G26vzwOEtHV69yqw_gcbwPAIq', KEY = 'akurider_id';
const rasmi = location.hostname === 'lubokmaju.github.io' && !navigator.webdriver; // salinan ujian tak dikira
function idPeranti() { try { let i = localStorage.getItem(KEY); if (!/^[0-9a-f-]{36}$/.test(i || '')) localStorage.setItem(KEY, i = crypto.randomUUID()); return i; } catch { return null; } }
if (rasmi) {
  const id = idPeranti(), hud = document.querySelector('#hud'), alat = matchMedia('(pointer:coarse)').matches ? 'telefon' : 'komputer';
  const denyut = () => { if (!id || document.hidden || navigator.onLine === false) return; fetch(URL_, { method: 'POST', headers: { apikey: KUNCI, 'Content-Type': 'application/json' }, body: JSON.stringify({ p_pemain: id, p_main: !hud.hidden, p_alat: alat }) }).catch(() => { /* tiada internet: game tetap jalan */ }); };
  denyut(); setInterval(denyut, 60000); let main = false; new MutationObserver(() => { if (!hud.hidden && !main) { main = true; denyut(); } }).observe(hud, { attributes: true, attributeFilter: ['hidden'] });
}
