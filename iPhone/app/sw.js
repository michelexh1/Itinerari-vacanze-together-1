// generato da build.py: non modificare a mano
const V = 'itin-20270101-113712';
const FILES = [
"./",
"agg.js",
"build.js",
"car-fraunces-latin-ext.woff2",
"car-fraunces-latin.woff2",
"car-fraunces-vietnamese.woff2",
"car-inter-cyrillic.woff2",
"car-inter-greek.woff2",
"car-inter-latin-ext.woff2",
"car-inter-latin.woff2",
"car-inter-vietnamese.woff2",
"car-licenza.txt",
"en.html",
"icon-180.png",
"icon-192.png",
"icon-512.png",
"icon-logo-192.png",
"icon-logo-512.png",
"icon.png",
"index.html",
"jspdf.umd.min.js",
"manifest.webmanifest",
"pdfjs.min.js",
"pdfjs.worker.min.js",
"qrcode.js"
];
self.addEventListener('install', e => { e.waitUntil(caches.open(V).then(c => c.addAll(FILES.map(f => new Request(f, { cache: 'reload' }))))); self.skipWaiting(); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== V).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(caches.match(e.request, { ignoreSearch: true }).then(r => r || fetch(e.request)));
});
