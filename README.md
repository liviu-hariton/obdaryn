<h1>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="src/core/data/brand/logo-dark.svg">
    <img src="src/core/data/brand/logo.svg" alt="" width="40" height="40" align="top">
  </picture>
  Obdaryn
</h1>

**Free, open-source, read-only OBD-II diagnostics for your car.**

Plug an ELM327-compatible adapter into the car's diagnostic port, connect your Mac to it, and Obdaryn tells you why the check-engine light is on, whether the car is ready for its emissions inspection (ITP), and whether a used car you're looking at had its codes cleared recently. Every code comes with a plain-language explanation. Nothing is behind a paywall.

It is developed with a [Vgate iCar Pro Wi-Fi](https://www.vgatemall.com/products-detail/i-14/) adapter.

**[Download for macOS](https://obdaryn.eu/download/)** · [Look up a trouble code](https://obdaryn.eu/codes/) · [User guide](docs/USER_GUIDE.md) · [Roadmap](docs/ROADMAP.md)

![Obdaryn overview, dark theme, connected to the built-in demo car](docs/images/overview-dark.png)

## Read-only and private

**Read-only by design.** A safety guard checks every command and refuses anything that could write to, code, actuate, reset or flash a vehicle module. The only change Obdaryn can make is clearing trouble codes, and only after you confirm. [How Obdaryn talks to the car](docs/CAR_INTERACTION.md) explains what each feature asks of the car and what Obdaryn [will never send](docs/CAR_INTERACTION.md#6-what-obdaryn-will-never-send).

**Private.** Obdaryn sends nothing about you or your car online. Its only internet request is the opt-in update check, which fetches one small file holding the newest version number ([privacy](https://obdaryn.eu/privacy/)). Recordings and reports stay on your computer.

## What it reads

The sections follow the app's sidebar.

### Diagnose

- **Trouble codes in plain language.** Stored, pending and permanent codes from every OBD module, each with what it means, likely causes, symptoms, whether it matters for the inspection, and a rough repair cost. The same explanations are on the web, one page per code: [obdaryn.eu/codes](https://obdaryn.eu/codes/).
- **All modules.** A full-vehicle scan reads codes from ABS, airbag, body, cluster and other modules too, from a module list per brand. For a brand with no list yet, or a module the list misses, **Search every address** asks each diagnostic address whether a module is there (about a minute, only "are you there?" requests) and then reads the codes of whatever answered.
- **Readiness for inspection.** Which self-tests (monitors) have completed, and whether the car is likely to pass the emissions check.
- **Self-test results (Mode 06).** The numbers behind the readiness monitors, each next to the limits the car judges it by, so a part that's wearing out shows before the check-engine light comes on.
- **Freeze frame.** The sensor snapshot taken when a fault was stored.
- **Clearing codes,** only when you ask, never with the engine running, and with the consequences explained first.

![Trouble codes with plain-language explanations](docs/images/trouble-codes-dark.png)

![All modules: a full-vehicle scan of the demo car](docs/images/all-modules-light.png)

![Self-test results (Mode 06) with their limits](docs/images/self-tests-light.png)

### Monitor

- **Live data.** Every standard sensor the car supports, with sparklines. A pinned dashboard refreshes several times per second thanks to multi-PID requests.
- **Manufacturer values (Hyundai and Kia).** What the car's modules report beyond standard OBD-II, such as oil temperature, wheel speeds, steering angle or tyre pressures, from the community [OBDb](https://github.com/OBDb) definitions. Obdaryn asks each module once which values it answers, then reads only those.
- **Charts.** Several live values on a shared time axis, presets for common questions (mixture, load, temperatures, charging), and two recordings side by side to compare drives before and after a repair.
- **Trip computer.** Distance, fuel used, average and instant consumption, driving and idle time, with recent trips per car. Works on cars without an air-flow sensor too (many Hyundai, Kia and Toyota engines), from manifold pressure and the engine size, and learns a correction from your fill-ups.

![Charts: several live values on a shared time axis](docs/images/charts-light.png)

![Two recordings compared on a chart, the second one dashed](docs/images/charts-compare-dark.png)

![The trip computer](docs/images/trip-light.png)

### Vehicle

- **Vehicle info.** Decoded VIN, calibration IDs, CVNs and ECU names, and the monitor counters: how often each emission self-test finished. Clearing codes doesn't reset them.
- **Shareable report.** One PDF or web page with everything read from the car: a summary at a glance, every code explained, all modules, readiness, freeze frame and vehicle identification. Useful for a used-car check or to hand to a mechanic. It also shows how recently the codes were cleared, which on a car for sale deserves a question.
- **Record and replay.** Record a session (a drive, a fault that comes and goes) and replay it later without the car: every screen works as if it were connected. Export the live data as CSV for a spreadsheet.

### Adapter

- **Adapter health.** What your adapter really supports (most are ELM327-compatible clones, which is usually fine), how fast it answers, and automatic reconnection when the Wi-Fi link drops or the adapter falls asleep. When the ignition goes off, Obdaryn waits and picks up again by itself.
- **Adapter console.** Every command and answer, for troubleshooting.

### Settings

- **English and Romanian**, switchable at runtime, and ready for [more languages](docs/TRANSLATING.md). Metric, UK or US units.
- **Update check, if you want one.** Off until you turn it on: once a day Obdaryn asks obdaryn.eu for the newest version number and, when there is one, links to the download page. It installs nothing by itself.

## Supported cars

Every car with OBD-II gets the generic explanations (9,533 codes from [obdex](https://github.com/foerbsnavi/obdex)) and a scan of the standard modules. These brands get more, written for Obdaryn from public sources that each code links to, in English and Romanian:

| Brand | Codes explained | Module list for the full scan |
|---|--:|---|
| Hyundai, Kia, Genesis | 159 | Yes |
| Toyota, Lexus | 96 | Yes |
| Ford | 62 | Yes |
| Volkswagen, Audi, Škoda, SEAT, Cupra, Porsche | 59 | Yes |
| Renault, Dacia, Alpine | 24 | Yes |
| Suzuki (engine and automatic gearbox, 2005–2014) | 23 | Not yet: use **Search every address** |

Hyundai, Kia and Genesis also get the manufacturer values for 50+ models (OBDb). How the brand explanations are researched and checked: [docs/brand-packs.md](docs/brand-packs.md).

## Status

Version 0.4, in active development. Tested on a real car: a 2015 Hyundai Elantra, through a Vgate iCar Pro Wi-Fi. Other cars and adapters haven't been tried yet. macOS comes first; Android and iOS will follow from the same Qt codebase. See the [roadmap](docs/ROADMAP.md).

## Install (macOS)

1. Download the installer from **[obdaryn.eu](https://obdaryn.eu/download/)** or the [GitHub releases](https://github.com/liviu-hariton/obdaryn/releases).
2. Open it and drag **Obdaryn** to **Applications**.
3. The app isn't notarized, so macOS blocks it the first time. Open it, click **Done**, then go to **System Settings → Privacy & Security** and click **Open Anyway**.

It runs on macOS 14.4 (Sonoma) or later, on Apple Silicon and Intel, from one installer.

The [user guide](docs/USER_GUIDE.md) is also in the app, under **Help** (⌘?).

## Build from source (macOS)

```bash
brew install qt cmake ninja
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Debug -DCMAKE_PREFIX_PATH="$(brew --prefix qt)"
cmake --build build
ctest --test-dir build --output-on-failure   # unit tests, no hardware needed
open build/src/app/Obdaryn.app
```

In CLion, open the folder and add `-DCMAKE_PREFIX_PATH=/opt/homebrew/opt/qt` to the CMake profile.

**No car nearby?** Choose **Try the demo car** or replay a recording on the connect screen, or run the Python ELM327 emulator (see [desk testing](docs/CAR_INTERACTION.md#9-desk-testing-without-the-car)).

To build the installer yourself, run `tools/make-release.sh`. It needs the official Qt, not Homebrew's; see [docs/RELEASE.md](docs/RELEASE.md).

## Contributing

Read [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) first. Every source file is commented for newcomers.

- **Translations:** [docs/TRANSLATING.md](docs/TRANSLATING.md) explains how to add a language.
- **Brand code explanations:** [docs/brand-packs.md](docs/brand-packs.md) explains the rules and the tools.
- **Bugs and ideas:** [issues](https://github.com/liviu-hariton/obdaryn/issues).

| Path | What it holds |
|---|---|
| `src/core` | Transport, ELM327 session, safety guard and OBD decoders (QtCore + QtNetwork only) |
| `src/app` | Qt Quick desktop app: controllers, models and QML screens |
| `tests` | Qt Test unit tests that run against recorded replies and the built-in simulator |
| `i18n` | Translations, one `obdaryn_<language>.ts` each |
| `tools` | Data import scripts (obdex codes, OBDb values, translated code texts), the first real-car test (`first-contact.sh`), and the release, website and screenshot scripts (`make-release.sh`, `publish-release.sh`, `deploy-site.sh`, `capture-site-images.sh`, `capture-readme-images.sh`) |
| `docs` | Architecture, car-interaction guide, roadmap, user guide (English and Romanian) |
| `site` | The obdaryn.eu website (Astro, static), built from the app's own data, including a page per trouble code and an [`llms.txt`](https://obdaryn.eu/llms.txt) for AI agents; see [docs/RELEASE.md](docs/RELEASE.md#the-website) |

## Support

Obdaryn is free and stays free. If it saved you a trip to the workshop, you can [buy me a coffee](https://www.buymeacoffee.com/liviuhariton). Bug reports and pull requests are just as welcome.

## Licence and credits

Copyright © 2026 Liviu Hariton and contributors.

Obdaryn is licensed under the **GNU General Public License v3.0 or later**; see [LICENSE](LICENSE). Third-party data and fonts are listed in [THIRD_PARTY.md](THIRD_PARTY.md).
