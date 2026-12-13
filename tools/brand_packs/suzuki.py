#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""
Source of the Suzuki trouble-code pack.

    python3 tools/brand_packs/suzuki.py      # writes src/core/data/dtc/brands/suzuki.json
    python3 tools/check_brand_pack.py src/core/data/dtc/brands/suzuki.json

Edit THIS file, not the JSON. Translations live in
src/core/data/dtc/brands/suzuki_<lang>.json (see docs/TRANSLATING.md) and are not
edited here.

Scope: Suzuki's own engine and automatic-gearbox codes (P1xxx) on 2005-2014
cars: Swift (RS, 2005-2010), SX4 (GY) and Grand Vitara (JT/JB). These are the
codes a generic reader receives from the engine and gearbox computers, so they
help any owner straight away. ABS, airbag and body codes wait until those
modules' addresses are known (vehicles/suzuki.json).

Sources
-------
Every entry is "two-sources": the meaning appears in the workshop manuals of at
least two different Suzuki models, each a separately written book with its own
code tables. Copies of the same manual on different hosts count once (the two
Grand Vitara uploads), and so do code-list sites that copy each other. No
Suzuki document filed with NHTSA defines a P1xxx code (all 48 Suzuki
manufacturer communications for the 2006-2013 SX4, Grand Vitara and Kizashi were
checked), so nothing here is "official".

Not confirmed yet for the 2010-2017 Swift (AZG) or later: no workshop manual for
those is public. The SX4 of 2008 already reports network faults as standard
U-codes (U0073, U0101, ...) instead of P1674-P1685, and newer cars may too.

Left out on purpose:
  * P1615, P1616: meaning differs between models (key registration on most,
    steering-lock and keyless faults on keyless Grand Vitaras).
  * P1874, P1875 (4WD low switch): only one model's manual, and an older code list.
  * The 1.3 DDiS Swift diesel codes: one source, and some clash with the petrol
    meanings (P1530).
  * Codes from 1996-2005 cars that no in-scope manual lists.

