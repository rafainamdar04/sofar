#!/usr/bin/env python3
"""Builds public/index.html and vercel.json from src/sofar.html.

  python3 build.py             # normal build
  python3 build.py --artifact out.html [--samples some.json]   # Claude-artifact variant (keeps owner stats)

Sample photos: drop your own images into samples/ and rebuild. They are resized to 440px,
re-encoded, and ALL metadata (including GPS) is dropped. With no images, neutral generated
placeholders are used so the site still works.
Needs Pillow:  pip install pillow
"""
import re, sys, json, base64, hashlib, io, pathlib, random

root = pathlib.Path(__file__).parent
EXT = {'.jpg', '.jpeg', '.png', '.webp'}
MAX_SAMPLES, MAX_PX, QUALITY = 16, 440, 74


def data_uri(im):
    b = io.BytesIO()
    im.save(b, 'JPEG', quality=QUALITY, optimize=True)          # no exif= argument: metadata is not carried over
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()


def sample_images():
    from PIL import Image, ImageOps, ImageDraw
    files = sorted(p for p in (root / 'samples').glob('*') if p.suffix.lower() in EXT)[:MAX_SAMPLES]
    out = []
    for p in files:
        try:
            im = ImageOps.exif_transpose(Image.open(p)).convert('RGB')   # apply rotation, then drop the metadata
        except Exception as e:
            print('  skipped', p.name, '-', e, '(HEIC? convert it to JPG first)')
            continue
        im.thumbnail((MAX_PX, MAX_PX), Image.LANCZOS)
        out.append(data_uri(im))
    if out:
        print(f'samples: {len(out)} photos from samples/')
        return out
    print('samples: none in samples/, using generated placeholders')
    cols = ['#F00FA9', '#7300ED', '#B7E44B', '#BFD0EE', '#FC5698', '#546FFA', '#EB3EE6', '#FF9F1C', '#2EC4B6', '#E71D36', '#FFD23F', '#3A86FF']
    rnd = random.Random(7)
    for i, c in enumerate(cols):
        w, h = (440, 330) if i % 3 else (330, 440)
        base = tuple(int(c[k:k + 2], 16) for k in (1, 3, 5))
        im = Image.new('RGB', (w, h)); d = ImageDraw.Draw(im)
        for y in range(h):                                    # soft vertical gradient
            t = y / h; d.line([(0, y), (w, y)], fill=tuple(int(v * (1 - .45 * t)) for v in base))
        shape = i % 4; cx, cy, r = w * rnd.uniform(.35, .65), h * rnd.uniform(.35, .6), min(w, h) * rnd.uniform(.2, .3)
        ink = (255, 255, 255) if i % 2 else (0, 0, 0)
        if shape == 0: d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=ink)
        elif shape == 1: d.rectangle([cx - r, cy - r * .7, cx + r, cy + r * .7], fill=ink)
        elif shape == 2: d.polygon([(cx, cy - r), (cx + r, cy + r * .8), (cx - r, cy + r * .8)], fill=ink)
        else: d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=ink, width=int(r * .25))
        out.append(data_uri(im))
    return out


