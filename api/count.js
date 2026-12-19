// Public export counter.
//   POST /api/count  adds 1 (called by the page when a video finishes). Stores a bare number, nothing about the visitor.
//   GET  /api/count  returns {"exports": N} (shown in the page footer).
// Storage: Upstash Redis from the Vercel Marketplace (sets KV_REST_API_URL and KV_REST_API_TOKEN).
const KEY = 'dumpr:exports';
const URL_ = process.env.KV_REST_API_URL || process.env.UPSTASH_REDIS_REST_URL;
const TOKEN = process.env.KV_REST_API_TOKEN || process.env.UPSTASH_REDIS_REST_TOKEN;

async function redis(...cmd) {
  const r = await fetch(URL_, { method: 'POST', headers: { Authorization: 'Bearer ' + TOKEN }, body: JSON.stringify(cmd) });
  if (!r.ok) throw new Error('redis ' + r.status);
  return (await r.json()).result;
}

module.exports = async (req, res) => {
  if (req.method === 'POST') {
    res.setHeader('Cache-Control', 'no-store');
    const origin = req.headers.origin;   // only count requests from this site's own pages
    if (origin && new URL(origin).host !== req.headers.host) return res.status(403).end();
    try { await redis('INCR', KEY); } catch (e) { /* never break an export over the counter */ }
    return res.status(204).end();
  }
  if (req.method === 'GET') {
    try {
      res.setHeader('Cache-Control', 'public, s-maxage=60');
      return res.status(200).json({ exports: Number(await redis('GET', KEY)) || 0 });
    } catch (e) { res.setHeader('Cache-Control', 'no-store'); return res.status(502).end(); }
  }
  res.setHeader('Allow', 'GET, POST');
  return res.status(405).end();
};