All descriptions are written for Obdaryn in our own words; nothing is copied from
the manuals.
"""

import json
import pathlib

OUT = pathlib.Path(__file__).resolve().parents[2] / "src/core/data/dtc/brands/suzuki.json"


# ---- Sources ---------------------------------------------------------------
def sw(page):
    """Swift 2005-2010 (RS413/RS415/RS416) service manual, hosted as "Swift Sport 2008"."""
    return f"https://www.manualslib.com/manual/3835202/Suzuki-Swift-Sport-2008.html?page={page}"


def sx(page):
    """SX4 (GY) 2008 service manual."""
    return f"https://www.manualslib.com/manual/1128304/Suzuki-Sx4.html?page={page}"


def gv(page):
    """Grand Vitara JB416/JB420 service manual."""
    return f"https://www.manualslib.com/manual/1811928/Suzuki-Grand-Vitara-Jb416.html?page={page}"


# Code list for older Suzukis (zukiworld; troublecodes.net shows the same table, so it counts once).
ZUKIWORLD = "https://www2.zukiworld.com/?p=417"

PACK = {}


def add(code, module, src, en, flags=()):
    """en: dict(t=title, d=description, c=[(likelihood, cause)], s=[symptoms])."""
    def text(x):
        out = {"t": x["t"], "d": x["d"]}
        if x.get("c"):
            out["c"] = [list(c) for c in x["c"]]
        if x.get("s"):
            out["s"] = list(x["s"])
        return out
    assert code not in PACK, code
    refs = [{"u": u} for u in dict.fromkeys(src)]
    # Two different models' manuals, at least: never one book counted twice.
    assert len(refs) >= 2, f"{code}: 'two-sources' needs two references"
    PACK[code] = {"module": module, "confidence": "two-sources", "src": refs,
                  "f": list(flags), **text(en)}


MIL = ("mil",)


# ============================================================================
# Engine computer: power supply and electrical load
# ============================================================================
add("P1510", "engine", [sw(80), sx(84), gv(40), ZUKIWORLD],
    dict(t="Engine computer back-up power supply fault",
         d="The engine computer keeps a permanent battery feed for its memory, which holds what it has learned and the "
           "stored codes. It sets this code when that feed is missing or out of range once the engine is running. Until "
           "it is fixed, the computer forgets what it learned every time the ignition is switched off.",
         c=[("high", "Back-up feed to the engine computer open or poor (fuse, wiring or connector)"),
            ("low", "Engine computer")],
         s=["Check-engine light on", "Learned values and stored codes lost when the ignition is switched off"]),
    flags=MIL)

for code, level_en in (("P1501", "low"), ("P1502", "high")):
    add(code, "engine", [sw(80), gv(40)],
        dict(t=f"Electric load current sensor: signal too {level_en}",
             d="The engine computer measures how much current the car's electrical equipment draws, with a sensor in the "
               f"main fuse box, and adjusts the alternator to it. The sensor's signal is too {level_en} to be real, so the "
               "computer stops adjusting the charging to the load.",
             c=[("high", "Open or short circuit in the sensor's wiring"),
                ("medium", "Electric load current sensor"),
                ("low", "Engine computer")],
             s=["Charging no longer follows the electrical load"]))

add("P1603", "engine", [sw(80), gv(40)],
    dict(t="Automatic gearbox computer has a fault stored",
         d="On cars with an automatic gearbox, the engine computer uses some values measured by the gearbox computer. "
           "This code means the gearbox computer has stored a fault of its own, so those values can't be trusted. The "
           "real fault is in the gearbox computer: read its codes first.",
         c=[("high", "A fault stored in the automatic gearbox computer")]))

# ============================================================================
# Engine computer: CAN network
# ============================================================================
add("P1674", "engine", [sw(80), gv(40), gv(49)],
    dict(t="CAN network: engine computer stopped transmitting (bus off)",
         d="The engine computer could not get its messages confirmed on the CAN network that links it to the other "
           "computers, so it stopped sending (a \"bus off\" state). The other computers then report that they lost "
           "contact with it.",
         c=[("high", "CAN wiring open or shorted, or a loose connector at one of the computers"),
            ("medium", "Another computer on the network disturbing it"),
            ("low", "Engine computer")],
         s=["Other computers store lost-communication codes"]))

for code, flags, who_en, fix_en, src, extra_s in (
        ("P1676", MIL, "the automatic gearbox computer",
         ("high", "Gearbox computer supply or ground"),
         [sw(80), gv(40)], None),
        ("P1678", (), "the body computer (BCM)",
         None, [sw(80), gv(40), gv(56)], None),
        ("P1685", MIL, "the ABS/ESP computer",
         None, [sw(80), gv(40), gv(60)],
         "The ABS or ESP warning light may be on too")):
    causes_en = ([fix_en] if fix_en else []) + [("medium", f"CAN wiring to {who_en}"), ("low", who_en[0].upper() + who_en[1:])]
    add(code, "engine", src,
        dict(t=f"CAN network: no valid data from {who_en}",
             d=f"The engine computer isn't receiving valid messages from {who_en} over the CAN network.",
             c=causes_en, s=[extra_s] if extra_s else None),
        flags=flags)

# ============================================================================
# Engine computer: immobiliser and keyless start
# ============================================================================
IMMO = "The immobiliser lets the engine run only with a key it knows. "

add("P1614", "engine", [sw(1449), sx(85), gv(441)],
    dict(t="Immobiliser: no reply from the key's transponder",
         d=IMMO + "With the ignition on, it reads a code from the transponder chip in the key through a coil around the "
           "ignition lock. This code means the key's reply could not be read.",
         c=[("high", "Key transponder damaged, or a key that doesn't belong to this car"),
            ("medium", "Immobiliser coil (antenna) or its control module"),
            ("low", "Engine computer")],
         s=["The engine may not start", "The immobiliser light flashes"]))

add("P1618", "engine", [sw(1449), sw(1455), sx(85), gv(441)],
    dict(t="CAN network: no data from the keyless start computer",
         d="On cars with keyless start, the engine computer isn't receiving messages from the keyless start computer over "
           "the CAN network.",
         c=[("high", "CAN wiring or connectors"),
            ("medium", "Keyless start computer supply or ground"),
            ("low", "Keyless start computer")]))

add("P1621", "engine", [sw(1449), sw(1455), sx(85), gv(441)],
    dict(t="Immobiliser: no communication between its module and the engine computer",
         d=IMMO + "This code means the immobiliser control module and the engine computer can't exchange data.",
         c=[("high", "Immobiliser module fuse, supply or ground"),
            ("medium", "Wiring between the immobiliser module and the engine computer"),
            ("low", "Immobiliser module or engine computer")],
         s=["The engine may not start"]))

add("P1622", "engine", [sw(1456), sx(85), gv(441)],
    dict(t="Engine computer: immobiliser memory fault",
         d="The engine computer could not read or write the memory where it keeps the immobiliser data. This is a fault "
           "in the computer itself.",
         c=[("high", "Engine computer (replacing it means registering the keys again)")],
         s=["The engine may not start"]))

add("P1623", "engine", [sw(1456), sx(85), gv(441)],
    dict(t="Immobiliser: key not registered to this car",
         d=IMMO + "The key's transponder answered, but its code isn't one the car has registered.",
         c=[("high", "A key that isn't registered to this car"),
            ("low", "Immobiliser module or engine computer")],
         s=["The engine won't start with that key"]))

add("P1625", "engine", [sw(1457), sx(85), gv(441)],
    dict(t="Immobiliser antenna (coil) fault",
         d=IMMO + "This code points to the coil around the ignition lock that talks to the key, or the module driving it.",
         c=[("high", "Immobiliser coil (antenna) or its module"),
            ("low", "Engine computer")],
         s=["The engine may not start"]))

add("P1636", "engine", [sw(1449), sw(1457), sx(85), gv(441)],
    dict(t="Immobiliser data couldn't be registered (engine and body computers)",
         d="The engine computer and the body computer share the immobiliser data. Registering it in both failed, "
           "usually because they can't talk to each other over the CAN network.",
         c=[("high", "CAN communication fault between the engine and body computers"),
            ("medium", "Body computer"),
            ("low", "Engine computer")],
         s=["The engine may not start"]))

add("P1638", "engine", [sw(1449), sx(85), gv(441)],
    dict(t="Immobiliser data doesn't match between engine and body computers",
         d="The immobiliser data held by the engine computer and by the body computer differ. It happens when one of "
           "them was replaced with a part from another car, or when they can't communicate.",
         c=[("high", "An engine or body computer from another car fitted without being matched"),
            ("medium", "Communication fault between the engine and body computers")],
         s=["The engine may not start"]))

# ============================================================================
# Automatic gearbox computer (4-speed automatic)
# ============================================================================
add("P1702", "transmission", [sw(663), sw(712), sx(721), gv(333)],
    dict(t="Gearbox computer: internal memory fault",
         d="The automatic gearbox computer found an error when checking its own memory. It goes into a fail-safe mode "
           "with a fixed gear and no torque-converter lock-up.",
         c=[("high", "Automatic gearbox computer")],
         s=["Gearbox stays in one gear (fail-safe)", "No torque-converter lock-up"]),
    flags=("mil", "limp_mode"))

add("P1703", "transmission", [sw(663), sw(712), gv(333)],
    dict(t="Gearbox computer: engine data flagged as faulty",
         d="The gearbox computer receives engine data over the CAN network (throttle, coolant temperature, engine speed, "
           "torque). The engine computer has marked some of it as faulty, so the gearbox limits how it shifts. The cause is "
           "an engine fault: read the engine computer's codes first.",
         c=[("high", "A fault stored in the engine computer")],
         s=["No 4th gear or no torque-converter lock-up"]))

add("P1723", "transmission", [sw(663), sw(713), sx(722), gv(333)],
    dict(t="Gear selector \"3\" position switch: signal doesn't match",
         d="The switch that reports the selector's \"3\" position says something different from the gear range sensor.",
         c=[("high", "\"3\" position switch or its wiring"),
            ("low", "Automatic gearbox computer")]))

add("P1774", "transmission", [sw(663), sw(715), gv(333), gv(341)],
    dict(t="CAN network: gearbox computer stopped transmitting (bus off)",
         d="The automatic gearbox computer could not get its messages confirmed on the CAN network, so it stopped sending "
           "(a \"bus off\" state) and limits shifting and lock-up.",
         c=[("high", "CAN wiring open or shorted, or a loose connector"),
            ("medium", "Another computer on the network disturbing it"),
            ("low", "Automatic gearbox computer")],
         s=["Limited shifting and no torque-converter lock-up"]),
    flags=("limp_mode",))

for code, who_en, src in (
        ("P1777", "the engine computer", [sw(664), sw(717), gv(333), gv(343)]),
        ("P1778", "the body computer (BCM)", [sw(664), gv(333)])):
    add(code, "transmission", src,
        dict(t=f"Gearbox computer: no data from {who_en} (CAN)",
             d=f"The automatic gearbox computer isn't receiving messages from {who_en} over the CAN network.",
             c=[("high", f"CAN wiring to {who_en}"), ("low", who_en[0].upper() + who_en[1:])]))

add("P1878", "transmission", [sw(664), sw(719), sx(722), gv(333)],
    dict(t="Torque converter lock-up clutch shudder",
         d="While the torque converter's lock-up clutch was slipping on purpose, the gearbox computer saw the output speed "
           "oscillate: the clutch shudders. It stops using this partial lock-up.",
         c=[("high", "Worn or degraded automatic gearbox fluid"),
            ("medium", "Torque converter lock-up clutch")],
         s=["Shudder as the torque converter locks up"]))


def main():
    pack = {
        "brand": "suzuki",
        "label": "Obdaryn's Suzuki pack",
        "brandName": "Suzuki",
        "source": {
            "license": "GPL-3.0-or-later (text written for Obdaryn)",
            "note": "Meanings checked against the workshop manuals of at least two different Suzuki models; each code "
                    "lists its sources. Not yet confirmed for the 2010-2017 Swift and later. Verify with a workshop before "
                    "replacing parts.",
            "scope": "Engine and automatic-gearbox codes of 2005-2014 Suzuki Swift (RS), SX4 (GY), Grand Vitara (JT/JB)",
        },
        "codes": dict(sorted(PACK.items())),
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(pack, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {len(PACK)} codes to {OUT}")


if __name__ == "__main__":
    main()
