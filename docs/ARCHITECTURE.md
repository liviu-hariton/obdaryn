# Obdaryn architecture

```
┌──────────────────────────── src/app (Qt Quick) ────────────────────────────┐
│  QML screens  ──►  App singleton (AppController)                            │
│                     ├─ LiveDataModel   (values + sparkline history)         │
│                     ├─ DtcModel        (codes + plain-language titles)      │
│                     └─ TrafficLogModel (adapter console)                    │
└──────────────────────────────────┬─────────────────────────────────────────┘
                                   │ asynchronous calls with callbacks
┌──────────────────────────── src/core (QtCore + QtNetwork only) ────────────┐
│  ObdClient      "read codes", "read PIDs", "clear", "vehicle info"…         │
│      │          builds requests, decodes answers (Pids, Dtc, Readiness,     │
│      │          VehicleInfo, DtcDatabase)                                    │
│      ▼                                                                       │
│  ElmSession     one command at a time, waits for '>', timeouts, init        │
│      │          ── every line passes RequestGuard (read-only allowlist) ──   │
│      ▼                                                                       │
│  Transport      TcpTransport (Wi-Fi) · SimulatedTransport (demo / tests)    │
│                 ReplayTransport (recordings) · later: BLE, USB serial         │
└──────────────────────────────────────────────────────────────────────────────┘
```

## Layers

- **Transport** (`src/core/transport`) moves bytes and nothing else. Adding Bluetooth LE or USB means one new class.
- **ElmSession** (`src/core/elm327`) speaks the ELM327 text protocol.
  - **Queueing.** It keeps a queue, because the adapter handles one command at a time.
  - **Prompt and errors.** It strips echoes and `SEARCHING...`, waits for the `>` prompt, and classifies `NO DATA`, `?`, `CAN ERROR` and similar replies.
  - **Initialization.** It sends the init sequence: `ATZ`, `ATE0`, `ATL0`, `ATS1`, `ATH1`, `ATAT1`, `ATSP0`, `0100`, `ATDPN`.
  - **Timeouts.** It never sends a bare CR, because the ELM327 would repeat the last command.
- **ConnectionKeeper** (`src/core/elm327`) keeps a session alive. `ElmSession` raises `adapterUnresponsive` after three timeouts in a row and switches itself to NoVehicle when live-data requests go unanswered for 8 s (`vehicleSilent`). The keeper reopens a lost link with backoff, only after the session was Ready once and never after the user disconnected, and asks the car again every 5 s while it is silent. Its connections are queued, so it never acts in the middle of the session's reply handling.
- **AdapterCheck** (`src/core/elm327`) asks identification and a few read-only adapter commands and returns a verdict and a capability list. `ElmSession::health()` keeps answer-time statistics.
- **Manufacturer values** (`ManufacturerData`, `ManufacturerReader`, `ModuleAddressing`): OBDb signal sets compiled in from `data/obdb` (CC BY-SA 4.0). `ManufacturerData` parses them and filters by model year; `ManufacturerReader` groups requests per module, addresses each module once, decodes the answers (bit positions after the service byte and identifier, big- or little-endian) and restores the standard addressing. `AppController` runs one discovery pass per car (remembered per VIN) and then reads the due commands in place of a live-data poll while the view is open.
- **Response counts** (`ObdClient`): live-data requests get the ELM327's trailing response-count digit when the answering ECUs are known from the supported-PID map and the answer fits one CAN frame; a "?" turns them off for the connection.
- **RequestGuard** (`src/core/safety`) is the only gate to the car. It holds an allowlist of read services and adapter commands, and lets clear services through only with explicit confirmation. Its unit tests pin down exactly what may pass.
- **ResponseParser** (`src/core/obd`) turns reply lines into per-ECU byte messages. It handles:
  - headers on and off,
  - spaces on and off,
  - 11-bit and 29-bit CAN,
  - ISO-TP multi-frame reassembly,
  - legacy protocols with checksum bytes.
- **Decoders** (`src/core/obd`):
  - `Pids`: about 90 standard SAE J1979 parameters with their formulas.
  - `Dtc`: 2-byte codes such as P0420, and the system each one belongs to.
  - `Readiness`: the monitor status in PID 01.
  - `MonitorTests`: service 06 test records (MID, TID, unit and scaling ID, value, limits), scaled and judged.
  - `VehicleInfo`: VIN, model year, manufacturer, calibration IDs, CVNs and ECU names.
  - `DtcDatabase`: plain-language explanations from obdex.
