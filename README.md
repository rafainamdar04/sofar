# sofar

Photo dumps, made easy. Pick photos and get a reel sorted by date: a **yearly dump**
(9:16, a 3×4 grid of months) or a **monthly dump** (16:9, a calendar of days), in a
pixel-window style. Made with love by rafa.

**Live:** https://sofar.rafainamdar.com

## How it works

Everything runs in the browser. Photos are read on the device (date from EXIF, or the
file date), drawn to a canvas and recorded with MediaRecorder. **Photos are never
uploaded.** On phones the finished video goes to the share sheet so it can be saved
straight to Photos; elsewhere it downloads as a file.

The only server code is `api/count.js`, a public counter that stores two numbers:

- **videos made**: +1 each time an export finishes
- **visits**: +1 once per browser tab session (sessionStorage flag, no cookies)

Both totals are shown in the page footer. Page views are also counted anonymously by
Vercel Web Analytics (Vercel dashboard, Analytics tab).

## Files

```
src/sofar.html             the app: one file, vanilla JS, no dependencies
src/art.json               paper stars, arrow and textures (data URIs)
samples/                   your own demo photos (originals are git-ignored)
build.py                   inlines photos and art, adds the counter and analytics,
                           hashes the scripts, writes public/index.html and vercel.json
public/index.html          built page, what Vercel serves
public/privacy.html        privacy page (/privacy)
public/.well-known/security.txt
public/logo.svg            logo and favicon
api/count.js               counter (Vercel Function + Upstash Redis)
vercel.json                generated: security headers incl. the script-hash CSP
SECURITY.md                how to report a vulnerability
```

## Develop

```
py build.py                                    # Mac/Linux: python3 build.py
py -m http.server 8000 --directory public      # then open http://localhost:8000
```

**Always run the build after editing `src/sofar.html`.** The Content-Security-Policy in
`vercel.json` holds hashes of the inline scripts, so an unbuilt edit makes the live page
block itself.

Expected differences on localhost: no footer totals (there is no `/api` locally), a 404
for `/_vercel/insights/script.js` (only exists on Vercel), and no security headers
(Vercel applies them).

Demo photos: put 10 to 16 photos you own in `samples/`, named `01-…`, `02-…`. The build
needs Pillow (`py -m pip install pillow`); it resizes them and strips all metadata,
location included. Originals never leave your computer.

## Publish an update

```
py build.py
git add .
git commit -m "what changed"
git push
```

Vercel redeploys `main` automatically in under a minute.

## Hosting setup (already done, for reference)

- **Vercel project `sofar`**, linked to GitHub `rafainamdar04/sofar`. Framework: Other,
  no build or install command, output directory `public`.
- **Storage:** Upstash for Redis (Vercel Marketplace), connected to the project. It sets
  `KV_REST_API_URL` and `KV_REST_API_TOKEN`. Without them `/api/count` returns 503 and the
  footer simply hides the totals.
- **Firewall:** one rate-limit rule: Request Path equals `/api/count` AND Method equals
  `POST`, 10 requests per 60 s per IP, action Deny, no header logging.
- **Domain:** `sofar.rafainamdar.com` (registered at Namecheap; WHOIS privacy, domain
  lock and auto-renew on). HTTPS is automatic.
- **Analytics:** Vercel Web Analytics enabled.

## Security

- Strict CSP: only the page's own hashed scripts run; no third-party scripts, fonts or
  packages. Trusted Types enforced through a single `sofar` policy.
- Headers: HSTS, CORP/COEP/COOP same-origin, X-Frame-Options DENY, nosniff, a tight
  Permissions-Policy (no camera, mic, location, sensors, etc.).
- The counter only counts same-site POSTs and stores nothing about visitors.
- Uploads are capped at 300 photos per pick and 50 MB per photo.
- Accounts use two-factor login (GitHub, Vercel, Namecheap); `main` is protected against
  force-pushes and deletion; GitHub secret scanning and push protection are on.

Found a problem? Report it privately: see [SECURITY.md](SECURITY.md).
