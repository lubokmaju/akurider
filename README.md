# Aku Rider

Permainan 3D rider penghantaran di Kuala Lumpur sebenar. Jalan contoh: Bukit Bintang ke KLCC.

**Main terus:** https://lubokmaju.github.io/akurider/

**Main dari salinan sendiri:** hidangkan folder ini dengan mana-mana pelayan web (contoh `python3 -m http.server`) dan buka `index.html`. Tiada langkah bina.

| Kawalan | Komputer | Telefon |
|---|---|---|
| Gas, brek, undur | W / S atau ↑ / ↓, X | Pulas (tarik ke bawah) atau butang, pilih dalam Laras |
| Belok | A / D atau ← / → | tuas kiri: atas ke kanan, bawah ke kiri |
| Kamera, hon (tekan lama), baju hujan | C, H, B | butang skrin |
| Keadaan badan, radio | R, M (`,` dan `.` tukar stesen) | butang skrin |
| Ambil job, buat tindakan, jeda | 1–3, E, P | sentuh |

**Pasang:** buka laman game dengan Chrome di Android dan tekan **Pasang**. Lepas sekali dimuat, game boleh dibuka tanpa internet (kecuali radio). `manifest.webmanifest`, `sw.js`, `src/pasang.js` dan `ikon/` mengurus pemasangan.

## Isi folder
- `src/tetapan.js` nama platform, warna, harga, waktu sesak dan tahap gambar (senang diubah)
- `src/bandar.js` bandar, `src/langit.js` cuaca, `src/pemain.js` motor dan kamera, `src/trafik.js` kereta dan orang, `src/kerja.js` job dan halangan, `src/hidup.js` lapar, dahaga, tandas dan rehat, `src/masjid.js` Masjid As-Syakirin, `src/mercu.js` Lot 10 dan Pavilion, `src/laman.js` kawasan lapang dan gerai, `src/radio.js` dan `src/stesen.js` radio langsung, `src/rider.js` gerak badan rider, `src/kira.js` sambungan Supabase dan kiraan pemain, `src/setuju.js` persetujuan, `src/akaun.js` akaun Google dan simpanan awan, `src/rekod.js` carta kutipan, pertandingan dan borang hubungi, `admin.html` laman pengurus (perlu log masuk), `laporan.html` laporan awam pertandingan, `src/utama.js` menu dan gelung permainan
- `JUADAH`, `MINUMAN`, `SUSUT` dan `IBADAT` dalam `src/tetapan.js` mengatur makanan, minuman, kadar lapar dan tempat solat. Kedudukan kedai makan dan tandas awam dipilih oleh permainan, bukan lokasi sebenar
- Senarai motor (nama, laju, pecut, brek, lincah, warna) ada dalam `MOTOR` di `src/tetapan.js`. Model dibina oleh `tools/bina_motor.py` (kapcai klasik), `tools/bina_motor_lain.py <nama>` (rim aloi) dan `tools/bina_motor_klasik.py <nama>` (rim jejari: renjer, cub); selepas itu jalankan `tools/bungkus_model.py`
- `tools/` skrip Python dan Blender yang menghasilkan peta, model dan tekstur
- `source/` data peta mentah kawasan contoh

## Main bersama
- `src/talian.js` sambungan (Supabase temukan pemain, WebRTC bawa gerakan), `src/riderlain.js` rider lain dalam bandar, `src/ramai.js` skrin bilik dan sapaan
- Satu bilik 8 rider. Rider lain tak berlanggar dengan kau. Trafik, cuaca dan jam dijana di peranti masing-masing
- Tiada pelayan TURN, jadi sesetengah rangkaian telefon tak dapat bersambung antara satu sama lain

## Kredit
- Data peta © penyumbang [OpenStreetMap](https://www.openstreetmap.org/copyright), melalui [Overture Maps](https://overturemaps.org), lesen ODbL
- [three.js](https://threejs.org) (MIT), fon Bowlby One dan Rubik (OFL)
- Langit, permukaan jalan, kaki lima dan kesan dinding: imbasan sebenar daripada [Poly Haven](https://polyhaven.com) (CC0); daun: [ambientCG](https://ambientcg.com) (CC0). Diproses oleh `tools/bahan_imbasan.py`
- Rider dan orang: [MakeHuman](http://www.makehumancommunity.org) base mesh, rig dan pemberat (CC0), baju dan peralatan dibina khas
- Suara orang dan hon angin bas: [ElevenLabs](https://elevenlabs.io) (elevenlabs.io), pelan percuma: bukan untuk kegunaan komersial
- Radio: siaran awam milik stesen masing-masing, dimainkan terus dari pelayan mereka
- Model motor, kereta dan muka bangunan dibina khas untuk permainan ini. Semua nama kedai dan platform adalah rekaan.