def main():
    a = sys.argv[1:]
    artifact = a[a.index('--artifact') + 1] if '--artifact' in a else None
    src = (root / 'src' / 'sofar.html').read_text(encoding='utf-8')
    art = (root / 'src' / 'art.json').read_text(encoding='utf-8')
    if '--samples' in a: samples = pathlib.Path(a[a.index('--samples') + 1]).read_text(encoding='utf-8')
    else: samples = json.dumps(sample_images())
    h = src.replace('__SAMPLES__', samples).replace('__ART__', art)

    if artifact:   # Claude artifact: keep the owner-only stats, no analytics tag
        h = h.replace('__ANALYTICS_NOTE__', 'visits and exports are counted for the site owner. nothing about your photos is.')
        pathlib.Path(artifact).write_text(h, encoding='utf-8', newline='\n'); print('artifact built', len(h) // 1024, 'KB'); return

    # strip the Claude-artifact-only owner stats: they need Claude's database, which doesn't exist on Vercel
    h = re.sub(r'/\* -+ visitor log.*?(?=/\* -+ loader)', 'const bump = () => {}, bumpExport = () => {};\n\n', h, flags=re.S)
    h = re.sub(r'<main id="stats".*?</main>\s*<style>.*?</style>\s*', '', h, count=1, flags=re.S)
    for x, y in [("['home', 'yearly', 'monthly', 'stats']", "['home', 'yearly', 'monthly']"), ("['', 'yearly', 'monthly', 'stats']", "['', 'yearly', 'monthly']"), ("['yearly', 'monthly', 'stats']", "['yearly', 'monthly']")]:
        h = h.replace(x, y)
    h = h.replace("try { if (window.claude && claude.use) claude.use('downloads').then(d => dl = d).catch(() => {}); } catch (e) {}\n", '')
    # public export counter (see api/count.js): POST when a video finishes, GET to show the total in the footer
    counter = ("const hit = k => { try { fetch('/api/count?k=' + k, { method: 'POST', keepalive: true }).catch(() => {}); } catch (e) {} };"
               " const exportDone = () => hit('export');"
               # one visit per browser tab session (sessionStorage, no cookie), then show the public totals in the footer
               " try { if (!sessionStorage.getItem('sv')) { sessionStorage.setItem('sv', '1'); hit('visit'); } } catch (e) {}"
               " fetch('/api/count').then(r => r.ok ? r.json() : null).then(d => { if (!d) return; const el = document.getElementById('stats'), f = n => Number(n || 0).toLocaleString('en');"
               " el.textContent = f(d.exports) + (d.exports == 1 ? ' video' : ' videos') + ' made · ' + f(d.visits) + (d.visits == 1 ? ' visit' : ' visits') + ' · '; el.hidden = false; }).catch(() => {});")
    h = h.replace('const exportDone = () => {}; // EXPORT_HOOK (build.py swaps in the real counter for the Vercel build)', counter)
    h = h.replace('__ANALYTICS_NOTE__', 'page views and exports are plain counts. no cookies, nothing about your photos.')
    h = h.replace('</body>', '<script>window.va=window.va||function(){(window.vaq=window.vaq||[]).push(arguments)};</script>\n<script defer src="/_vercel/insights/script.js"></script>\n</body>')

    hashes = ["'sha256-" + base64.b64encode(hashlib.sha256(m.group(1).encode()).digest()).decode() + "'" for m in re.finditer(r'<script>(.*?)</script>', h, flags=re.S)]
    csp = '; '.join(["default-src 'none'", "script-src 'self' " + ' '.join(hashes), "style-src 'unsafe-inline'", "img-src 'self' data: blob:", "media-src 'self' blob:", "connect-src 'self'", "base-uri 'none'", "form-action 'none'", "frame-ancestors 'none'", "object-src 'none'", "require-trusted-types-for 'script'", "trusted-types sofar", "upgrade-insecure-requests"])
    (root / 'public').mkdir(exist_ok=True)
    (root / 'public' / 'index.html').write_text(h, encoding='utf-8', newline='\n')
    sec = [{"key": "Content-Security-Policy", "value": csp}, {"key": "Strict-Transport-Security", "value": "max-age=63072000; includeSubDomains"}, {"key": "X-Content-Type-Options", "value": "nosniff"}, {"key": "Referrer-Policy", "value": "strict-origin-when-cross-origin"}, {"key": "Permissions-Policy", "value": "camera=(), microphone=(), geolocation=(), payment=(), usb=(), serial=(), bluetooth=(), hid=(), midi=(), magnetometer=(), gyroscope=(), accelerometer=(), display-capture=()"}, {"key": "Cross-Origin-Opener-Policy", "value": "same-origin"}, {"key": "Cross-Origin-Resource-Policy", "value": "same-origin"}, {"key": "Cross-Origin-Embedder-Policy", "value": "require-corp"}, {"key": "X-Frame-Options", "value": "DENY"}]
    (root / 'vercel.json').write_text(json.dumps({"$schema": "https://openapi.vercel.sh/vercel.json", "framework": None, "outputDirectory": "public", "cleanUrls": True, "trailingSlash": False, "headers": [{"source": "/(.*)", "headers": sec}]}, indent=2) + '\n', encoding='utf-8', newline='\n')
    print('NOTE: only public/index.html and vercel.json go to GitHub. The originals in samples/ stay on your computer (they are git-ignored).')
    print('built public/index.html', len(h) // 1024, 'KB;', len(hashes), 'script hashes in vercel.json')


main()
