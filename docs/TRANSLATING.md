# Translating Obdaryn

Obdaryn's source language is English. Every other language is a set of files; no C++ or QML code lists the languages. The app finds them when it starts, shows them in **Settings → Language** under their own names ("Deutsch", "Română"), and on first launch picks the first language in the system's preferred list that it has.

Romanian is the first complete translation. Use it as the reference for how much there is to do.

## What a language is made of

| Part | File | Needed? |
|---|---|---|
| The app's text: every screen, menu, dialog, message, the report and the help | `i18n/obdaryn_<code>.ts` | **Yes.** It is what makes the language appear in Settings. |
| Generic trouble-code explanations (obdex) | `src/core/data/dtc_generic_<code>.json` | Optional. Without it the explanations stay in English and the app says "Available in English for now". |
| Brand trouble-code explanations | a `"<code>"` key next to `"en"` in each entry of `src/core/data/dtc/brands/<brand>.json` (built from `tools/brand_packs/<brand>.py`), and `"label_<code>"` at the top | Optional. Missing entries fall back to English. |
| Module notes in the vehicle profiles | `"notes_<code>"` next to `"notes"` in `src/core/data/vehicles/<brand>.json` | Optional. Falls back to English. |
| The website's download link from the update check | `UpdateChecker::downloadUrl()` in `src/app/UpdateChecker.cpp` | Only when obdaryn.eu has a page in that language. |

`<code>` is a Qt locale code: the language alone (`de`, `fr`, `hu`) unless a regional variant really differs (`pt_BR`).

## Adding a language

1. Append the code to `OBDARYN_LANGUAGES` in the top-level `CMakeLists.txt`:

   ```cmake
   set(OBDARYN_LANGUAGES ro de)
   ```

   This is the only list in the project. It also fills the macOS bundle's `CFBundleLocalizations`, so standard menus and dialogs follow the language.

2. Re-run CMake and create the translation file from the sources:

   ```sh
   cmake -S . -B build -G Ninja -DCMAKE_PREFIX_PATH=/opt/homebrew/opt/qt
   cmake --build build --target Obdaryn_lupdate
   ```

   `i18n/obdaryn_de.ts` now exists with every message marked unfinished.

3. Translate it with Qt Linguist (`open -a Linguist i18n/obdaryn_de.ts`, or `linguist` from the Qt install). For bulk work, `tools/fill_translations.py` fills unfinished messages from a Python dictionary (see its header).

   - Keep placeholders (`%1`, `%n`) and their meaning. Messages with `%n` have one form per plural form of the language; lupdate writes the right number of empty forms.
   - Read the translator comments (lines starting with `//:` in the code, shown by Linguist): they say where a text appears and how long it may be.
   - Trouble codes, VINs, hex, PIDs and standard names (`EOBD`, `ISO 15765-4`) stay as they are.

4. Build and switch to the language in Settings, or start the app in it:

   ```sh
   cmake --build build
   OBDARYN_LANG=de build/src/app/Obdaryn.app/Contents/MacOS/Obdaryn
   ```

   Walk every screen with the demo car. Long words wrap or elide in most places; report any screen where text is cut.

5. Optional data, in any order:
   - Generic codes: `python3 tools/build_generic_layer.py de de_titles.json [de_full.json ...]` writes `src/core/data/dtc_generic_de.json`. Titles are `{"P0420": "title"}`; full entries also carry `d`, `c` and `s`, and the tool refuses one that drops a cause or a symptom. See `docs/brand-packs.md`.
   - Brand packs: add a `"de"` text next to `"en"` in the pack source, rebuild the pack, then run `python3 tools/check_brand_pack.py src/core/data/dtc/brands/<brand>.json`. It warns about every entry that lacks a language the pack carries.

6. Run the tests (`ctest --test-dir build`) and send the changes as one pull request.

## Keeping translations current

When code adds or changes a text, run `cmake --build build --target Obdaryn_lupdate`. It updates every `.ts` file: new messages are marked unfinished, and texts that no longer exist are removed. Until a message is translated, the app shows the English text.

## For developers

- QML: every visible text goes through `qsTr()`. Proper nouns that never change (the name "Obdaryn") are the only exceptions.
- C++: `tr()` in QObject classes; `QT_TRANSLATE_NOOP` plus `QCoreApplication::translate()` in tables and in `src/core`, which has no QObject strings.
- Never compare against a language code in code (`language == "ro"`). Look the text up by the current language and fall back to English, as `DtcDatabase` and `ModuleCatalog::notesFor()` do.
- Numbers, dates and sorting follow `QLocale()`, which the app sets to the UI language. Use `QLocale().toString()` and `Qt.locale()` instead of formatting by hand.
- The list of languages and their names comes from `obdaryn::Languages` (`src/core/i18n/Languages.h`).
