const DEFAULT_ORIGIN = "https://stop-carabineros-api-253925950091.southamerica-west1.run.app";
const NO_CACHE_PATHS = new Set(["/health", "/diagnostico"]);
const ALLOWED_METHODS = new Set(["GET", "HEAD", "OPTIONS"]);

function addCorsHeaders(headers) {
  headers.set("Access-Control-Allow-Origin", "*");
  headers.set("Access-Control-Allow-Methods", "GET, HEAD, OPTIONS");
  headers.set("Access-Control-Allow-Headers", "Content-Type, Accept");
  headers.delete("Vary");
  return headers;
}

function buildCacheKey(url) {
  const normalized = new URL(url.origin + url.pathname);
  const sorted = [...url.searchParams.entries()].sort(([aKey, aVal], [bKey, bVal]) => {
    if (aKey !== bKey) return aKey.localeCompare(bKey);
    return aVal.localeCompare(bVal);
  });
  for (const [k, v] of sorted) {
    normalized.searchParams.append(k, v);
  }
  return new Request(normalized.toString(), { method: "GET" });
}

export default {
  async fetch(request, env, ctx) {
    if (!ALLOWED_METHODS.has(request.method)) {
      const headers = addCorsHeaders(new Headers({ "Content-Type": "application/json" }));
      return new Response(
        JSON.stringify({ error: "method_not_allowed", detail: "Solo se permiten peticiones GET/HEAD." }),
        { status: 405, headers }
      );
    }

    if (request.method === "OPTIONS") {
      return new Response(null, {
        status: 204,
        headers: addCorsHeaders(new Headers({ "Access-Control-Max-Age": "86400" })),
      });
    }

    const incomingUrl = new URL(request.url);
    const originBase = (env && env.ORIGIN_URL ? env.ORIGIN_URL : DEFAULT_ORIGIN).replace(/\/+$/, "");
    const targetUrl = `${originBase}${incomingUrl.pathname}${incomingUrl.search}`;

    const shouldCache = request.method === "GET" && !NO_CACHE_PATHS.has(incomingUrl.pathname);
    const cache = caches.default;
    const cacheKey = shouldCache ? buildCacheKey(incomingUrl) : null;

    if (cacheKey) {
      const cached = await cache.match(cacheKey);
      if (cached) {
        const hitHeaders = addCorsHeaders(new Headers(cached.headers));
        hitHeaders.set("X-Edge-Cache", "HIT");
        return new Response(cached.body, {
          status: cached.status,
          statusText: cached.statusText,
          headers: hitHeaders,
        });
      }
    }

    const forwardHeaders = new Headers();
    const accept = request.headers.get("Accept");
    if (accept) forwardHeaders.set("Accept", accept);
    const clientIp = request.headers.get("CF-Connecting-IP");
    if (clientIp) forwardHeaders.set("CF-Connecting-IP", clientIp);

    const originResponse = await fetch(targetUrl, {
      method: request.method,
      headers: forwardHeaders,
    });

    const respHeaders = addCorsHeaders(new Headers(originResponse.headers));
    respHeaders.delete("Set-Cookie");

    const cacheControl = respHeaders.get("Cache-Control") || "";
    const isCacheable =
      shouldCache &&
      originResponse.status === 200 &&
      cacheControl.includes("public") &&
      !cacheControl.includes("no-store");

    if (isCacheable && cacheKey) {
      const responseToCache = new Response(originResponse.clone().body, {
        status: originResponse.status,
        statusText: originResponse.statusText,
        headers: new Headers(respHeaders),
      });
      ctx.waitUntil(cache.put(cacheKey, responseToCache));
      respHeaders.set("X-Edge-Cache", "MISS");
    } else {
      respHeaders.set("X-Edge-Cache", "BYPASS");
    }

    return new Response(originResponse.body, {
      status: originResponse.status,
      statusText: originResponse.statusText,
      headers: respHeaders,
    });
  },
};
