// Persetujuan masa game dimuat: hak cipta dan perkongsian maklumat. Kedua-duanya wajib sebelum menu boleh digunakan.
import { panggil, ingat, alat } from './kira.js';
import { padamAkaun } from './akaun.js';
const VERSI = '2026-12-26b', KEY = 'akurider_setuju', $ = q => document.querySelector(q), el = $('#setuju'), menu = $('#menu'), a = $('#stHak'), b = $('#stData'), ok = $('#stMasuk'), pl = $('#stPilih');
let buka = null; try { buka = JSON.parse(ingat.baca(KEY)); } catch { }
const dah = () => buka?.versi === VERSI;
async function lapor() { if (!dah() || buka.sampai) return; const r = await panggil('setuju', { p_versi: VERSI, p_alat: alat }); if (r.ok && dah()) { buka.sampai = true; ingat.tulis(KEY, JSON.stringify(buka)); } }
const semak = () => { ok.disabled = pl.disabled = !(a.checked && b.checked); $('#stPesan').textContent = ok.disabled ? 'Tanda kedua-dua kotak dulu.' : 'Terima kasih. Jom kerja.'; };
function papar(baca) { el.classList.toggle('baca', !!baca); a.checked = b.checked = !!baca; a.disabled = b.disabled = !!baca; $('#stTajuk').textContent = baca ? 'Syarat dan privasi' : 'Jom jadi rider!'; ok.textContent = baca ? 'Tutup' : 'Setuju dan terus main'; $('#stTarik').hidden = !baca; pl.hidden = $('#stRingkas').hidden = !!baca; $('#stPenuh').open = !!baca; semak(); if (baca) $('#stPesan').textContent = 'Kau dah setuju pada ' + new Date(buka.masa).toLocaleDateString('ms-MY', { day: 'numeric', month: 'long', year: 'numeric' }) + '.'; el.hidden = false; menu.inert = true; $('#setuju>div').scrollTop = 0; (baca ? ok : $('#stTajuk')).focus({ preventScroll: true }); }
function siap() { el.hidden = true; menu.inert = false; window.dahSetuju = true; dispatchEvent(new Event('akurider:setuju')); }
a.onchange = b.onchange = semak;
const setuju = () => { if (!dah()) { buka = { versi: VERSI, masa: Date.now() }; ingat.tulis(KEY, JSON.stringify(buka)); lapor(); } };
const sedia = () => !$('#pilih').hidden, mulaTerus = () => { siap(); $('#pilih').requestSubmit(); };
pl.onclick = () => { if (pl.disabled) return; setuju(); siap(); };
ok.onclick = () => {
  if (ok.disabled) return; if (el.classList.contains('baca')) return siap(); setuju(); if (sedia()) return mulaTerus();
  if (/iPhone|iPad|iPod/.test(navigator.userAgent) || (/Macintosh/.test(navigator.userAgent) && navigator.maxTouchPoints > 1)) return siap(); // iPhone: izin iring phone perlu sentuhan baru, jadi mula dari menu
  a.disabled = b.disabled = ok.disabled = pl.disabled = true; ok.textContent = 'Memuatkan bandar…'; $('#stPesan').textContent = 'Kejap, game mula sendiri bila siap.'; const o = new MutationObserver(() => { if (sedia()) { o.disconnect(); a.disabled = b.disabled = false; setTimeout(mulaTerus, 60); } }); o.observe($('#pilih'), { attributes: true, attributeFilter: ['hidden'] });
};
addEventListener('pointerdown', () => { const q = window.AR; if (q?.s.main && q.bunyi.c?.state === 'suspended') q.bunyi.c.resume(); }); // game mula sendiri selepas muat: bunyi hidup pada sentuhan pertama
$('#bSyarat').onclick = () => papar(true);
let pasti = 0; $('#stTarik').onclick = async e => { const t = e.currentTarget; if (Date.now() - pasti > 6000) { pasti = Date.now(); t.textContent = 'Tekan sekali lagi untuk padam rekod'; return; } const g = await padamAkaun(), r = g === null ? await panggil('padam_saya') : { ok: g }; if (!r.ok) { t.textContent = 'Tiada sambungan. Cuba lagi nanti'; pasti = 0; return; } for (const k of [KEY, 'akurider_id', 'akurider_nama']) ingat.tulis(k, null); location.reload(); };
// tunjuk kemajuan muat turun peta di bawah persetujuan
const m = $('#muatan'), bar = $('#stMuat i'), kt = $('#stMuat span'), salin = () => { bar.style.width = m.hidden ? '100%' : m.querySelector('i').style.width || '2%'; kt.textContent = m.hidden ? 'Bandar dah sedia' : m.querySelector('span').textContent; }; new MutationObserver(salin).observe(m, { attributes: true, subtree: true, childList: true, characterData: true }); salin();
addEventListener('akurider:id', () => { if (buka) { buka.sampai = false; ingat.tulis(KEY, JSON.stringify(buka)); lapor(); } });
if (dah()) { window.dahSetuju = true; lapor(); } else papar(false);
