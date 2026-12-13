#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""
Source of the Renault/Dacia trouble-code pack.

    python3 tools/brand_packs/renault_dacia.py      # writes src/core/data/dtc/brands/renault-dacia.json
    python3 tools/check_brand_pack.py src/core/data/dtc/brands/renault-dacia.json

Edit THIS file, not the JSON. Families of codes (wheel-speed sensors, ...) are
written once and expanded, so their texts stay consistent.
Translations live in src/core/data/dtc/brands/renault-dacia_<lang>.json (see
docs/TRANSLATING.md) and are not edited here.

Scope: 2010-2020 Dacia Logan, Sandero, Duster, Lodgy, Dokker and Renault Clio,
Megane, Captur, Kangoo (K7M, K9K dCi, H4Bt/H5Ft TCe and K4M engines).

How Renault codes reach a generic reader
----------------------------------------
Renault's own tools (CLIP, DDT4All) show internal "DFxxx" fault numbers. Each DF
number has an "associated DTC" in Renault's fault-finding tables, and that DTC is
what a generic OBD/UDS reader receives: Renault writes it as four hex digits
(9007, 50C3, 5608, ...), which a reader shows as B1007, C10C3, C1608, ...
(first hex digit 0-3 = P, 4-7 = C, 8-B = B, C-F = U). The DF number itself never
leaves the car and changes from one computer version to the next (DF165 on a
Duster airbag unit is DF010 on another), so DF numbers are not in this pack.

Engine computers use standard SAE P0/P2 codes for almost everything; only a few
P1xxx codes are Renault-specific. Renault's own numbers are mostly in the chassis
and body computers, and their meaning can change between generations of the same
computer (for example B1036 is a side-impact sensor on older airbag units but a
supply-voltage fault on Logan II/Duster units), so only codes whose meaning was
confirmed without contradiction are included.

No Renault/Dacia document is filed with NHTSA (the brands are not sold in the
US), so every entry is "two-sources": at least two independent public pages,
each covering that exact code, agree on the meaning. All descriptions are written
for Obdaryn in our own words; nothing is copied from service manuals. Codes that
were disputed, generation- or engine-dependent, or backed by only one source were
left out on purpose (see docs/brand-packs.md).
"""

import json
import pathlib

OUT = pathlib.Path(__file__).resolve().parents[2] / "src/core/data/dtc/brands/renault-dacia.json"

# ---- Sources ---------------------------------------------------------------
# Renault fault-finding tables (DF number -> associated DTC), compiled by a French tool seller.
AUTODIAG = ("https://autodiag-france.com/en/blogs/infos/"
            "la-liste-complete-des-codes-defaut-renault-comprendre-et-diagnostiquer-efficacement")


def autoxuga(hexcode):
    """Spanish workshop's per-code page for a Renault 4-hex DTC (gives the reader-format code)."""
    return f"https://www.autoxuga.com/averiasrecibidas/faultcars/faultsrenault/renaultdtc{hexcode}.html"


# Real scan reports (Autel MaxiSys, published by DEKRA / MFC auctions) of in-scope cars.
DEKRA_LOGAN2_A = "https://www.mfcauctions.co.za/dekra-reports/DIGVF15SRAA455903438.pdf"   # Logan II / Sandero II
DEKRA_LOGAN2_B = "https://mfcauctions.co.za/dekra-reports/DIGAAPV0342010672620.pdf"       # Logan II / Sandero II
DEKRA_LOGAN2_C = "https://mfcauctions.co.za/dekra-reports/DIGVF15SRLA463065623.pdf"       # Logan II / Sandero II
DEKRA_CLIO4 = "https://mfcauctions.co.za/dekra-reports/DIGVF15R400E59090389.pdf"          # Clio IV
DEKRA_DUSTER = "https://mfcauctions.co.za/dekra-reports/DIGVF1HJD20462169972.pdf"         # Duster
DEKRA_CAPTUR = "https://mfcauctions.co.za/dekra-reports/DIGVF12R141A58555675.pdf"         # Captur
# Scan reports from a different tool maker (ThinkCar).
THINKCAR_LOGAN2 = "https://reportview.thinkcar.com/report/think_car/?id=76be4be7geTd1uAEAE2YLroG54&type=diag&lan=en-us"
THINKCAR_SANDERO3 = "https://reportview.thinkcar.com/report/think_car/?id=289129aage3b3bTd8cTdLrIFOM&type=diag&lan=en-us"
# Forum threads and other pages covering one code.
PLANETE_P1525 = "https://www.planeterenault.com/forum/post1067302.html"            # Megane III 1.5 dCi, DTC1525F3
ELEKTRODA_P1560 = "https://www.elektroda.pl/rtvforum/topic4149141.html"              # Twingo 3, DTC156013 / P1560
CLIOSPORT_9040 = "https://cliosport.net/threads/airbag-fault-code-df165-restraint-system-malfunction-warnlight.682452/"
CRASHDATA_907F = ("https://crashdata.co.uk/product/"
                  "a2c80613911-renault-clio-dacia-duster-airbag-module-repair-and-reset-985101389r-a/")

