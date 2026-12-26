// Bandar yang ada dalam permainan. Hanya peta bandar yang dipilih dimuat turun.
export const KOTA = {
  kl: {
    id: 'kl', nama: 'Kuala Lumpur', pendek: 'KL', ket: 'Bukit Bintang ke KLCC', data: 'data/', papan: 'textures/jalan.webp', kedai: 'textures/kedai.webp', utama: 'Jalan Bukit Bintang', mula: [70, 700], pentas: ['Jalan Alor', .45], tanglung: /^(Jalan Alor|Changkat Bukit Bintang)$/, rel: 9.2, malam: /Bukit Bintang|Imbi/, subuh: null, iklan: ['JOM KUALA LUMPUR', 'Bukit Bintang tak pernah tidur'],
    kotor: { 'Jalan Tun Razak': 1, 'Jalan Ampang': 1, 'Jalan Sultan Ismail': 1, 'Jalan Bukit Bintang': .9, 'Jalan Imbi': .8, 'Jalan Pudu': .7, 'Jalan Raja Chulan': .7, 'Jalan P. Ramlee': .6 },
    /** tempat solat [jenis, nama, x, z] daripada data peta sebenar; yang jelas tersalah letak dalam data dibuang */
    ibadat: [
      ['masjid', 'Masjid As-Syakirin KLCC', 587, -618], ['surau', 'Surau Ar-Rahman', -434, -835], ['surau', 'Surau MaTiC', -419, -486], ['surau', 'Surau Shangri-La', -533, -199], ['surau', 'Surau Bangunan AmBank', -515, 188],
      ['surau', 'Surau Menara Prestige', -143, -402], ['surau', 'Surau Menara Etiqa', 40, -186], ['surau', 'Surau Permata Sapura', 247, -121], ['surau', 'Surau ExxonMobil', 451, -240], ['surau', 'Surau Hotel Pullman', 363, 213],
      ['surau', 'Surau MYTR', 663, 474], ['surau', 'Surau Bangladesh', -194, 398], ['surau', 'Surau Plaza Low Yat', -151, 874], ['surau', 'Surau Menara Public Bank', 23, -760], ['surau', 'Surau Al-Muhsinin KLCC', 16, -645],
    ],
  },
  jb: {
    id: 'jb', nama: 'Johor Bahru', pendek: 'JB', ket: 'JB Sentral, City Square, CIQ dan Tambak', data: 'data/jb/', papan: 'textures/jalan_jb.webp', kedai: 'textures/kedai_jb.webp', utama: 'Jalan Wong Ah Fook', mula: [150, 134], pentas: ['Jalan Tan Hiok Nee', .5], tanglung: /^(Jalan Tan Hiok Nee|Jalan Dhoby)$/, rel: 15.5, dek: true, /* gerbang jalan: [x, z, arah jalan dx, dz, separuh bukaan] */ gerbang: [57, 664, -.934, .357, 4.9], lampuKlasik: ['Jalan Tan Hiok Nee', 'Jalan Wong Ah Fook'], gerai: { had: 430, /* [jalan, paling banyak gerai tambahan] */ pasar: [['Jalan Meldrum', 40], ['Jalan Segget', 45], ['Jalan Tan Hiok Nee', 30], ['Jalan Dhoby', 20], ['Jalan Siu Nam', 20], ['Jalan Siu Koon', 15], ['Jalan Wong Ah Fook', 45], ['Jalan Trus', 32], ['Jalan Station', 15], ['Jalan Lumba Kuda', 15], ['Jalan Jim Quee', 15], ['Jalan Pahang', 12], ['Jalan Ibrahim', 15], ['Jalan Ungku Puan', 15]] }, malam: /Wong Ah Fook|Tun Abdul Razak|CIQ|Tambak/, subuh: /Tun Abdul Razak|CIQ|Tambak|Lingkaran/, iklan: ['JOM JOHOR BAHRU', 'Jumpa di Wong Ah Fook'],
    kotor: { 'Jalan Wong Ah Fook': 1, 'Jalan Tun Abdul Razak': 1, 'Tambak Johor': 1, 'Laluan CIQ': 1, 'Jalan Tebrau': .9, 'Jalan Lingkaran Dalam': .9, 'Jalan Station': .8, 'Jalan Ismail Sultan': .7, 'Jalan Ibrahim': .6, 'Jalan Trus': .6, 'Jalan Meldrum': .6 },
    ibadat: [['masjid', 'Masjid Al-Attas', -152, -348], ['masjid', 'Masjid Bukit Chagar', 424, -588], ['masjid', 'Masjid An-Nur Kotaraya', 34, 233], ['masjid', 'Masjid India', 83, 571], ['surau', 'Surau Ittihad Mariam', -618, -620]],
  },
  ipoh: {
    id: 'ipoh', nama: 'Ipoh', pendek: 'Ipoh', ket: 'Stesen Keretapi, Pekan Lama dan Pekan Baru', data: 'data/ipoh/', papan: 'textures/jalan_ipoh.webp', kedai: 'textures/kedai_ipoh.webp', utama: 'Jalan Sultan Idris Shah', mula: [-512, -30], pentas: ['Jalan Panglima', .5], tanglung: /^(Jalan Panglima|Lorong Panglima|Market Lane|Jalan Market)$/, topi: /^(Jalan|Lorong) Panglima$/, air: 0x5a5a3c, dek: true, lampuKlasik: ['Jalan Panglima Bukit Gantang Wahab', 'Jalan Dato Sagor', 'Jalan Sultan Yusuf'],
    gerai: { had: 430, pasar: [['Jalan Dato Tahwil Azar', 40], ['Jalan Yau Tet Shin', 40], ['Jalan Bandar Timah', 35], ['Jalan Bijeh Timah', 30], ['Jalan Market', 20], ['Jalan Theatre', 25], ['Jalan Sultan Yusuf', 25], ['Jalan Leong Sin Nam', 20]] }, malam: /Dato Tahwil Azar|Yau Tet Shin|Sultan Idris Shah|Sultan Iskandar/, subuh: null, iklan: ['JOM IPOH', 'Pekan lama, rasa baru'],
    kotor: { 'Jalan Sultan Idris Shah': 1, 'Jalan Sultan Iskandar': 1, 'Jalan Raja Ekram': .9, 'Jalan Panglima Bukit Gantang Wahab': .9, 'Jalan Sultan Yusuf': .8, 'Jalan Dato Onn Jaafar': .8, 'Jalan Raja Musa Aziz': .8, 'Jalan Leong Boon Swee': .7, 'Jalan Yang Kalsom': .7, 'Jalan Tun Abdul Razak': .7 },
    // bukit batu kapur di kaki langit dan papan nama di lerengnya: pemandangan sahaja, kedudukan anggaran
    bukit: [[1750, -1500, 430, 230], [2250, -1050, 480, 290], [1500, -420, 330, 190], [2450, 260, 520, 300], [2150, 980, 400, 230], [1500, -2150, 460, 250], [-3300, -900, 900, 420], [-3500, 500, 1000, 470]], papanBukit: [1195, 112, -300, -1.4, 210, 'IPOH'],
    ibadat: [['masjid', 'Masjid Sultan Idris Shah II', -352, 95], ['masjid', 'Masjid Pakistani Ipoh', -332, 317], ['masjid', 'Masjid Paloh', -206, 788], ['masjid', 'Masjid India Muslim', -146, -324], ['masjid', 'Masjid Panglima Kinta', 197, 386], ['masjid', 'Masjid Abu Bakar', 484, 466]],
  },
  alor: {
    id: 'alor', nama: 'Alor Setar', pendek: 'Alor Setar', ket: 'Masjid Zahir, Menara Alor Setar dan Pekan Rabu', data: 'data/alor/', papan: 'textures/jalan_alor.webp', kedai: 'textures/kedai_alor.webp', utama: 'Lebuhraya Darul Aman', mula: [-243, 100], pentas: ['Lebuhraya Darul Aman', .5], tanglung: /^(Jalan Penjara Lama|Jalan Tunku Yaakob)$/, air: 0x4d5a36, dek: true, lampuKlasik: ['Jalan Raja', 'Jalan Penjara Lama'], huruf: [-212, 114, -.28, 17, 'Alor Setar'],
    gerai: { had: 400, pasar: [['Jalan Tunku Ibrahim', 50], ['Jalan Langgar', 45], ['Jalan Penjara Lama', 30], ['Jalan Raja', 25], ['Jalan Tunku Yaakob', 30], ['Jalan Kampung Perak', 25], ['Jalan Tunku Abdul Rahman Putra', 25], ['Jalan Kota', 20]] }, malam: /Darul Aman|Tunku Ibrahim|Pintu Sepuluh/, subuh: null, iklan: ['JOM ALOR SETAR', 'Jumpa di Pekan Rabu'],
    kotor: { 'Lebuhraya Darul Aman': 1, 'Lebuhraya Sultan Abdul Halim': .9, 'Jalan Langgar': .9, 'Jalan Tunku Ibrahim': .8, 'Jalan Stadium': .8, 'Jalan Sultan Badlishah': .8, 'Jalan Telok Wanjah': .8, 'Jalan Tunku Abdul Rahman Putra': .7, 'Jalan Pintu Sepuluh': .6 },
    bukit: [[-2300, -3300, 420, 210]],
    ibadat: [['masjid', 'Masjid Zahir', -321, 82], ['masjid', 'Masjid Nagore', -353, 427], ['masjid', 'Masjid Alor Merah', -246, -577], ['masjid', 'Masjid Al Aqla', -371, 4], ['surau', 'Surau IPD Kota Setar', 381, 141]],
  },
};
const KUNCI = 'akurider_bandar', sah = k => Object.hasOwn(KOTA, k || '') ? k : null; let simpan = null;
const pautan = sah(new URLSearchParams(location.search).get('bandar')); try { if (pautan) localStorage.setItem(KUNCI, pautan); simpan = sah(localStorage.getItem(KUNCI)); } catch { }
export const kota = KOTA[pautan || simpan || 'kl'];
/** tukar bandar: simpan pilihan dan muat semula dengan peta baru; kod = bilik kawan untuk dimasuki */
export function pindah(id, kod) { if (!sah(id)) return; try { localStorage.setItem(KUNCI, id); } catch { } const u = new URL('./', location.href); u.searchParams.set('bandar', id); if (kod) u.searchParams.set('bilik', kod); location.replace(u); }
if (pautan) { const u = new URL(location.href); u.searchParams.delete('bandar'); history.replaceState(null, '', u); }
