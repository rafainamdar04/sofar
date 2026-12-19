# Deploying dumpr: GitHub, sample photos, Vercel, your domain

Everything here is click-by-click. Windows commands use `py`; on Mac/Linux use `python3`.

## 0. Lock down your accounts first (5 minutes)

1. GitHub, Settings, Emails: tick **Keep my email addresses private** and **Block command line pushes that expose my email**. Copy the `...@users.noreply.github.com` address shown there.
2. GitHub, Settings, Password and authentication: turn on **two-factor authentication**. Do the same on Vercel and at your domain registrar.

## Run it on your own machine first (VS Code)

1. Install VS Code, Git and Python (tick "Add Python to PATH" in the Python installer).
2. Unzip `dumpr-repo.zip`. In VS Code: File, Open Folder, pick the `repo` folder.
3. Terminal, New Terminal, then run `py -m http.server 8000 --directory public`
   (on Mac or Linux: `python3 -m http.server 8000 --directory public`).
4. Open http://localhost:8000 in your browser. That is the real site.
5. Stop the server with Ctrl+C in the terminal.

You can also just double-click `public/index.html`, but the local server is closer to the
deployed site, so prefer it when testing.

Two things look different on localhost and that is expected:
- the browser console logs a 404 for `/_vercel/insights/script.js`. That file only exists on
  Vercel. It does nothing else.
- the security headers in `vercel.json` are not applied locally. Vercel applies them.

### Changing the site

Edit `src/dumpr.html`. Then always run `py build.py` before reloading, because the build
writes `public/index.html` and recalculates the script fingerprints in `vercel.json`. If you
skip the build, the deployed page will be blocked by its own security policy.


## 1. Put it on GitHub

**Easiest: GitHub Desktop** (it respects `.gitignore`, so your original photos never get uploaded).

1. Install GitHub Desktop (desktop.github.com) and sign in.
2. File, Options, Git: set Name to `rafa` and Email to the **noreply address** from step 0.
3. Unzip `dumpr-repo.zip`. In GitHub Desktop choose File, Add local repository, pick the unzipped `repo` folder. If it says it is not a repository, click **create a repository** and accept.
4. Commit all files with the message `first commit`.
5. Click **Publish repository**. Name it `dumpr`. **Untick "Keep this code private"** if you want it public (Vercel works with either). Publish.

**Command line instead**

```
cd repo
git init -b main
git config user.name "rafa"
git config user.email "<your-noreply-address>"
git add .
git commit -m "first commit"
git remote add origin https://github.com/<your-username>/dumpr.git
git push -u origin main
```

(Create the empty `dumpr` repo on github.com first, with no README or licence ticked.)

Do **not** use drag-and-drop upload on github.com for the whole folder: it ignores `.gitignore` and would publish the originals in `samples/`.

## VS Code quick path (instead of GitHub Desktop)

1. Install VS Code and Git. Open the unzipped `repo` folder: File, Open Folder.
2. Terminal, New Terminal. Set your private identity for this repo only (use your own noreply email from GitHub, Settings, Emails):
   `git config user.name "rafa"` and `git config user.email "ID+username@users.noreply.github.com"`
3. `git init -b main`, then `git status`. Check that nothing from `samples/` except README.md is listed.
4. `git add .` then `git commit -m "first commit"`.
5. Create an empty repo named `dumpr` on github.com (no README, no licence), then:
   `git remote add origin https://github.com/YOURUSERNAME/dumpr.git` and `git push -u origin main`
   (a browser sign-in opens the first time; never paste a password into the terminal).
6. After any change: `py build.py`, then `git add .`, `git commit -m "what changed"`, `git push`. Vercel redeploys by itself.

## 2. Add your own sample photos

1. Choose 10 to 16 photos you own: places, food, cafes, books, pets. Mix landscape and portrait. Skip other people's faces, number plates, addresses and screens with private info.
2. HEIC (iPhone) must be converted to JPG first. Copy the photos into the `samples/` folder. Name them `01-...`, `02-...`: that is the play order.
3. One-time: `py -m pip install pillow`
4. In the repo folder: `py build.py`. It prints `samples: N photos from samples/`. It resizes each to 440px and **strips all metadata, GPS included**.
5. Double-click `public/index.html` to preview.
6. Commit and push (GitHub Desktop: commit, then Push origin). Only `public/index.html` and `vercel.json` change. The originals stay on your computer because `samples/` is git-ignored.
7. Fill in `CREDITS.md`.

