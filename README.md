# Aku Rider

Permainan 3D rider penghantaran di Kuala Lumpur sebenar. Jalan contoh: Bukit Bintang ke KLCC.

**Main:** hidangkan folder ini dengan mana-mana pelayan web (contoh `python3 -m http.server`) dan buka `index.html`. Tiada langkah bina.

| Kawalan | Komputer | Telefon |
|---|---|---|
| Gas, brek | W / S atau ↑ / ↓ | butang kanan |
| Belok | A / D atau ← / → | gelongsor kiri |
| Kamera, hon (tekan lama), baju hujan | C, H, B | butang skrin |
| Ambil job, buat tindakan, jeda | 1–3, E, P | sentuh |

## Isi folder
- `src/tetapan.js` nama platform, warna, harga, waktu sesak dan tahap gambar (senang diubah)
- `src/bandar.js` bandar, `src/langit.js` cuaca, `src/pemain.js` motor dan kamera, `src/trafik.js` kereta dan orang, `src/kerja.js` job dan halangan, `src/utama.js` menu dan gelung permainan
- Senarai motor (nama, laju, pecut, brek, lincah, warna) ada dalam `MOTOR` di `src/tetapan.js`. Model dibina oleh `tools/bina_motor.py` (kapcai klasik) dan `tools/bina_motor_lain.py <nama>`; selepas itu jalankan `tools/bungkus_model.py`
- `tools/` skrip Python dan Blender yang menghasilkan peta, model dan tekstur
- `source/` data peta mentah kawasan contoh

## Kredit
- Data peta © penyumbang [OpenStreetMap](https://www.openstreetmap.org/copyright), melalui [Overture Maps](https://overturemaps.org), lesen ODbL
- [three.js](https://threejs.org) (MIT), fon Bowlby One dan Rubik (OFL)
- Model motor, rider, kereta dan muka bangunan dibina khas untuk permainan ini. Semua nama kedai dan platform adalah rekaan.
