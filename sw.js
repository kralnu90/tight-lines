// Tight Lines service worker: lets the game install and play offline.
// Game files load network-first, so uploading a new index.html still updates players.
const CACHE = "tightlines-v0.45";
// Sound packs never change under the same name (a new version goes in a new audio/vN/ folder), so they get their own
// long-lived cache: saved copy first, and kept across game updates so players don't re-download music every release.
const AUDIO = "tightlines-audio-v1";
const CORE = ["./", "./index.html", "./manifest.webmanifest", "./icons/icon-192.png", "./icons/icon-512.png"];
const AUDIO_CORE = ["./audio/v1/sfx.pak"]; // effects and ambience: small enough to save on install so sound works offline straight away

self.addEventListener("install", e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(CORE))
    .then(() => caches.open(AUDIO).then(c => c.addAll(AUDIO_CORE)).catch(() => {}))
    .then(() => self.skipWaiting()));
});

self.addEventListener("activate", e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k.startsWith("tightlines-") && k !== CACHE && k !== AUDIO).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

self.addEventListener("fetch", e => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  // version.json is the update check: always ask the network, never keep a copy.
  if (url.pathname.endsWith('/version.json')) return;
  // Sound packs: saved copy first (music tracks are saved the first time they play)
  if (url.origin === location.origin && url.pathname.includes("/audio/")) {
    e.respondWith(caches.open(AUDIO).then(c => c.match(req).then(hit => hit || fetch(req).then(res => {
      if (res.ok) c.put(req, res.clone());
      return res;
    }))));
    return;
  }
  if (req.mode === "navigate" || url.origin === location.origin) {
    // Network first, fall back to the saved copy when offline
    e.respondWith(fetch(req, { cache: "no-cache" }).then(res => {
      const copy = res.clone();
      caches.open(CACHE).then(c => c.put(req, copy));
      return res;
    }).catch(() => caches.match(req).then(hit => hit || caches.match("./index.html"))));
    return;
  }
  // Fonts and other outside files: saved copy first
  e.respondWith(caches.match(req).then(hit => hit || fetch(req).then(res => {
    const copy = res.clone();
    caches.open(CACHE).then(c => c.put(req, copy));
    return res;
  })));
});