- **Recording** (`src/core/recording`) saves and replays sessions.
  - `SessionRecorder` listens to `ElmSession::exchanged` and writes every command with its raw reply, its timing and the module it was addressed to (`AT SH`) to a `.obdrec` file (JSON Lines, flushed line by line). Answers from before Record was pressed (the handshake, the VIN) go in first as snapshot entries, so a replay can always connect.
  - `ReplayTransport` is a pretend adapter that answers from a recording, following the recording's clock and looping at the end. Requests are matched by module + command; live data (service 01) is rebuilt value by value, so any combination of values the app asks for still gets answers. Clears are never replayed.
  - `Recording::toCsv()` exports the live data, one row per moment and one column per value.
  - The same files work in the app ("Replay a recording" on the connect screen) and in the probe (`--record`, `--replay`).
- **VehicleReport** (`src/core/report`) turns a `ReportInput` (the last scan, module scan, readiness, freeze frame, "since codes were cleared" counters) into one standalone HTML document. Every value from the car or a recording is HTML-escaped. It keeps to tables, paragraphs and simple CSS so the same document works as a web page and in Qt's rich-text engine; `Target::Pdf` drops screen-only rules and uses static system fonts, because PDF output can't use the variable Inter.
  - The app's `ReportWriter` (`src/app/report`, it needs QtGui) renders the PDF: A4, laid out at screen DPI and scaled onto the page, with a fixed dark ink (never the dark-mode palette) and a page-number footer.