# No Renault/Dacia document filed with a regulator was found, so nothing is flagged official.
OFFICIAL_PREFIXES = ()
OFFICIAL = set()


PACK = {}


def add(code, module, confidence, src, en, flags=(), key=None):
    """en: dict(t=title, d=description, c=[(likelihood, cause)], s=[symptoms])."""
    def text(x):
        out = {"t": x["t"], "d": x["d"]}
        if x.get("c"):
            out["c"] = [list(c) for c in x["c"]]
        if x.get("s"):
            out["s"] = list(x["s"])
        return out
    k = key or code
    assert k not in PACK, k
    refs = [{"u": u, "o": True} if u in OFFICIAL or u.startswith(OFFICIAL_PREFIXES) else {"u": u}
            for u in dict.fromkeys(src)]
    n_official = sum(1 for r in refs if r.get("o"))
    # Confidence comes from the references, never from wishful thinking.
    if confidence == "official":
        assert n_official >= 1, f"{k}: 'official' without an official reference"
    else:
        assert len(refs) >= 2, f"{k}: 'two-sources' needs two references"
    PACK[k] = {"module": module, "confidence": confidence, "src": refs,
               "f": list(flags), **text(en)}


LAMP = ("warning_lamp",)

# ============================================================================
# Engine
# ============================================================================
add("P1525", "engine", "two-sources", [DEKRA_LOGAN2_A, DEKRA_CLIO4, DEKRA_DUSTER, PLANETE_P1525],
    dict(t="Cruise control / speed limiter: inconsistent network data",
         d="The engine computer received data for the cruise control or speed limiter over the CAN network that does not "
           "make sense, so it switches both functions off. It is often a side effect of another stored fault (network, ABS "
           "or engine), so read every module and repair the other faults first, then clear the codes.",
         c=[("medium", "Another stored fault that makes the cruise-control data invalid (CAN network, ABS or engine fault)"),
            ("low", "Faulty cruise control / speed limiter switch, or brake or clutch pedal switch")],
         s=["Cruise control and speed limiter not available"]),
    key="P1525@engine")

add("P1560", "engine", "two-sources", [DEKRA_LOGAN2_A, ELEKTRODA_P1560],
    dict(t="Oil pump solenoid valve circuit",
         d="Petrol engines with a variable-pressure oil pump (such as the TCe and SCe engines) let the engine computer "
           "control the pump through a solenoid valve. The computer found an electrical fault in that circuit, most often "
           "an open circuit. The valve gets +12 V from the fuse and relay box and is switched to ground by the engine "
           "computer. Older diesel computers outside this pack's range used P1560 for a supply-voltage fault instead.",
         c=[("medium", "Broken wire or poor connector between the valve, the fuse/relay box and the engine computer"),
            ("medium", "No +12 V supply at the valve connector"),
            ("low", "Failed oil pump solenoid valve")]),
    key="P1560@engine")

# Without module context (e.g. a manual lookup) the same text applies.
for _code in ("P1525", "P1560"):
    PACK[_code] = dict(PACK[_code + "@engine"])

# ============================================================================
# ABS / ESP (Renault numbering of the older Bosch ABS/ESP 8.0 units)
# ============================================================================
ABS_EN = ("This meaning comes from Renault's tables for its older Bosch ABS/ESP 8.0 units; newer ABS units (for example "
          "on Logan II and Clio IV) report wheel faults under other codes. While the fault is present, ABS (and ESP, if "
          "fitted) is usually switched off; normal braking still works.")
ABS_S_EN = ["ABS (and ESP) warning light", "ABS does not work"]

WHEELS = [  # (sensor circuit code, target code, wheel)
    ("500F", "5041", "front-right"),
    ("501F", "5042", "front-left"),
    ("502F", "5043", "rear-right"),
    ("503F", "5044", "rear-left"),
]


def reader(hexcode):
    """Renault 4-hex DTC -> the code a reader shows (9007 -> B1007)."""
    n = int(hexcode, 16)
    return "PCBU"[n >> 14] + str((n >> 12) & 3) + hexcode[1:].upper()


