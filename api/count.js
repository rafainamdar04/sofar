// Public usage counter for sofar. Stores two bare numbers, nothing about the visitor.
//   POST /api/count?k=visit   +1 visit (the page sends it once per browser tab session)
//   POST /api/count?k=export  +1 finished video
//   GET  /api/count           {"visits": N, "exports": N}, shown in the page footer
// Storage: Upstash Redis from the Vercel Marketplace (sets KV_REST_API_URL and KV_REST_API_TOKEN).
// Abuse: only same-site POSTs are counted; add a Vercel Firewall rate-limit rule on /api/count as well.
const KEYS = { visit: 'sofar:visits', export: 'sofar:exports' };
const URL_ = process.env.KV_REST_API_URL || process.env.UPSTASH_REDIS_REST_URL;
const TOKEN = process.env.KV_REST_API_TOKEN || process.env.UPSTASH_REDIS_REST_TOKEN;

async function redis(cmd) {
  const r = await fetch(URL_, { method: 'POST', headers: { Authorization: 'Bearer ' + TOKEN }, body: JSON.stringify(cmd) });
  if (!r.ok) throw new Error('redis ' + r.status);
  return (await r.json()).result;
}

function sameSite(req) {
  // browsers always send Origin on a POST fetch; scripts and curl usually don't, so a missing Origin is refused
  const origin = req.headers.origin, site = req.headers['sec-fetch-site'];
  if (!origin || (site && site !== 'same-origin')) return false;
  try { return new URL(origin).host === req.headers.host; } catch (e) { return false; }
}

module.exports = async (req, res) => {
  res.setHeader('X-Robots-Tag', 'noindex');
  if (!URL_ || !TOKEN) { res.setHeader('Cache-Control', 'no-store'); return res.status(503).end(); }
  if (req.method === 'POST') {
    res.setHeader('Cache-Control', 'no-store');
    const key = KEYS[String((req.query && req.query.k) || '')];
    if (!key) return res.status(400).end();
    if (!sameSite(req)) return res.status(403).end();
    try { await redis(['INCR', key]); } catch (e) { /* never break the page over the counter */ }
    return res.status(204).end();
  }
  if (req.method === 'GET') {
    try {
      const [v, e] = await redis(['MGET', KEYS.visit, KEYS.export]);
      res.setHeader('Cache-Control', 'public, s-maxage=60, stale-while-revalidate=300');
      return res.status(200).json({ visits: Number(v) || 0, exports: Number(e) || 0 });
    } catch (e) { res.setHeader('Cache-Control', 'no-store'); return res.status(502).end(); }
  }
  res.setHeader('Allow', 'GET, POST');
  return res.status(405).end();
};
