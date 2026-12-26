// Tetapan yang senang diubah: nama platform, warna, harga, had masa.
export const PLATFORM = [
  { id: 'kejap', nama: 'Kejap', warna: '#12a150', gelap: '#0b5e31', ket: 'Makanan dan barang, laju siap laju sampai' },
  { id: 'tapau', nama: 'Tapau', warna: '#e2247c', gelap: '#8d124b', ket: 'Makanan panas dari gerai sampai pejabat' },
  { id: 'angkut', nama: 'Angkut', warna: '#f07a13', gelap: '#96480a', ket: 'Barang segala jenis, bayaran lebih tinggi' },
];
export const PAKAIAN = [{ id: 'jaket', nama: 'Jaket penuh' }, { id: 'tshirt', nama: 'Baju T' }, { id: 'rompi', nama: 'Rompi' }];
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
  tinggi: { nama: 'Tinggi', muka: 1024, pokok: 1, pokokDekat: 220, pandang: 1600, bayang: 4096, jarakBayang: 130, hujan: 6000, pantul: .6, bloom: 1, msaa: 4, dpr: 1.75, kereta: 70, orang: 44, jauh: 5600 },
};
