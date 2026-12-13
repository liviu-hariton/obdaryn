#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""
Helper for the translations of a brand trouble-code pack.

A brand pack (src/core/data/dtc/brands/<brand>.json) holds the facts and the
English text, and is built from tools/brand_packs/<brand>.py. Each translation
is a separate file next to it, edited by hand:

    src/core/data/dtc/brands/<brand>_<lang>.json      e.g. vag_ro.json, ford_de.json

    {
      "label": "pachetul Obdaryn pentru Suzuki",
      "codes": {
        "P1510": {
          "t": "title",
          "d": "description",
          "c": [["high", "cause"], ["low", "cause"]],
          "s": ["symptom"],
          "from": "3f9a1c2e"
        }
      }
    }

Keys of "codes" are the same as in the English pack ("C1604" or "C1604@steering").
"c" keeps the English likelihoods, in the same order; "c" and "s" have as many
items as the English entry. "from" is a fingerprint of the English text the
entry was translated from: when the English text changes, the fingerprint no
longer matches and tools/check_brand_pack.py warns that the translation needs a
look. A code without an entry stays in English in the app.

    python3 tools/brand_pack_lang.py stamp  <brand>_<lang>.json CODE [CODE...]
        after translating or reviewing those codes: records the current English
        fingerprint for them (--all for every code in the file).
    python3 tools/brand_pack_lang.py todo   <brand>_<lang>.json
        lists the codes that are missing or whose English text changed, with
        the English text to translate.
    python3 tools/brand_pack_lang.py format <brand>_<lang>.json
        rewrites the file in the standard layout (the tools above do it too).
"""

import hashlib
import json
import pathlib
import re
import sys

TEXT_KEYS = ("t", "d", "c", "s")


def fingerprint(entry):
    """First 8 hex digits of the SHA-1 of an entry's English text (t, d, c, s)."""
    canon = json.dumps({k: entry[k] for k in TEXT_KEYS if k in entry}, ensure_ascii=False, sort_keys=True,
                       separators=(",", ":"))
    return hashlib.sha1(canon.encode("utf-8")).hexdigest()[:8]


def split_name(path):
    """'.../vag_ro.json' -> ('vag', 'ro'); 'pt_BR' keeps its underscore. Brand ids never have one."""
    brand, _, lang = pathlib.Path(path).stem.partition("_")
    return brand, lang


def english_pack(layer_path):
    brand, _ = split_name(layer_path)
    return pathlib.Path(layer_path).with_name(f"{brand}.json")


def load(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def dumps(layer):
    """Two-space JSON with each [likelihood, cause] pair on one line."""
    text = json.dumps(layer, ensure_ascii=False, indent=2)
    pair = re.compile(r'\[\n\s+("(?:high|medium|low)"),\n\s+("(?:[^"\\]|\\.)*")\n\s+\]')
    return pair.sub(r"[\1, \2]", text) + "\n"


def save(path, layer):
    pathlib.Path(path).write_text(dumps(layer), encoding="utf-8")


def stamp(path, codes):
    layer = load(path)
    english = load(english_pack(path))["codes"]
    targets = list(layer.get("codes", {})) if codes == ["--all"] else codes
    for code in targets:
        if code not in layer.get("codes", {}):
            sys.exit(f"{code}: not in {path}")
        if code not in english:
            sys.exit(f"{code}: not in the English pack")
        entry = layer["codes"][code]
        entry.pop("from", None)
        entry["from"] = fingerprint(english[code])  # kept last
    save(path, layer)
    print(f"stamped {len(targets)} code(s) in {path}")


def todo(path):
    layer = load(path)
    english = load(english_pack(path))["codes"]
    have = layer.get("codes", {})
    pending = [(c, "missing") for c in english if c not in have]
    pending += [(c, "English changed") for c in english
                if c in have and have[c].get("from") != fingerprint(english[c])]
    for code, why in sorted(pending):
        print(f"== {code} ({why})")
        print(json.dumps({k: english[code][k] for k in TEXT_KEYS if k in english[code]}, ensure_ascii=False, indent=2))
    print(f"{len(pending)} code(s) to translate or review")


def main(argv):
    if len(argv) < 2 or argv[0] not in ("stamp", "todo", "format"):
        sys.exit(__doc__)
    command, path, rest = argv[0], argv[1], argv[2:]
    if command == "stamp":
        if not rest:
            sys.exit("name the codes to stamp, or --all")
        stamp(path, rest)
    elif command == "todo":
        todo(path)
    else:
        save(path, load(path))


if __name__ == "__main__":
    main(sys.argv[1:])