for circuit, target, wen in WHEELS:
    code = reader(circuit)
    add(code, "abs", "two-sources", [AUTODIAG, autoxuga(circuit)],
        dict(t=f"Wheel-speed sensor {wen}: circuit fault",
             d=f"The ABS unit sees an electrical fault in the {wen} wheel-speed sensor circuit. " + ABS_EN,
             c=[("medium", "Damaged sensor wire or connector (chafing, corrosion)"), ("medium", "Failed sensor"),
                ("low", "ABS unit fault")],
             s=ABS_S_EN),
        LAMP, key=code + "@abs")
    code = reader(target)
    add(code, "abs", "two-sources", [AUTODIAG, autoxuga(target)],
        dict(t=f"Wheel-speed signal {wen}: sensor target (tone ring) fault",
             d=f"The {wen} wheel-speed signal is not plausible. Renault's tables link this code to the sensor target, the "
               "toothed or magnetic ring the sensor reads. " + ABS_EN,
             c=[("medium", "Damaged, dirty or rusted tone ring"), ("medium", "Loose sensor or too large a gap to the ring"),
                ("low", "Wheel bearing play")],
             s=ABS_S_EN),
        LAMP, key=code + "@abs")

ABS_OTHER = [
    ("5046",
     "Wheel speeds inconsistent",
     "The speeds measured at the four wheels do not agree with each other.",
     [("medium", "Mixed tyre sizes, or one tyre very worn or under-inflated"), ("medium", "Wheel-speed sensor or tone ring problem")]),
    ("50C3",
     "ABS/ESP computer fault or configuration missing",
     "The ABS/ESP computer reports an internal fault, or that its configuration (such as the tyre-size index or other "
     "vehicle parameters) has not been programmed. A workshop with Renault-compatible software can check and program it.",
     [("medium", "Configuration not programmed after the ABS unit was replaced"), ("low", "ABS/ESP computer internal fault")]),
    ("50C6",
     "Brake light switch circuit",
     "The ABS/ESP unit sees a fault in the brake light switch signal.",
     [("medium", "Badly adjusted or failed brake light switch"), ("low", "Wiring or connector at the brake pedal")]),
    ("50CC",
     "ABS/ESP supply voltage fault",
     "The supply voltage of the ABS/ESP unit is out of range.",
     [("medium", "Weak battery or charging-system fault"), ("low", "Corroded ground or supply connection, or a blown fuse")]),
    ("50E6",
     "ABS/ESP network (CAN) fault",
     "The ABS/ESP unit reports a fault on the CAN network it uses to talk to the other computers.",
     [("medium", "CAN wiring or connector fault"), ("low", "Another computer on the network disturbing it")]),
    ("50F4",
     "ESP yaw-rate / lateral-acceleration sensor fault",
     "The combined sensor that measures how fast the car turns and how hard it is pushed sideways gives an implausible "
     "signal or has a circuit fault. Stability control needs it, so ESP is switched off.",
     [("medium", "Sensor wiring or connector"), ("medium", "Failed combined sensor"), ("low", "Sensor loose on its mounting")]),
    ("5180",
     "No engine-computer data on the network",
     "The ABS/ESP unit is not receiving the messages the engine computer sends over the CAN network. Check the engine "
     "computer for its own faults first.",
     [("medium", "CAN wiring fault between the ABS unit and the engine computer"), ("medium", "Engine computer fault or unpowered"),
      ("low", "Battery voltage dropped during starting")]),
]
for hexcode, t_en, d_en, c_en in ABS_OTHER:
    code = reader(hexcode)
    add(code, "abs", "two-sources", [AUTODIAG, autoxuga(hexcode)],
        dict(t=t_en, d=d_en + " " + ABS_EN, c=c_en, s=ABS_S_EN), LAMP, key=code + "@abs")

# ============================================================================
# Airbag (SRS)
# ============================================================================
SRS_EN = ("While an airbag fault is stored, the affected airbag or pretensioner may not deploy in a crash. "
          "Have it repaired before relying on it. Never probe airbag connectors with a meter: that can fire the airbag.")
SRS_LAMP_EN = ["Airbag warning light"]


def srs(code, src, title_en, d_en, causes_en):
    add(code, "airbag", "two-sources", list(src),
        dict(t=title_en, d=d_en + " " + SRS_EN, c=causes_en, s=SRS_LAMP_EN), LAMP, key=code + "@airbag")


