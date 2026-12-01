import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { runInNewContext } from "node:vm";
import test from "node:test";

const serviceWorkerSource = await readFile(new URL("../sw.js", import.meta.url), "utf8");

function createServiceWorker({ fetchImpl, cachedResponse = null }) {
  const listeners = {};
  const calls = [];
  const cache = {
    addAll: async () => {},
    put: async () => {},
  };
  const caches = {
    open: async () => cache,
    match: async (request, options) => {
      calls.push({ type: "cache", request, options });
      return cachedResponse;
    },
    keys: async () => [],
    delete: async () => true,
  };
  const self = {
    location: { origin: "https://example.test" },
    addEventListener: (type, listener) => {
      listeners[type] = listener;
    },
    skipWaiting: async () => {},
    clients: { claim: async () => {} },
  };

  runInNewContext(serviceWorkerSource, {
    caches,
    fetch: fetchImpl,
    Response,
    URL,
    self,
  });

  return { listeners, calls };
}

function dispatchFetch(listeners, request) {
  let responsePromise;
  listeners.fetch({
    request,
    respondWith: (promise) => {
      responsePromise = promise;
    },
  });
  return responsePromise;
}

test("refreshes same-origin assets from the network before using cached copies", async () => {
  const request = {
    method: "GET",
    mode: "cors",
    url: "https://example.test/blog.js?v=14",
  };
  const { listeners, calls } = createServiceWorker({
    fetchImpl: async () => {
      calls.push({ type: "network" });
      return new Response("fresh bundle");
    },
    cachedResponse: new Response("stale bundle"),
  });

  const response = await dispatchFetch(listeners, request);

  assert.equal(await response.text(), "fresh bundle");
  assert.equal(calls[0].type, "network");
});

test("uses a cached asset when the network is unavailable", async () => {
  const request = {
    method: "GET",
    mode: "cors",
    url: "https://example.test/blog.js?v=14",
  };
  const { listeners, calls } = createServiceWorker({
    fetchImpl: async () => {
      throw new TypeError("offline");
    },
    cachedResponse: new Response("cached bundle"),
  });

  const response = await dispatchFetch(listeners, request);

  assert.equal(await response.text(), "cached bundle");
  assert.equal(calls[0].type, "cache");
  assert.equal(calls[0].options.ignoreSearch, true);
});
