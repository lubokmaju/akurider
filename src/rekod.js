// Carta lima teratas, pertandingan, dan borang hubungi.
import { panggil, ingat, kemasRekod } from './kira.js';
import { bukaT } from './tetingkap.js';
const $ = q => document.querySelector(q), kecil = $('#carta'), jalur = $('#jalur'), rm = v => 'RM' + Number(v).toFixed(2); let data = null, P = null;
const tarikh = t => new Date(t).toLocaleString('ms-MY', { timeZone: 'Asia/Kuala_Lumpur', weekday: 'long', day: 'numeric', month: 'long', hour: 'numeric', minute: '2-digit' });
const baki = t => { const m = Math.max(0, Math.round((new Date(t) - Date.now()) / 6e4)); return m >= 2880 ? Math.floor(m / 1440) + ' hari lagi' : m >= 60 ? Math.floor(m / 60) + ' jam lagi' : m + ' minit lagi'; };
function baris(t, ringkas) { const li = document.createElement('li'); li.className = t.saya ? 'saya' : ''; const n = document.createElement('b'), k = document.createElement('span'), w = document.createElement('strong'); n.textContent = t.no; k.textContent = t.nama; if (t.online && !ringkas) { const o = document.createElement('i'); o.title = 'Tengah online'; o.setAttribute('role', 'img'); o.setAttribute('aria-label', 'tengah online'); k.append(o); } w.textContent = ringkas ? 'RM' + Math.floor(t.wang) : rm(t.wang); li.append(n, k, w); return li; }
const bersihNama = v => v.replace(/[^\p{L}\p{N} _.-]/gu, '').replace(/\s+/g, ' ').trim().slice(0, 16);
// papan pemenang: tiga teratas pertandingan yang baru tamat, pelayan hantar selama 5 hari selepas tarikh tutup
const juara = $('#juara');
function hadiahIkutTempat(t) { const v = [...(t || '').matchAll(/RM\s?(\d+(?:\.\d+)?)/gi)].slice(0, 3).map(m => +m[1]); return v.length === 3 && v[0] >= v[1] && v[1] >= v[2] ? v : null; }
function lukisJuara() {
  const J = P?.juara, l = J?.atas || [], ada = l.length > 0; juara.hidden = !ada; if (!ada) return; const h = hadiahIkutTempat(J.hadiah), k = JSON.stringify([J, P.id]); if (juara.dataset.k === k) return; juara.dataset.k = k; juara.classList.toggle('tiadaHadiah', !h);
  $('#juKet').textContent = (J.id === P.id ? '' : J.nama.replace(/\s*\(.*\)$/, '') + '. ') + (J.disahkan ? 'Keputusan rasmi' : 'Menunggu pengesahan');
  const sel = (n, t, c) => { const e = document.createElement(n); e.textContent = t; if (c) e.className = c; return e; }, kepala = sel('li', '', 'kepala'); kepala.append(sel('span', 'Rider'), sel('span', 'Kutipan'), ...(h ? [sel('span', 'Menang')] : []));
  juara.querySelector('ol').replaceChildren(kepala, ...l.map(t => { const li = sel('li', '', t.saya ? 'saya' : ''); li.append(sel('b', t.no), sel('span', t.nama, 'nama'), sel('span', 'RM' + Math.floor(t.wang), 'kutip'), ...(h ? [sel('strong', 'RM' + h[t.no - 1])] : [])); return li; }));
}
juara.onclick = () => { if (P?.juara && P.juara.id !== P.id) window.open('laporan.html?p=' + P.juara.id, '_blank', 'noopener'); else bukaTanding(); };
function lukis() {
  const l = data?.atas || []; kecil.hidden = !data; kecil.querySelector('ol').replaceChildren(...l.map(t => baris(t, 1))); kecil.querySelector('p').hidden = l.length > 0; { const n = ingat.baca('akurider_nama'); kecil.querySelector('.tukarNama span').textContent = n ? 'Tukar nama kau' : 'Tekan sini, letak nama kau'; }
  $('#rkSenarai').replaceChildren(...l.map(t => baris(t))); const s = data?.saya; $('#rkPesan').textContent = !data ? 'Carta perlukan internet. Cuba lagi bila ada sambungan.' : !l.length ? 'Belum ada rekod. Siapkan satu hantaran untuk jadi yang pertama.' : s ? (s.no <= 5 ? `Kau di tempat ${s.no}. Pertahankan.` : `Kau di tempat ${s.no} dengan ${rm(s.wang)}.`) : 'Siapkan satu hantaran untuk masuk carta.'; $('#rkOnline').textContent = data ? `${data.online} rider tengah online` : '';
  lukisJuara(); jalur.hidden = $('#rkTanding').hidden = !P; if (!P) return; const st = P.keadaan, j = P.saya;
  jalur.querySelector('b').textContent = P.nama; jalur.querySelector('span').textContent = st === 'tamat' ? 'Pertandingan sudah tamat' : (st === 'akan' ? `Mula ${tarikh(P.mula)}` : `Tutup ${baki(P.tutup)}`) + (j ? '. Kau dah sertai' : '');
  jalur.querySelector('em').textContent = st === 'tamat' || j ? 'Lihat' : 'Sertai';
  $('#tdTajuk').textContent = P.nama; $('#tdHadiah').hidden = !P.hadiah; $('#tdHadiah span').textContent = P.hadiah;
  $('#tdTarikh').textContent = st === 'tamat' ? `Tamat ${tarikh(P.tutup)}` : `${st === 'akan' ? 'Mula ' + tarikh(P.mula) + '. ' : ''}Tutup ${tarikh(P.tutup)}`;
  $('#tdSyarat').hidden = !P.syarat; $('#tdSyarat p').textContent = P.syarat; $('#tdSenarai').replaceChildren(...P.atas.map(t => baris(t)));
  $('#tdPeserta').textContent = `${P.peserta} rider dah sertai.` + (P.atas.length ? '' : st === 'jalan' ? ' Belum ada kutipan.' : '');
  $('#tdLaporan').hidden = st === 'akan'; $('#tdLaporan').href = 'laporan.html?p=' + P.id;
  $('#tdStatus').textContent = P.disahkan ? `Pemenang: ${P.atas[0]?.nama || 'tiada'}. Keputusan dah disahkan.` : st === 'tamat' ? 'Pemenang akan disahkan dan dihubungi oleh penganjur.' : j ? (st === 'akan' ? 'Kau dah sertai. Kutipan mula dikira bila pertandingan bermula.' : `Kau di tempat ${j.no} dengan ${rm(j.wang)}. Main dengan internet supaya kutipan dikira.`) : 'Yang dikira ialah jumlah duit job yang kau kutip selepas sertai, sampai tarikh tutup.';
  $('#tdBorang').hidden = st === 'tamat' || !!j;
}
async function muat() { const [a, b] = await Promise.all([panggil('papan'), panggil('pertandingan')]); if (a.ok) data = a.isi; if (b.ok) P = b.isi; lukis(); }
async function bukaCarta() { const n = $('#rkNama'); n.value = ingat.baca('akurider_nama') || ''; $('#rkSimpan').textContent = 'Simpan nama'; lukis(); bukaT($('#rekod')); await kemasRekod(); await muat(); if (!n.value && data?.saya) n.placeholder = data.saya.nama; }
async function bukaTanding() { $('#tdRider').value = ingat.baca('akurider_nama') || ''; $('#tdRalat').textContent = ''; lukis(); bukaT($('#tanding')); await kemasRekod(); await muat(); }
$('#rkBorang').onsubmit = async e => { e.preventDefault(); const n = bersihNama($('#rkNama').value), b = $('#rkSimpan'); if (n.length < 2) { b.textContent = 'Sekurangnya 2 huruf'; return; } $('#rkNama').value = n; ingat.tulis('akurider_nama', n); const r = await panggil('rekod', { p_nama: n }); b.textContent = r.ok ? 'Dah disimpan' : 'Disimpan di telefon'; muat(); };
const RALAT = { nama: ['Isi nama penuh kau.', '#tdNama'], email: ['Email tak lengkap. Contoh: nama@email.com', '#tdEmail'], telefon: ['Nombor telefon tak lengkap. Contoh: 0123456789', '#tdTelefon'], tutup: ['Pertandingan ini dah tutup.'], setuju: ['Persetujuan kau belum sampai ke pelayan. Muat semula game dan cuba lagi.'] };
$('#tdBorang').onsubmit = async e => {
  e.preventDefault(); const b = $('#tdHantar'), n = bersihNama($('#tdRider').value), s = window.AR?.s, k = (() => { try { return JSON.parse(localStorage.getItem('akurider1'))?.kerja; } catch { } })(), kini = s?.main ? s : k || {};
  if (n.length < 2) { $('#tdRalat').textContent = 'Isi nama rider, sekurangnya 2 huruf.'; return $('#tdRider').focus(); } b.disabled = true; $('#tdRalat').textContent = '';
  const r = await panggil('sertai', { p_id: P.id, p_nama: $('#tdNama').value, p_email: $('#tdEmail').value, p_telefon: $('#tdTelefon').value, p_rider: n, p_wang: Math.round((kini.wang || 0) * 100) / 100, p_hantar: kini.hantar || 0 }); b.disabled = false;
  if (r.ok && r.isi === 'ok') { ingat.tulis('akurider_nama', n); await muat(); $('#tdTajuk').focus(); return; } const x = RALAT[r.isi]; $('#tdRalat').textContent = x?.[0] || 'Tak dapat dihantar. Semak internet dan cuba lagi.'; if (x?.[1]) $(x[1]).focus();
};
const bukaHubungi = jenis => { $('#hbSiap').hidden = true; $('#hbBorang').hidden = false; $('#hbRalat').textContent = ''; if (jenis) $('#hbJenis').value = jenis; bukaT($('#hubungi')); };
$('#hbBorang').onsubmit = async e => { e.preventDefault(); const b = $('#hbHantar'); b.disabled = true; $('#hbRalat').textContent = ''; const r = await panggil('hubungi', { p_jenis: $('#hbJenis').value, p_nama: $('#hbNama').value, p_hubung: $('#hbHubung').value, p_isi: $('#hbIsi').value }); b.disabled = false; if (r.ok && r.isi === 'ok') { $('#hbIsi').value = ''; $('#hbBorang').hidden = true; $('#hbSiap').hidden = false; $('#hubungi .tutup').focus(); } else $('#hbRalat').textContent = r.isi === 'isi' ? 'Isi semua ruang dulu. Mesej sekurangnya 5 huruf.' : r.isi === 'had' ? 'Terlalu banyak mesej hari ini. Cuba lagi esok.' : 'Tak dapat dihantar. Semak internet dan cuba lagi.'; };
kecil.onclick = async e => { const t = e.target.closest?.('.tukarNama'); bukaCarta(); if (t) $('#rkNama').focus(); }; jalur.onclick = $('#rkTanding').onclick = bukaTanding; $('#bHubungi').onclick = () => bukaHubungi(); $('#tdTaja').onclick = () => bukaHubungi('taja'); addEventListener('akurider:carta', bukaCarta); addEventListener('akurider:id', () => setTimeout(muat, 1500));
muat(); setInterval(() => { if (!document.hidden && $('#hud').hidden) muat(); }, 60000);
