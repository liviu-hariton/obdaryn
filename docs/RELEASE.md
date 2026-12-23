# Making an installable Obdaryn (macOS)

```bash
tools/make-release.sh              # ad-hoc signature, for your own Macs: nothing is uploaded, no paid account
tools/make-release.sh --notarize   # Developer ID signature, notarized by Apple: for publishing (setup below)
```

It builds with **the official Qt binaries**, not Homebrew's: Homebrew builds Qt and its libraries for the newest macOS only, so an installer made with them opens only on that version. Install the official Qt once, into `~/Qt` (the script looks for `~/Qt/6.12.0/macos`; set `QT=...` to use another folder). [aqtinstall](https://github.com/miurahr/aqtinstall) downloads it without a Qt account:

```bash
python3 -m venv /tmp/aqt && /tmp/aqt/bin/pip install aqtinstall
/tmp/aqt/bin/aqt install-qt mac desktop 6.12.0 clang_64 --outputdir ~/Qt
```

Day-to-day development keeps using Homebrew's Qt; only the installer needs the official one.

The script:

1. builds a Release configuration in `build-release/` (configured fresh each time) for macOS 14.4 and later, as one universal binary for Apple Silicon and Intel, and runs the unit tests;
2. copies `Obdaryn.app` to `dist/` and makes it self-contained with `macdeployqt` (the Qt frameworks and plugins go inside the app);
3. removes the build's Qt library path, so a missing library can't hide behind the Qt installed on this Mac;
4. leaves out the Qt modules the app never loads (about 48 MB: the other Qt Quick Controls styles, SQL and LocalStorage, Particles, VectorImage, the design helpers, the network-status and SVG icon plugins, and the TLS backends other than macOS's own, which the update check uses). The list is explicit in the script and came from tracing the packaged app through every screen and both report formats with `DYLD_PRINT_LIBRARIES=1`. Two checks follow: every Qt library a remaining binary links to must still be there, and, once the app is signed, every screen must open from it (their windows flash up for a moment);
5. checks that every binary in the app runs on macOS 14.4, and stops if one needs a newer macOS;
6. signs the plugins, the Qt frameworks and then the app: ad hoc (`codesign --sign -`), which Apple Silicon requires before an app may run, or with the Developer ID when `--notarize` is given;
7. makes `dist/Obdaryn-<version>.dmg` with the app and an Applications shortcut (installers of other versions stay in `dist/`).

`macdeployqt` prints "Cannot resolve rpath" for some QML plugins (3D, virtual keyboard, PDF, timeline) and "no file at" for the Mimer, ODBC and PostgreSQL client libraries. Obdaryn never loads any of them, so those messages are expected.

The installer is about 58 MB. The website states the size (`fileLine` and the download-started lede in `site/src/i18n/ui.ts`); update it when a release changes it noticeably. If a new Qt version adds a module the app needs, the screen check fails with "Type … unavailable" or "module … is not installed": take that module off the trim list.

## Installing and the first launch

1. Open the `.dmg` and drag **Obdaryn** to **Applications**.
2. Open it. A notarized copy (every release since 0.4.23) only asks you to confirm once that it was downloaded from the internet. An ad-hoc copy (0.4.22 and earlier, or `tools/make-release.sh` without `--notarize`) that was downloaded or came from another Mac is refused the first time: click **Done**, then go to **System Settings → Privacy & Security** and click **Open Anyway** next to "Obdaryn was blocked". After that it opens normally. (Right-click → Open no longer bypasses this on macOS 15 and later.)
3. The first time you connect to the adapter, macOS asks whether Obdaryn may find devices on the local network. Allow it.

## Which macOS versions it runs on

macOS 14.4 (Sonoma) and later, on Apple Silicon and Intel. That is the minimum of the official Qt 6.12 binaries; `MIN_MACOS` in `tools/make-release.sh` sets the build's deployment target and `LSMinimumSystemVersion` in `Info.plist` to match. Going lower needs an older Qt (or Qt built from source) with a lower minimum.

The Intel half has been run under Rosetta on an Apple Silicon Mac, not yet on an Intel Mac.

## Publishing a release and the website

1. `tools/make-release.sh --notarize` builds `dist/Obdaryn-<version>.dmg`. Releases are always notarized: the website, the README and the user guide say so.
2. Write what changed in `docs/releases/<version>.md` and commit it: Markdown, starting with what's new and what's fixed, in plain words for car owners (see `docs/releases/0.4.19.md`). The publish script adds the opening line, whether the installer is notarized, and the checksum around it. `tools/publish-release.sh --dry-run` prints the finished notes without publishing anything.
3. `tools/publish-release.sh` tags the commit `v<version>` and creates the GitHub release with the `.dmg`, the notes and its SHA-256. Without a notes file it asks before publishing a release with no changelog. It needs the GitHub CLI, signed in once (`brew install gh`, `gh auth login`).
4. `tools/deploy-site.sh` rebuilds the website so its download button names the new version, and copies it to obdaryn.eu. See [the website section](#the-website).

Keep this order. The website takes its version from `CMakeLists.txt`, so deploying it before the release exists makes every Download button point to a file that isn't there yet. The deploy also publishes `latest.json`, which tells apps with the update check turned on that the new version is out.

To check the update check end to end after a deploy, run the packaged app once with `OBDARYN_SETTINGS_DIR` set to an empty folder holding `obdaryn.ro/Obdaryn.ini` with `[updates] automatic=true`, plus `OBDARYN_CAPTURE` (so it quits by itself): after a few seconds the file gains `latest=<version>`. The release keeps Qt's Secure Transport TLS plugin for that request.

## The website

The site at https://obdaryn.eu lives in `site/` (Astro, static, English at `/` and Romanian at `/ro/`). It reads the version from `CMakeLists.txt`, the explained codes and supported cars from `src/core/data/`, and the guide from `docs/USER_GUIDE.md` and `docs/USER_GUIDE.ro.md`, so it changes with the app. It loads nothing from other servers and sets no cookies.

- Preview: `cd site && npm install && npm run dev`, then open http://localhost:4321.
- Size: about 10,700 pages (one per trouble code, in English, and in Romanian where the explanation is translated), about 180 MB, built in a few seconds. The first upload takes a while; later ones send only what changed.
- Screenshots: `tools/capture-site-images.sh` (after building the app) captures every screen the site shows, in both languages and themes, from the demo car.
- Adapter photo: `site/src/assets/products/vgate-icar-pro-wifi.png`, Vgate's product photo cut out of its white background (credited on the page and in `THIRD_PARTY.md`). To use another picture, replace that file (a transparent PNG, about 730 px wide); the build makes the WebP sizes.
- Deploy: create `site/.deploy.env` (git-ignored) with `OBDARYN_SITE_SSH="user@server"` (a login with an SSH key; add `OBDARYN_SITE_PORT` when SSH isn't on port 22), then run `tools/deploy-site.sh` (or `--dry-run` first, which lists what would change). It builds, asks, and `rsync`s `site/dist/` into the HestiaCP web root (`~/web/obdaryn.eu/public_html/`), deleting files the build no longer has but never `.well-known` (Let's Encrypt).
- Server settings live in `site/public/.htaccess`: security headers, long caching for the hashed files in `/_astro/`, the 404 page (`site/public/ro/.htaccess` gives `/ro/` its Romanian one), and `ModPagespeed off`, because the server's mod_pagespeed would otherwise rewrite the pages and recompress the screenshots.
- Caching: the server's nginx serves `.json`, `.png`, `.svg` and other static files itself, with a ten-year cache, and ignores `.htaccess` for them. So a file outside `/_astro/` that changes needs a new address: the code-lookup list is fetched with `?v=<fingerprint of its contents>`; a new social image, logo or favicon needs a new file name. The app's update check always asks the server, so `latest.json` is unaffected. `robots.txt`, `llms.txt` and the guide's `.md` copies are cached the same way: crawlers fetch them again on their own schedule, but proxies and browsers may keep an old copy, so get them right before a deploy.
- Social images: `site/public/og-en.png` and `og-ro.png` are captures of the home page's first screen at 1200 × 630, dark theme. Recapture them when the hero changes (under a new file name, see Caching).

## README screenshots

`tools/capture-readme-images.sh` (after `cmake --build build`) recaptures the screenshots in `docs/images/` from the demo car, offscreen and in English, at the app's real size. It first records two short demo drives (the second starts later, so the comparison chart shows two different lines) and drives two demo trips (so the Trip screen has a history). It takes about ten minutes.

## Version and icon

- The version comes from `project(Obdaryn VERSION …)` in the top-level `CMakeLists.txt`.
- The in-app logo is `src/core/data/brand/logo.svg` (32px and up) and `logo-small.svg` (below 32px), each with a `-dark` variant that adds the hairline edge. The app icon is the same drawing with the macOS margins: `src/app/macos/icon-master.svg` and `icon-master-small.svg`. Change them together.
- The icon is `src/app/macos/Obdaryn.icns`, built from the PNGs in `src/app/macos/Obdaryn.iconset` (the 16 and 32px slots use the small drawing, so don't resample them from the 1024px master):

  ```bash
  iconutil -c icns src/app/macos/Obdaryn.iconset -o src/app/macos/Obdaryn.icns
  ```

## Developer ID signing and notarization

`tools/make-release.sh --notarize` signs with a Developer ID certificate and has Apple notarize the result, so the app opens on other Macs without the Open Anyway step. This is for distribution outside the App Store: no App Store listing, no App Review, no sandbox. Notarization is an automated malware scan. It needs a paid Apple Developer account; without one, anyone can still build and run their own copy as above.

One-time setup:

1. **Certificate.** In Xcode → Settings → Accounts, select the team, then Manage Certificates → + → Developer ID Application. Only the team's Account Holder can create it. The certificate carries the team's legal name, which anyone can read in the app's signature. Back it up with its private key as a password-protected `.p12`, outside the repository.
2. **Notary credentials.** Make an app-specific password at account.apple.com for an Apple Account in the team, then store it in the keychain. The command asks for the password, so it stays out of the shell history:

   ```bash
   xcrun notarytool store-credentials obdaryn --apple-id <apple-id> --team-id <team-id>
   ```

   The credentials belong to the team, not to one app: a profile already stored for another app works too, with `OBDARYN_NOTARY_PROFILE=<name>`.

What `--notarize` adds:

1. Before the build, it checks that the certificate and the credentials work.
2. It signs every plugin and Qt framework, then the app, with the certificate, Apple's secure timestamp and the hardened runtime. The hardened runtime loads only libraries signed by the same team, which is why Qt's are signed again. There are no entitlements: without the one for JIT, QML runs in Qt's interpreter, and every screen opens on both architectures.
3. It notarizes the app and staples the ticket to it, then makes the `.dmg` from the stapled app.
4. It signs, notarizes and staples the `.dmg`. Gatekeeper (`spctl`) must accept both.

If Apple rejects a file, the script prints Apple's log and stops. `OBDARYN_SIGN_IDENTITY` chooses between several certificates.
