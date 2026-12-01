export const rssProxyUrl = "https://rss.garanggati.web.id/";

export const rssProxyConfigured =
  typeof rssProxyUrl === "string" &&
  rssProxyUrl.length > 0 &&
  !rssProxyUrl.startsWith("REPLACE_WITH_") &&
  /^https?:\/\//.test(rssProxyUrl);