- **TripComputer** (`src/core/trip`) integrates live values into trip statistics: distance from speed (trapezoids, gaps over 5 s not counted), fuel from PID 5E, from MAF (with the commanded equivalence ratio), or by speed-density (ideal-gas air density × displacement × rpm/120 × 85 % volumetric efficiency) for cars without an air-flow sensor, with zero fuel during deceleration fuel cut. `learnCalibration()` turns fill-ups into a liter-weighted correction factor. The app polls the trip's inputs on every cycle (`LiveDataModel::setRequiredPids`), banks fuel toward the per-car fill-up count every 30 s, and saves trips per car (QSettings, keyed by VIN) on disconnect, new trip or quit.
- **SignalSeries** (`src/core/chart`) keeps time-stamped values and reduces them to at most two points per pixel column (`envelope`), so long windows stay cheap to draw without losing spikes. The app's `ChartModel` feeds it from live polls or recordings and hands QML each strip's line in pixels.
- **ModuleCatalog** (`src/core/vehicles`) loads the brand profiles from `data/vehicles/*.json`: one file per brand listing each module's category, request and response CAN IDs, preferred protocol, and whether the address is verified. A profile is picked from the VIN prefix, then from the manufacturer name, else the generic list.
- **ModuleScanner** (`src/core/obd`) runs the full-vehicle scan. For each module it:
  1. points the adapter at the module (`AT SH`, `AT CRA`, and standard flow control when the response ID isn't request ID + 8);
  2. reads codes with UDS `19 02 FF` or KWP2000 `18 02 FF 00`, falling back from one to the other;
  3. reads the part number and software version.

  It always restores functional addressing (`AT SH 7DF`) afterwards. The app pauses live polling for the duration, and waits for an in-flight poll to finish first, because the adapter's target address is shared state.
- **ModuleDiscovery** (`src/core/obd`) finds modules no brand list knows. After `AT CRA` it asks every 11-bit request ID from 700 to 7F7 with `AT SH <id>` and TesterPresent (`3E 00`), skipping 7DF, the standard reply IDs 7E8–7EF and every reply ID found so far, so it never transmits on an ID a module answers with. A positive answer (`7E`) or a refusal (`7F 3E`) both mean a module is there. `asProfile()` turns the answers into a `VehicleProfile`: an address the brand's list knows keeps its entry, the others become "Module at 7D1" (category `other`, unconfirmed). `ModuleScanner` then reads them like any list. The app runs it from **Search every address** (All modules screen, Car menu), the probe from `--discover`; see [CAR_INTERACTION.md](CAR_INTERACTION.md#4c-looking-for-modules-a-brand-list-doesnt-know-discovery).
- **ObdClient** (`src/core/obd`) offers diagnostic intents as single asynchronous calls:
  - **Multi-PID batching.** On CAN it batches up to 6 PIDs per request, falling back to one per request when an ECU ignores the extras. Only PIDs the car lists as supported are batched: an unsupported one is never answered, and in a batch it would look like an ECU that ignores extras (a real 2015 Elantra did this with PIDs 1C + 51).
  - **Safe clearing.** It refuses to clear codes while the engine runs.
- **App** (`src/app`):
  - **QML singleton.** `AppController` is exposed to QML as the `App` singleton and sequences the first scan: vehicle info → readiness → codes → freeze frame → supported PIDs.
  - **Polling.** After the scan, live data is polled continuously. Pinned values refresh on every cycle; the rest refresh in rotation.
  - **Update check.** `UpdateChecker` (`src/app`, exposed as `App.updates`) is off unless the user turns it on. It GETs `https://obdaryn.eu/latest.json` (`{"version":"0.4.18"}`, written by the site build) at most once a day, reads at most 4 KB, compares with `QVersionNumber` and remembers the answer in the settings. It never downloads or installs anything, and links to a download page whose address is fixed in the app. The only network code outside the adapter connection; no `QNetworkAccessManager` exists until a check runs. `OBDARYN_UPDATE_URL` points it at a test file.
- **Release** (`tools/make-release.sh`): a Release build against the official Qt 6.12 binaries, as one universal binary (arm64 + x86_64) for macOS 14.4 and later, made self-contained by `macdeployqt`. The script then leaves out the Qt modules the app never loads, by name, and checks the result before signing: no binary may link to a library that was left out, every binary must run on macOS 14.4, and every screen must open from the packaged app. See [RELEASE.md](RELEASE.md).
- **Website** (`site/`): the obdaryn.eu presentation site, a static Astro build that is separate from the app. At build time it reads the app's version, its code databases, its brand data and the user guide straight from this repo, so it can't drift from the app.
  - `site/src/data/allCodes.ts` turns `dtc_generic*.json` and the brand packs into one page per code (`/codes/P0420/`, `/codes/<brand>/<code>/`), in Romanian only where the whole explanation is translated; `codeRoutes.ts` holds the static paths, and `/codes/lookup.json` is the list the "Look up a code" box checks against.
  - Download buttons open `/download/started/`, which starts the installer from the GitHub release named by the version and shows macOS's first-open step.
  - `/latest.json` holds the version for the app's update check. The lookup list is fetched as `/codes/lookup.json?v=<fingerprint>` (`site/src/data/lookup.ts`), because the server's nginx caches `.json` for years.
  - Images (the app screenshots in `site/src/assets/screens/`, the adapter photo in `site/src/assets/products/`) go through Astro's image pipeline: WebP at the sizes the page needs, under hashed `/_astro/` names, so the server's long cache never serves an old one.
  - AI agents: `robots.txt` allows search and agents and asks not to train on the site (`Content-Signal: search=yes, ai-input=yes, ai-train=no`); `/llms.txt` (`src/pages/llms.txt.ts`, built from the code data) maps the site and spells out how code pages are addressed; the guide is also served as Markdown (`/guide.md`, `/ro/ghid.md`, announced with `rel="alternate"`). Code pages describe themselves as a schema.org `DefinedTerm`.
  - Search engines: the layout (`Base.astro`) adds " · Obdaryn" to a title only when it fits, cuts descriptions to 160 characters, and writes JSON-LD passed by the page (SoftwareApplication on the home and download pages, BreadcrumbList on code pages).
  - See [RELEASE.md](RELEASE.md#the-website).

## Conventions

- **Licence header.** Every file starts with `SPDX-License-Identifier: GPL-3.0-or-later`.
- **Translatable strings.**
  - QML uses `qsTr()`.
  - C++ uses `tr()` in QObject classes, or `QT_TRANSLATE_NOOP` plus `QCoreApplication::translate()` in tables.
  - Each language is `i18n/obdaryn_<code>.ts`, edited with Qt Linguist or `tools/fill_translations.py`. The languages are listed once, in `OBDARYN_LANGUAGES` (top-level `CMakeLists.txt`); the app finds the embedded translations at runtime (`src/core/i18n/Languages.h`). Data text (code explanations, module notes) is looked up by language code with an English fallback. Never compare against a language code. See `docs/TRANSLATING.md`.
- **Callbacks.** Asynchronous APIs take a callback that is **always called exactly once**, even on errors or disconnects.
- **No GUI in core.** `obdaryn_core` must stay free of QtGui and QtQuick, so it can back a CLI or a mobile app.

## Tests

`ctest --test-dir build --output-on-failure` runs the unit tests. They need no hardware:

- `tst_requestguard`: what may and may not reach the car.
- `tst_responseparser`: recorded adapter output, including multi-frame, 29-bit and legacy.
- `tst_decoders`: PID formulas, DTC decoding, readiness, VIN and the DTC database.
- `tst_session`: end-to-end runs against the simulator (connect, scan, clear with the engine on and off, guard enforcement).
- `tst_modules`: brand profiles, UDS and KWP code decoding, and a full module scan of the simulated Hyundai, including the protocol fallback, the retry of a busy module, restored addressing and a guarded per-module clear.
- `tst_realcars`: replays of trimmed recordings from real cars (`tests/data/*.obdrec`, VIN removed) that once showed a bug, such as the 2015 Elantra's PID 51 and its module refusals.
