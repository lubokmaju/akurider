// Simpan game dalam telefon. Internet dulu (guna ETag, jadi fail yang sama tak dimuat turun semula); tanpa internet atau talian lembap, guna simpanan.
const SIMPAN = 'aku-rider-23', ASAS = new URL('./', self.location).href;
const punya = u => u.startsWith(ASAS) && !u.includes('/sw.js');
const kunci = u => { const q = new URL(u); q.search = q.hash = ''; if (q.pathname.endsWith('/index.html')) q.pathname = q.pathname.slice(0, -10); return q.href; };
async function simpan(k, r) { try { const c = await caches.open(SIMPAN), l = await c.match(k), e = r.headers.get('etag') || r.headers.get('last-modified'); if (l && e && e === (l.headers.get('etag') || l.headers.get('last-modified'))) return; await c.put(k, r); } catch { /* ruang penuh: game tetap jalan melalui internet */ } }
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil((async () => { for (const n of await caches.keys()) if (n.startsWith('aku-rider-') && n !== SIMPAN) await caches.delete(n); await self.clients.claim(); })()));
self.addEventListener('fetch', e => {
  const q = e.request; if (q.method !== 'GET' || !punya(q.url) || q.headers.has('range')) return; const k = kunci(q.url);
  e.respondWith((async () => {
    const net = fetch(q.mode === 'navigate' ? q.url : q, { cache: 'no-cache' }).then(r => { if (r.ok) e.waitUntil(simpan(k, r.clone())); return r; }); net.catch(() => { });
    const lama = await (await caches.open(SIMPAN)).match(k); if (!lama) return net;
    try { const r = await Promise.race([net, new Promise((_, no) => setTimeout(no, 5000, new Error('lembap')))]); return r.ok ? r : lama; } catch { return lama; }
  })());
});
// lawatan pertama: halaman hantar senarai fail yang dah dimuat supaya lawatan kedua boleh tanpa internet
self.addEventListener('message', e => { if (Array.isArray(e.data?.fail)) e.waitUntil((async () => { const c = await caches.open(SIMPAN); for (const u of e.data.fail) { if (typeof u !== 'string' || !punya(u)) continue; const k = kunci(u); if (await c.match(k)) continue; try { const r = await fetch(u); if (r.ok) await c.put(k, r); } catch { } } e.source?.postMessage({ siap: 1 }); })()); });
