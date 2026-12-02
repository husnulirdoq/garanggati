import assert from "node:assert/strict";
import test from "node:test";
import rssWorker from "../workers/cointelegraph-rss-proxy/worker.js";

async function withMockedFetch(mockFetch, callback) {
  const originalFetch = globalThis.fetch;
  globalThis.fetch = mockFetch;
  try {
    return await callback();
  } finally {
    globalThis.fetch = originalFetch;
  }
}

test("proxies allowlisted feed URLs and enables five-minute caching", async () => {
  const upstreamUrl = "https://cointelegraph.com/rss/tag/bitcoin";
  let upstreamRequest;
  const response = await withMockedFetch(async (url, options) => {
    upstreamRequest = { url, options };
    return new Response("<rss />", { status: 200 });
  }, () => rssWorker.fetch(new Request(
    `https://rss.garanggati.web.id/?url=${encodeURIComponent(upstreamUrl)}`,
    { headers: { Origin: "https://garanggati.web.id" } },
  )));

  assert.equal(response.status, 200);
  assert.equal(response.headers.get("access-control-allow-origin"), "https://garanggati.web.id");
  assert.equal(response.headers.get("cache-control"), "public, max-age=300, s-maxage=300");
  assert.equal(upstreamRequest.url, upstreamUrl);
  assert.equal(upstreamRequest.options.cf.cacheTtl, 300);
  assert.equal(await response.text(), "<rss />");
});

test("proxies the Bloomberg markets RSS feed", async () => {
  const upstreamUrl = "https://feeds.bloomberg.com/markets/news.rss";
  let upstreamRequest;
  const response = await withMockedFetch(async (url) => {
    upstreamRequest = url;
    return new Response("<rss />", { status: 200 });
  }, () => rssWorker.fetch(new Request(
    `https://rss.garanggati.web.id/?url=${encodeURIComponent(upstreamUrl)}`,
    { headers: { Origin: "https://garanggati.web.id" } },
  )));

  assert.equal(response.status, 200);
  assert.equal(upstreamRequest, upstreamUrl);
});

test("rejects upstream URLs outside the configured feed allowlist", async () => {
  const response = await withMockedFetch(async () => {
    throw new Error("upstream must not be requested");
  }, () => rssWorker.fetch(new Request(
    "https://rss.garanggati.web.id/?url=https%3A%2F%2Fexample.com%2Ffeed",
    { headers: { Origin: "https://garanggati.web.id" } },
  )));

  assert.equal(response.status, 400);
});
