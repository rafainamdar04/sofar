# sofar

Photo dumps, made easy. Pick photos, get a reel: a yearly dump (9:16) or a monthly
calendar dump (16:9), in a pixel-window style. Made with love by rafa.

Everything runs in the browser. Photos are read locally, drawn to a canvas and
recorded with MediaRecorder. **Photos are never uploaded.** The only server code is `api/count.js`, which keeps a single
number, how many videos have been exported, shown in the page footer.

## Layout

```
api/count.js       export counter (Vercel function + Upstash Redis)
src/sofar.html     the app (one file, vanilla JS, no dependencies)
samples/           your own demo photos (git-ignored originals)
src/art.json       cut-out stars and texture (data URIs)
build.py           inlines the data, hashes the scripts, writes vercel.json
public/index.html  built output, what Vercel serves
vercel.json        security headers incl. a script-hash CSP (generated)
```

## Develop

```
python3 build.py          # rebuild public/ and vercel.json
python3 -m http.server -d public 8000
```

Always rebuild before committing: the CSP in `vercel.json` contains hashes of the
inline scripts, so editing `src/sofar.html` without running `build.py` will make
the browser block the page.

## Deploy

Import the repo at vercel.com/new. Framework preset: Other. Build command: none.
Output directory: `public`. Then add your domain under Settings, Domains.

## Photos and licences

See DEPLOY.md for the full GitHub, Vercel and domain walkthrough.