srs("B1040", [AUTODIAG, autoxuga("9040"), CLIOSPORT_9040],
    "Airbag warning light circuit fault",
    "The airbag computer found a fault in the circuit of the airbag warning light, so the light may not warn you about "
    "other airbag faults. Seen on airbag units such as the first-generation Duster; on Logan II and Clio IV a warning-light "
    "fault is reported as B00D2 instead.",
    [("medium", "Warning light or its wiring in the instrument cluster faulty, or the light removed"),
     ("low", "Instrument cluster or airbag computer fault")])
srs("B107E", [AUTODIAG, autoxuga("907E"), THINKCAR_LOGAN2, CRASHDATA_907F],
    "Airbag computer locked",
    "The airbag computer reports that it is locked. Renault workshops lock it with the diagnostic tool before working on "
    "the airbag system, and it has to be unlocked with a Renault-compatible tool afterwards.",
    [("medium", "Computer left locked after work on the airbags, steering wheel or seats"),
     ("low", "Airbag computer internal fault")])
srs("B107F", [AUTODIAG, autoxuga("907F"), CRASHDATA_907F],
    "Crash recorded: airbag computer must be replaced",
    "The airbag computer has recorded a crash. Renault's rule is that the computer is replaced after an impact; until then "
    "the airbag system cannot be trusted. Have the whole system checked by a workshop.",
    [("medium", "A crash in which airbags or pretensioners fired"), ("low", "Airbag computer internal fault")])

# ============================================================================
# Electric power steering
# ============================================================================
EPS_EN = ("Steering assistance may be reduced or lost; the car can still be steered, but the wheel is much heavier. "
          "Battery or charging problems can set power-steering faults, so check them first.")
EPS_S_EN = ["Power steering warning light", "Heavy steering"]

add("C1607", "steering", "two-sources", [AUTODIAG, DEKRA_LOGAN2_A],
    dict(t="Power steering computer memory fault",
         d="The electric power steering computer reports an internal memory or electronic fault. " + EPS_EN,
         c=[("medium", "Power steering computer internal fault"), ("low", "Supply voltage dropped while the computer was working")],
         s=EPS_S_EN), LAMP, key="C1607@steering")
add("C1608", "steering", "two-sources", [AUTODIAG, DEKRA_LOGAN2_B, DEKRA_LOGAN2_C],
    dict(t="Power steering computer fault",
         d="The electric power steering computer reports an internal electronic failure. " + EPS_EN,
         c=[("medium", "Power steering computer internal fault"), ("low", "Poor supply or ground connection at the computer")],
         s=EPS_S_EN), LAMP, key="C1608@steering")

# ============================================================================
# Instrument cluster
# ============================================================================
add("B1411", "cluster", "two-sources", [DEKRA_LOGAN2_A, DEKRA_LOGAN2_C, THINKCAR_LOGAN2],
    dict(t="Oil pressure sensor circuit fault",
         d="The instrument cluster, which shows the oil-pressure warning, found a fault on the oil-pressure sensor circuit "
           "(on the cars checked, a short to ground). The oil warning light cannot be trusted until this is fixed: check the "
           "oil level, and stop the engine if the oil light comes on while driving.",
         c=[("medium", "Damaged wire or connector at the oil-pressure sensor"), ("medium", "Failed oil-pressure sensor"),
            ("low", "Instrument cluster fault")],
         s=["Oil warning light stays on, or never comes on"]),
    LAMP, key="B1411@cluster")
add("B1408", "cluster", "two-sources", [DEKRA_CLIO4, DEKRA_CAPTUR, THINKCAR_SANDERO3],
    dict(t="Seat-belt warning light circuit fault",
         d="The instrument cluster found a fault on the circuit of the seat-belt reminder light, so the reminder may not work.",
         c=[("medium", "Wiring or connector fault"), ("low", "Instrument cluster fault")],
         s=["Seat-belt reminder light does not work correctly"]),
    key="B1408@cluster")


def main():
    pack = {
        "brand": "renault-dacia",
        "label": "Obdaryn's Renault/Dacia pack",
        "brandName": "Renault/Dacia",
        "source": {
            "license": "GPL-3.0-or-later (text written for Obdaryn)",
            "note": "Meanings compiled from public Renault fault-finding tables, scan-tool reports of real cars and owner "
                    "forums; each code lists its sources. Renault's internal DF numbers are not used. Verify with a "
                    "workshop before replacing parts.",
            "scope": "2010-2020 Dacia Logan, Sandero, Duster, Lodgy, Dokker; Renault Clio, Megane, Captur, Kangoo",
        },
        "codes": dict(sorted(PACK.items())),
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(pack, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {len(PACK)} codes to {OUT}")


if __name__ == "__main__":
    main()