Rebuild (`py build.py`) every time you change anything under `src/` or `samples/`. The security policy in `vercel.json` holds hashes of the page's scripts, so a stale build is blocked by the browser.

## 3. Deploy on Vercel

1. vercel.com, Sign up, **Continue with GitHub**. The free Hobby plan is for personal, non-commercial use, which fits a passion project.
2. Add New, Project, import `dumpr`. When asked about repository access, choose **Only select repositories** and pick just this one.
3. Settings on the import page: Framework Preset **Other**. Build Command and Install Command empty. **Output Directory: `public`** (`vercel.json` already says this; if the form shows something else, set it to `public`).
4. Deploy. Open the `...vercel.app` address and click through yearly and monthly.
5. Project, Analytics, **Enable** Web Analytics. This gives you real visitor counts, without cookies.
6. Project, Settings, Deployment Protection: leave **Vercel Authentication** on for previews. Production stays public.
7. From now on every push to `main` redeploys automatically.

## 4. Attach your domain

1. Vercel project, Settings, **Domains**, add `yourdomain.com`. Accept the suggested `www` redirect.
2. Vercel shows the DNS records it needs. **Use the exact values on that screen**; they can be project-specific. (Older guides show A `76.76.21.21` and CNAME `cname.vercel-dns.com`; treat those as examples only.)
3. At your registrar's DNS page: delete any existing A, AAAA or CNAME records for `@` and `www` (parking pages), then add the records Vercel shows: an **A** record for `@` and a **CNAME** for `www`.
4. Wait a few minutes up to a few hours. The Domains page turns to Valid Configuration, and HTTPS is issued automatically.
5. Choose which one is primary (`yourdomain.com` or `www`) and let the other redirect.
6. At the registrar: turn on **WHOIS privacy**, domain lock, auto-renew and 2FA.

Alternative: change the registrar's nameservers to Vercel's. It is simpler but moves all your DNS to Vercel, including any email records.

## Before you announce it

- Demo photos are your own (step 2).
- The hand-drawn stars and halftone in `src/art.json` were cut from reference images, not drawn by you. Confirm you may publish them, or replace them, and note it in `CREDITS.md`.
- Test on a real iPhone (Safari) and an Android phone: picking photos, export, download.


## Where your visitor stats live

The "stats" page inside the Claude version of dumpr does not exist on your deployed site, and
it could not: it counts signed-in Claude users, not web visitors. The deployed build strips
that page out. Your real numbers come from Vercel Web Analytics instead.

To see them:
1. Go to vercel.com and open your `dumpr` project.
2. Click the **Analytics** tab.

It shows visitors, page views, which pages, where people came from, country, browser and
device. Only you (and anyone you add to the project) can see it. It is cookieless and stores
no personal data about your visitors, which is why the site's fine print can honestly say so.

Two caveats:
- Data only appears after Analytics is enabled and someone visits. Your own visits count too,
  so test in a private window if you want clean numbers.
- The free Hobby plan includes a monthly event allowance. The Analytics tab shows how much of
  it you have used. I could not verify the current figure, so check it there.

It cannot tell you how many videos were exported, because exporting happens entirely in the
visitor's browser and nothing is sent anywhere. If you want that number later, say so and I
will add a single anonymous "export finished" event to Vercel Analytics.


## Export counter

`api/count.js` counts finished video exports and the total is shown in the page footer. It stores one number and nothing about the visitor or their photos.

1. Vercel project, Storage (or Marketplace), add **Upstash Redis**, connect it to this project. That sets `KV_REST_API_URL` and `KV_REST_API_TOKEN` for you. Redeploy.
2. That's it. No other settings. Until Redis is connected, the footer line simply stays hidden.

Anyone can add to the count by posting to the endpoint, so treat it as a rough number, not an audited one.
