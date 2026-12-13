#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""
Builds src/core/data/dtc_generic_<lang>.json, a translation layer over the
obdex generic codes for one UI language: a title for as many codes as are
translated and, for the most common codes, the full explanation (description,
causes, symptoms). The app finds every such file at runtime.

    python3 tools/build_generic_layer.py LANG TITLES.json [FULL.json ...]
    python3 tools/build_generic_layer.py ro ro_titles.json ro_full.json

LANG is the Qt language code used for the UI (i18n/obdaryn_<LANG>.ts).
TITLES.json: {"P0420": "Eficiența catalizatorului sub prag, banc 1", ...}
FULL.json:   {"P0420": {"t": ..., "d": ..., "c": [[likelihood, text]], "s": [...]}}

Translations of obdex text (CC0) are released with Obdaryn. Checks that every
code exists in dtc_generic.json and that causes/symptoms match the English
counts, so a translation can't silently drop information.
"""

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
EN = json.loads((ROOT / "src/core/data/dtc_generic.json").read_text(encoding="utf-8"))["codes"]


def main(lang, paths):
    out_path = ROOT / f"src/core/data/dtc_generic_{lang}.json"
    codes = {}
    errors = []
    for path in paths:
        data = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
        for code, value in data.items():
            if code not in EN:
                errors.append(f"{code}: not a generic obdex code")
                continue
            entry = codes.setdefault(code, {})
            if isinstance(value, str):
                entry.setdefault("t", value.strip())
                continue
            en = EN[code]
            if len(value.get("c", [])) != len(en.get("c", [])) or len(value.get("s", [])) != len(en.get("s", [])):
                errors.append(f"{code}: causes/symptoms count differs from English; full text skipped")
                continue
            # Keep the title set's consistent style; take the full text from here.
            entry.setdefault("t", value.get("t", ""))
            entry.update({k: value[k] for k in ("d", "c", "s") if k in value})
    for err in errors:
        print("warning:", err)
    # Keep the source name of an existing layer ("obdex (Romanian translation
    # for Obdaryn)"); a new language gets a neutral one.
    name = f"obdex ({lang} translation for Obdaryn)"
    if out_path.exists():
        name = json.loads(out_path.read_text(encoding="utf-8")).get("source", {}).get("name", name)
    out = {"source": {"name": name, "license": "CC0-1.0 source; translation GPL-3.0-or-later"},
           "codes": dict(sorted(codes.items()))}
    out_path.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    full = sum(1 for e in codes.values() if "d" in e)
    print(f"wrote {len(codes)} titles ({full} with full text) to {out_path}; {len(EN) - len(codes)} codes without '{lang}' text")


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] == "en" or sys.argv[1].endswith(".json"):
        sys.exit("usage: build_generic_layer.py LANG TITLES.json [FULL.json ...]  (LANG: ro, de, pt_BR...; not en)")
    main(sys.argv[1], sys.argv[2:])
