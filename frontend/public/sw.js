const CACHE_NAME = "janseva-public-v6-rc2";
const PUBLIC_SHELL = [
  "/",
  "/schemes",
  "/eligibility",
  "/loans",
  "/fraud",
  "/offices",
  "/services",
  "/states",
  "/knowledge-graph",
  "/agriculture",
  "/finance-utilities",
  "/public-services",
  "/simplified",
  "/manifest.webmanifest",
  "/icon.svg",
];

const OFFLINE_FALLBACK_HTML = `<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>JanSeva AI — Offline</title></head>
<body style="font-family:system-ui,sans-serif;max-width:600px;margin:48px auto;padding:20px;line-height:1.5;color:#0f172a">
  <h1>JanSeva AI — Offline Mode</h1>
  <p>You appear to be offline. Cached public reference pages remain available when previously visited, while live AI inference and account actions require backend connectivity.</p>
  <p><strong>Disclaimer:</strong> JanSeva AI is an independent informational platform, not an official Government of India service.</p>
  <a href="/">Return to cached Home</a>
</body>
</html>`;

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => Promise.allSettled(PUBLIC_SHELL.map(async path => {
      const response = await fetch(path, {credentials: "omit", cache: "no-cache"});
      if (response.ok && !response.redirected &&
          !/private|no-store/i.test(response.headers.get("cache-control") || "")) {
        await cache.put(path, response);
      }
    })))
  );
  self.skipWaiting();
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k.startsWith("janseva-public-") && k !== CACHE_NAME).map((k) => caches.delete(k)))
    )
  );
  self.clients.claim();
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  const url = new URL(req.url);

  if (req.method !== "GET" || url.origin !== self.location.origin || url.search) return;
  const page = req.mode === "navigate" && PUBLIC_SHELL.includes(url.pathname);
  const asset = url.pathname.startsWith("/_next/static/") ||
    ["/icon.svg", "/manifest.webmanifest"].includes(url.pathname);
  if (!page && !asset) return;

  event.respondWith((async () => {
    const cache = await caches.open(CACHE_NAME).catch(() => null);
    try {
      const response = await fetch(req, {cache: page ? "no-cache" : "default"});
      if (cache && response.ok && !response.redirected &&
          !/private|no-store/i.test(response.headers.get("cache-control") || "") &&
          (!page || response.headers.get("content-type")?.includes("text/html"))) {
        await cache.put(req, response.clone()).catch(() => {});
      }
      return response;
    } catch {
      const saved = await cache?.match(req);
      if (saved) return saved;
      return page ? new Response(OFFLINE_FALLBACK_HTML, {
        status: 503, headers: {"Content-Type": "text/html; charset=utf-8"}
      }) : Response.error();
    }
  })());
});
