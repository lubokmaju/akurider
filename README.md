# Aku Rider

Permainan 3D rider penghantaran di enam bandar sebenar: Kuala Lumpur (Bukit Bintang ke KLCC), Johor Bahru (JB Sentral, City Square, CIQ dan Tambak), Ipoh (Stesen Keretapi, Pekan Lama dan Pekan Baru), Alor Setar (Masjid Zahir, Menara Alor Setar dan Pekan Rabu), Kota Bharu (Pasar Besar Siti Khadijah, Masjid Muhammadi, KB Mall) dan Kuala Terengganu (Pasar Payang, Kampung Cina, jambatan angkat).

**Main terus:** https://lubokmaju.github.io/akurider/

**Main dari salinan sendiri:** hidangkan folder ini dengan mana-mana pelayan web (contoh `python3 -m http.server`) dan buka `index.html`. Tiada langkah bina.

| Kawalan | Komputer | Telefon |
|---|---|---|
| Gas, brek, undur | W / S atau ↑ / ↓, X | Pulas (tarik ke bawah) atau butang, pilih dalam Laras |
| Belok | A / D atau ← / → | tuas kiri: atas ke kanan, bawah ke kiri. Sengetkan phone ke arah sama untuk belok lebih tajam (`src/iring.js`, tukar dalam Laras) |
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


## Video selingan, minyak dan bonus

- `src/klip.js`: babak pendek (3 hingga 6 saat) yang dilakon rider pemain: ambil, hantar, pam tayar, pimpin melintas, tunda motor, angkat orang jatuh, isi minyak, solat, makan, minum, bengkel, rehat. Boleh dilangkau, atau ditutup dalam menu Jeda
- `src/pam.js`: tujuh stesen minyak setiap bandar, tapak dicari automatik di tanah lapang tepi jalan. Tangki penuh tahan lebih kurang 18 km
- Job bonus RM20 hingga RM30 keluar sekali-sekala (`BONUS` dalam `src/kerja.js`)

## Bandar
- `src/kota.js` senarai bandar: titik mula, jalan utama, jalan sesak, tempat solat, fail peta. Hanya peta bandar yang dipilih dimuat turun
- `src/mercu_jb.js` mercu tanda Johor Bahru. City Square, gerbang dan kedai warisan Tan Hiok Nee, serta hotel di Meldrum dibina ikut gambar jalan. Data peta JB tiada tinggi bangunan, jadi tinggi dianggar daripada bilangan tingkat, jenis dan luas bangunan (`tools/bandar_cfg.py`)
- Bina semula peta: `BANDAR=jb python tools/bake_map.py`, kemudian `tools/bina_laman.py` dan `tools/bina_tekstur.py` dengan `BANDAR` yang sama. `tools/ambil_peta.py` memuat turun data mentah kawasan baru
- `src/mercu_utara.js` mercu tanda Ipoh dan Alor Setar, dibina ikut gambar. Tinggi kebanyakan bangunan ialah anggaran. Bukit batu kapur dan papan IPOH di kaki langit ialah pemandangan sahaja, kedudukannya anggaran
- `src/mercu_timur.js` mercu tanda Kota Bharu dan Kuala Terengganu. Tapak ikut data peta, tetapi tinggi, warna dan butiran muka ialah tafsiran sendiri (belum ada gambar rujukan). Jambatan angkat diberi pusingan U di hujung utara kerana seberang sungai di luar kawasan main
- Data peta kadang menyatukan sebaris rumah kedai; `tools/bake_map.py` memecahkannya semula kepada lot kira-kira 6 m di jalan warisan
- Data laluan kereta api ringan di JB ialah laluan RTS

## Main bersama
- Bilik ikut bandar: kawan yang beri kod dari bandar lain, game tawarkan untuk pindah
- `src/talian.js` sambungan (Supabase temukan pemain, WebRTC bawa gerakan), `src/riderlain.js` rider lain dalam bandar, `src/ramai.js` skrin bilik dan sapaan, `src/suara.js` mik bilik, `src/acara.js` konvoi dan lumba hantar
- Suara guna sambungan WebRTC yang sama. Mik tertutup secara asal dan mati bila keluar bilik
- Konvoi dan lumba tidak memberi duit, sebab keputusannya dikira di peranti pemain dan tak boleh dicampur dengan carta atau pertandingan. Job dan tempat asal rider dipulangkan selepas acara
- Satu bilik 8 rider. Rider lain tak berlanggar dengan kau. Trafik, cuaca dan jam dijana di peranti masing-masing
- Tiada pelayan TURN, jadi sesetengah rangkaian telefon tak dapat bersambung antara satu sama lain

## Kredit
- Data peta © penyumbang [OpenStreetMap](https://www.openstreetmap.org/copyright), melalui [Overture Maps](https://overturemaps.org), lesen ODbL
- [three.js](https://threejs.org) (MIT), fon Bowlby One dan Rubik (OFL)
- Langit, permukaan jalan, kaki lima dan kesan dinding: imbasan sebenar daripada [Poly Haven](https://polyhaven.com) (CC0); daun: [ambientCG](https://ambientcg.com) (CC0). Diproses oleh `tools/bahan_imbasan.py`
- Rider dan orang: [MakeHuman](http://www.makehumancommunity.org) base mesh, rig dan pemberat (CC0), baju dan peralatan dibina khas
- Azan (`data/azan.mp3`): [Eid al-Fitr Fajr azan at Malmö Mosque](https://commons.wikimedia.org/wiki/File:Eid_al-Fitr_Fajr_azan_at_Malm%C3%B6_Mosque_-_19_August_2012.webm), Islamic Center Malmö, Besim Azemi, Barakah, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Dipotong kepada empat takbir pertama, diselaraskan kuatnya
- Suara orang dan hon angin bas: [ElevenLabs](https://elevenlabs.io) (elevenlabs.io), pelan percuma: bukan untuk kegunaan komersial
- Radio: siaran awam milik stesen masing-masing, dimainkan terus dari pelayan mereka
- Model motor, kereta dan muka bangunan dibina khas untuk permainan ini. Semua nama kedai dan platform adalah rekaan.
