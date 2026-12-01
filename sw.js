const CACHE_NAME = "ruang-blog-v16";
const BUILD_CHUNKS = [];
const APP_SHELL = ["/index.html", "/admin/index.html", "/shop/index.html", "/styles.css", "/blog.js", "/admin.js", "/posts.json", "/manifest.json", "/icon.svg", "/icon-192.png", "/icon-512.png", ...BUILD_CHUNKS];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then((cache) => cache.addAll(APP_SHELL))
      .then(() => self.skipWaiting()),
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((key) => key !== CACHE_NAME).map((key) => caches.delete(key))))
      .then(() => self.clients.claim()),
  );
});

self.addEventListener("fetch", (event) => {
  if (event.request.method !== "GET") return;
  const url = new URL(event.request.url);
  if (url.origin !== self.location.origin) return;

  if (event.request.mode === "navigate") {
    event.respondWith(
      fetch(event.request)
        .then((response) => {
          if (response.ok) {
            const copy = response.clone();
            caches.open(CACHE_NAME).then((cache) => cache.put(event.request, copy));
          }
          return response;
        })
        .catch(async () => {
          const fallback = url.pathname.startsWith("/admin")
            ? "/admin/index.html"
            : url.pathname.startsWith("/shop")
              ? "/shop/index.html"
              : "/index.html";
          return (
            (await caches.match(event.request, { ignoreSearch: true })) ||
            (await caches.match(fallback))
          );
        }),
    );
    return;
  }

  event.respondWith(
    fetch(event.request)
      .then((response) => {
        if (response.ok) {
          const copy = response.clone();
          caches.open(CACHE_NAME).then((cache) => cache.put(event.request, copy));
        }
        return response;
      })
      .catch(async () =>
        (await caches.match(event.request, { ignoreSearch: true })) || Response.error(),
      ),
  );
});
