// Tetapan yang senang diubah: nama platform, warna, harga, had masa.
export const PLATFORM = [
  { id: 'kejap', nama: 'Kejap', warna: '#12a150', gelap: '#0b5e31', ket: 'Makanan dan barang, laju siap laju sampai' },
  { id: 'tapau', nama: 'Tapau', warna: '#e2247c', gelap: '#8d124b', ket: 'Makanan panas dari gerai sampai pejabat' },
  { id: 'angkut', nama: 'Angkut', warna: '#f07a13', gelap: '#96480a', ket: 'Barang segala jenis, bayaran lebih tinggi' },
];
export const PAKAIAN = [{ id: 'jaket', nama: 'Jaket penuh' }, { id: 'tshirt', nama: 'Baju T' }, { id: 'rompi', nama: 'Rompi' }];
// Motor: nama senang diubah. laju m/s, pecut/brek m/s², lincah = selekoh. Warna pertama ialah warna asal.
export const MOTOR = [
  { id: 'kapcai', nama: 'Ekslima 110', ket: 'Kapcai klasik, jimat dan tahan lasak', laju: 26.5, pecut: 4.3, brek: 8.6, lincah: 7.2, H: [.815, .17], kaki: [.205, .335, .06], cond: .13, kotak: 1.045, bunyi: { f: 1, v: 1 }, warna: ['#c4252a', '#1c4f9c', '#1d1f22', '#1f7a4d'] },
  { id: 'lejen', nama: 'Lejen 115', ket: 'Lembut dibawa, sedap untuk sehari suntuk', laju: 28, pecut: 4.6, brek: 9.2, lincah: 7.4, H: [.822, .17], kaki: [.205, .335, .06], cond: .12, kotak: 1.092, bunyi: { f: .96, v: .9 }, warna: ['#2874a0', '#8e1b22', '#24262a', '#b8bcc0'] },
  { id: 'ombak', nama: 'Ombak 125', ket: 'Seimbang: laju, jimat, brek cakera', laju: 29.5, pecut: 5, brek: 9.6, lincah: 7.5, H: [.822, .17], kaki: [.205, .335, .06], cond: .13, kotak: 1.092, bunyi: { f: .92, v: 1 }, warna: ['#c0262c', '#1b56a8', '#222428', '#d9a21b'] },
  { id: 'suku', nama: 'Waisuku 150', ket: 'Pecut laju, tajam di selekoh', laju: 35, pecut: 6.6, brek: 10.6, lincah: 8.3, H: [.838, .18], kaki: [.205, .355, .08], cond: .20, kotak: 1.148, bunyi: { f: 1.12, v: 1.25 }, warna: ['#1a4bb0', '#1c1e21', '#c9ccd0', '#2aa39a'] },
  { id: 'rs', nama: 'Aresah 150', ket: 'Paling laju, brek paling kuat', laju: 36.5, pecut: 6.3, brek: 11, lincah: 8, H: [.840, .18], kaki: [.205, .355, .08], cond: .21, kotak: 1.143, bunyi: { f: 1.2, v: 1.2 }, warna: ['#c81f28', '#1d1f23', '#14408f', '#e07b14'] },
  { id: 'fz', nama: 'Efzi 150', ket: 'Naked bertangki, tenang waktu laju', laju: 35.5, pecut: 6.1, brek: 10.6, lincah: 8.1, H: [.840, .18], kaki: [.205, .355, .08], cond: .17, kotak: 1.148, bunyi: { f: 1.06, v: 1.2 }, warna: ['#1a59b8', '#b81c24', '#1d1f22', '#c9ccd0'] },
  { id: 'fz2', nama: 'Efzi 150 Baru', ket: 'Generasi baru, muka tajam, tarikan kuat', laju: 36, pecut: 6.4, brek: 10.8, lincah: 8.2, H: [.840, .18], kaki: [.205, .355, .08], cond: .18, kotak: 1.143, bunyi: { f: 1.10, v: 1.2 }, warna: ['#ecebe8', '#1d1f22', '#1a4bb0', '#a81a22'] },
  { id: 'renjer', nama: 'Renjer Max 130', ket: 'Tayar berketul, tahan jalan berlubang', lasak: 1, laju: 27.5, pecut: 5, brek: 9.4, lincah: 7.7, H: [.826, .17], kaki: [.205, .342, .06], cond: .08, kotak: 1.092, bunyi: { f: .90, v: 1.05 }, warna: ['#557f73', '#b9a47c', '#25272a', '#b5452a'] },
  { id: 'cub', nama: 'Lampu Bulat 70', ket: 'Klasik lama, perlahan tetapi penuh gaya', laju: 21.5, pecut: 3.5, brek: 7.4, lincah: 7.3, H: [.815, .17], kaki: [.205, .342, .06], cond: .09, kotak: 1.060, bunyi: { f: 1.10, v: .85 }, warna: ['#4e5358', '#1c3266', '#a3262b', '#5d8f86'] },
  { id: 'elektrik', nama: 'Senyap-E', ket: 'Skuter elektrik, senyap dan terus pecut', laju: 22.5, pecut: 5.8, brek: 9, lincah: 8.4, H: [.850, .25], kaki: [.115, .385, -.10], cond: .05, kotak: 1.080, bunyi: { f: 1, v: .5, elektrik: 1 }, warna: ['#cbdcd2', '#e8e6df', '#2b2e33', '#e79aa8'] },
];
export const SASARAN = [50, 100, 200];
export const BAYAR = { makanan: { asas: 6, km: 1.5 }, barang: { asas: 8, km: 1.8 }, laju: { asas: 10, km: 2 } };
export const MASA_LAJU = 12;            // 1 minit sebenar = 12 minit dalam permainan
export const KAMERA = [{ id: 'dekat', nama: 'Belakang dekat' }, { id: 'jauh', nama: 'Belakang jauh' }, { id: 'mata', nama: 'Mata rider' }, { id: 'depan', nama: 'Depan' }, { id: 'atas', nama: 'Atas' }, { id: 'bebas', nama: 'Pusing bebas' }];
export const KOTOR = { 'Jalan Tun Razak': 1, 'Jalan Ampang': 1, 'Jalan Sultan Ismail': 1, 'Jalan Bukit Bintang': .9, 'Jalan Imbi': .8, 'Jalan Pudu': .7, 'Jalan Raja Chulan': .7, 'Jalan P. Ramlee': .6 };
/** tahap sesak 0..1 ikut jam dan jalan */
export function sesak(nama, jam, hujan = 0) {
  const p = KOTOR[nama] ?? .25, b = (a, z, k) => jam > a && jam < z ? k * Math.min(1, (jam - a) * 1.6, (z - jam) * 1.6) : 0;
  let s = Math.max(.12, b(7, 9.7, .85), b(11.9, 14.2, .55), b(16.4, 19.7, 1)); if (/Bukit Bintang|Imbi/.test(nama)) s = Math.max(s, b(19.5, 24, .8)); return Math.min(1, s * p + hujan * .22);
}
export const TAHAP = {
  rendah: { nama: 'Rendah', muka: 512, pokok: .55, pokokDekat: 70, pandang: 700, bayang: 1024, jarakBayang: 60, hujan: 1400, pantul: 0, bloom: 0, msaa: 0, dpr: 1, kereta: 26, orang: 14, jauh: 3400 },
  sederhana: { nama: 'Sederhana', muka: 512, pokok: .85, pokokDekat: 120, pandang: 1000, bayang: 2048, jarakBayang: 85, hujan: 3000, pantul: .35, bloom: 1, msaa: 0, dpr: 1.25, kereta: 44, orang: 26, jauh: 4500 },
  tinggi: { nama: 'Tinggi', kelam: 1, muka: 1024, pokok: 1, pokokDekat: 220, pandang: 1600, bayang: 4096, jarakBayang: 130, hujan: 6000, pantul: .6, bloom: 1, msaa: 4, dpr: 1.75, kereta: 70, orang: 44, jauh: 5600 },
};
/** tempat solat [jenis, nama, x, z] daripada data peta sebenar; yang jelas tersalah letak dalam data dibuang */
export const IBADAT = [
  ['masjid', 'Masjid As-Syakirin KLCC', 587, -618], ['surau', 'Surau Ar-Rahman', -434, -835], ['surau', 'Surau MaTiC', -419, -486], ['surau', 'Surau Shangri-La', -533, -199], ['surau', 'Surau Bangunan AmBank', -515, 188],
  ['surau', 'Surau Menara Prestige', -143, -402], ['surau', 'Surau Menara Etiqa', 40, -186], ['surau', 'Surau Permata Sapura', 247, -121], ['surau', 'Surau ExxonMobil', 451, -240], ['surau', 'Surau Hotel Pullman', 363, 213],
  ['surau', 'Surau MYTR', 663, 474], ['surau', 'Surau Bangladesh', -194, 398], ['surau', 'Surau Plaza Low Yat', -151, 874], ['surau', 'Surau Menara Public Bank', 23, -760], ['surau', 'Surau Al-Muhsinin KLCC', 16, -645],
];
/** makanan: kos RM, kenyang = tambah perut, minit = masa makan */
export const JUADAH = [
  { id: 'burger', nama: 'Burger', kos: 7, kenyang: 45, minit: 12, warna: '#b3261e', kedai: ['Burger Bakar Abang Man', 'Burger Tepi Jalan'] },
  { id: 'kandar', nama: 'Nasi kandar', kos: 10, kenyang: 65, minit: 20, warna: '#1d6b3a', kedai: ['Nasi Kandar Kampung', 'Nasi Kandar Pak Mail'] },
  { id: 'lemak', nama: 'Nasi lemak', kos: 5, kenyang: 45, minit: 12, warna: '#8a5a12', kedai: ['Nasi Lemak Wangi', 'Warung Mak Teh'] },
  { id: 'mi', nama: 'Mi goreng', kos: 7, kenyang: 50, minit: 15, warna: '#c4570c', kedai: ['Mi Mamak Corner', 'Mi Goreng Seri'] },
  { id: 'ayam', nama: 'Ayam goreng', kos: 12, kenyang: 60, minit: 15, warna: '#a3341a', kedai: ['Ayam Goreng Rangup'] },
  { id: 'roti', nama: 'Roti canai', kos: 3, kenyang: 28, minit: 10, warna: '#234f8f', kedai: ['Roti Canai Kencang', 'Kopitiam Ah Weng'] },
];
export const MINUMAN = [['Air mineral, RM2', 2, 55, 3, 0], ['Teh ais, RM3', 3, 45, 5, 6], ['Air isotonik, RM4', 4, 70, 3, 10], ['Roti dan susu, RM5', 5, 40, 5, 6, 22]]; // nama, kos, air, minit, tenaga, perut
/** kadar susut setiap saat bermain */
export const SUSUT = { perut: .09, air: .12, lega: .085 };
