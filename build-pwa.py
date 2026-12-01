"""Builds the installable PWA in ./pwa from fitmap.html (the same app published as the Claude artifact).
Run:  python build-pwa.py
Then upload the ./pwa folder to any static HTTPS host (GitHub Pages, Netlify, Cloudflare Pages)."""
import json, pathlib, time
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "pwa"
(OUT / "icons").mkdir(parents=True, exist_ok=True)
RED, BG = (255, 59, 48), (11, 11, 12)

def icon(size, pad):
    """Red dumbbell on black, same geometry as markSVG (120x120 box)."""
    im = Image.new("RGB", (size, size), BG)
    d = ImageDraw.Draw(im)
    s = (size * (1 - 2 * pad)) / 120
    o = size * pad
    def r(x, y, w, h, rad):
        d.rounded_rectangle([o + x * s, o + y * s, o + (x + w) * s, o + (y + h) * s], radius=rad * s, fill=RED)
    r(12, 42, 12, 36, 4); r(27, 30, 15, 60, 5); r(42, 55, 36, 10, 3); r(78, 30, 15, 60, 5); r(96, 42, 12, 36, 4)
    return im

def badge(size=96):
    """Monochrome (white on transparent) dumbbell for the Android status bar."""
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im); s = size / 120
    for x, y, w, h, rad in [(12, 42, 12, 36, 4), (27, 30, 15, 60, 5), (42, 55, 36, 10, 3), (78, 30, 15, 60, 5), (96, 42, 12, 36, 4)]:
        d.rounded_rectangle([x * s, y * s, (x + w) * s, (y + h) * s], radius=rad * s, fill=(255, 255, 255, 255))
    return im

badge().save(OUT / "icons" / "badge-96.png")
for name, size, pad in [("icon-192.png", 192, .12), ("icon-512.png", 512, .12), ("maskable-512.png", 512, .22), ("apple-touch-icon.png", 180, .16), ("favicon-32.png", 32, .04)]:
    icon(size, pad).save(OUT / "icons" / name)

manifest = {
    "name": "Fit Track", "short_name": "Fit Track", "lang": "es",
    "description": "Registra tus series, peso y progreso en el gimnasio.",
    "start_url": "./#hoy", "scope": "./", "display": "standalone", "orientation": "portrait",
    "background_color": "#0B0B0C", "theme_color": "#0B0B0C",
    "icons": [
        {"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
        {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png"},
        {"src": "icons/maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
    ],
}
(OUT / "manifest.webmanifest").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")

head = """<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#0B0B0C">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="Fit Track">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icons/favicon-32.png">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}body{margin:0}img{max-width:100%}</style>
</head><body>"""
app = (ROOT / "fitmap.html").read_text(encoding="utf-8")
(OUT / "index.html").write_text(head + app + "</body></html>", encoding="utf-8")

version = time.strftime("%Y%m%d%H%M%S")
sw = """const CACHE = "fittrack-%s";
const SHELL = ["./", "./index.html", "./manifest.webmanifest", "./icons/icon-192.png", "./icons/icon-512.png", "./icons/apple-touch-icon.png", "./icons/badge-96.png"];
self.addEventListener("install", e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())); });
self.addEventListener("activate", e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", e => {
  const req = e.request; if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (req.mode === "navigate") { e.respondWith(fetch(req.url, { cache: "no-cache", credentials: "same-origin" }).then(r => { caches.open(CACHE).then(c => c.put("./index.html", r.clone())); return r; }).catch(() => caches.match("./index.html"))); return; }
  if (url.origin === location.origin || url.hostname.endsWith("gstatic.com") || url.hostname.endsWith("googleapis.com")) {
    e.respondWith(caches.match(req).then(hit => hit || fetch(req).then(r => { if (r.ok || r.type === "opaque") { const cp = r.clone(); caches.open(CACHE).then(c => c.put(req, cp)); } return r; })));
  }
});
self.addEventListener("notificationclick", e => {
  e.notification.close();
  e.waitUntil(clients.matchAll({ type: "window", includeUncontrolled: true }).then(cs => {
    for (const c of cs) if ("focus" in c) return c.focus();
    return clients.openWindow("./#hoy");
  }));
});
""" % version
(OUT / "sw.js").write_text(sw, encoding="utf-8")
print("PWA lista en", OUT)
