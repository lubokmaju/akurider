"""Tetapan setiap bandar untuk paip peta. Bandar dipilih melalui pembolehubah BANDAR (lalai: kl)."""
import os
KOD=os.environ.get('BANDAR','kl')
KL=dict(pusat=(101.7112,3.1520),src='source/',data='data/',papan='textures/jalan')
JB=dict(pusat=(103.7625,1.4622),src='source/jb/',data='data/jb/',papan='textures/jalan_jb',
 # tinggi (m) bangunan yang data petanya tiada tinggi; anggaran ikut bilangan tingkat yang diketahui
 tinggi={'Johor Bahru City Square':27,'Menara JLand':165,'Komtar':104,'Komtar JBCC':30,'Suasana':138,'Amari':94,'The Coronade Residences':146,'Coronation Square':32,'Zenith Lifestyle Centre':30,'Menara Landmark':108,'TriTower Residences':128,'Twin Tower Residence':124,'KPJ Healthcare Tower':112,'Menara Bank Rakyat':52,'Johor Tower':66,'Menara Tjb':92,'Wisma Persekutuan':68,'Puteri Pan Pacific Hotel':62,'Merlin Tower':82,'Menara Public Bank':34,'Bank Negara Malaysia':26,'Grand Bluewave Hotel':64,'Skysuites at Meldrum HILL':112,'V Summerplace':126,'Sky Habitat @ Meldrum Hills':106,'Paragon Suites @ CIQ':104,'Menara MSC Cyberport':66,'Orchid View Condominium':58,'Apartment PDRM':44,'Istana Besar':12,'Bukit Timbalan':22,'Johor Bahru Sentral':19,'Bangunan Sultan Iskandar':36,'Bukit Chagar RTS Station':30,'Bukit Chagar Immigration and Customs Complex':30,'Sunway Multi-Storey Park-and-Ride':28,'Persada International Convention Center':24,'Gallaria@Kotaraya':30,'Menara Wisma Maria':58,'JB Waterfront':9,'KTM Muzium':8,'Kuil Kuno Johor':6,'R&F Mall':24,'R&F Marina Place':24,'Majlis Bandaraya Johor Bahru':24,'Masjid Al-Attas':12,'Dewan Jubli Intan Johor Bahru':10,'Mahkamah Seksyen/Majistret Johor Bahru':20,'Suruhanjaya Kehakiman':14,'Loji Rawatan Air Kumbahan Sungai Segget':16,'PE Stesen Suis JB Sentral Gerbang Selatan':7,'Klinik Pesakit Luar':14,'Johor International Convention':16},
 # bangunan tanpa nama yang jelas salah tinggi: (x,z,tinggi) titik di dalamnya, contoh jejantas JB Sentral ke CIQ
 titik=[(262,-205,12.5)],
 # rumah kedai warisan ikut gambar pemain: baris di jalan ini jadi dua tingkat; bucu = (x,z,nama,tinggi) bangunan khas
 warisan=('Jalan Tan Hiok Nee',9.5,'Warisan Tan Hiok Nee'),
 bucu=[(146,615,'Warisan Rumah Merah',8.6),(355,384,'Hotel Meldrum',23.6)],
 # nama papan jalan dalam data terlalu panjang untuk paparan
 nama=lambda n:'' if n=='CIQ' else 'Tambak Johor' if 'Causeway' in n or n.startswith('Tambak') else 'Laluan CIQ' if 'CIQ' in n else 'Lebuhraya EDL' if 'Penyuraian' in n else n,
 buang={'Basikal dan Basikal Pedal'})
C=dict(kl=KL,jb=JB)[KOD]
