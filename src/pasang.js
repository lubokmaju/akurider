// Pasang ke skrin utama: tanya masa game dibuka, dan butang Pasang kekal di menu.
const $ = q => document.querySelector(q), UA = navigator.userAgent, KEY = 'akurider_pasang', TUNGGU = 3 * 864e5;
const luar = window.top === window.self && (location.protocol === 'https:' || /^(localhost|127\.)/.test(location.hostname));
const dipasang = () => ['fullscreen', 'standalone', 'minimal-ui'].some(m => matchMedia(`(display-mode:${m})`).matches && !document.fullscreenElement) || navigator.standalone === true;
const ios = /iPhone|iPad|iPod/.test(UA) || (/Macintosh/.test(UA) && navigator.maxTouchPoints > 1), android = /Android/.test(UA), dalamApp = /; wv\)|FBAN|FBAV|Instagram|Line\/|TikTok|musical_ly/i.test(UA);
let acara = window.acaraPasang || null, dahTanya = false; const baca = () => { try { return +localStorage.getItem(KEY) || 0; } catch { return 0; } }, tulis = v => { try { localStorage.setItem(KEY, v); } catch { } };
const el = $('#pasang'), diMenu = () => $('#hud').hidden;
function papar() {
  const cara = $('#pasang ol'), b = $('#pasangYa'); cara.replaceChildren(); let l = [];
  if (!acara) l = dalamApp ? ['Tekan menu di penjuru skrin ini.', `Pilih buka dalam ${ios ? 'Safari' : 'Chrome'}.`, 'Kemudian pasang dari situ.'] : ios ? ['Tekan butang Kongsi pada Safari.', 'Pilih Tambah ke Skrin Utama.', 'Tekan Tambah.'] : android ? ['Tekan menu tiga titik pada browser.', 'Pilih Pasang aplikasi atau Tambah ke skrin utama.', 'Tekan Pasang.'] : ['Buka laman ini dengan Chrome atau Edge.', 'Tekan ikon pasang di hujung bar alamat.'];
  for (const t of l) { const i = document.createElement('li'); i.textContent = t; cara.append(i); } cara.hidden = !l.length; b.hidden = !acara; $('#pasangNanti').textContent = acara ? 'Main dulu' : 'Faham, main dulu'; el.hidden = false; (acara ? b : $('#pasangNanti')).focus({ preventScroll: true });
}
const tutup = () => { el.hidden = true; };
const pernahMain = () => { try { return (JSON.parse(localStorage.getItem('akurider1'))?.kerja?.hantar || 0) > 0; } catch { return false; } }; // jangan halang pemain baru: tanya selepas job pertama
function tanya() { if (!window.dahSetuju || !pernahMain() || dahTanya || dipasang() || !diMenu() || Date.now() - baca() < TUNGGU) return; dahTanya = true; papar(); }
const butang = () => { $('#bPasang').hidden = !luar || dipasang() || !(acara || ios || android); };
function mulaPasang() {
  if (!luar) return; if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js').catch(e => console.warn('sw', e));
  butang(); if (dipasang()) return;
  addEventListener('beforeinstallprompt', e => { e.preventDefault(); acara = e; butang(); if (!el.hidden) papar(); else tanya(); });
  addEventListener('appinstalled', () => { acara = null; tulis(0); tutup(); $('#bPasang').hidden = true; });
  $('#bPasang').onclick = papar; $('#pasangNanti').onclick = () => { tulis(Date.now()); tutup(); };
  $('#pasangYa').onclick = async () => { const a = acara; if (!a) return papar(); acara = null; tutup(); try { await a.prompt(); const p = await a.userChoice; if (p.outcome !== 'accepted') tulis(Date.now()); } catch { } butang(); };
  addEventListener('akurider:setuju', () => { if (acara || ios || android) setTimeout(tanya, 1500); }); if (acara) tanya(); if (ios || android) setTimeout(tanya, 3500); // browser yang tiada tetingkap pasang sendiri
}
/** selepas semua fail dimuat: simpan salinan untuk main tanpa internet */
async function simpanSalinan() { if (!luar || !('serviceWorker' in navigator)) return; try { const r = await navigator.serviceWorker.ready; r.active.postMessage({ fail: [location.href.split(/[?#]/)[0], ...performance.getEntriesByType('resource').map(x => x.name)] }); } catch { } }
mulaPasang(); addEventListener('akurider:sedia', simpanSalinan);
