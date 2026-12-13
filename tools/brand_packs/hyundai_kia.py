#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""
Source of the Hyundai/Kia trouble-code pack.

    python3 tools/brand_packs/hyundai_kia.py      # writes src/core/data/dtc/brands/hyundai-kia.json
    python3 tools/check_brand_pack.py src/core/data/dtc/brands/hyundai-kia.json

Edit THIS file, not the JSON. Families of codes (wheel-speed sensors, airbag
firing circuits, ...) are written once and expanded, so they stay consistent.
Translations live in src/core/data/dtc/brands/hyundai-kia_<lang>.json (see
docs/TRANSLATING.md) and are not edited here.

Scope: 2010-2016 Hyundai/Kia (Elantra MD/UD, i30 GD, Ceed JD, Cerato/Forte).
Every meaning comes from public sources listed per code. "official" means a
Hyundai/Kia document (technical service bulletin, recall or chart filed with
NHTSA) states it; "two-sources" means at least two independent sources agree.
All descriptions are written for Obdaryn in our own words; nothing is copied
from service manuals. Codes whose meaning was uncertain or contradictory, or whose sources could only be
read through search-engine summaries, were left out on purpose (see docs/brand-packs.md).
"""

import json
import pathlib

OUT = pathlib.Path(__file__).resolve().parents[2] / "src/core/data/dtc/brands/hyundai-kia.json"

# ---- Sources ---------------------------------------------------------------
YCN = "https://www.youcanic.com/guide/hyundai-fault-code-dtc"
CMH = "https://carmanualshub.com/kia-diagnostic-trouble-codes/"
SRS_CHART = "https://static.nhtsa.gov/odi/inv/2019/INRD-EA19001-76579.pdf"   # Kia Forte TD SRS chart (NHTSA EA19-001)
MDPS_TSB = "https://static.nhtsa.gov/odi/tsbs/2020/MC-10179244-0001.pdf"      # Hyundai MDPS diagnosis TSB
MDPS_TSB2 = "https://static.nhtsa.gov/odi/tsbs/2022/MC-10209439-0001.pdf"
ESC_RECALL = "https://static.nhtsa.gov/odi/rcl/2022/RCRIT-22V800-5083.pdf"     # Kia SC253 HECU
WSS_REAR = "https://static.nhtsa.gov/odi/tsbs/2024/MC-11005362-0002.pdf"       # Kia SC301Y
WSS_FR = "https://static.nhtsa.gov/odi/tsbs/2015/MC-10089848-5448.pdf"         # Kia TT066 ESC harness
YAW_RECALL = "https://static.nhtsa.gov/odi/rcl/2015/RCMN-15V871-1878.pdf"      # Elantra recall 137
BRAKE_SW_TSB = "https://static.nhtsa.gov/odi/tsbs/2016/SB-10082449-0699.pdf"
BRAKE_SW_RCL = "https://static.nhtsa.gov/odi/rcl/2017/RCRIT-17V769-4932.pdf"
CLOCKSPRING = "https://static.nhtsa.gov/odi/tsbs/2026/MC-11036632-0001.pdf"    # Hyundai TXXA warranty extension
CLOCKSPRING_KIA = "https://static.nhtsa.gov/odi/tsbs/2020/MC-10184998-0001.pdf"
OCS_TSB = "https://static.nhtsa.gov/odi/tsbs/2026/MC-11032525-0001.pdf"
TPMS_TSB = "https://www.slideshare.net/slideshow/hyundai-tpms-tire-pressure-monitoring-system-tsb/256996681"
BCM_TSB = ("https://workshop-manuals.com/hyundai/genesis_sedan/v6-3.8l/powertrain_management/"
           "computers_and_control_systems/body_control_module/component_information/"
           "technical_service_bulletins/body_controls_dtcs_b1602/b1603/battery_drain/")

OFFICIAL_PREFIXES = ("https://vehicleservicepros.com/tsbs/", "https://www.vehicleservicepros.com/tsbs/")
OFFICIAL = {SRS_CHART, MDPS_TSB, MDPS_TSB2, ESC_RECALL, WSS_REAR, WSS_FR, YAW_RECALL, BRAKE_SW_TSB, BRAKE_SW_RCL,
            CLOCKSPRING, CLOCKSPRING_KIA, OCS_TSB, TPMS_TSB, BCM_TSB,
            "https://static.nhtsa.gov/odi/tsbs/2020/MC-10183332-0001.pdf"}
MANUALS = "https://manuals.autorepairshq.com"


def manual(make, year, model, letter, code, page="General Information"):
    """Exact page of a code in a service-manual mirror (spaces encoded)."""
    path = (f"{make}/{year}/{model}/Repair and Diagnosis/A L L  Diagnostic Trouble Codes ( DTC )/"
            f"Testing and Inspection/{letter} Code Charts/{code}" + (f"/{page}" if page else ""))
    return MANUALS + "/" + path.replace(" ", "%20").replace("(", "%28").replace(")", "%29")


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


# ============================================================================
# ABS / ESC
# ============================================================================
ABS_EN = "The ABS/ESC unit has switched off ABS, traction and stability control for safety; normal braking still works."
LAMP = ("warning_lamp",)

add("C1101", "abs", "two-sources", [YCN, CMH],
    dict(t="ABS/ESC supply voltage too high",
         d="The ABS/ESC unit measured too high a supply voltage, usually from a charging-system fault. " + ABS_EN,
         c=[("medium", "Alternator voltage regulator fault (overcharging)"), ("low", "Jump-starting or a charger connected with the engine running")],
         s=["ABS/ESC warning light"]), LAMP)
add("C1102", "abs", "two-sources", [YCN, CMH],
    dict(t="ABS/ESC supply voltage too low",
         d="The ABS/ESC unit measured too low a supply voltage. A weak battery, a poor ground or a charging fault are the usual reasons. " + ABS_EN,
         c=[("medium", "Weak or discharged battery"), ("medium", "Charging-system fault"), ("low", "Corroded ground or supply connection")],
         s=["ABS/ESC warning light", "Often set together with other low-voltage codes"]), LAMP)
add("C1112", "abs", "two-sources", [YCN, CMH],
    dict(t="ESC sensor supply voltage fault",
         d="The supply the ESC unit provides to its sensors is out of range. " + ABS_EN,
         c=[("medium", "Shorted sensor or sensor wiring"), ("low", "ESC unit internal fault")], s=["ABS/ESC warning light"]), LAMP)

# Wheel-speed sensors: three codes per wheel.
WHEELS = [
    ("C1200", "front left"),
    ("C1203", "front right"),
    ("C1206", "rear left"),
    ("C1209", "rear right"),
]
# Sources per code: the two Hyundai/Kia code lists cover every code; extra pages only where they cover that exact code.
WSS_SOURCES = {
    "C1202": ("two-sources", [YCN, CMH, "https://www.autocodes.com/c1202_kia.html"]),
    "C1203": ("official", [WSS_FR, YCN, CMH]),
    "C1205": ("two-sources", [YCN, CMH, "https://www.autocodes.com/c1205_kia.html"]),
    "C1206": ("official", [WSS_REAR, YCN, CMH]), "C1207": ("official", [WSS_REAR, YCN, CMH]),
    "C1208": ("official", [WSS_REAR, YCN, CMH]), "C1209": ("official", [WSS_REAR, YCN, CMH]),
    "C1210": ("official", [WSS_REAR, YCN, CMH]),
    "C1211": ("official", [WSS_REAR, YCN, "https://www.innova.com/blogs/fix-advices/hyundai-elantra-replace-anti-lock-brake-system-abs-wheel-speed-sensor-wss-to-fix-dtc-c1211"]),
}
WSS_KINDS = [
    ("open or short circuit",
     "The electrical circuit of the {w} wheel-speed sensor is open or shorted.",
     [("high", "Damaged sensor wire or connector (chafing, corrosion)"), ("medium", "Failed sensor")]),
    ("range, performance or intermittent signal",
     "The {w} wheel-speed sensor signal is out of range or comes and goes.",
     [("medium", "Loose sensor or too large an air gap"), ("medium", "Damaged or dirty tone ring"), ("medium", "Intermittent wiring fault")]),
    ("invalid or no signal",
     "The {w} wheel-speed sensor sends no usable signal while the car moves.",
     [("high", "Failed sensor"), ("medium", "Missing, cracked or rusted tone ring"), ("medium", "Wheel bearing play")]),
]
for first, wen in WHEELS:
    base = int(first[1:], 16)
    for i, (ken, den, cen) in enumerate(WSS_KINDS):
        code = "C%04X" % (base + i)
        conf, src = WSS_SOURCES.get(code, ("two-sources", [YCN, CMH]))
        add(code, "abs", conf, src,
            dict(t=f"Wheel-speed sensor {wen}: {ken}", d=den.format(w=wen) + " " + ABS_EN, c=cen,
                 s=["ABS, traction and ESC warning lights", "ABS does not work"]), LAMP)

# C1213 (wheel-speed difference implausible) is left out: its sources could only be
# read through search-engine summaries.
add("C1235", "abs", "two-sources", [YCN, CMH],
    dict(t="Brake pressure sensor circuit fault",
         d="The sensor that measures brake-fluid pressure in the master cylinder has an electrical fault. Stability control needs it, so ESC is switched off.",
         c=[("medium", "Pressure sensor (often inside the hydraulic unit)"), ("medium", "Wiring or connector")], s=["ESC warning light"]), LAMP)
add("C1237", "abs", "two-sources", [YCN, CMH, "https://2carpros.com/questions/abs-esc-light"],
    dict(t="Brake pressure sensor signal implausible",
         d="The brake-pressure reading doesn't match what the unit expects, for example pressure without the pedal pressed. ESC is switched off. Often appears together with C1513 (brake light switch).",
         c=[("medium", "Pressure sensor"), ("medium", "Brake light switch out of adjustment")], s=["ABS and ESC warning lights"]), LAMP)
add("C1260", "abs", "two-sources", [YCN, CMH],
    dict(t="Steering angle sensor signal fault (seen by ESC)",
         d="Stability control can't trust the steering angle, so ESC is switched off. ABS keeps working.",
         c=[("medium", "Steering angle sensor needs calibration after alignment or battery work"), ("medium", "Sensor or wiring fault")], s=["ESC warning light"]), LAMP)
add("C1261", "abs", "two-sources", [CMH, manual("Hyundai", 2008, "Elantra L4-2.0L", "C", "C1261", page="")],
    dict(t="Steering angle sensor not calibrated",
         d="The steering angle sensor has lost its zero point, typically after the battery, the sensor or the steering column was disconnected, or after a wheel alignment. ESC stays off until the sensor is calibrated with a scan tool.",
         c=[("high", "Battery or steering angle sensor disconnected"), ("medium", "Steering or alignment work without recalibration")], s=["ESC warning light"]), LAMP)
for code, en_t in (("C1282", "Yaw-rate / lateral acceleration sensor electrical fault"),
                   ("C1283", "Yaw-rate / lateral acceleration sensor signal implausible")):
    add(code, "abs", "official", [YAW_RECALL, YCN],
        dict(t=en_t, d="The sensor that tells the stability control how the car turns and slides is faulty. On 2011-2012 Elantra this was covered by recall 137 (sensor replacement and a software update for the ABS/ESC unit).",
             c=[("high", "Yaw-rate sensor"), ("medium", "Sensor wiring")], s=["ESC warning light", "Unwanted stability-control intervention"]), LAMP)
add("C1503", "abs", "official", [ESC_RECALL],
    dict(t="TCS/ESC OFF switch fault", d="The button that switches traction/stability control off reports an impossible state.",
         c=[("medium", "Switch or its wiring"), ("low", "ABS/ESC unit internal fault")], s=["ESC warning light"]), LAMP)
add("C1513", "abs", "official", [BRAKE_SW_TSB, BRAKE_SW_RCL],
    dict(t="Brake light switch fault",
         d="The brake light switch says the pedal is pressed (or released) while the brake pressure says otherwise. On Elantra MD/UD a broken pedal stopper pad can keep the switch on; Hyundai fixed this under a recall.",
         c=[("high", "Brake light switch faulty or out of adjustment"), ("medium", "Missing or broken brake pedal stopper pad")],
         s=["ESC warning light", "Brake lights stay on, or don't light"]), LAMP)
for code, conf, src, en_t in (
        ("C1604", "official", [ESC_RECALL], "ABS/ESC unit internal hardware fault"),
        ("C1605", "two-sources", [YCN, CMH], "ABS/ESC unit CAN hardware fault"),
        ("C2112", "official", [ESC_RECALL], "Valve relay fault in the hydraulic unit"),
        ("C2380", "official", [ESC_RECALL], "ABS/ESC solenoid valve fault"),
        ("C2402", "official", [ESC_RECALL], "ABS pump motor electrical fault")):
    add(code, "abs", conf, src,
        dict(t=en_t, d="The ABS/ESC control unit found a fault in its own electronics or hydraulics. " + ABS_EN + " Check its fuses and connector first; otherwise the unit usually needs repair or replacement.",
             c=[("medium", "ABS/ESC unit (HECU) internal fault"), ("low", "Blown fuse or poor power/ground connection")], s=["ABS and ESC warning lights"]), LAMP)
for code, en_from in (("C1611", "the engine computer (ECM)"),
                      ("C1612", "the transmission computer (TCM)")):
    add(code, "abs", "two-sources", [YCN, CMH, MDPS_TSB],
        dict(t=f"CAN timeout: no messages from {en_from}",
             d=f"The ABS/ESC unit stopped receiving data from {en_from} over the CAN network. Usually a wiring, connector or power problem at either module rather than a faulty ABS unit.",
             c=[("high", "CAN wiring or connector pins"), ("medium", f"Power or ground of {en_from}"), ("low", "Faulty module")],
             s=["ABS/ESC warning light", "Other warning lights at the same time"]), LAMP)
add("C1613", "abs", "two-sources", [YCN, CMH],
    dict(t="Invalid CAN message received", d="The ABS/ESC unit received a CAN message with impossible content.",
         c=[("medium", "Network or sending-module fault"), ("low", "Mismatched software after a module replacement")], s=["ABS/ESC warning light"]), LAMP)
add("C1616", "abs", "two-sources", [YCN, CMH, MDPS_TSB],
    dict(t="CAN bus-off (ABS/ESC unit)", d="The ABS/ESC unit dropped off the CAN network because of too many communication errors.",
         c=[("high", "Short or open in the chassis CAN wiring"), ("medium", "A faulty module disturbing the network")], s=["Several warning lights at once"]), LAMP)
add("C2227", "abs", "two-sources", [YCN, CMH],
    dict(t="Brake disc over-temperature (estimated)",
         d="The ESC unit estimates the brake discs got very hot from repeated traction or stability interventions, and limits its braking interventions until they cool. Usually clears by itself.",
         c=[("high", "Long wheel spin on a slippery surface, or hard driving"), ("low", "Dragging brake")], s=["Temporary ESC/TCS limitation"]))

# ============================================================================
# MDPS electric power steering (some codes share numbers with ABS: keyed @steering)
# ============================================================================
STEER_EN = "When the power steering limits or stops its assistance, the steering becomes heavy but still works mechanically."


def steer(code, title_en, d_en, causes_en, symptoms=("Power steering warning light",), src=(MDPS_TSB,), keyed=False):
    add(code, "steering", "official", list(src),
        dict(t=title_en, d=d_en + " " + STEER_EN, c=causes_en, s=list(symptoms)),
        LAMP, key=(code + "@steering") if keyed else None)


steer("C1102", "Power steering supply voltage problem",
      "The power steering unit measured a supply voltage outside its working range.",
      [("high", "Weak battery or charging fault"), ("medium", "Poor power or ground connection")],
      src=(MDPS_TSB, "https://static.nhtsa.gov/odi/tsbs/2020/MC-10183332-0001.pdf"), keyed=True)
steer("C1112", "Torque sensor supply voltage fault",
      "The supply to the steering torque sensor is out of range.",
      [("high", "Wiring or connector between torque sensor and unit")], keyed=True)
steer("C1259", "Steering angle sensor signal fault (in the column)",
      "The steering angle signal from the column sensor is faulty.",
      [("medium", "Torque/angle sensor wiring"), ("medium", "Steering column assembly")])
steer("C1260", "Steering angle sensor signal fault",
      "The steering angle signal is implausible, often because the sensor needs a calibration (reset).",
      [("high", "Sensor needs calibration"), ("medium", "Wiring")], keyed=True)
steer("C1261", "Steering angle zero point not set",
      "The steering angle sensor has no valid zero point and must be calibrated with a scan tool.",
      [("high", "Calibration lost after battery or steering work")], keyed=True)
steer("C1290", "Torque sensor signal fault",
      "The sensor that measures how hard you turn the wheel gives an implausible signal, so assistance may stop.",
      [("high", "Torque sensor cable or wiring"), ("medium", "Steering column / sensor assembly")],
      symptoms=("Power steering warning light", "Heavy steering"), src=(MDPS_TSB, MDPS_TSB2))
steer("C1603", "Power steering thermal protection active",
      "The electric motor got hot from a lot of steering at low speed (for example repeated parking manoeuvres) and assistance is reduced to protect it. Nothing needs replacing; it recovers as the motor cools.",
      [("high", "Heavy steering use at standstill or low speed")],
      symptoms=("Temporarily heavier steering",))
steer("C1604", "Power steering unit over/discharge fault",
      "The power steering control unit reports an internal power-stage fault.",
      [("medium", "Unit wiring or connector"), ("medium", "Power steering control unit")], keyed=True)
for code, en_from in (("C1611", "the engine computer (ECM)"),
                      ("C1612", "the transmission computer (TCM)"),
                      ("C1646", "the transmission computer (TCM)")):
    steer(code, f"Signal from {en_from} missing or invalid (CAN)",
          f"The power steering unit doesn't get valid data from {en_from} over CAN; it uses engine and speed data to decide how much to assist.",
          [("high", "CAN wiring or connectors"), ("medium", f"Power or ground of {en_from}")],
          keyed=code in ("C1611", "C1612"))
steer("C1616", "CAN bus-off (power steering)",
      "The power steering unit dropped off the CAN network.",
      [("high", "Chassis CAN wiring")], keyed=True)
steer("C1622", "Vehicle speed signal fault from the engine computer",
      "The power steering unit receives an invalid vehicle-speed signal, which it needs to reduce assistance at speed.",
      [("medium", "Engine computer or CAN wiring")])
steer("C1623", "CAN timeout from the steering angle sensor",
      "The steering angle sensor stopped sending data over CAN.",
      [("medium", "Power steering fuse, power or ground"), ("medium", "CAN wiring"), ("low", "Power steering unit")])
for code in ("C1628", "C1656"):
    steer(code, "Instrument cluster signal fault (CAN)",
          "The power steering unit receives an invalid signal from the instrument cluster.",
          [("medium", "Cluster or CAN wiring")])
for code, d_en in (("C1687", "No data from the stability control (VSM/ESC) reaches the power steering unit."),
                   ("C1688", "The stability control (VSM/ESC) sends invalid data to the power steering unit."),
                   ("C1692", "The stability control (VSM/ESC) signal on CAN is invalid."),
                   ("C1693", "The stability control (VSM/ESC) signal on CAN is invalid.")):
    steer(code, "Stability control (VSM) signal fault", d_en,
          [("medium", "CAN wiring between power steering and ESC"), ("medium", "Power steering power or ground")])
for code, title_en, src in (
        ("C1704", "Power steering fail-safe relay fault", (MDPS_TSB, MDPS_TSB2)),
        ("C1705", "Power steering control unit hardware fault", (MDPS_TSB,)),
        ("C2413", "Power steering control unit fault (motor current)", (MDPS_TSB,))):
    steer(code, title_en, "The power steering control unit found an internal fault and may stop assisting.",
          [("medium", "Unit wiring or connector"), ("medium", "Power steering control unit")],
          symptoms=("Power steering warning light", "Heavy steering"), src=src)
for code, title_en in (("C2400", "Power steering motor signal fault"),
                       ("C2401", "Power steering motor circuit fault"),
                       ("C2412", "Power steering motor supply fault")):
    steer(code, title_en, "The electric assist motor or its wiring has a fault.",
          [("medium", "Motor wiring between unit and motor"), ("medium", "Assist motor")],
          symptoms=("Power steering warning light", "Heavy steering"))

# ============================================================================
# Airbag (SRS)
# ============================================================================
SRS_EN = ("While an airbag fault is stored, the affected airbag or pretensioner may not deploy in a crash. "
          "Have it repaired before relying on it. Never probe airbag connectors with a meter: that can fire the airbag.")
SRS_LAMP_EN = ["Airbag warning light"]


def srs(code, title_en, d_en, causes_en, src=(SRS_CHART, YCN), key=None):
    add(code, "airbag", "official", list(src),
        dict(t=title_en, d=d_en + " " + SRS_EN, c=causes_en, s=SRS_LAMP_EN), LAMP, key=key)


srs("B1101", "Airbag unit supply voltage too high",
    "The airbag control unit measured more than about 16 V.",
    [("high", "Charging-system overvoltage")])
srs("B1102", "Airbag unit supply voltage too low",
    "The airbag control unit measured less than about 9 V.",
    [("high", "Weak battery or charging fault"), ("medium", "Poor supply or ground connection")])
for code, side_en, kind in (("B1328", "driver", "defect"), ("B1329", "driver", "comm"),
                            ("B1333", "passenger", "defect"), ("B1334", "passenger", "comm")):
    srs(code, f"Front impact sensor ({side_en} side): " + ("sensor fault" if kind == "defect" else "communication fault"),
        f"The front crash sensor on the {side_en} side " + ("reports an internal fault." if kind == "defect" else "doesn't communicate correctly with the airbag unit."),
        [("medium", "Sensor"), ("medium", "Sensor wiring or connector (front-end damage)")])

# Firing circuits ("squibs"): four codes each.
SQUIB_KINDS = [
    ("resistance too high", "The circuit's resistance is too high, as from a loose connector or a broken wire."),
    ("resistance too low", "The circuit's resistance is too low, as from a short between its two wires."),
    ("short to ground", "The circuit is shorted to ground."),
    ("short to battery", "The circuit is shorted to a supply voltage."),
]
SQUIBS = [
    ("B1346", "Driver front airbag, stage 1", True),
    ("B1481", "Driver front airbag, stage 2", True),
    ("B1352", "Passenger front airbag, stage 1", False),
    ("B1485", "Passenger front airbag, stage 2", False),
    ("B1361", "Driver seat-belt pretensioner", False),
    ("B1367", "Passenger seat-belt pretensioner", False),
    ("B1378", "Driver seat side airbag", False),
    ("B1382", "Passenger seat side airbag", False),
    ("B1473", "Driver-side curtain airbag", False),
    ("B1477", "Passenger-side curtain airbag", False),
]
for first, name_en, driver_wheel in SQUIBS:
    base = int(first[1:], 16)
    for i, (k_en, d_en) in enumerate(SQUIB_KINDS):
        code = "B%04X" % (base + i)
        if driver_wheel:
            # Hyundai extended the warranty of the clock spring (the coil behind the
            # steering wheel) for 2011-2014 Elantra MD/UD over exactly these codes.
            causes_en = [("high", "Clock spring behind the steering wheel (warranty extension on 2011-2014 Elantra)"),
                         ("medium", "Airbag connector"), ("low", "Airbag module")]
            src = (CLOCKSPRING, SRS_CHART, CLOCKSPRING_KIA)
        else:
            causes_en = [("medium", "Connector (often under the seat or behind trim)"), ("medium", "Wiring"), ("low", "The airbag or pretensioner itself")]
            src = (SRS_CHART, YCN)
        srs(code, f"{name_en}: {k_en}",
            f"Firing circuit of the {name_en.lower()}. {d_en}",
            causes_en, src=src)
srs("B1395", "Airbag firing circuits cross-connected",
    "Two airbag firing circuits are electrically connected to each other.",
    [("high", "Harness damage or a wrongly mated connector")])
for code, side_en, kind in (("B1400", "driver", "defect"), ("B1409", "driver", "comm"),
                            ("B1403", "passenger", "defect"), ("B1410", "passenger", "comm")):
    srs(code, f"Side impact sensor ({side_en} side): " + ("sensor fault" if kind == "defect" else "communication fault"),
        f"The side crash sensor on the {side_en} side " + ("reports an internal fault." if kind == "defect" else "doesn't communicate correctly with the airbag unit."),
        [("medium", "Sensor"), ("medium", "Wiring or connector in the door pillar")])
for code, seat_en, kind_en in (
        ("B1511", "Driver", "open or short to battery"),
        ("B1512", "Driver", "short to ground"),
        ("B1515", "Driver", "switch fault"),
        ("B1513", "Passenger", "open or short to battery"),
        ("B1514", "Passenger", "short to ground"),
        ("B1516", "Passenger", "switch fault")):
    srs(code, f"{seat_en} seat-belt buckle switch: {kind_en}",
        "The airbag unit uses the buckle switch to know whether the seat belt is fastened.",
        [("high", "Buckle switch or the connector under the seat")])
srs("B1620", "Airbag control unit internal fault",
    "The airbag control unit found a fault in itself and must be replaced.",
    [("high", "Airbag control unit")])
for code, en_t, d_en in (
        ("B1650", "Frontal crash recorded (stage 1 deployed)",
         "The airbag unit recorded a frontal crash in which the first stage deployed."),
        ("B1670", "Frontal crash recorded (both stages deployed)",
         "The airbag unit recorded a frontal crash in which both stages deployed."),
        ("B1651", "Side crash recorded (driver side)",
         "The airbag unit recorded a side crash on the driver side."),
        ("B1652", "Side crash recorded (passenger side)",
         "The airbag unit recorded a side crash on the passenger side.")):
    srs(code, en_t, d_en + " Crash data cannot be cleared: the unit must be replaced, together with every deployed part. On a used car, this tells you it has been in a crash.",
        [("high", "A crash took place")])
srs("B1763", "Passenger occupant detection unit fault",
    "The unit that detects whether someone sits in the passenger seat (to switch the passenger airbag on or off) reports a fault. Not every model has it.",
    [("medium", "Occupant detection unit or its wiring")], src=(OCS_TSB,))
srs("B1764", "Passenger occupant detection mat fault",
    "The sensor mat in the passenger seat cushion reports a fault. Not every model has it.",
    [("medium", "Seat sensor mat"), ("medium", "Seat wiring")], src=(OCS_TSB,))
srs("B2500", "Airbag warning lamp circuit fault",
    "The circuit of the airbag warning lamp itself is shorted, so the lamp may not be able to warn you.",
    [("medium", "Lamp circuit in the instrument cluster or wiring")])
srs("B2502", "Passenger airbag ON/OFF lamp fault",
    "The lamp that shows whether the passenger airbag is enabled has a circuit fault.",
    [("medium", "Indicator lamp circuit")])

# ============================================================================
# TPMS
# ============================================================================
# C1121-C1124 (sensor battery low) are left out: their sources could only be read
# through search-engine summaries, which is not enough to cite them.
for i in range(4):
    add("C%04X" % (0x1312 + i), "tpms", "official", [TPMS_TSB],
        dict(t=f"Tyre pressure sensor {i + 1}: no radio signal",
             d=f"The TPMS unit stopped receiving tyre-pressure sensor number {i + 1}. Radio interference often sets this code as a history code that clears itself; a sensor that was never learned after a wheel change, or a failed sensor, keeps it active.",
             c=[("medium", "Radio interference (chargers, dash cams, aftermarket electronics)"), ("medium", "Sensor not learned after a wheel or tyre change"), ("medium", "Failed sensor")],
             s=["TPMS warning light after about 25 minutes of driving", "Low-pressure lamp blinks, then stays on (models without a separate TPMS lamp)"]), LAMP)

# ============================================================================
# Body control / smart key
# ============================================================================
add("B1602", "body", "official", [BCM_TSB, YCN, CMH],
    dict(t="Body CAN communication error",
         d="A module on the body CAN network (body computer, smart key, cluster...) reports communication errors. A module that keeps the network awake can drain the battery overnight.",
         c=[("medium", "Body CAN wiring"), ("medium", "A failing module on the body network")], s=["Battery drained after standing", "Odd behaviour of body functions"]))
add("B1603", "body", "official", [BCM_TSB, YCN, "https://www.go-parts.com/garage/obd-b1603"],
    dict(t="Body CAN bus-off",
         d="A module dropped off the body CAN network. On cars with a smart key, a failing smart-key unit can also cause a 'key not detected' no-start.",
         c=[("medium", "Body CAN wiring"), ("medium", "Smart-key unit or another body module")], s=["Battery drain", "Possible no-start on smart-key cars"]))
add("B1978", "body", "two-sources", [CMH, "https://www.tat.net.au/scandata/codes/code-view.php?id=8407"],
    dict(t="Electronic steering lock fault",
         d="On push-button-start cars with an electronic steering column lock, the lock reports a fault or its locked/unlocked feedback doesn't match.",
         c=[("medium", "Steering lock unit"), ("low", "Wiring")], s=["Possible no-start", "Steering stays locked"]))

# ============================================================================
# Automatic climate control (self-diagnosis codes)
# ============================================================================
CLIMATE = [
    ("B1208", "Recirculation door position sensor: open or low"),
    ("B1209", "Recirculation door position sensor: short or high"),
    ("B1233", "In-car temperature sensor: short or low"),
    ("B1234", "In-car temperature sensor: open or high"),
    ("B1237", "Outside temperature sensor: short or low"),
    ("B1238", "Outside temperature sensor: open or high"),
    ("B1241", "Evaporator temperature sensor: short or low"),
    ("B1242", "Evaporator temperature sensor: open or high"),
    ("B1245", "Temperature blend door position sensor (driver): open or low"),
    ("B1246", "Temperature blend door position sensor (driver): short or high"),
    ("B1249", "Air distribution door position sensor (driver): open or low"),
    ("B1250", "Air distribution door position sensor (driver): short or high"),
]
CLIMATE_SRC = [YCN, CMH]
for code, en_t in CLIMATE:
    add(code, "climate", "two-sources", CLIMATE_SRC + (["https://www.go-parts.com/garage/obd-b1241"] if code == "B1241" else []),
        dict(t=en_t, d="The automatic climate control found a fault in one of its sensors or flap position sensors. It keeps working with a substitute value, but temperature or air direction may not follow the settings.",
             c=[("medium", "The sensor or actuator"), ("medium", "Wiring or connector behind the dashboard")], s=["Temperature or airflow doesn't respond as set"]))
for code, en_t in (("B2406", "Temperature blend door motor fault (driver)"),
                   ("B2408", "Recirculation door motor fault"),
                   ("B2409", "Air distribution door motor fault (driver)")):
    add(code, "climate", "two-sources", CLIMATE_SRC,
        dict(t=en_t, d="A flap motor of the climate control doesn't reach the position it was told to. A clicking noise behind the dashboard often points to a broken actuator gear.",
             c=[("high", "Actuator motor or its gears"), ("medium", "Jammed flap or linkage"), ("low", "Wiring")], s=["Clicking behind the dashboard", "Air temperature or direction stuck"]))


# ============================================================================
# Engine: knock sensor detection (KSDS), immobilizer (SMARTRA), battery sensor
# ============================================================================
KSDS = ["https://static.nhtsa.gov/odi/tsbs/2021/MC-10200346-0001.pdf",
        "https://static.nhtsa.gov/odi/tsbs/2020/MC-10172065-0002.pdf",
        "https://static.nhtsa.gov/odi/tsbs/2024/MC-11010507-0001.pdf"]
add("P1326", "engine", "official", KSDS,
    dict(t="Knock Sensor Detection System: possible connecting-rod bearing wear",
         d="Engines with the Knock Sensor Detection System (KSDS) software listen with the knock sensor for the vibration that early "
           "connecting-rod bearing wear makes. When they hear it, the check-engine light flashes and the engine goes into limp mode to "
           "protect itself. Stop driving soon and have a dealer check it: Hyundai/Kia cover this under campaigns and extended warranties "
           "on many Theta, Nu and Gamma GDI engines. Not every 2010-2016 model has KSDS.",
         c=[("high", "Connecting-rod bearing wear"), ("low", "Interference on the knock sensor wiring (checked first by the dealer)")],
         s=["Flashing check-engine light", "Limp mode: engine speed limited to about 2000 rpm", "Possible knocking noise"]),
    ("mil", "limp_mode"), key="P1326@engine")
# Without module context (e.g. a manual lookup) the same text applies.
PACK["P1326"] = dict(PACK["P1326@engine"])

IMMO_EN = ("The immobilizer (SMARTRA) checks the chip in the key before the engine computer allows a start. ")
IMMO = [
    ("P1676", [manual("Hyundai", 2012, "Accent L4-1.6L", "P", "P1676"), "https://www.youcanic.com/hyundai-fault-code-dtc/"],
     "Invalid message from the immobilizer unit",
     "The engine computer received a faulty message from the SMARTRA immobilizer unit.",
     [("medium", "SMARTRA unit"), ("medium", "Wiring or connector between SMARTRA and engine computer")], ["Possible no-start"]),
    ("P1690", [manual("Kia", 2012, "Rio L4-1.6L", "P", "P1690"), "https://www.youcanic.com/hyundai-fault-code-dtc/",
               "https://iaaf.co.uk/news/tecrmi-what-the-fix-hyundai-i30"],
     "No answer from the immobilizer unit",
     "The engine computer gets no response from the SMARTRA immobilizer unit. On i30 FD, a corroded immobilizer connector in the A-pillar is a known cause.",
     [("medium", "SMARTRA unit"), ("medium", "Corroded connector or wiring"), ("low", "Antenna coil circuit")],
     ["Cranks but won't start, often intermittently"]),
    ("P1691", [manual("Kia", 2012, "Rio L4-1.6L", "P", "P1691"), "https://blog.upfix.com/hyundai-factory-dtc-code-definitions"],
     "Immobilizer antenna coil open or shorted",
     "The antenna coil around the ignition lock, which reads the key chip, has an open or short circuit.",
     [("high", "Antenna coil"), ("medium", "Wiring or connector to the SMARTRA unit")], ["No start"]),
    ("P1694", [manual("Hyundai", 2011, "Accent L4-1.6L", "P", "P1694"), "https://blog.upfix.com/hyundai-factory-dtc-code-definitions"],
     "Invalid request from the engine computer to the immobilizer",
     "The communication line between the engine computer and the SMARTRA unit carried an invalid request.",
     [("medium", "Wiring between engine computer and SMARTRA"), ("low", "Engine computer")],
     ["Possible no-start"]),
    ("P1695", [manual("Kia", 2012, "Rio L4-1.6L", "P", "P1695"), "https://www.youcanic.com/hyundai-fault-code-dtc/", "https://obdadvisor.com/codes/code/kia-p1695"],
     "Immobilizer memory in the engine computer inconsistent",
     "The immobilizer data stored in the engine computer (key count, PIN state) doesn't add up. Re-teaching all keys usually fixes it; the computer is replaced only if the code returns.",
     [("high", "Corrupted immobilizer data")], ["No start possible"]),
    ("P1696", [manual("Kia", 2012, "Forte L4-2.4L", "P", "P1696"), "https://www.youcanic.com/hyundai-fault-code-dtc/", "https://www.elektroda.com/rtvforum/topic3204706.html"],
     "Key authentication failed",
     "The key was read but not accepted: it isn't taught to this car, or its transponder is faulty.",
     [("high", "Key not taught to this car"), ("medium", "Faulty key transponder")],
     ["Cranks but won't start, or starts only sometimes"]),
    ("P1699", [manual("Kia", 2012, "Rio L4-1.6L", "P", "P1699"), "https://www.youcanic.com/hyundai-fault-code-dtc/", "https://obdadvisor.com/codes/code/kia-p1699"],
     "Limp-start mode used too often",
     "A new or replaced engine computer allows a limited number of starts before keys are taught. That limit has been reached.",
     [("high", "Engine computer replaced but keys never taught")], ["No start"]),

]
for code, src, t_en, d_en, c_en, s_en in IMMO:
    add(code, "engine", "two-sources", src,
        dict(t=t_en, d=IMMO_EN + d_en + " Applies to cars with an immobilizer.", c=c_en, s=s_en))

add("P1529", "engine", "two-sources", ["https://blog.upfix.com/hyundai-factory-dtc-code-definitions",
                                        manual("Hyundai", 2004, "Tiburon L4-2.0L", "P", "P1529", page="")],
    dict(t="Transmission computer requests the check-engine light",
         d="This code only says that the transmission computer stored a fault and asked the engine computer to light the check-engine lamp. "
           "The real fault is in the transmission computer: read its codes too (All modules). Mostly seen on older Hyundai/Kia.",
         c=[("medium", "Any fault stored in the transmission computer, often a speed sensor")], s=["Depends on the transmission fault: harsh shifts or limp mode"]),
    ("mil",))

AMS_TSB = "https://vehicleservicepros.com/tsbs/article/53093078/kia-no-more-grounds-please-2011-12-28"
for code, t_en, d_en, src2 in (
        ("U1111", "Battery sensor fault",
         "The engine computer found a fault in the battery sensor on the negative battery terminal, which it uses to control the alternator.",
         "https://www.go-parts.com/garage/obd-u1111"),
        ("U1112", "Battery sensor communication fault",
         "The engine computer can't talk to the battery sensor over its single-wire (LIN) link.",
         "https://obdadvisor.com/codes/code/hyundai-u1112")):
    add(code, "engine", "official", [AMS_TSB, src2],
        dict(t=t_en, d=d_en + " An extra ground cable bolted to the negative terminal (for accessories) is a known cause: Kia asks not to add one. Only on cars with a battery sensor.",
             c=[("high", "Extra ground cable on the negative battery terminal"), ("medium", "Battery sensor or its connector"), ("low", "Wiring")],
             s=["Alternator charges wrongly", "Stop-start (ISG) misbehaves"]))

# ============================================================================
# 6-speed automatic (A6): standard codes, with Hyundai/Kia's solenoid names
# ============================================================================
A6_TSB = "https://static.nhtsa.gov/odi/tsbs/2014/SB-10059670-2273.pdf"
A6 = [
    ("P0741", [A6_TSB, "https://www.vehicleservicepros.com/service-repair/underhood/article/21189506/a-little-more-about-the-6-speed-from-korea"],
     "Torque converter clutch: performance or stuck off",
     "The torque converter lock-up (damper) clutch doesn't engage as commanded.",
     "Hyundai advises replacing the transmission if this returns after the basic checks."),
    ("P0743", [A6_TSB, "https://static.nhtsa.gov/odi/tsbs/2024/MC-10253275-0001.pdf"],
     "Torque converter clutch solenoid: electrical fault",
     "The solenoid that controls the converter lock-up clutch has an electrical fault.", ""),
    ("P0748", [A6_TSB, "https://static.nhtsa.gov/odi/tsbs/2014/SB-10059669-2273.pdf"],
     "Line pressure control solenoid (VFS) fault",
     "The variable-force solenoid that sets the transmission's hydraulic line pressure has a fault.", ""),
    ("P0753", [A6_TSB, "https://static.nhtsa.gov/odi/tsbs/2014/SB-10059669-2273.pdf"],
     "Shift solenoid A (UD brake) fault",
     "On Hyundai/Kia 6-speed automatics, solenoid A controls the underdrive (UD) brake.", ""),
    ("P0758", [A6_TSB, "https://static.nhtsa.gov/odi/tsbs/2014/SB-10059669-2273.pdf"],
     "Shift solenoid B (2-6 brake) fault",
     "On Hyundai/Kia 6-speed automatics, solenoid B controls the 2nd/6th gear brake.", ""),
    ("P0763", [A6_TSB, "https://static.nhtsa.gov/odi/tsbs/2014/SB-10059669-2273.pdf"],
     "Shift solenoid C (3-5-R clutch) fault",
     "On Hyundai/Kia 6-speed automatics, solenoid C controls the 3rd/5th/reverse clutch.", ""),
    ("P0768", [A6_TSB, "https://static.nhtsa.gov/odi/tsbs/2014/SB-10059669-2273.pdf"],
     "Shift solenoid D (overdrive clutch) fault",
     "On Hyundai/Kia 6-speed automatics, solenoid D controls the overdrive (OD) clutch.", ""),
    ("P0773", [A6_TSB, "https://static.nhtsa.gov/odi/tsbs/2022/MC-10215602-0001.pdf"],
     "Shift solenoid E (SS-A) fault",
     "On Hyundai/Kia 6-speed automatics, solenoid E is the on/off shift solenoid SS-A.", ""),
    ("P2709", [A6_TSB, "https://static.nhtsa.gov/odi/tsbs/2022/MC-10215602-0001.pdf"],
     "Shift solenoid F (SS-B) fault",
     "On Hyundai/Kia 6-speed automatics, solenoid F is the on/off shift solenoid SS-B.", ""),
]
for code, src, t_en, d_en, extra_en in A6:
    en = dict(t=t_en, d=d_en + " The transmission may go into a fail-safe gear. " + extra_en + " Check the wiring between computer and transmission before the solenoid or valve body.",
              c=[("medium", "The solenoid"), ("medium", "Valve-body internal harness or the external transmission harness"), ("low", "Engine/transmission computer")],
              s=["Check-engine light", "Harsh shifts or stuck in one gear"])
    # Standard SAE codes: the brand text only adds Hyundai/Kia's solenoid names, so it overrides
    # the generic text. The transmission may be run by a separate TCM (7E9) or the engine PCM (7E8).
    for module in ("transmission", "engine"):
        add(code, module, "official", src, en, ("mil",), key=code + "@" + module)
        PACK[code + "@" + module]["override"] = True


def main():
    pack = {
        "brand": "hyundai-kia",
        "label": "Obdaryn's Hyundai/Kia pack",
        "brandName": "Hyundai/Kia",
        "source": {
            "license": "GPL-3.0-or-later (text written for Obdaryn)",
            "note": "Meanings compiled from public Hyundai/Kia documents filed with NHTSA and independent sources; "
                    "each code lists its sources. Verify with a workshop before replacing parts.",
            "scope": "2010-2016 Hyundai/Kia: Elantra MD/UD, i30 GD, Ceed JD, Cerato/Forte",
        },
        "codes": dict(sorted(PACK.items())),
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(pack, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {len(PACK)} codes to {OUT}")


if __name__ == "__main__":
    main()
