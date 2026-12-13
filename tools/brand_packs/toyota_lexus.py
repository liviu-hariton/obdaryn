#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""
Source of the Toyota/Lexus trouble-code pack.

    python3 tools/brand_packs/toyota_lexus.py      # writes src/core/data/dtc/brands/toyota-lexus.json
    python3 tools/check_brand_pack.py src/core/data/dtc/brands/toyota-lexus.json

Edit THIS file, not the JSON. Families of codes (wheel-speed sensors, airbag
squib circuits, tyre-pressure transmitters, ...) are written once and expanded,
so the text stays consistent. This file holds the facts and the English text;
translations live in src/core/data/dtc/brands/toyota-lexus_<lang>.json (see
docs/TRANSLATING.md) and are not edited here.

Scope: 2008-2020 Toyota/Lexus sold in Europe and the US (Corolla, Auris, Yaris,
RAV4, C-HR, Prius and the other hybrids, Avensis). Every meaning comes from
public sources listed per code. "official" means a Toyota/Lexus document filed
with NHTSA (technical service bulletin, tech tip or warranty notice) states it;
"two-sources" means at least two independent sources agree. The independent
sources are Toyota repair-manual pages for the 2006+ RAV4, the 2007 FJ Cruiser
and the Yaris, republished on the web, and the toyota-club.net code tables.
All descriptions are written for Obdaryn in our own words; nothing is copied
from service manuals. Codes whose meaning was uncertain, contradictory or
model-dependent were left out on purpose (see docs/brand-packs.md).
"""

import json
import pathlib

OUT = pathlib.Path(__file__).resolve().parents[2] / "src/core/data/dtc/brands/toyota-lexus.json"

# ---- Sources ---------------------------------------------------------------
# toyota-club.net code tables (independent enthusiast site, compiled from Toyota data).
TC = "https://toyota-club.net/files/techdata/dtc/"
TC_VSC = TC + "br_vsc.htm"
TC_VSC_SAE = TC + "br_vsc_sae.htm"
TC_ABS_SAE = TC + "br_abs_sae.htm"
TC_ECB = TC + "br_ecb_4d.htm"
TC_ECB6 = TC + "br_ecb_6d.htm"
TC_EPS = TC + "ch_eps_4d.htm"
TC_SRS = TC + "be_srs.htm"
TC_SRS2 = TC + "be_srs_rav4.htm"
TC_TPMS = TC + "be_tpms_4d.htm"
TC_ESS = TC + "be_ess.htm"
TC_HV = TC + "hv_p410.htm"
TC_2ZR = TC + "ems_2zrfe.htm"
TC_1NZX = TC + "ems_1nzfxe.htm"
TC_2ZRX = TC + "ems_2zrfxe.htm"

# Toyota repair-manual pages republished on the web (2006+ RAV4, 2007 FJ Cruiser, Yaris).
RAV4 = "https://share.qclt.com/%E4%B8%B0%E7%94%B0Toyota%20RAV4%20Repair%20Manual/"
RAV4_VSC = RAV4 + "Brake%20Control/Vehicle%20Stability%20Control%20System/0370010.pdf"
RAV4_SRS = RAV4 + "Supplemental%20Restraint%20System/Airbag%20System/043005.pdf"
RAV4_TPMS = RAV4 + "Tire%20and%20Wheel/Tire%20Pressure%20Warning%20System/036007.pdf"
RAV4_IMMO = RAV4 + "Engine%20Immobiliser/Engine%20Immobiliser%20System/045004.pdf"
RAV4_EPS = RAV4 + "Power%20Steering/Electronic%20Power%20Steering%20System/041004.pdf"
FJ = "https://www.purefjcruiser.com/docs/2007%20Toyota%20FJ%20Cruiser%20Repair%20Manual/"
FJ_VSC = FJ + "Brake%20Control/Vehicle%20Stability%20Control%20System/0280012.pdf"
FJ_SRS = FJ + "Supplemental%20Restraint%20System/Airbag%20System/034005.pdf"
YARIS_EPS = "https://mgaguru.com/mgtech/steering/pdf/power_steering_yaris.pdf"
MTD_CHR = "https://www.moderntiredealer.com/retail/article/11546521/tpms-toyota-ch-r-2018-2020"

# Toyota/Lexus documents filed with NHTSA.
NHTSA = "https://static.nhtsa.gov/odi/tsbs/"
SRS_TSB = NHTSA + "2013/MC-10132282-9999.pdf"         # T-SB-0035-13: 2012 Corolla/Prius SRS DTC cross reference
B1000_TSB = NHTSA + "2017/MC-10132448-9999.pdf"       # L-SB-0148-17: B1000 on NX/RX
KNEE_TSB = NHTSA + "2019/MC-10155240-9999.pdf"        # L-SB-0007-19: B1861 knee airbag
ECB_TSB = NHTSA + "2014/MC-10109482-9999.pdf"         # T-SB-0041-14: Camry HV brake actuator (C1391, C1252)
PRIUS_BOOSTER = NHTSA + "2019/MC-10158575-9999.pdf"   # T-SB-0024-19: 2011-2015 Prius brake booster
STROKE_TSB = NHTSA + "2014/MC-10132768-9999.pdf"      # T-SB-0174-12: Prius C1247
YAW_TSB = NHTSA + "2018/MC-10131753-9999.pdf"         # T-SB-0012-18: C1234 yaw rate sensor
SAS_TSB = NHTSA + "2013/MC-10132241-9999.pdf"         # T-SB-0086-13: C1231 steering angle sensor
P3000_TT = NHTSA + "2015/MC-10132527-9999.pdf"        # T-TT-0303-14: P3000 information code 123
IPM_TSB = NHTSA + "2016/MC-10140583-9999.pdf"         # T-SB-0036-16: 2010-2014 Prius inverter
IPM_ZE3 = NHTSA + "2014/MC-10109602-9999.pdf"         # ZE3 warranty enhancement (inverter IPM)
PURGE_TSB = NHTSA + "2015/MC-10111144-9999.pdf"       # T-SB-0041-15: Prius P0A0F/P3190/P3191
P3190_TSB = NHTSA + "2018/MC-10143923-9999.pdf"       # T-SB-0056-18: P3190 Highlander HV
FLEX_TSB = NHTSA + "2014/MC-10132332-9999.pdf"        # T-SB-0058-13: P1604/P1605 definitions
MISFIRE_TSB = NHTSA + "2018/MC-10143946-9999.pdf"     # T-SB-0071-18: P160500 rough idling
CARBON_TSB = NHTSA + "2016/MC-10132874-9999.pdf"      # S-SB-0008-16: P1604/P1605 carbon build-up
P148F_TSB = NHTSA + "2019/MC-10166037-9999.pdf"       # T-SB-0135-19: 2016-2019 Prius P148F
BOOSTER_CSP = NHTSA + "2024/MC-11011632-0001.pdf"     # 24TE01: brake booster coverage, Prius c / Highlander HV

OFFICIAL = {SRS_TSB, B1000_TSB, KNEE_TSB, ECB_TSB, PRIUS_BOOSTER, STROKE_TSB, YAW_TSB, SAS_TSB, P3000_TT,
            IPM_TSB, IPM_ZE3, PURGE_TSB, P3190_TSB, FLEX_TSB, MISFIRE_TSB, CARBON_TSB, P148F_TSB, BOOSTER_CSP}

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
    refs = [{"u": u, "o": True} if u in OFFICIAL or "static.nhtsa.gov" in u else {"u": u}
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
MIL = ("mil",)

# ============================================================================
# ABS / VSC (skid control ECU)
# ============================================================================
VSC_EN = ("While this fault is stored, the skid control unit may switch off VSC (stability control) and traction "
          "control, and sometimes ABS; normal braking still works. Drive gently and have it checked.")
VSC_LAMPS_EN = ["VSC / slip indicator or ABS warning light"]
ABS_SRC = [RAV4_VSC, FJ_VSC, TC_VSC]


def vsc(code, src, t_en, d_en, c_en, s_en=None, conf="two-sources", note=True):
    add(code, "abs", conf, src,
        dict(t=t_en, d=d_en + (" " + VSC_EN if note else ""), c=c_en, s=s_en or VSC_LAMPS_EN), LAMP)


vsc("C1201", ABS_SRC + [TC_ECB],
    "Engine control system fault (VSC switched off)",
    "The engine computer has a fault of its own, so the skid control unit switches VSC and traction control off as a "
    "precaution: it can no longer rely on reducing engine power. This code points elsewhere; read and repair the "
    "engine codes first and it usually clears by itself afterwards.",
    [("medium", "Any stored engine (P) code, for example a misfire or an EVAP fault"), ("low", "Engine computer fault")],
    ["Check-engine light together with the VSC / slip light"])
vsc("C1203", [RAV4_VSC, FJ_VSC, TC_VSC_SAE],
    "No valid communication with the engine computer",
    "The skid control unit doesn't get the data it expects from the engine computer over the CAN network.",
    [("medium", "CAN wiring or connectors"), ("low", "Engine computer, or a wrong computer fitted after a replacement")])
for code, src, en_s in (("C1210", [RAV4_VSC, FJ_VSC, TC_VSC_SAE], "yaw rate sensor"),
                        ("C1336", [RAV4_VSC, FJ_VSC, TC_ECB], "acceleration (deceleration) sensor")):
    vsc(code, src, f"Zero point of the {en_s} not calibrated",
        f"The skid control unit has no stored zero point for the {en_s}. This is normal after the skid control unit or the "
        "sensor was replaced, or after some battery and alignment work. A workshop clears it with a scan tool and a short "
        "calibration, done with the car level, stationary and the steering straight. C1210 and C1336 often appear together.",
        [("medium", "Calibration not done after a part was replaced"), ("low", "Yaw rate / acceleration sensor fault")])
vsc("C1223", [RAV4_VSC, FJ_VSC, TC_VSC_SAE],
    "ABS control system fault",
    "The ABS side of the skid control system reports a fault, so VSC is switched off too. Look for other ABS codes "
    "stored at the same time; they say what actually failed.",
    [("medium", "Another ABS fault, such as a wheel-speed sensor or low battery voltage"), ("low", "Skid control unit")])
vsc("C1231", [RAV4_VSC, FJ_VSC, TC_ECB, SAS_TSB],
    "Steering angle sensor circuit fault",
    "The steering angle signal the stability control needs is missing or faulty. The sensor sits in the steering "
    "column and talks to the skid control unit over CAN. On some 2009-2011 Camry with Bosch ABS, Toyota updated the "
    "ABS unit logic for this code.",
    [("medium", "Steering angle sensor or its wiring"), ("medium", "CAN communication fault"), ("low", "Skid control unit")],
    conf="official")
vsc("C1232", [RAV4_VSC, FJ_VSC],
    "Deceleration sensor stuck",
    "The signal from the sensor that measures how fast the car slows down or speeds up does not change as it should.",
    [("medium", "Yaw rate / deceleration sensor"), ("medium", "Sensor wiring or connector")])
vsc("C1234", ABS_SRC + [YAW_TSB],
    "Yaw rate sensor fault",
    "The sensor that tells the stability control how fast the car is turning gives a faulty signal. A bad yaw rate "
    "signal can make VSC brake a wheel when it shouldn't, so it is switched off.",
    [("medium", "Yaw rate sensor"), ("medium", "Sensor wiring or connector")],
    ["VSC / slip indicator light", "Possible unexpected VSC activation"],
    conf="official")
vsc("C1241", ABS_SRC + [TC_ECB],
    "Skid control supply voltage out of range",
    "The skid control unit measured too low (on some systems also too high) a supply voltage. Check the battery and "
    "the charging system before suspecting the ABS unit.",
    [("medium", "Weak or discharged battery"), ("medium", "Charging-system fault"), ("low", "Fuse, power or ground connection")],
    ["ABS and VSC warning lights", "Often other low-voltage codes at the same time"])
vsc("C1246", ABS_SRC,
    "Master cylinder pressure sensor fault",
    "The sensor that measures brake-fluid pressure from the pedal gives a wrong or missing signal. The stop light "
    "switch signal is checked against it, so a faulty switch can also set this code.",
    [("medium", "Pressure sensor (in the brake actuator or booster)"), ("medium", "Stop light switch or its circuit")])
vsc("C1249", ABS_SRC + [TC_ECB],
    "Stop light switch circuit open",
    "The skid control unit does not see the brake pedal signal from the stop light switch.",
    [("medium", "Stop light switch faulty or out of adjustment"), ("medium", "STOP fuse, wiring or connector"), ("low", "Brake lamp bulbs or stop light relay")],
    ["VSC / ABS warning light", "Brake lights may not work"])
vsc("C1251", [RAV4_VSC, FJ_VSC],
    "Pump motor circuit open",
    "The electric pump motor in the brake actuator (or in the brake booster pump, on cars with a hydraulic booster) "
    "has an open circuit.",
    [("medium", "Pump motor wiring or connector"), ("medium", "Brake actuator or booster pump assembly")])

# Hydraulic brake booster / electronically controlled brakes (hybrids and some 4x4s).
ECB_EN = ("Braking still works, but the brake assist may be reduced and the pedal can feel different. "
          "If the red brake warning light is on, have the car checked before driving further.")
ECB_S_EN = ["Brake, ABS and/or VSC warning lights", "Pump running more often or longer than usual"]
vsc("C1252", [FJ_VSC, ECB_TSB, PRIUS_BOOSTER, BOOSTER_CSP],
    "Brake booster pump runs too long",
    "The pump that keeps the brake booster's accumulator under pressure ran for longer than it should, which means it "
    "can't build or hold the pressure. On 2011-2015 Prius and 2007-2011 Camry Hybrid, Toyota links this code, "
    "together with C1256 and C1391, to a small internal fluid leak in the brake booster or actuator. " + ECB_EN,
    [("medium", "Internal leak in the brake booster / actuator"), ("medium", "Brake booster pump"), ("low", "Accumulator pressure sensor")],
    ECB_S_EN, conf="official", note=False)
vsc("C1256", [FJ_VSC, TC_ECB6, PRIUS_BOOSTER, BOOSTER_CSP],
    "Brake accumulator pressure low",
    "The pressure stored in the brake booster's accumulator is lower than it should be. On 2011-2015 Prius, Toyota "
    "lists it with C1252 and C1391 as a sign of an internal leak in the brake booster. " + ECB_EN,
    [("medium", "Internal leak in the brake booster / actuator"), ("medium", "Brake booster pump"), ("low", "Accumulator pressure sensor")],
    ECB_S_EN, conf="official", note=False)
vsc("C1391", [ECB_TSB, TC_ECB6, PRIUS_BOOSTER, BOOSTER_CSP],
    "Brake accumulator leak detected",
    "The skid control unit sees the accumulator pressure falling when it should hold steady, which points to fluid "
    "leaking inside the brake booster or actuator. Toyota has run support programs that cover the brake booster and pump "
    "on some hybrids (for example 2015-2017 Prius c and 2014-2016 Highlander Hybrid), using this code as proof. " + ECB_EN,
    [("medium", "Internal leak in the brake booster / actuator"), ("low", "External brake-fluid leak")],
    ECB_S_EN, conf="official", note=False)
vsc("C1247", [STROKE_TSB],
    "Brake pedal stroke sensor fault",
    "On hybrids with electronically controlled brakes, a sensor measures how far the brake pedal moves. The skid "
    "control unit considers its signal faulty. On 2004-2009 Prius Toyota found the monitoring logic too sensitive and "
    "released an updated skid control unit. " + ECB_EN,
    [("medium", "Over-sensitive monitoring logic (updated unit available)"), ("medium", "Stroke sensor or its wiring")],
    ["Check-engine, brake, ABS and VSC warning lights"], conf="official", note=False)
vsc("C1290", [RAV4_VSC, FJ_VSC, TC_VSC_SAE],
    "Steering angle sensor zero point fault",
    "The steering angle reading doesn't agree with where the car actually goes when driving straight. Typical after "
    "a wheel alignment with the steering wheel not centred, or when the yaw rate zero point was not calibrated.",
    [("medium", "Steering wheel not centred or wheel alignment off"), ("medium", "Zero point calibration not done")])
vsc("C1380", ABS_SRC,
    "Stop light control relay fault",
    "The relay the skid control unit uses to switch the brake lights on during automatic braking has a fault.",
    [("medium", "Stop light control relay or its wiring"), ("low", "Stop light switch circuit")])
vsc("C1381", ABS_SRC,
    "Yaw rate / acceleration sensor supply voltage fault",
    "The power supply to the yaw rate and acceleration sensor is out of range.",
    [("medium", "Sensor wiring or connector"), ("low", "Low battery voltage"), ("low", "Yaw rate / acceleration sensor")])

# Wheel-speed sensors. Toyota uses RH = right, LH = left.
WHEELS = ["front right", "front left", "rear right", "rear left"]
for code, wen in zip(("C1235", "C1236", "C1238", "C1239"), WHEELS):
    vsc(code, [RAV4_VSC, FJ_VSC],
        f"Foreign matter on the {wen} wheel-speed sensor",
        f"The {wen} wheel-speed signal looks as if dirt or metal particles are stuck to the sensor tip or its tone ring.",
        [("medium", "Dirt or rust on the sensor tip or tone ring"), ("medium", "Sensor not seated correctly"), ("low", "Sensor wiring")])
# Test-mode codes: only appear when a workshop runs Toyota's sensor check.
TEST_EN = "This is a test-mode code: it only appears during the sensor check a workshop runs with a scan tool."
for i, wen in enumerate(WHEELS):
    vsc("C%04d" % (1271 + i), ABS_SRC,
        f"Low output from the {wen} wheel-speed sensor (test mode)",
        f"During the sensor check the {wen} wheel-speed signal was too weak. " + TEST_EN,
        [("medium", "Sensor too far from the tone ring, or loose"), ("medium", "Dirty or damaged tone ring"), ("low", "Sensor or wiring")],
        ["ABS warning light blinks in test mode"], note=False)
    vsc("C%04d" % (1275 + i), ABS_SRC,
        f"Irregular signal from the {wen} wheel-speed sensor (test mode)",
        f"During the sensor check the {wen} wheel-speed signal changed abnormally. " + TEST_EN,
        [("medium", "Damaged or dirty tone ring"), ("medium", "Sensor installation"), ("low", "Sensor or wiring")],
        ["ABS warning light blinks in test mode"], note=False)

# ============================================================================
# Electric power steering (EPS)
# ============================================================================
STEER_EN = "When the power steering limits or stops its assistance, the steering becomes heavy but still works mechanically."
EPS_SRC = [YARIS_EPS, RAV4_EPS, TC_EPS]
EPS_S_EN = ["P/S (power steering) warning light", "Heavy steering"]


def eps(code, src, t_en, d_en, c_en, s_en=EPS_S_EN):
    add(code, "steering", "two-sources", src,
        dict(t=t_en, d=d_en + " " + STEER_EN, c=c_en, s=list(s_en)), LAMP)


TORQUE_C_EN = [("medium", "Torque sensor in the steering column (usually replaced with the column)"), ("medium", "Wiring between column and EPS unit"), ("low", "EPS control unit")]
for code, src, t_en in (
        ("C1511", EPS_SRC, "Torque sensor 1 fault"),
        ("C1512", EPS_SRC, "Torque sensor 2 fault"),
        ("C1513", EPS_SRC, "Torque sensor signals disagree"),
        ("C1514", EPS_SRC, "Torque sensor supply voltage fault"),
        ("C1517", [YARIS_EPS, TC_EPS], "Torque sensor signal frozen")):
    eps(code, src, t_en,
        "The sensor in the steering column that measures how hard you turn the wheel reports a fault, so the power "
        "steering limits or stops its assistance.",
        TORQUE_C_EN)
eps("C1515", [YARIS_EPS, TC_EPS], "Torque sensor zero point not set",
    "The torque sensor has no zero point stored. This is expected after the EPS unit or the steering column was "
    "replaced; a workshop sets it with a scan tool, with the wheels straight and the steering wheel untouched.",
    [("medium", "Zero point calibration not done after a replacement")],
    ["P/S warning light", "Steering may pull or feel uneven left and right"])
eps("C1516", [YARIS_EPS, TC_EPS], "Torque sensor zero point calibration failed",
    "A zero point calibration of the torque sensor was started but did not finish correctly, often because the "
    "steering wheel was touched during the procedure. Repeat it.",
    [("medium", "Calibration disturbed or interrupted"), ("low", "Steering column (torque sensor)")],
    ["P/S warning light"])
MOTOR_C_EN = [("medium", "Wiring or connector between EPS unit and motor"), ("medium", "Assist motor (part of the column)"), ("low", "EPS control unit")]
eps("C1521", [RAV4_EPS, TC_EPS], "Short in the assist motor circuit",
    "The EPS unit detected a short circuit in the electric assist motor circuit and stops assisting.", MOTOR_C_EN)
eps("C1524", [YARIS_EPS, RAV4_EPS], "Assist motor circuit fault",
    "The EPS unit sees a wrong voltage or current in the electric assist motor circuit and stops assisting.", MOTOR_C_EN)
eps("C1528", [RAV4_EPS, TC_EPS], "Motor rotation angle sensor fault",
    "The sensor that tells the EPS unit the position of the assist motor gives a faulty signal.", MOTOR_C_EN)
for code, src, t_en, d_en in (
        ("C1531", EPS_SRC, "EPS control unit internal fault",
         "The power steering control unit found a fault in its own electronics."),
        ("C1532", EPS_SRC, "EPS control unit internal fault",
         "The power steering control unit found a fault in its own electronics."),
        ("C1533", EPS_SRC, "EPS unit temperature sensor fault",
         "The temperature sensor inside the power steering unit reads out of range, so assistance is reduced to protect the system."),
        ("C1534", EPS_SRC, "EPS unit memory (EEPROM) fault",
         "The power steering unit can't read or write its internal memory.")):
    eps(code, src, t_en, d_en + " Check its power, ground and connectors before replacing it.",
        [("medium", "EPS control unit"), ("low", "Poor power or ground connection")])
for code, en_s, c_en in (
        ("C1551", "ignition (IG) supply",
         [("medium", "ECU-IG fuse or IG supply wiring"), ("medium", "Weak battery"), ("low", "EPS control unit")]),
        ("C1552", "main power (PIG) supply",
         [("medium", "Weak battery or charging fault"), ("medium", "EPS fuse or main power wiring"), ("low", "EPS control unit")])):
    eps(code, [YARIS_EPS, RAV4_EPS, TC_EPS], f"EPS {en_s} voltage fault",
        f"The power steering unit measured its {en_s} voltage out of range, so assistance is reduced.", c_en)
eps("C1554", EPS_SRC, "EPS power supply relay fault",
    "The relay that powers the assist motor inside the EPS unit doesn't work correctly, so assistance stops.",
    [("medium", "EPS fuse or main power wiring"), ("medium", "EPS control unit")])
eps("C1555", EPS_SRC, "EPS motor relay stuck (welded)",
    "The motor relay inside the EPS unit appears stuck closed, so assistance stops.",
    [("medium", "EPS control unit")])
eps("C1581", EPS_SRC, "EPS assist map not written",
    "The power steering unit has no assist map stored for this car. It happens when a new or replacement EPS unit "
    "was fitted without loading the map with a scan tool.",
    [("medium", "Assist map not written after the EPS unit was replaced")])

# ============================================================================
# Airbag (SRS)
# ============================================================================
SRS_EN = ("While an airbag fault is stored, the affected airbag or pretensioner may not deploy in a crash. "
          "Have it repaired before relying on it. Never probe airbag connectors with a meter: that can fire the airbag.")
SRS_LAMP_EN = ["SRS (airbag) warning light"]
SRS_SRC = [RAV4_SRS, FJ_SRS, TC_SRS]


def srs(code, src, title_en, d_en, causes_en, conf="two-sources"):
    add(code, "airbag", conf, list(src),
        dict(t=title_en, d=d_en + " " + SRS_EN, c=causes_en, s=SRS_LAMP_EN), LAMP)


srs("B1000", SRS_SRC + [B1000_TSB], "Airbag control unit (center airbag sensor) fault",
    "The center airbag sensor assembly, which is the airbag control unit, found an internal fault. On some 2015-2017 "
    "Lexus NX and RX Toyota issued a software update for an intermittent B1000 stored in history.",
    [("medium", "Center airbag sensor assembly"), ("low", "Software fault on some Lexus models (update available)")], conf="official")
for code, side_en, src in (("B1603", "right", [SRS_TSB, RAV4_SRS, FJ_SRS]),
                           ("B1608", "left", [SRS_TSB, RAV4_SRS, FJ_SRS])):
    srs(code, src, f"Front crash sensor line ({side_en}) not initialised",
        f"The airbag control unit could not finish setting up the {side_en} front crash sensor line at start-up.",
        [("medium", "Wiring or connector to the front crash sensor"), ("low", "Front crash sensor"), ("low", "Airbag control unit")], conf="official")
for code, side_en in (("B1610", "right"), ("B1615", "left")):
    srs(code, [RAV4_SRS, FJ_SRS, TC_SRS, TC_SRS2], f"Front crash sensor ({side_en}) fault",
        f"The {side_en} front crash sensor, at the front of the engine bay, or its circuit has a fault.",
        [("medium", "Front crash sensor (often after front-end damage or repair)"), ("medium", "Sensor wiring or connector"), ("low", "Airbag control unit")])
for code, side_en, kind in (("B1612", "right", "comm"), ("B1613", "right", "init"),
                            ("B1617", "left", "comm"), ("B1618", "left", "init")):
    srs(code, [SRS_TSB, RAV4_SRS, FJ_SRS, TC_SRS2],
        f"Front crash sensor ({side_en}): " + ("no communication" if kind == "comm" else "not initialised"),
        f"The airbag control unit " + ("lost communication with" if kind == "comm" else "could not finish initialising") + f" the {side_en} front crash sensor.",
        [("medium", "Wiring or connector to the front crash sensor"), ("low", "Front crash sensor"), ("low", "Airbag control unit")], conf="official")
srs("B1650", [RAV4_SRS, FJ_SRS, TC_SRS2], "Occupant classification system fault",
    "The system under the front passenger seat that decides whether the passenger airbag may deploy reports a fault. "
    "Diagnose the occupant classification system itself; it may also need a zero point calibration after seat work.",
    [("medium", "Seat wiring or connector under the passenger seat"), ("medium", "Occupant classification sensor or ECU"), ("low", "Airbag control unit")])
srs("B1653", [RAV4_SRS, FJ_SRS, TC_SRS2], "Driver seat position sensor circuit fault",
    "The sensor that tells the airbag unit whether the driver's seat is far forward has a fault; the unit uses it to "
    "adapt how the driver airbag deploys.",
    [("medium", "Seat wiring or connector under the driver's seat"), ("medium", "Seat position sensor")])
srs("B1660", [RAV4_SRS, FJ_SRS, TC_SRS, TC_SRS2], "Passenger airbag ON/OFF indicator circuit fault",
    "The indicator that shows whether the front passenger airbag is on or off has a circuit fault, so you can't trust "
    "what it shows.",
    [("medium", "Indicator wiring or connector"), ("low", "Indicator / panel assembly"), ("low", "Airbag control unit")])

# Squib (firing) circuits: four codes per airbag.
SQUIB_KINDS = [
    ("short in the circuit", "The two wires of the firing circuit for {w} are shorted together."),
    ("open circuit", "The firing circuit for {w} is open."),
    ("short to ground", "The firing circuit for {w} is shorted to ground."),
    ("short to battery voltage", "The firing circuit for {w} is shorted to battery voltage."),
]
SQUIBS = [
    ("B1800", "Driver airbag", "the driver airbag in the steering wheel",
     [("medium", "Spiral cable (clock spring) behind the steering wheel"), ("medium", "Connector at the steering wheel airbag"), ("low", "Driver airbag or airbag control unit")]),
    ("B1805", "Front passenger airbag", "the front passenger airbag in the dashboard",
     [("medium", "Wiring or connector behind the dashboard"), ("low", "Passenger airbag or airbag control unit")]),
]
for first, nen, wen, cen in SQUIBS:
    base = int(first[1:])
    for i, (ken, den) in enumerate(SQUIB_KINDS):
        srs("B%04d" % (base + i), SRS_SRC + [TC_SRS2], f"{nen} firing circuit: {ken}",
            den.format(w=wen), cen)
srs("B1861", [KNEE_TSB, TC_SRS, TC_SRS2], "Driver knee airbag firing circuit open",
    "The firing circuit of the knee airbag under the steering column is open. For 2006-2008 Lexus IS, Lexus issued a "
    "wiring-harness repair for this code.",
    [("medium", "Connector or wiring at the knee airbag"), ("low", "Knee airbag or airbag control unit")], conf="official")

# ============================================================================
# Tyre pressure (TPMS)
# ============================================================================
TPMS_EN = ("Toyota numbers the sensors in the order they were registered (ID1, ID2, ...), not by wheel position, so a "
           "workshop identifies the wheel from the stored sensor IDs. Until it is fixed, check tyre pressures yourself with a gauge.")
TPMS_S_EN = ["Tyre-pressure warning light blinks, then stays on"]
TPMS_SRC = [RAV4_TPMS, TC_TPMS]


def tpms(code, src, t_en, d_en, c_en, per_sensor=True):
    add(code, "tpms", "two-sources", src,
        dict(t=t_en, d=d_en + (" " + TPMS_EN if per_sensor else " Until it is fixed, check tyre pressures yourself with a gauge."), c=c_en, s=TPMS_S_EN),
        LAMP)


for n in range(1, 5):
    tpms("C211%d" % n, TPMS_SRC, f"Tyre-pressure sensor ID{n} stopped transmitting",
         f"The tyre-pressure sensor registered as ID{n} has stopped transmitting. If it starts sending again, the code clears.",
         [("medium", "Tyre-pressure sensor (valve and transmitter)"), ("low", "Tyre-pressure control unit")])
    tpms("C212%d" % n, TPMS_SRC, f"No signal from tyre-pressure sensor ID{n}",
         f"The receiver doesn't hear the tyre-pressure sensor registered as ID{n}.",
         [("medium", "Wheel without a sensor fitted (for example winter wheels)"), ("medium", "Tyre-pressure sensor"),
          ("low", "Radio interference, receiver or wiring")])
    tpms("C214%d" % n, TPMS_SRC, f"Tyre-pressure sensor ID{n} internal fault",
         f"The tyre-pressure sensor registered as ID{n} reports a fault in its own electronics.",
         [("medium", "Tyre-pressure sensor (valve and transmitter)")])
tpms("C2171", [RAV4_TPMS, TC_TPMS, MTD_CHR], "Tyre-pressure sensor IDs not registered",
     "The tyre-pressure system has no sensor IDs stored, typically after the control unit was replaced or new sensors "
     "were fitted. The IDs must be registered with a scan tool.",
     [("medium", "IDs not registered after a sensor or control unit replacement")],
     per_sensor=False)
tpms("C2176", TPMS_SRC, "Tyre-pressure receiver fault",
     "The receiver that picks up the tyre-pressure sensors' radio signals, or its connection to the control unit, has a fault.",
     [("medium", "Receiver wiring or connector"), ("medium", "Receiver"), ("low", "Tyre-pressure control unit")], per_sensor=False)
tpms("C2177", [TC_TPMS, MTD_CHR], "Tyre-pressure initialisation not completed",
     "After the tyre pressures were set and the system was reset, it could not finish learning the new pressures while "
     "driving. Set the pressures cold and repeat the reset.",
     [("medium", "Reset not completed or interrupted"), ("low", "A sensor not received during learning")], per_sensor=False)

# ============================================================================
# Hybrid system
# ============================================================================
HV_EN = "A hybrid warning shows the system protecting itself; if the car limits power or won't go into READY, stop somewhere safe and get help."
HV_S_EN = ["Check-engine light", "Hybrid system warning on the display"]
add("P3000", "hybrid", "official", [P3000_TT, TC_HV],
    dict(t="Hybrid battery control system fault", d="The hybrid control unit stored this code because the high-voltage battery system reported a fault. "
         "The information code (sub-code) stored with it matters: with 123 it only records that the battery computer set its own code, so "
         "read and repair the battery computer's codes, not this one. " + HV_EN,
         c=[("medium", "Fault reported by the high-voltage battery computer"), ("low", "Hybrid battery or its sensors")], s=HV_S_EN), MIL)
for code, t_en in (("P3004", "High-voltage power source fault (hybrid inverter)"),
                   ("P324E", "Hybrid inverter control (MG ECU) internal fault")):
    add(code, "hybrid", "official", [IPM_TSB, IPM_ZE3, TC_HV],
        dict(t=t_en, d="A fault inside the hybrid inverter, the unit that converts battery power for the electric motors. On 2010-2014 Prius and "
             "2012-2014 Prius v, Toyota names this code (alone or with P0A94 and P0A1A) as a sign of a failed power module in the inverter, "
             "covered by an extended warranty; check with a Toyota dealer. The car usually goes into a fail-safe mode with reduced power. " + HV_EN,
             c=[("medium", "Inverter power module (IPM) or MG control board"), ("low", "Inverter wiring or connectors")], s=HV_S_EN + ["Reduced power (fail-safe mode)"]), MIL)
# P3190/P3191 are judged by the hybrid system from the engine's behaviour; depending on the car they
# can be read from the hybrid unit (7E2) or the engine computer (7E0).
for module in ("hybrid", "engine"):
    add("P3190", module, "official", [PURGE_TSB, P3190_TSB],
        dict(t="Poor engine power", d="The hybrid system found that the petrol engine delivers less power than expected. The cause is on the engine side: "
             "air, fuel or ignition. On 2010-2013 Prius and 2012-2013 Prius v, Toyota found a detached purge (EVAP) hose at the throttle body "
             "causing this together with P0A0F and P3191; on 2017-2018 Highlander Hybrid an engine software update addresses it at high altitude and heat.",
             c=[("medium", "Air leak, such as a detached vacuum or purge hose"), ("medium", "Fuel supply problem, such as low fuel or a weak pump"),
                ("low", "Dirty air filter or throttle body")], s=["Check-engine light", "Weak acceleration"]), MIL, key="P3190@" + module)
    add("P3191", module, "official", [PURGE_TSB],
        dict(t="Engine does not start (hybrid)", d="The hybrid system tried to start the petrol engine but it didn't start running. The car may still drive "
             "on the battery for a short while. Check fuel level first; on 2010-2013 Prius and 2012-2013 Prius v Toyota also found a detached "
             "purge (EVAP) hose at the throttle body behind this code.",
             c=[("medium", "Fuel supply: empty tank, fuel pump or filter"), ("medium", "Air leak, such as a detached purge hose"), ("low", "Ignition or sensor fault")],
             s=["Check-engine light", "Engine does not run; limited driving on the battery"]), MIL, key="P3191@" + module)
# Without module context (e.g. a manual lookup) the same text applies.
for code in ("P3190", "P3191"):
    PACK[code] = dict(PACK[code + "@hybrid"])

# ============================================================================
# Engine
# ============================================================================
add("P1604", "engine", "official", [FLEX_TSB, CARBON_TSB, TC_2ZR, TC_1NZX],
    dict(t="Startability malfunction (hard or long start)", d="The engine computer noticed that the engine took too long to start or did not start "
         "properly. It is a symptom code: look at other codes stored with it. Toyota has linked it to carbon build-up in the combustion chambers on "
         "the 2012-2013 iQ and to a fuel-quality learning error on flex-fuel V8 engines.",
         c=[("medium", "Fuel supply problem (pressure, pump, injectors)"), ("medium", "Air leak or dirty throttle body"), ("low", "Carbon build-up in the engine")],
         s=["Check-engine light", "Long cranking before the engine starts"]), MIL)
add("P1605", "engine", "official", [FLEX_TSB, MISFIRE_TSB, CARBON_TSB, TC_2ZR, TC_1NZX],
    dict(t="Rough idling", d="The engine computer saw the idle speed drop or become unstable. It is a symptom code that often comes with misfire or "
         "mixture codes, so diagnose those first.",
         c=[("medium", "Misfire (spark plugs, ignition coils)"), ("medium", "Air leak or dirty throttle body"), ("low", "Carbon build-up in the engine")],
         s=["Check-engine light", "Shaky idle or idle dips"]), MIL)
add("P148F", "engine", "official", [P148F_TSB, TC_1NZX, TC_2ZRX],
    dict(t="Electric coolant pump running too fast", d="The electric engine coolant pump on Toyota hybrids spins faster than it should, which can happen "
         "when it pumps air because the coolant level is low. On 2016-2019 Prius and Prius Prime, Toyota traced this to a coolant leak at "
         "the exhaust heat exchanger. Check the coolant level only with the engine cold.",
         c=[("medium", "Low coolant level or a coolant leak"), ("low", "Air in the cooling system after a repair"), ("low", "Coolant pump")],
         s=["Check-engine light", "Low coolant level", "Poor cabin heating"]), MIL)

# ============================================================================
# Body: engine immobiliser
# ============================================================================
add("B2784", "body", "two-sources", [RAV4_IMMO, TC_ESS],
    dict(t="Immobiliser antenna coil open or shorted", d="The antenna coil around the ignition (or the start button) that reads the key's chip has an "
         "open or short circuit, so the key may not be recognised and the engine may not start.",
         c=[("medium", "Antenna coil / key amplifier or its wiring"), ("low", "Immobiliser (transponder key) control unit")],
         s=["Engine may not start", "Security light behaves abnormally"]))
# B2799 is stored by the engine computer (the RAV4 manual lists it under the ECM).
add("B2799", "engine", "two-sources", [RAV4_IMMO, TC_ESS],
    dict(t="Engine immobiliser system fault", d="The engine computer and the immobiliser could not agree that a valid key is present, so the engine "
         "is blocked from starting or stops right after starting. Try your spare key; if it starts with that one, the first key is the problem.",
         c=[("medium", "Key not recognised (damaged key, or not registered)"), ("medium", "Wiring between the immobiliser unit and the engine computer"),
            ("low", "Immobiliser control unit or engine computer")],
         s=["Engine does not start, or stops after a second or two", "Security light blinks"]))


def main():
    pack = {
        "brand": "toyota-lexus",
        "label": "Obdaryn's Toyota/Lexus pack",
        "brandName": "Toyota/Lexus",
        "source": {
            "license": "GPL-3.0-or-later (text written for Obdaryn)",
            "note": "Meanings compiled from public Toyota/Lexus documents filed with NHTSA, republished Toyota repair-manual "
                    "pages and independent code tables; each code lists its sources. Verify with a workshop before replacing parts.",
            "scope": "2008-2020 Toyota/Lexus sold in Europe and the US: Corolla, Auris, Yaris, RAV4, C-HR, Prius and hybrids, Avensis",
        },
        "codes": dict(sorted(PACK.items())),
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(pack, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {len(PACK)} codes to {OUT}")


if __name__ == "__main__":
    main()
