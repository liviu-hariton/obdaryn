# Obdaryn user guide

How to connect, what to do in the three situations people usually open Obdaryn for (a warning light, the coming inspection, a used car), and what each screen tells you. A shorter version is in the app under **Help** (⌘?). For what each feature asks of the car and the adapter in more depth, see [how Obdaryn talks to the car](CAR_INTERACTION.md).

## Install and open it the first time

1. Download the installer from [obdaryn.eu](https://obdaryn.eu/download/), open it and drag **Obdaryn** to **Applications**. It runs on macOS 14.4 or later, on Apple Silicon and Intel.
2. Open Obdaryn. Because it isn't notarized by Apple yet, macOS says it can't check the app for malicious software. Click **Done**.
3. Open **System Settings → Privacy & Security**. Under Security, next to "Obdaryn was blocked", click **Open Anyway** and confirm with your password. You do this once; after that it opens normally.

## Connect to the car

Obdaryn reads what the car's computers report through an ELM327-compatible Wi-Fi adapter such as the [Vgate iCar Pro Wi-Fi](https://www.vgatemall.com/products-detail/i-14/), the one Obdaryn is developed with. It only reads: it can't change anything in the car.

1. Plug the adapter into the OBD-II socket, under the dashboard on the driver's side.
2. Turn the ignition ON. The engine can stay off; start it only when you want live data from a running engine.
3. Close other OBD apps (Car Scanner, Torque), on the phone too: a Wi-Fi adapter takes one connection at a time.
4. Join the adapter's Wi-Fi (usually "V-LINK", no password). The computer has no internet while it's connected; that's normal.
5. Press **Connect**. The first time, macOS asks to let Obdaryn find devices on the local network: allow it.

No car nearby? Try the **demo car**, or replay a recording: every screen works with both.

## Three common situations

### The check-engine light is on

1. Connect with the ignition ON. The **Overview** shows the light and how many codes are stored, pending or permanent.
2. Open **Trouble codes** and select a code: what it means, likely causes and symptoms, whether it matters for the ITP, and a rough repair cost.
3. Look at the **Freeze frame**: the engine's state at the moment the fault was stored (temperature, speed, load) often narrows down the cause.
4. Other warning lights (ABS, airbag) come from other modules: **All modules** reads them.
5. Fix the cause before you clear anything. Clearing only turns the light off, and it erases the freeze frame; see [what clearing codes really does](#what-clearing-codes-really-does).

### Before the ITP

1. Open **Readiness**. It says whether the car is ready for the emissions check, and which self-tests haven't finished yet.
2. Self-tests reset whenever codes are cleared or the battery is disconnected. If some haven't finished, drive normally for a few days, usually 50–150 km of mixed driving, and check again.
3. **Read test results** shows the numbers behind the self-tests, each next to its limit. A result close to its limit points to a part that's wearing out, before the light comes on.
4. Never clear codes right before an inspection: the car fails the emissions check until the self-tests have run again.

### Checking a used car

1. Ask the seller to let you connect with the ignition ON, then press **Save report…** (⌘S). The report holds everything Obdaryn read. Under **Codes last cleared** it gives the distance, warm-ups and engine hours since the codes were erased, and marks a recent clearing (not every car reports this). Normal after a repair; on a car for sale, ask why.
2. Unfinished self-tests on **Readiness** point the same way: codes cleared, or the battery disconnected, recently.
3. On **Vehicle info**, the monitor counters say how often each emission self-test has finished. Clearing codes doesn't reset them, so low numbers on a high-mileage car hint at a recent reset of the engine computer.
4. Run **All modules** too: airbag and ABS codes don't show on the Trouble codes screen.

## Supported cars

Every car with a standard OBD-II socket works: in the EU, petrol cars from 2001 and diesels from 2004; in the US, every car from 1996. On all of them Obdaryn reads trouble codes, readiness, the freeze frame, self-test results, live data and vehicle info, and clears codes when you ask.

For these brands it knows more, from data that comes with the app. Each one has its manufacturer codes explained, in English and Romanian:

| Brand | All modules | Manufacturer values |
|---|---|---|
| Ford | Brand module list | |
| Hyundai, Kia, Genesis | Brand module list | 50+ Hyundai and Kia models (OBDb) |
| Renault, Dacia, Alpine | Brand module list | |
| Suzuki | Standard addresses; **Search every address** finds the rest | |
| Toyota, Lexus | Brand module list | |
| Volkswagen group (VW, Audi, Škoda, SEAT, Cupra, Porsche) | Brand module list | |

Any other brand gets everything standard, and an all-module scan at the standard OBD-II addresses. Module addresses and manufacturer values come from public and community sources; the ones not yet confirmed on a real car are marked as such. **Help → Supported cars** in the app lists the exact numbers and models of the version you have.

## What to do in which car state

| Car state | What you can do |
|---|---|
| Ignition ON, engine off | Read trouble codes, the freeze frame, readiness and self-test results, vehicle info, and scan all modules. The only state in which codes can be cleared. |
| Engine running, parked | Everything above except clearing, plus meaningful live data: temperatures, fuel trims, charging voltage. |
| Driving | Live data, charts, the trip computer and recording a session. A passenger watches the screen, never the driver. |
| Not connected | Replay or chart recordings, export their data as CSV, and look through saved trips. |

With the ignition ON and the engine off, the car drains its battery. Keep such sessions under 20–30 minutes, or start the engine. Obdaryn shows the battery voltage on the Overview.

## What clearing codes really does

Clearing is the only thing Obdaryn does that changes anything in the car, and only after you confirm with the engine off. It doesn't repair anything:

- The warning light goes off, but comes back if the fault is still there, sometimes after a few drives.
- The freeze frame is erased. Read it, or save a report, first.
- Every readiness monitor resets. The car fails the ITP emissions check until it has been driven enough, usually 50–150 km of mixed driving over a few days. Never clear codes right before an inspection.
- Permanent codes stay. They clear themselves once the car has re-tested the system and found it fixed.

## The screens

In the order of the sidebar; ⌘1 to ⌘9 open the first nine.

- **Overview** (⌘1). The check-engine light, readiness, battery, codes and the main live values at a glance. **Save report…** (⌘S) makes a PDF or web page to share with a buyer or a mechanic.
- **Trouble codes** (⌘2). Codes from the engine and transmission, each explained: what it means, likely causes, whether it matters for the ITP.
- **All modules** (⌘3). Asks ABS, airbag, body and the other modules for their codes, using the module list of your car's brand. **Search every address** finds modules the list doesn't know (about a minute, ignition on).
- **Readiness** (⌘4). Which self-tests have finished since codes were last cleared. **Read test results** shows the self-test results (Mode 06) with their limits: a result close to its limit points to a part that's wearing out.
- **Freeze frame** (⌘5). The sensor values saved when a fault was stored.
- **Live data** (⌘6). Every value the car reports, with its recent history. Pin values to the Overview. On Hyundai and Kia cars, **Hyundai values** (or **Kia values**) lists what the car's modules report beyond the standard: choose the model, then **Find values**. These definitions come from the OBDb community and aren't checked on your car.
- **Charts** (⌘7). Up to six values over time, one chart each on a shared time axis, live or from a recording. Compare two recordings to see a drive before and after a repair. Hover, or focus the charts and use the arrow keys, to read every value at one moment.
- **Trip** (⌘8). Distance, fuel and consumption. On cars without an air-flow sensor, enter the engine size. Calibrate the fuel estimate with two fill-ups, and set a fuel price to see the cost.
- **Vehicle info** (⌘9). The VIN and what it tells, software versions, the modules that answer, and the monitor counters: how often each emission self-test finished. Clearing codes doesn't reset those, so low numbers on a high-mileage car hint at a recent reset.
- **Adapter log**. What the adapter supports, how fast it answers, and every command and answer, for troubleshooting.
- **Help** (⌘?) and **Settings** (⌘,). This guide; language, appearance, units (metric, UK, US), and the update check (off until you turn it on).

### Recording and replaying

Press **Record** in the sidebar while connected, or ⇧⌘R. Obdaryn saves everything the car says to `~/Documents/Obdaryn/Recordings`. On the connect screen, **Replay a recording** (⌘O) plays it back as if the car were there, and **CSV** exports its live data. Charts can show a recording, or compare two. Recordings include the VIN, so check them before sharing.

## Keyboard shortcuts

| Keys | What they do |
|---|---|
| ⌘1 to ⌘9 | Open a screen, in the order of the sidebar |
| ⌘R | Scan the car again |
| ⌘S | Save a report |
| ⇧⌘R | Start or stop recording |
| ⌘O | Replay a recording |
| ⌘, | Settings |
| ⌘? | Help |

The **Car** menu also has **Scan All Modules**, **Read Self-Test Results** and **Clear Trouble Codes…**, which asks for confirmation first.

## When something doesn't work

| Problem | What to do |
|---|---|
| Can't reach the adapter | Check that the computer is on the adapter's Wi-Fi; macOS sometimes jumps back to your usual network. On macOS 15 and later, allow Obdaryn under System Settings → Privacy & Security → Local Network. |
| The adapter refuses | Another app is connected to it, often a phone app. Close it and connect again. |
| The car isn't answering | Turn the ignition ON. If you switched it off, Obdaryn picks up again by itself when it's back on. |
| The connection drops | The adapter may have fallen asleep or the Wi-Fi changed. Obdaryn reconnects by itself; if it gives up, turn the ignition off and on, then press Connect again. |
| A module shows "Not found" | Your model may not have it, or uses another address. Addresses marked "unconfirmed" come from community lists. Try **Search every address**. |
| Live data is slow | Cheap adapters and older cars answer slowly. Pin fewer values to the Overview; pinned and charted values refresh first. |
| A code came back | The fault is still there. Clearing only turns the light off; the cause needs fixing. |

## Words you'll see

| Term | Meaning |
|---|---|
| Check-engine light (MIL) | The engine warning lamp, turned on by the engine computer for faults that affect emissions. |
| Trouble code (DTC) | A five-character code such as P0420: P powertrain, C chassis, B body, U network. |
| Stored, pending, permanent | Stored: confirmed. Pending: seen once, stored if it happens again. Permanent: can't be cleared by a tool, clears itself once fixed. |
| Freeze frame | A snapshot of sensor values taken when a code was stored. |
| Readiness monitors | Self-tests of the emission systems. Incomplete monitors can fail an emissions inspection. |
| Self-test results (Mode 06) | The numbers behind the monitors, each with the limits the car judges it by. |
| ITP | The periodic technical inspection in Romania, which includes an emissions check. |
| VIN | The car's 17-character serial number. |

## Privacy and safety

- Obdaryn sends nothing about you or your car online. It talks to the adapter and, only if you turn on **Check for updates** in Settings, asks obdaryn.eu once a day for the newest version number.
- Recordings and reports stay on your computer and include the VIN. Check them before sharing.
- A safety guard checks every command and refuses anything that could write to, code, reset or flash a module. The only change it allows is clearing trouble codes, after you confirm, with the engine off.
- Code explanations are guidance from public sources. Confirm with a workshop before replacing parts.
