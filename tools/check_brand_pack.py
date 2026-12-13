#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""
Validates a brand trouble-code pack (src/core/data/dtc/brands/<brand>.json)
and its translations (<brand>_<lang>.json next to it).

    python3 tools/check_brand_pack.py src/core/data/dtc/brands/hyundai-kia.json
    python3 tools/check_brand_pack.py src/core/data/dtc/brands/hyundai-kia_ro.json   # one language only

A brand pack explains manufacturer-specific codes (P1xxx, C1xxx, B1xxx, U1xxx...)
for one vehicle profile. Rules, because a wrong meaning on an airbag or ABS
code misleads people about safety systems:

  * every entry names its module and its public sources ("src": [{"u": url, "o": true if official}]);
  * "confidence" is "official" (a manufacturer document states it; at least one
    source) or "two-sources" (independent sources agree; at least two);
  * the English text ("t", "d", "c", "s") sits in the entry itself; a
    translation sits in <brand>_<lang>.json (see tools/brand_pack_lang.py);
  * a translated entry keeps the English causes' likelihoods and order, and has
    as many causes and symptoms as the English one (errors otherwise: the app
    would fall back to English for it);
  * a code missing from a translation, or whose English text changed since it
    was translated, is a warning;
  * text is written for Obdaryn in its own words: never paste manual text.

Exits 1 on errors, so it can run in CI.
"""

import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from brand_pack_lang import fingerprint, split_name  # noqa: E402

MODULES = {"engine", "transmission", "hybrid", "abs", "airbag", "steering", "tpms",
           "body", "cluster", "climate", "gateway", "infotainment", "other"}
CODE = re.compile(r"^[PCBU][0-3][0-9A-F]{3}(@[a-z]+)?$")  # "C1604" or "C1604@steering"
FLAGS = {"mil", "emissions", "limp_mode", "warning_lamp"}
LIKELIHOOD = {"high", "medium", "low"}
ENTRY_KEYS = {"module", "confidence", "src", "f", "override", "t", "d", "c", "s"}
LAYER_KEYS = {"t", "d", "c", "s", "from"}


def check_text(code, where, t, errors):
    if not t.get("t"):
        errors.append(f"{code}: {where} title ('t') missing")
        return
    if not t.get("d"):
        errors.append(f"{code}: {where} description ('d') missing")
    if len(t["t"]) > 90:
        errors.append(f"{code}: {where} title longer than 90 characters")
    for cause in t.get("c", []):
        if not (isinstance(cause, list) and len(cause) == 2 and cause[0] in LIKELIHOOD and cause[1]):
            errors.append(f"{code}: {where} causes must be [likelihood, text]")


def check_pack(pack, errors):
    for key in ("brand", "label", "codes"):
        if key not in pack:
            errors.append(f"top-level '{key}' missing")
    for key in pack:
        if key.startswith("label_"):
            errors.append(f"'{key}': translated labels go in the language file, as 'label'")
    for code, e in pack.get("codes", {}).items():
        if not CODE.match(code):
            errors.append(f"{code}: not a valid trouble code")
        unknown_keys = set(e) - ENTRY_KEYS
        if unknown_keys:
            errors.append(f"{code}: unknown keys {sorted(unknown_keys)} (translations go in the language file)")
        if e.get("module") not in MODULES:
            errors.append(f"{code}: module must be one of {sorted(MODULES)}")
        if "@" in code and code.split("@")[1] != e.get("module"):
            errors.append(f"{code}: the @module suffix must match 'module'")
        conf = e.get("confidence")
        src = e.get("src", [])
        if conf not in ("official", "two-sources"):
            errors.append(f"{code}: confidence must be 'official' or 'two-sources'")
        elif conf == "official" and len(src) < 1:
            errors.append(f"{code}: 'official' needs at least one source")
        elif conf == "two-sources" and len(src) < 2:
            errors.append(f"{code}: 'two-sources' needs at least two sources")
        urls = [r["u"] if isinstance(r, dict) else r for r in src]
        n_official = sum(1 for r in src if isinstance(r, dict) and r.get("o"))
        if conf == "official" and n_official < 1:
            errors.append(f"{code}: 'official' but no reference is flagged official (\"o\": true)")
        for url in urls:
            if not url.startswith(("http://", "https://")):
                errors.append(f"{code}: source '{url}' is not a URL")
        unknown = set(e.get("f", [])) - FLAGS
        if unknown:
            errors.append(f"{code}: unknown flags {sorted(unknown)}")
        check_text(code, "English", e, errors)


def check_layer(lang, layer, pack, errors, warnings):
    english = pack.get("codes", {})
    if not layer.get("label"):
        warnings.append(f"[{lang}] no 'label': the pack's name stays in English")
    for code, t in layer.get("codes", {}).items():
        where = f"[{lang}]"
        if code not in english:
            errors.append(f"{code}: {where} not in the English pack")
            continue
        unknown_keys = set(t) - LAYER_KEYS
        if unknown_keys:
            errors.append(f"{code}: {where} unknown keys {sorted(unknown_keys)}")
        check_text(code, where, t, errors)
        en = english[code]
        if len(t.get("c", [])) != len(en.get("c", [])):
            errors.append(f"{code}: {where} has {len(t.get('c', []))} causes, English has {len(en.get('c', []))}")
        elif [c[0] for c in t.get("c", [])] != [c[0] for c in en.get("c", [])]:
            errors.append(f"{code}: {where} cause likelihoods differ from the English ones")
        if len(t.get("s", [])) != len(en.get("s", [])):
            errors.append(f"{code}: {where} has {len(t.get('s', []))} symptoms, English has {len(en.get('s', []))}")
        if t.get("from") != fingerprint(en):
            warnings.append(f"{code}: {where} English text changed since it was translated "
                            f"(review it, then: tools/brand_pack_lang.py stamp <file> {code})")
    for code in english:
        if code not in layer.get("codes", {}):
            warnings.append(f"{code}: [{lang}] no translation")


def main(path):
    path = pathlib.Path(path)
    brand, only = split_name(path)
    pack_path = path.with_name(f"{brand}.json")
    pack = json.loads(pack_path.read_text(encoding="utf-8"))
    errors, warnings = [], []
    check_pack(pack, errors)
    layers = [path] if only else sorted(pack_path.parent.glob(f"{brand}_*.json"))
    for layer_path in layers:
        _, lang = split_name(layer_path)
        check_layer(lang, json.loads(layer_path.read_text(encoding="utf-8")), pack, errors, warnings)

    for w in warnings:
        print("warning:", w)
    for err in errors:
        print("error:", err)
    langs = ", ".join(split_name(p)[1] for p in layers) or "none"
    print(f"{len(pack.get('codes', {}))} codes, translations: {langs}; {len(errors)} errors, {len(warnings)} warnings")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main(sys.argv[1])
