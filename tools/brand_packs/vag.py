#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""
Source of the Volkswagen group (VW, Audi, Škoda, SEAT, Cupra) trouble-code pack.

    python3 tools/brand_packs/vag.py      # writes src/core/data/dtc/brands/vag.json
    python3 tools/check_brand_pack.py src/core/data/dtc/brands/vag.json

Edit THIS file, not the JSON. Families of codes (data-bus codes, DSG clutches,
remote keys, ...) are written once and expanded, so their wording stays
consistent. This file holds the English text only; translations live in
src/core/data/dtc/brands/vag_<lang>.json (see docs/TRANSLATING.md) and are not
edited here.

Scope: 2013-2020 MQB cars (Golf 7, Octavia 3, Leon 3, A3 8V, Passat B8,
Tiguan 2, Polo 6) with TSI/TFSI petrol and TDI diesel engines and DSG gearboxes
(DQ200, DQ250, DQ381). Over UDS these modules report standard-format codes
(P/C/B/U plus a failure-type byte); the pack is keyed on the 5-character code,
so "B100001" and "B10001B" both use the "B1000" entry.

Every meaning comes from public sources listed per code. "official" means a
Volkswagen/Audi document filed with NHTSA (technical bulletin, tech tip, ODIS
service information, warranty bulletin or recall) states it; "two-sources" means
at least two independent sources agree. All descriptions are written for
Obdaryn in our own words; nothing is copied from service manuals. Codes whose
meaning was disputed, platform-specific or sourced only by search-engine
summaries were left out on purpose (see docs/brand-packs.md).
"""

import json
import pathlib

OUT = pathlib.Path(__file__).resolve().parents[2] / "src/core/data/dtc/brands/vag.json"

# ---- Sources ---------------------------------------------------------------
NHTSA = "https://static.nhtsa.gov/odi/"


def tsb(path):
    """A Volkswagen/Audi document hosted by NHTSA (path below /odi/)."""
    return NHTSA + path


# Airbag
CLOCKSPRING_EXT = tsb("tsbs/2018/MC-10149942-9999.pdf")     # VWP-18-11 clock spring warranty extension (B100001)
VOS_25_04 = tsb("tsbs/2025/MC-11013855-0001.pdf")           # ODIS hotfix: Golf 2015-2021 B10001B
VOS_20_11 = tsb("tsbs/2020/MC-10172984-0001.pdf")           # ODIS fixes: B10001B, B10A115, B116854
THORAX_VW = tsb("tsbs/2022/MC-10211688-0001.pdf")           # 69-22-01 Atlas: B100B1B / B100A1B
THORAX_AUDI = tsb("tsbs/2023/MC-10247497-0001.pdf")         # Audi 69 23 05: B100A1B / B100B1B
PAX_LAMP_2014 = tsb("tsbs/2014/MC-10124290-9999.pdf")       # 69-14-02: B101614
PAX_LAMP_2023 = tsb("tsbs/2023/MC-10230571-0001.pdf")       # 69-20-02 rev 7: B101612, B201300
PAX_LAMP_2020 = tsb("tsbs/2020/MC-10181980-0001.pdf")       # 69-20-02 rev 1: B101612
VOS_19_29 = tsb("tsbs/2019/MC-10166780-0001.pdf")           # ODIS fixes: B10131B (driver G551), P148D00
VOS_23_08 = tsb("tsbs/2023/MC-10234534-0001.pdf")           # ODIS fixes: B10131B, B101C07, B102201
VOS_23_14 = tsb("tsbs/2023/MC-10238206-0001.pdf")           # ODIS fixes: B103629
DOOR_HARNESS_TT = tsb("tsbs/2022/MC-10208280-0001.pdf")     # 97-21-02TT door harness: B103629, B101715 ...
VOS_19_24 = tsb("tsbs/2019/MC-10165029-0001.pdf")           # ODIS fixes: B200000 airbag Golf, B103E1B cluster
AIRBAG_RAM = tsb("tsbs/2023/MC-10241183-0001.pdf")          # 69-13-05: B200049, U101200
AIRBAG_SUPPLY = tsb("tsbs/2020/MC-10180569-0001.pdf")       # 69-20-01 Tiguan: B201C00
VOS_20_08 = tsb("tsbs/2020/MC-10172585-0001.pdf")           # ODIS fixes: U101300 airbag, B10AD17, P142900
VOS_19_15 = tsb("tsbs/2019/MC-10161265-0001.pdf")           # ODIS fixes: U101300 A/C, P159200
# Engine
OIL_TT_2012 = tsb("tsbs/2012/SB-10072894-0699.pdf")         # TT 17-12-03: P164B / P164D switch colours
OIL_LIST_2017 = tsb("tsbs/2017/MC-10127873-9999.pdf")       # on-car analysis list: P164D on EA888 Gen 3, B103E1B
OIL_LIST_2016 = tsb("tsbs/2016/MC-10121008-9999.pdf")       # on-car analysis list: P164D on 1.8T
OIL_AUDI = tsb("tsbs/2016/MC-10118390-9999.pdf")            # Audi 01 16 54: P164D00
P3081_TSB = tsb("tsbs/2017/MC-10128047-9999.pdf")           # 01-17-02 Jetta 1.4T: P3081
P1612_TT = tsb("tsbs/2018/MC-10150806-9999.pdf")            # 01-18-10TT: P1612
P1647_TT = tsb("tsbs/2019/MC-10168335-0001.pdf")            # 01-19-10TT: P1647
EA211_2021 = tsb("tsbs/2021/MC-10185659-0001.pdf")          # 01-21-01 Jetta 1.4 DGXA: P13EA, U1008
VOS_19_34 = tsb("tsbs/2019/MC-10169140-0001.pdf")           # ODIS fixes: P102F00, P159200
VOS_20_20 = tsb("tsbs/2020/MC-10176773-0001.pdf")           # ODIS fixes: P16C600 Atlas
VOS_19_32 = tsb("tsbs/2019/MC-10168670-0001.pdf")           # ODIS fixes: P307300 Tiguan
VOS_19_11 = tsb("tsbs/2019/MC-10160831-0001.pdf")           # ODIS fixes: U110300 in the ECM
# Transmission (DSG)
DQ381_2024 = tsb("tsbs/2024/MC-10250796-0001.pdf")          # 37-23-01 Golf R 0GC: P175D ... P1899
DQ381_2023 = tsb("tsbs/2023/MC-10241181-0001.pdf")
A3_0GC_2018 = tsb("tsbs/2018/MC-10144636-9999.pdf")         # Audi 35 18 30: P175E00, P176E00, P176F00
A3_GEARBOX_2023 = tsb("tsbs/2023/MC-10242931-0001.pdf")     # Audi 35 23 44: P1735 ... P176F
A3_PUMP_2023 = tsb("tsbs/2023/MC-10241221-0001.pdf")        # Audi 35 23 43: P175D ... P1899
A3_CLUTCH_2024 = tsb("tsbs/2024/MC-10251625-0001.pdf")      # Audi 35 24 49: P175D ... P176F
P1701_TT = tsb("tsbs/2018/MC-10150859-9999.pdf")            # 38-18-01TT: P1701
# ABS / steering
SAS_A3_2015 = tsb("tsbs/2015/MC-10119991-9999.pdf")         # Audi 46 15 08: B116816 in J104
SAS_A3_2021 = tsb("tsbs/2021/MC-10199929-0001.pdf")         # Audi 48 21 08: B116831 in J104
ESP_TEST_TT = tsb("tsbs/2020/MC-10180603-0001.pdf")         # 45-09-05TT: C101F00
STEER_VW = tsb("tsbs/2019/MC-10169517-0001.pdf")            # 48-19-01: C10AC07 Golf/Jetta/Tiguan
STEER_A3 = tsb("tsbs/2021/MC-10198162-0001.pdf")            # Audi 48 21 06: C10AC07 A3 2018-2020
STEER_B2000 = tsb("tsbs/2021/MC-10191005-0001.pdf")         # Audi 48 21 97: B200000 in J500
# Body / gateway / cluster / climate
KEY_2019 = tsb("tsbs/2019/MC-10161290-0002.pdf")            # 57-19-02: B147918 / B147A18 / B147B18
KEY_2024 = tsb("tsbs/2024/MC-10250541-0001.pdf")
KEY_LIST_2024 = tsb("tsbs/2024/MC-11011376-0001.pdf")       # on-car list: B147918/B147A18 in address 09
BCM_B2005 = tsb("tsbs/2017/MC-10127941-9999.pdf")           # Audi 91 17 40: BCM B200500
GW_LOCKED = tsb("tsbs/2023/MC-10245531-0001.pdf")           # Audi 90: B201700 in gateway 0019
OCU_2015 = tsb("tsbs/2014/MC-10121609-9999.pdf")            # 91-14-13 Golf 2015: B201700, U112300
CLUSTER_BLANK = tsb("tsbs/2019/MC-10164232-0001.pdf")       # 90-19-01 Jetta: B159AF0
CP_2022 = tsb("tsbs/2022/MC-10220396-0001.pdf")             # Audi 97 22 87: U110100 in cluster
CP_2022B = tsb("tsbs/2022/MC-10214780-0001.pdf")
FUEL_LIST_2017 = tsb("tsbs/2017/MC-10150884-9999.pdf")      # on-car list: fuel gauge with B103E1B
BLOWER_TT = tsb("tsbs/2018/MC-10149907-9999.pdf")           # 80-13-01TT: B10A115, B10BE07, B10BE96
AC_SENSOR_TT = tsb("tsbs/2019/MC-10160842-0001.pdf")        # 87-19-01TT Jetta: B10AE31
AC_FUSE_TT = tsb("tsbs/2018/MC-10149909-9999.pdf")          # 87-18-03TT Tiguan: B10AE31
AC_ATLAS = tsb("tsbs/2024/MC-11008863-0001.pdf")            # 87-24-03: B10AE22, B10AE31, U101100, U112300
# Data-bus codes
BUS_A3_2015 = tsb("tsbs/2015/MC-10123730-9999.pdf")         # Audi 2015 A3: U112100 in J519
BUS_A8 = tsb("tsbs/2024/MC-11009334-0001.pdf")              # Audi: U112100 in ESC modules
BUS_ID4 = tsb("tsbs/2023/MC-10233278-0001.pdf")             # irrelevant-DTC list: U112100, U112300 in ECM
BUS_Q3 = tsb("tsbs/2023/MC-10233766-0001.pdf")              # Audi: U112200 data bus implausible message
BUS_ABS = tsb("tsbs/2024/MC-11009349-0001.pdf")             # Audi: U112200 / U112300 in ABS
BUS_A3_T15 = tsb("tsbs/2023/MC-10235530-0001.pdf")          # Audi A3: U112300 logged in 0044 and 0075

# Independent public sources (each page was opened and covers that exact code).
RT = "https://wiki.ross-tech.com/wiki/index.php/"
RT_B1022 = RT + "B1022"
RT_B2000 = RT + "B2000"
RT_B2005 = RT + "B2005"
RT_B2013 = RT + "B2013"
RT_B1168 = RT + "B1168"
RT_C10AC = RT + "C10AC"
RT_P164B = RT + "P164B/005707"
RT_P189C = RT + "P189C/006300"
RT_U1122 = RT + "U1122"
ACTRONICS_P189C = "https://www.actronics.co.uk/dq200-dsg-p17bf-p189c-fault-codes-tcu-repair"

OFFICIAL_PREFIXES = (NHTSA,)
# Every official document of this pack is a Volkswagen/Audi file hosted under static.nhtsa.gov.
OFFICIAL = {v for k, v in dict(globals()).items() if k.isupper() and isinstance(v, str) and v.startswith(NHTSA)}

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
    refs = [{"u": u, "o": True} if u in OFFICIAL or "static.nhtsa.gov" in u or u.startswith(OFFICIAL_PREFIXES) else {"u": u}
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
# Safety note for every airbag entry (same wording as the Hyundai/Kia pack).
SRS_EN = ("While an airbag fault is stored, the affected airbag or pretensioner may not deploy in a crash. "
          "Have it repaired before relying on it. Never probe airbag connectors with a meter: that can fire the airbag.")

# ============================================================================
# Data-bus codes. VW uses the same numbers in every module, so each module gets
# its own entry (Obdaryn never borrows an entry written for another module).
# ============================================================================
MODULES = [
    ("engine", "engine computer"),
    ("transmission", "gearbox computer"),
    ("abs", "ABS/ESC unit"),
    ("airbag", "airbag unit"),
    ("steering", "power steering unit"),
    ("body", "central electrics (body computer)"),
    ("gateway", "gateway"),
    ("cluster", "instrument cluster"),
    ("climate", "climate control unit"),
]
BUS_EN = (" The code names no single part: it says something went wrong on the network. Check the other modules' codes first;"
          " a weak battery, a voltage drop at start-up or a module whose software needs an update are the usual reasons.")
BUS_ONCE_EN = " If it was stored once and doesn't come back, it is often harmless."
BUS = [
    ("U1121", [BUS_A3_2015, BUS_A8, BUS_ID4],
     "Data bus: missing message",
     "The {m} expected a message from another module over the CAN network and didn't get it."),
    ("U1122", [BUS_Q3, BUS_ABS, RT_U1122],
     "Data bus: implausible message",
     "The {m} received a message over the CAN network whose content doesn't make sense."),
    ("U1123", [OCU_2015, BUS_ABS, BUS_A3_T15, AC_ATLAS],
     "Data bus: error value received",
     "Another module sent the {m} an \"error\" value instead of real data, usually because that module has a fault of its own."),
]
for code, src, t_en, d_en in BUS:
    for module, m_en in MODULES:
        note_en = (" " + SRS_EN) if module == "airbag" else BUS_ONCE_EN
        add(code, module, "official", src,
            dict(t=t_en, d=d_en.format(m=m_en)[0].upper() + d_en.format(m=m_en)[1:] + BUS_EN + note_en,
                 c=[("medium", "A fault in the module that should send the data (see its own codes)"),
                    ("medium", "Low battery voltage or a voltage drop when starting"),
                    ("low", "Module software that needs an update"), ("low", "CAN wiring or connector")],
                 s=["Often no symptom", "Sometimes warnings for other systems at the same time"]),
            key=f"{code}@{module}")

# ============================================================================
# Airbag (SRS)
# ============================================================================
SRS_LAMP_EN = ["Airbag warning light"]


SHARED = {"B2000", "B2013", "B201C", "U1012", "U1013"}  # generic VW numbers used by many modules


def srs(code, src, title_en, d_en, causes_en, symptoms_en=()):
    add(code, "airbag", "official", list(src),
        dict(t=title_en, d=d_en + " " + SRS_EN, c=causes_en, s=SRS_LAMP_EN + list(symptoms_en)), LAMP,
        key=(code + "@airbag") if code in SHARED else None)


IGNITER_EN = ("The airbag unit measured a fault in this firing circuit. The failure-type byte says which: "
              "resistance too high (most often a loose connector or a broken wire), too low, or a short circuit.")

srs("B1000", [CLOCKSPRING_EXT, VOS_25_04, VOS_20_11],
    "Driver front airbag igniter circuit",
    IGNITER_EN + " For this circuit Volkswagen names a torn clock spring (the coiled ribbon cable behind the steering wheel) "
    "as a known cause and extended its warranty on many 2010-2018 cars, Golf included.",
    [("medium", "Torn clock spring behind the steering wheel"), ("medium", "Driver airbag connector"), ("low", "Driver airbag module")],
    ["Horn or steering-wheel buttons not working (when the clock spring is torn)"])
for code, src, side_en in (
        ("B100A", [THORAX_VW, THORAX_AUDI], "Front passenger"),
        ("B100B", [THORAX_VW, THORAX_AUDI], "Driver")):
    srs(code, src, f"{side_en} side (thorax) airbag igniter circuit",
        IGNITER_EN + " This airbag sits in the seat backrest. Volkswagen and Audi bulletins trace high resistance here to the seat "
        "harness and its connector being pushed around by the seat foam.",
        [("medium", "Seat wiring harness or connector under the seat"), ("low", "Side airbag module")])
srs("B1013", [VOS_19_29, VOS_23_08], "Driver seat-belt force limiter igniter circuit",
    IGNITER_EN + " This circuit fires the force limiter of the driver's seat belt.",
    [("medium", "Wiring or connector at the driver's seat belt"), ("low", "Seat-belt force limiter / belt unit")])
srs("B1016", [PAX_LAMP_2014, PAX_LAMP_2020, PAX_LAMP_2023], "Passenger airbag off indicator lamp circuit",
    "The airbag unit found a fault in the circuit of the lamp that shows whether the front passenger airbag is switched off "
    "(for example a short to battery voltage or an open circuit). Volkswagen bulletins name an unplugged lamp connector "
    "and, on some 2019-2021 cars, airbag-unit software that needs an update. The airbag itself is not the problem here.",
    [("medium", "Loose or unplugged connector of the indicator lamp"), ("medium", "Airbag unit software (update available on some cars)"), ("low", "Indicator lamp or its wiring")])
srs("B101C", [VOS_23_08], "Driver seat-belt buckle switch fault",
    "The switch in the driver's seat-belt buckle reports a mechanical fault, so the airbag unit can't tell reliably whether the belt is fastened.",
    [("medium", "Buckle switch or buckle"), ("medium", "Connector under the driver's seat")],
    ["Seat-belt reminder behaving oddly"])
srs("B1022", [VOS_23_08, RT_B1022], "Passenger occupant detection unit fault",
    "The unit that detects whether someone sits on the front passenger seat (and switches the passenger airbag on or off) "
    "reports an electrical fault or is not configured.",
    [("medium", "Fuse or wiring of the occupant detection unit"), ("low", "Occupant detection unit, or its configuration after a replacement")],
    ["Passenger airbag status lamp wrong"])
srs("B1036", [VOS_23_14, DOOR_HARNESS_TT], "Front passenger side crash sensor signal fault",
    "The side crash sensor on the front passenger side (in the door) sends a signal outside its expected range. "
    "Volkswagen ties this code, with communication faults, to a poor connection in the door wiring at the A-pillar.",
    [("medium", "Door wiring harness connection at the A-pillar"), ("low", "Side crash sensor")],
    ["Windows may misbehave if the door harness is the cause"])
srs("B2000", [VOS_19_24, AIRBAG_RAM, RT_B2000], "Airbag control unit internal fault",
    "The airbag control unit found a fault in its own electronics. If the code stays after the battery voltage and wiring have "
    "been checked, the unit has to be replaced with a new one; used or repaired airbag units must not be fitted.",
    [("medium", "Airbag control unit"), ("low", "Low supply voltage during its self-test")])
srs("B2013", [PAX_LAMP_2023, RT_B2013], "Airbag unit: end-of-line programming missing",
    "The airbag unit lacks the vehicle-specific data it normally gets at the factory, typically after it was replaced or updated. "
    "A dealer-level tool must load that data online.",
    [("high", "Unit replaced or reprogrammed without the online configuration step")])
srs("B201C", [AIRBAG_SUPPLY], "Airbag unit supply voltage out of range",
    "The airbag unit sees an unexpected supply voltage. On 2020 Tiguans with a dealer-fitted long-range remote start kit, "
    "Volkswagen found a fuse that had to be removed after the installation.",
    [("medium", "Battery or charging problem"), ("medium", "Accessory installation (remote start kit)"), ("low", "Supply wiring or ground")])
srs("U1012", [AIRBAG_RAM], "Airbag unit supply voltage too high",
    "The airbag unit measured too high a supply voltage, usually from the charging system or from jump-starting.",
    [("medium", "Alternator overcharging"), ("low", "Jump-starting or a charger connected with the engine running")])
srs("U1013", [VOS_20_08], "Airbag unit not coded",
    "The airbag unit has no coding, so it doesn't know the car's equipment. It needs coding with a scan tool, usually after a replacement.",
    [("high", "Unit replaced without coding")])

# ============================================================================
# Engine
# ============================================================================
add("P164D", "engine", "official", [OIL_TT_2012, OIL_LIST_2017, OIL_LIST_2016, OIL_AUDI],
    dict(t="Reduced-oil-pressure switch malfunction",
         d="VW engines check oil pressure with two switches: one for the low pressure stage and one for the high stage. This code "
           "concerns the reduced-pressure switch (brown housing on many engines). Volkswagen lists it with the oil pressure light on "
           "EA888 Gen 3 1.8T/2.0T engines. Check the oil level and have the real oil pressure measured before blaming the switch; "
           "stop the engine if the red oil-pressure warning stays on.",
         c=[("medium", "Faulty switch or oil in its connector"), ("medium", "Genuinely low oil pressure (low oil level, oil pump, filter housing)"), ("low", "Wiring")],
         s=["Oil pressure warning", "Check-engine light"]), ("mil", "warning_lamp"))
add("P164B", "engine", "official", [OIL_TT_2012, RT_P164B],
    dict(t="Oil pressure switch malfunction (high-pressure stage)",
         d="The switch that watches the higher oil-pressure stage (blue housing on many engines) reports a fault. Check the real oil pressure "
           "before replacing the switch.",
         c=[("medium", "Faulty oil pressure switch"), ("medium", "Genuinely low oil pressure"), ("low", "Wiring")],
         s=["Check-engine light", "Oil pressure warning on some cars"]), ("mil",))
add("P3081", "engine", "official", [P3081_TSB],
    dict(t="Engine temperature too low",
         d="The engine warms up more slowly than the engine computer expects. A thermostat or coolant-control valve that stays open "
           "is the usual mechanical reason; on 2016-2017 Jetta 1.4T Volkswagen released engine-computer software that improves this check.",
         c=[("medium", "Thermostat or coolant control valve stuck open"), ("low", "Coolant temperature sensor"), ("low", "Engine computer software (update on some cars)")],
         s=["Check-engine light possible", "Slow warm-up, weak cabin heating"]))
add("P1612", "engine", "official", [P1612_TT],
    dict(t="Engine computer programming error",
         d="The engine computer is not correctly programmed or coded, typically after it was replaced. Volkswagen advises bringing both the "
           "engine and gearbox computers to the latest software and then running the software configuration.",
         c=[("high", "Engine computer replaced or reprogrammed without the final configuration")],
         s=["Related software-incompatibility codes in engine and gearbox"]))
add("P1647", "engine", "official", [P1647_TT],
    dict(t="Coding/versions of drivetrain modules don't match",
         d="The engine computer checks that the modules of the drivetrain have matching coding and software. Volkswagen saw this after "
           "online programming of unrelated modules on 2015-2019 cars; the gateway configuration has to be redone with a dealer-level tool.",
         c=[("high", "Recent programming or replacement of another module"), ("low", "Wrong coding of a drivetrain module")],
         s=["Check-engine light possible"]))
add("P13EA", "engine", "official", [EA211_2021],
    dict(t="Cold-start ignition timing performance (off idle)",
         d="During a cold start the engine retards the ignition to heat the catalytic converter quickly; this code says that strategy did "
           "not work as planned. On the 2019 Jetta 1.4 TSI Volkswagen fixed it, among other codes, with engine-computer software.",
         c=[("medium", "Engine computer software (update on some cars)"), ("low", "Misfires or air leaks during warm-up")],
         s=["Check-engine light possible"]))
add("P102F", "engine", "official", [VOS_19_34],
    dict(t="Torque limited because of fuel pressure",
         d="The engine computer reduces power because the fuel rail pressure is not where it should be.",
         c=[("medium", "Low-pressure fuel supply (pump, filter)"), ("medium", "High-pressure fuel pump or pressure sensor"), ("low", "Wiring")],
         s=["Reduced power", "Check-engine light"]), ("limp_mode",))
add("P1429", "engine", "official", [VOS_20_08],
    dict(t="Brake vacuum pump control: open circuit",
         d="The circuit the engine computer uses to switch the electric brake vacuum pump is open. Braking still works, but the pedal can "
           "feel harder if the brake servo lacks vacuum.",
         c=[("medium", "Wiring or connector to the vacuum pump"), ("medium", "Fuse or relay"), ("low", "Vacuum pump")],
         s=["Warning light possible", "Harder brake pedal"]))
add("P148D", "engine", "official", [VOS_19_29],
    dict(t="EVAP leak-detection pump: implausible frequency",
         d="The pump that tests the fuel-vapour (EVAP) system for leaks gives a signal the engine computer can't use, so the leak test can't run.",
         c=[("medium", "Leak-detection pump"), ("medium", "Wiring or connector"), ("low", "Blocked filter or hose at the pump")],
         s=["Check-engine light possible"]))
add("P16C6", "engine", "official", [VOS_20_20],
    dict(t="Heater support pump: running dry",
         d="The electric pump that helps circulate coolant through the heater detects that it is running without coolant.",
         c=[("high", "Low coolant level or air in the cooling system"), ("low", "Pump")],
         s=["Weak cabin heating", "Coolant warning possible"]))
add("P3073", "engine", "official", [VOS_19_32],
    dict(t="Fuel pump: electrical fault in the circuit",
         d="The fuel pump circuit has an electrical fault, so the fuel supply may be cut or limited.",
         c=[("medium", "Fuel pump wiring or connector"), ("medium", "Fuel pump control unit or fuse"), ("low", "Fuel pump")],
         s=["Hard starting or stalling", "Check-engine light possible"]))
add("P1592", "engine", "official", [VOS_19_15, VOS_19_34],
    dict(t="Barometric and boost pressure sensors disagree",
         d="With the engine off or idling, the barometric pressure sensor and the charge-air (boost) pressure sensor should read almost the "
           "same; here the difference is too large.",
         c=[("medium", "Charge-air pressure sensor"), ("low", "Barometric sensor (inside the engine computer on many engines)"), ("low", "Wiring")],
         s=["Check-engine light possible", "Reduced power possible"]))
add("U1103", "engine", "official", [VOS_19_11],
    dict(t="Production (transport) mode active",
         d="The car is still in the mode used at the factory and during transport, which limits some functions. A dealer switches it off "
           "before delivery; if the code is stored on a car in use, that step was missed.",
         c=[("high", "Transport mode not switched off at delivery")],
         s=["Some comfort functions limited"]), key="U1103@engine")
add("U1008", "engine", "official", [EA211_2021],
    dict(t="Diagnostic interface (gateway) reports stored codes",
         d="The engine computer notes that the data-bus diagnostic interface (gateway) holds fault codes of its own. Read the gateway's codes.",
         c=[("high", "Faults stored in the gateway or other modules")],
         s=["Usually none by itself"]), key="U1008@engine")

# ============================================================================
# DSG gearbox (mechatronics). Clutch and gear-actuator numbering from
# Volkswagen/Audi bulletins for the DQ381 (0GC) wet-clutch 7-speed.
# ============================================================================
DSG_EN = (" The gearbox may switch to an emergency mode with only some gears (for example only odd or only even gears) and show a warning."
          " Check for software updates and bulletins before replacing the mechatronic unit or the clutch.")
DSG_CLUTCH_SRC = [DQ381_2024, DQ381_2023, A3_GEARBOX_2023, A3_PUMP_2023, A3_CLUTCH_2024]
DSG_CAUSES_EN = [("medium", "Mechatronic unit (valves, pressure, software)"), ("medium", "Gearbox oil pressure supply (auxiliary pump on the DQ381)"),
                 ("low", "Clutch pack")]
DSG_SYMPT_EN = ["Gearbox warning", "Jerks, shudder or missing gears"]


def dsg(code, src, t_en, d_en, causes_en=None):
    add(code, "transmission", "official", src,
        dict(t=t_en, d=d_en + DSG_EN, c=causes_en or DSG_CAUSES_EN, s=DSG_SYMPT_EN),
        ("warning_lamp", "limp_mode"))


for code, n, act_en in (("P175D", 1, "opens"), ("P175E", 1, "closes"),
                        ("P176E", 2, "opens"), ("P176F", 2, "closes")):
    shaft_en = "odd gears (1-3-5-7)" if n == 1 else "even gears and reverse"
    dsg(code, DSG_CLUTCH_SRC + ([A3_0GC_2018] if code != "P175D" else []),
        f"DSG clutch {n} {act_en} unintentionally",
        f"The gearbox computer saw clutch {n} (it drives the {shaft_en}) {act_en} when it had not commanded it.")
for i in range(4):
    code = "P176%X" % (0xA + i)
    dsg(code, [DQ381_2024, DQ381_2023, A3_GEARBOX_2023],
        f"DSG gear actuator {i + 1} cannot be regulated",
        f"Gear actuator {i + 1} in the mechatronic unit (it moves a selector fork to engage gears) does not reach or hold its position.")
for code, n in (("P1735", 1), ("P1736", 2)):
    dsg(code, [A3_GEARBOX_2023], f"DSG clutch {n} position sensor: electrical fault",
        f"The sensor that tells the gearbox computer how far clutch {n} is engaged has an electrical fault.",
        [("medium", "Mechatronic unit / sensor"), ("low", "Gearbox computer hardware (Audi bulletin for 0GC/0DL)")])
dsg("P1899", [DQ381_2024, DQ381_2023, A3_PUMP_2023], "DSG clutch 2 function restricted",
    "The gearbox computer limits the use of clutch 2 (even gears and reverse) after detecting a problem with it.")
add("P189C", "transmission", "two-sources", [RT_P189C, ACTRONICS_P189C],
    dict(t="DSG function restricted: hydraulic pressure builds up too slowly",
         d="On the 7-speed dry-clutch DSG (DQ200/0AM) the mechatronic unit has its own electric pump that keeps hydraulic pressure up. "
           "This code says the pressure doesn't build up as it should, so the gearbox limits its operation." + DSG_EN,
         c=[("medium", "Mechatronic unit (pump motor, accumulator, internal leak)"), ("low", "Fuse or power supply to the mechatronic unit"), ("low", "Wiring")],
         s=DSG_SYMPT_EN + ["Basic settings cannot be completed"]), ("limp_mode",))
add("P1701", "transmission", "official", [P1701_TT],
    dict(t="Gearbox computer locked (component protection)",
         d="The gearbox computer is locked because it is not yet registered to this car, typically after the mechatronic unit or the gearbox "
           "was replaced. It must be adapted to the immobilizer with a dealer-level tool.",
         c=[("high", "Mechatronic unit or gearbox replaced without immobilizer adaptation")],
         s=["Gearbox warning", "Gearbox may not work"]))

# ============================================================================
# ABS / ESC
# ============================================================================
add("B1168", "abs", "official", [SAS_A3_2015, SAS_A3_2021, VOS_20_11, RT_B1168],
    dict(t="Steering angle sensor signal fault",
         d="The ESC unit doesn't get a usable steering-angle signal: no signal, too low a supply voltage or no basic setting (calibration). "
           "Audi bulletins for the A3 trace the sporadic version to a voltage drop at the power steering unit during engine start. "
           "While it is stored, stability control may be switched off; normal braking still works.",
         c=[("medium", "Steering angle sensor needs calibration (after alignment or steering work)"), ("medium", "Voltage drop at start-up (battery, main fuse carrier)"),
            ("low", "Power steering unit software")],
         s=["ESC, ABS or TPMS warnings at start-up"]), LAMP)
add("C101F", "abs", "official", [ESP_TEST_TT],
    dict(t="ESC system function test still active",
         d="A workshop function test of the stability control was started and did not end by itself. It must be ended through the ABS "
           "module's basic settings with a scan tool, not just cleared.",
         c=[("high", "Function test left active after a repair")],
         s=["ESC warning light possible"]))

# ============================================================================
# Power steering
# ============================================================================
STEER_EN = "When the power steering limits or stops its assistance, the steering becomes heavy but still works mechanically."
add("C10AC", "steering", "official", [STEER_VW, STEER_A3, RT_C10AC],
    dict(t="Steering gear: mechanical malfunction / end stops not learned",
         d="The power steering unit reports a problem with the steering rack, or (failure type F0) that the steering end stops were not "
           "learned after a calibration. On 2018-2020 Golf, Jetta and Tiguan Volkswagen says to update the steering unit's software before "
           "replacing anything. " + STEER_EN,
         c=[("medium", "Steering unit software (update available)"), ("medium", "End stops not learned after a steering-angle calibration"), ("low", "Steering rack")],
         s=["Steering warning light", "Heavy steering possible"]), LAMP)
add("B2000", "steering", "official", [STEER_B2000, RT_B2000],
    dict(t="Power steering control unit internal fault", d="The power steering control unit found a fault in its own electronics. " + STEER_EN,
         c=[("medium", "Steering unit software (updates exist for some models)"), ("medium", "Power steering control unit")],
         s=["Red steering warning", "Heavy steering"]), LAMP, key="B2000@steering")

# ============================================================================
# Body (central electrics), gateway, cluster
# ============================================================================
for code, n in (("B1479", 1), ("B147A", 2), ("B147B", 3)):
    add(code, "body", "official", [KEY_2019, KEY_2024, KEY_LIST_2024],
        dict(t=f"Remote key {n}: battery voltage too low",
             d=f"The central electrics report that remote key number {n} sends with a weak battery. Volkswagen asks workshops to run "
               "its remote-battery test before replacing the battery, because a simple voltmeter reading can mislead.",
             c=[("high", "Weak key battery")], s=["Remote lock/unlock works only close to the car, or not at all"]))
add("B2005", "body", "official", [BCM_B2005, RT_B2005],
    dict(t="Body computer: invalid data record",
         d="The parameter data (data record) stored in the central electrics is missing or wrong, so some functions may be limited. "
           "It is fixed by loading the correct data online with a dealer-level tool.",
         c=[("high", "Module replaced or updated without loading its data record"), ("low", "Factory software error")],
         s=["Some lighting or comfort functions limited"]), key="B2005@body")
add("B2017", "gateway", "official", [GW_LOCKED, OCU_2015],
    dict(t="Control module locked",
         d="The module is locked against changes (a security lock), so coding, adaptation or key matching through it is refused until it is "
           "unlocked by an authorised online procedure. It is not a hardware fault.",
         c=[("high", "Security lock active during coding or adaptation work")], s=["Coding or key adaptation refused"]), key="B2017@gateway")
add("B103E", "cluster", "official", [VOS_19_24, OIL_LIST_2017, FUEL_LIST_2017],
    dict(t="Fuel level sensor 1: resistance too high",
         d="The instrument cluster reads too high a resistance from the fuel level sender in the tank, as from an open circuit, so the gauge "
           "can drop to empty. Volkswagen lists it on 2017 Jetta, Passat and Golf SportWagen with a fuel gauge falling to empty.",
         c=[("medium", "Fuel level sender in the tank"), ("medium", "Wiring or connector at the fuel pump flange")],
         s=["Fuel gauge drops to empty", "Check-engine light possible (fuel level code in the engine computer)"]))
add("B159A", "cluster", "official", [CLUSTER_BLANK],
    dict(t="Digital cockpit: display replacement function active",
         d="The digital instrument cluster detected a problem with its screen output and switched to a fallback mode. On 2019 Jetta "
           "Volkswagen traced a blank screen to a start-up software error in the cluster, fixed by a software update.",
         c=[("high", "Cluster software (update available on some cars)"), ("low", "Instrument cluster")],
         s=["Blank or frozen cluster screen", "Several warning lamps on"]), LAMP)
add("B2000", "cluster", "official", [VOS_19_24, RT_B2000],
    dict(t="Instrument cluster internal fault",
         d="The instrument cluster reports a fault in its own electronics. It often appears right after keys were matched with a third-party "
           "tool; if the cluster no longer works properly with this code, it usually has to be replaced.",
         c=[("medium", "Cluster data damaged by third-party key or mileage tools"), ("medium", "Instrument cluster")],
         s=["Cluster or immobilizer functions faulty"]), key="B2000@cluster")
add("U1101", "cluster", "official", [CP_2022, CP_2022B],
    dict(t="Component protection active",
         d="VW's component protection (the anti-theft pairing of modules to one car) is active, so a module restricts its functions or stays "
           "silent on the network. It is cleared online by a dealer after a module change; Audi also found sporadic cases fixed by software.",
         c=[("high", "Module replaced or swapped without online component-protection removal"), ("low", "Module software")],
         s=["A system (radio, parking aid, ...) not working", "Check-engine light possible as a side effect"]), key="U1101@cluster")

# ============================================================================
# Climate control
# ============================================================================
add("B10A1", "climate", "official", [BLOWER_TT, VOS_20_11],
    dict(t="Fresh-air blower diagnosis line: open or short to battery",
         d="The blower motor's control unit reports back to the climate control over a separate diagnosis wire; that wire is open or shorted "
           "to battery voltage.",
         c=[("medium", "Loose connector or terminal at the blower control unit"), ("medium", "Fuse or power supply to the blower"), ("low", "Blower control unit")],
         s=["Blower slow, erratic or not working"]))
add("B10BE", "climate", "official", [BLOWER_TT],
    dict(t="Fresh-air blower motor fault (overloaded or blocked)",
         d="The fresh-air blower is overloaded, blocked or electrically faulty (current limit, open circuit or short).",
         c=[("medium", "Blocked fan or fan wheel rubbing / loose"), ("medium", "Blower connector"), ("low", "Blower control unit or motor")],
         s=["Blower not working or noisy"]))
add("B10AD", "climate", "official", [VOS_20_08],
    dict(t="Climate control sensor reference voltage too high",
         d="The reference voltage the climate control unit supplies to its sensors is too high, so sensor readings can't be trusted.",
         c=[("medium", "Sensor wiring shorted to a supply voltage"), ("low", "Climate control unit")],
         s=["Climate control not regulating properly"]))
add("B10AE", "climate", "official", [AC_SENSOR_TT, AC_FUSE_TT, AC_ATLAS],
    dict(t="A/C refrigerant pressure sensor fault",
         d="The sensor that measures the refrigerant high-side pressure gives no signal or a value out of range, so the A/C compressor is kept "
           "off for safety. On 2018-2019 Tiguan and Jetta Volkswagen found the sensor's 5 A fuse missing or wrongly fitted.",
         c=[("medium", "Fuse of the pressure sensor missing or loose"), ("medium", "Sensor connector (corrosion)"), ("low", "Pressure sensor"),
            ("low", "Refrigerant pressure genuinely too high or too low")],
         s=["Air conditioning doesn't cool"]))
add("U1011", "climate", "official", [AC_ATLAS],
    dict(t="Climate control unit supply voltage too low",
         d="The climate control unit measured too low a supply voltage and may switch off some functions to save power.",
         c=[("high", "Weak battery or charging fault"), ("low", "Poor supply or ground connection")],
         s=["A/C or blower temporarily limited"]), key="U1011@climate")
add("U1013", "climate", "official", [VOS_19_15],
    dict(t="Climate control unit not coded",
         d="The climate control unit has no coding, so it doesn't know the car's equipment. It needs coding with a scan tool, usually after a replacement.",
         c=[("high", "Unit replaced without coding")], s=["Climate functions missing or wrong"]), key="U1013@climate")


def main():
    pack = {
        "brand": "vag",
        "label": "Obdaryn's Volkswagen group pack",
        "brandName": "Volkswagen group",
        "source": {
            "license": "GPL-3.0-or-later (text written for Obdaryn)",
            "note": "Meanings compiled from public Volkswagen/Audi documents filed with NHTSA and independent sources; "
                    "each code lists its sources. Verify with a workshop before replacing parts.",
            "scope": "2013-2020 MQB cars: Golf 7, Octavia 3, Leon 3, A3 8V, Passat B8, Tiguan 2, Polo 6 "
                     "(TSI/TFSI, TDI, DSG DQ200/DQ250/DQ381)",
        },
        "codes": dict(sorted(PACK.items())),
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(pack, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {len(PACK)} codes to {OUT}")


if __name__ == "__main__":
    main()
