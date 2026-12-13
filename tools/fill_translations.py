#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""
Fills a Qt Linguist .ts file from a Python dictionary of translations.

Qt Linguist is the normal way to edit i18n/obdaryn_<lang>.ts. This script
exists for bulk work, e.g. after many new strings were added:

    python3 tools/fill_translations.py i18n/obdaryn_ro.ts my_translations.py [RO]

The dictionary file must define a dictionary named after the language code in
capitals (RO for obdaryn_ro.ts, DE for obdaryn_de.ts, PT_BR for obdaryn_pt_BR.ts),
or the one named by the third argument: {"English source": "translation", ...}.
The English file only needs plural forms: EN = {"%n code(s)": ["%n code", "%n codes"]}.
Plural messages (qsTr("%n stored", "", n)) take one form per plural form of the
language, in the order the .ts file lists them (lupdate writes the right number
of empty <numerusform> entries): Romanian has 3, [one, few, other] ->
["%n memorat", "%n memorate", "%n de memorate"]; German has 2; Polish has 3.

Only messages still marked "unfinished" are touched, so translations made in
Qt Linguist are never overwritten. Prints the sources that are still missing.
"""

import runpy
import sys
import xml.etree.ElementTree as ET


def main(ts_path, dict_path, dict_name=None):
    if dict_name is None:  # i18n/obdaryn_pt_BR.ts -> PT_BR
        dict_name = ts_path.rsplit("/", 1)[-1].removeprefix("obdaryn_").removesuffix(".ts").upper()
    translations = runpy.run_path(dict_path)[dict_name]
    tree = ET.parse(ts_path)
    missing = []
    filled = 0
    for message in tree.getroot().iter("message"):
        source = message.find("source").text or ""
        translation = message.find("translation")
        if translation is None:
            translation = ET.SubElement(message, "translation")
        if translation.get("type") not in ("unfinished", None) or (
            translation.get("type") is None and (translation.text or list(translation))
        ):
            continue  # already translated by a human
        value = translations.get(source)
        if value is None:
            missing.append(source)
            continue
        for child in list(translation):
            translation.remove(child)
        if message.get("numerus") == "yes":
            forms = value if isinstance(value, list) else [value] * (2 if dict_name == "EN" else 3)
            translation.text = None
            for form in forms:
                ET.SubElement(translation, "numerusform").text = form
        else:
            translation.text = value
        translation.attrib.pop("type", None)
        filled += 1

    tree.write(ts_path, encoding="utf-8", xml_declaration=True)
    print(f"filled {filled} messages; {len(missing)} still untranslated")
    # ElementTree drops the DOCTYPE and writes entities differently; lupdate
    # puts the file back in Qt's own format, so the diff shows only translations.
    print("now run: cmake --build build --target Obdaryn_lupdate")
    if dict_name != "EN":  # the English file only carries plural forms
        for m in missing:
            print("  missing:", m)


if __name__ == "__main__":
    main(*sys.argv[1:4])
