// SPDX-License-Identifier: GPL-3.0-or-later
//
// Help: how to connect, the three situations people open Obdaryn for (a
// warning light, the coming ITP, a used car), supported cars, what to do in
// which car state, what clearing really does, the screens, keyboard shortcuts,
// troubleshooting, words, privacy and safety. It follows docs/USER_GUIDE.md
// (the website's guide), minus installing; change the two together.
//
// A reading page. In a wide window an "On this page" rail stays on the left
// and follows the reading position; in a narrow one the same links sit under
// the title. Prose and label rows share one measure, so the right edge is even.
import QtQuick
import QtQuick.Controls.Basic as C
import QtQuick.Layouts
import Obdaryn

Item {
    id: page
    objectName: "helpPage"
    signal openPage(int p)

    // ---- Measures ------------------------------------------------------------
    readonly property int measure: 620          // prose and rows: about 80 characters
    readonly property int railWidth: 200
    readonly property int railGap: Theme.s6
    /// The rail needs room for itself plus the full measure, with gutters.
    readonly property bool wide: width >= railWidth + railGap + measure + 2 * Theme.s7
    readonly property int columnWidth: Math.min(measure, width - 2 * Theme.s6)
    readonly property int groupWidth: wide ? railWidth + railGap + columnWidth : columnWidth
    readonly property real groupX: Math.max(Theme.s6, (width - groupWidth) / 2)
    readonly property real columnX: wide ? groupX + railWidth + railGap : groupX

    readonly property var sections: [start, situations, supported, states, clearing, screens, shortcuts, trouble, words, safety]
    /// Sections by name, for the menu bar ("Supported Cars" opens "supported"),
    /// so adding a section never sends a menu item to the wrong place.
    readonly property var sectionNames: ["start", "situations", "supported", "states", "clearing", "screens",
                                         "shortcuts", "trouble", "words", "safety"]

    // ---- Keyboard shortcuts, as this system writes them ------------------------
    // Disabled Shortcuts that never fire: they only turn a key sequence into the
    // platform's own text ("⌘S" on macOS, "Ctrl+S" elsewhere), so Help always
    // names the keys the menus and Main.qml really use.
    readonly property bool mac: Qt.platform.os === "osx"
    Shortcut { id: keyScreen; sequence: "Ctrl+1"; enabled: false }
    Shortcut { id: keyScan; sequence: StandardKey.Refresh; enabled: false }
    Shortcut { id: keySave; sequence: StandardKey.Save; enabled: false }
    Shortcut { id: keyRecord; sequence: "Ctrl+Shift+R"; enabled: false }
    Shortcut { id: keyReplay; sequence: StandardKey.Open; enabled: false }
    Shortcut { id: keySettings; sequence: StandardKey.Preferences; enabled: false }
    Shortcut { id: keyHelp; sequence: StandardKey.HelpContents; enabled: false }
    /// ⌘1 … ⌘9 open the sidebar's first nine screens.
    function screenKey(n) { return keyScreen.nativeText.slice(0, -1) + n }
    /// The section being read: the last one whose heading has reached the top area.
    property int current: 0
    function updateCurrent() {
        if (jump.running)
            return // a jump decides when it lands
        const y = scroll.contentItem.contentY + Theme.s7 * 2
        let index = 0
        for (let i = 0; i < sections.length; ++i) {
            if (sections[i].y <= y)
                index = i
        }
        // At the very end, the last section is the one on screen even if it's short.
        if (scroll.contentItem.contentY >= content.height - scroll.height - 2)
            index = sections.length - 1
        current = index
    }

    // ---- Building blocks, so the content below reads like the text it is -----
    component Para: Text {
        Layout.fillWidth: true
        color: Theme.text
        font.family: Theme.sans
        font.pixelSize: Theme.fontBody
        lineHeight: 1.4
        wrapMode: Text.WordWrap
    }
    component Bullets: ColumnLayout {
        id: bullets
        property var items: []
        Layout.fillWidth: true
        spacing: Theme.s2
        Repeater {
            model: bullets.items
            delegate: RowLayout {
                required property string modelData
                Layout.fillWidth: true
                spacing: Theme.s3
                Rectangle { Layout.alignment: Qt.AlignTop; Layout.topMargin: 8; Layout.leftMargin: 2; width: 4; height: 4; radius: 2; color: Theme.textMuted }
                Para { text: modelData }
            }
        }
    }
    /// Numbered steps: the order matters (plug in, ignition, Wi-Fi, connect; read, then clear).
    component Steps: ColumnLayout {
        id: steps
        property var items: []
        Layout.fillWidth: true
        spacing: Theme.s2
        Repeater {
            model: steps.items
            delegate: RowLayout {
                required property string modelData
                required property int index
                Layout.fillWidth: true
                spacing: Theme.s3
                Text {
                    Layout.alignment: Qt.AlignTop
                    Layout.preferredWidth: 14
                    text: index + 1
                    color: Theme.textMuted
                    font.family: Theme.sans
                    font.pixelSize: Theme.fontBody
                    font.weight: Font.DemiBold
                    font.features: { "tnum": 1 }
                    horizontalAlignment: Text.AlignRight
                    lineHeight: 1.4
                }
                Para { text: modelData }
            }
        }
    }
    /// Label on the left, explanation on the right, hairline between rows. An
    /// optional hint sits under the label (a screen's keyboard shortcut).
    component Rows: ColumnLayout {
        id: rows
        property var items: []    // [{ label, text, hint? }]
        property int labelWidth: 170
        Layout.fillWidth: true
        spacing: 0
        Repeater {
            model: rows.items
            delegate: ColumnLayout {
                required property var modelData
                required property int index
                Layout.fillWidth: true
                spacing: 0
                Rectangle { visible: index > 0; Layout.fillWidth: true; implicitHeight: 1; color: Theme.hairline }
                RowLayout {
                    Layout.fillWidth: true
                    Layout.topMargin: Theme.s3
                    Layout.bottomMargin: Theme.s3
                    spacing: Theme.s4
                    ColumnLayout {
                        // Fixed width, so every row's explanation starts at the same x
                        // (a long explanation would otherwise squeeze the label).
                        Layout.minimumWidth: rows.labelWidth
                        Layout.preferredWidth: rows.labelWidth
                        Layout.maximumWidth: rows.labelWidth
                        Layout.alignment: Qt.AlignTop
                        spacing: 0
                        Text {
                            Layout.fillWidth: true
                            text: modelData.label
                            color: Theme.text
                            font.family: Theme.sans
                            font.pixelSize: Theme.fontBody
                            font.weight: Font.DemiBold
                            font.features: { "tnum": 1 }
                            lineHeight: 1.4
                            wrapMode: Text.WordWrap
                        }
                        Text {
                            visible: !!modelData.hint
                            text: modelData.hint || ""
                            color: Theme.textFaint
                            font.family: Theme.sans
                            font.pixelSize: Theme.fontSmall
                            font.features: { "tnum": 1 }
                        }
                    }
                    Para { text: modelData.text; color: Theme.textMuted }
                }
            }
        }
    }
    /// Brand on the left; on the right, one line per thing Obdaryn knows for it,
    /// each starting with its name in the text colour. Built from App.supportedCars.
    component BrandRows: ColumnLayout {
        id: brandRows
        property var items: []    // [{ brand, lines: [{ label, text }] }]
        Layout.fillWidth: true
        spacing: 0
        function esc(t) { return String(t).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;") }
        Repeater {
            model: brandRows.items
            delegate: ColumnLayout {
                id: brandRow
                required property var modelData
                required property int index
                Layout.fillWidth: true
                spacing: 0
                Rectangle { visible: brandRow.index > 0; Layout.fillWidth: true; implicitHeight: 1; color: Theme.hairline }
                RowLayout {
                    Layout.fillWidth: true
                    Layout.topMargin: Theme.s3
                    Layout.bottomMargin: Theme.s3
                    spacing: Theme.s4
                    Text {
                        Layout.preferredWidth: 170
                        Layout.maximumWidth: 170
                        Layout.alignment: Qt.AlignTop
                        text: brandRow.modelData.brand
                        textFormat: Text.PlainText
                        color: Theme.text
                        font.family: Theme.sans
                        font.pixelSize: Theme.fontBody
                        font.weight: Font.DemiBold
                        lineHeight: 1.4
                        wrapMode: Text.WordWrap
                    }
                    ColumnLayout {
                        Layout.fillWidth: true
                        spacing: Theme.s2
                        Repeater {
                            model: brandRow.modelData.lines
                            delegate: Para {
                                required property var modelData
                                textFormat: Text.StyledText
                                color: Theme.textMuted
                                text: "<font color=\"" + Theme.text + "\">" + brandRows.esc(modelData.label) + "</font> · "
                                      + brandRows.esc(modelData.text)
                            }
                        }
                    }
                }
            }
        }
    }
    component Section: ColumnLayout {
        property alias title: heading.text
        Layout.fillWidth: true
        Layout.topMargin: Theme.s7 // generous above, tight below: the heading belongs to what follows
        spacing: Theme.s3
        Text {
            id: heading
            Layout.fillWidth: true
            Layout.bottomMargin: 2
            color: Theme.text
            font.family: Theme.sans
            font.pixelSize: Theme.fontSection
            font.weight: Font.DemiBold
            font.letterSpacing: -0.2
            wrapMode: Text.WordWrap
            Accessible.role: Accessible.Heading
        }
    }
    /// A heading inside a section ("The check-engine light is on"): one step
    /// down from the section title, with room above it.
    component Subheading: Text {
        Layout.fillWidth: true
        Layout.topMargin: Theme.s3
        color: Theme.text
        font.family: Theme.sans
        font.pixelSize: Theme.fontEmphasis
        font.weight: Font.DemiBold
        wrapMode: Text.WordWrap
        Accessible.role: Accessible.Heading
    }

    /// One "On this page" entry: the rail and the narrow link row share it.
    component TocItem: C.AbstractButton {
        id: toc
        property bool current: false
        property bool fill: true
        implicitHeight: Math.max(30, label.implicitHeight + 10)
        implicitWidth: label.implicitWidth + 20
        hoverEnabled: true
        focusPolicy: Qt.StrongFocus
        Accessible.role: Accessible.Link
        Accessible.name: text
        background: Rectangle {
            radius: Theme.radius
            color: toc.current ? Theme.selected : toc.hovered ? Theme.hover : "transparent"
            Rectangle {
                anchors.fill: parent
                anchors.margins: -2
                radius: Theme.radius + 2
                color: "transparent"
                border.width: 2
                border.color: Theme.blue
                visible: toc.visualFocus
            }
        }
        contentItem: Text {
            id: label
            leftPadding: 10
            rightPadding: 10
            text: toc.text
            color: toc.current || toc.hovered ? Theme.text : Theme.textMuted
            font.family: Theme.sans
            font.pixelSize: Theme.fontBody
            font.weight: toc.current ? Font.DemiBold : Font.Medium
            wrapMode: toc.fill ? Text.WordWrap : Text.NoWrap
            verticalAlignment: Text.AlignVCenter
            lineHeight: 1.2
        }
    }
    component TocLabel: Text {
        text: qsTr("On this page")
        color: Theme.textFaint
        font.family: Theme.sans
        font.pixelSize: Theme.fontSmall
        font.weight: Font.DemiBold
        leftPadding: 10
    }

    // Smooth jumps (none under Reduce motion: Theme.normal is 0 then).
    NumberAnimation {
        id: jump
        property int section: -1 // the one clicked: it stays highlighted even if the page can't scroll that far
        target: scroll.contentItem
        property: "contentY"
        duration: Theme.normal
        easing.type: Easing.OutExpo
        onFinished: if (section >= 0) { page.current = section; section = -1 }
    }
    function jumpTo(item) {
        jump.stop()
        jump.section = sections.indexOf(item)
        jump.to = Math.max(0, Math.min(item.y - Theme.s5, content.height - scroll.height))
        jump.start()
    }
    /// Jumps straight to a section, by index or by name ("supported"): for the
    /// menu bar, screenshots and tests.
    function showSection(which) {
        const index = typeof which === "string" ? sectionNames.indexOf(which) : which
        if (index < 0 || index >= sections.length)
            return
        scroll.contentItem.contentY = Math.max(0, Math.min(sections[index].y - Theme.s5, content.height - scroll.height))
    }

    // ---- The rail (wide windows): stays put while the text scrolls ------------
    ColumnLayout {
        visible: page.wide
        z: 1 // above the scroll view, which covers the whole page and would take the clicks
        x: page.groupX
        y: Theme.s5 + 4
        width: page.railWidth
        spacing: 2
        TocLabel { Layout.bottomMargin: Theme.s1 }
        Repeater {
            model: page.sections
            delegate: TocItem {
                required property var modelData
                required property int index
                Layout.fillWidth: true
                text: modelData.title
                current: index === page.current
                onClicked: page.jumpTo(modelData)
            }
        }
    }

    C.ScrollView {
        id: scroll
        anchors.fill: parent
        contentWidth: availableWidth
        // Keyboard reading: arrows, Page Up / Down, Home / End.
        focus: true
        activeFocusOnTab: true
        Keys.onPressed: e => {
            const f = scroll.contentItem
            const page = scroll.height * 0.9
            const max = Math.max(0, content.height - scroll.height)
            let y = f.contentY
            if (e.key === Qt.Key_Down) y += 40
            else if (e.key === Qt.Key_Up) y -= 40
            else if (e.key === Qt.Key_PageDown || e.key === Qt.Key_Space) y += page
            else if (e.key === Qt.Key_PageUp) y -= page
            else if (e.key === Qt.Key_Home) y = 0
            else if (e.key === Qt.Key_End) y = max
            else return
            f.contentY = Math.max(0, Math.min(max, y))
            e.accepted = true
        }
        Connections {
            target: scroll.contentItem
            function onContentYChanged() { page.updateCurrent() }
        }

        ColumnLayout {
            id: content
            x: page.columnX
            width: page.columnWidth
            spacing: 0

            PageHeader {
                Layout.fillWidth: true
                Layout.topMargin: Theme.s5
                title: qsTr("Help")
                subtitle: qsTr("How to connect, what to do in the three situations people usually open Obdaryn for, and what each screen tells you.")
            }

            // Narrow windows: the same links, under the title.
            ColumnLayout {
                visible: !page.wide
                Layout.fillWidth: true
                Layout.topMargin: Theme.s4
                spacing: Theme.s1
                TocLabel {}
                Flow {
                    Layout.fillWidth: true
                    spacing: 2
                    Repeater {
                        model: page.sections
                        delegate: TocItem {
                            required property var modelData
                            fill: false
                            text: modelData.title
                            onClicked: page.jumpTo(modelData)
                        }
                    }
                }
            }

            Section {
                id: start
                title: qsTr("Connect to the car")
                Para { text: qsTr("Obdaryn reads what the car's computers report through an ELM327-compatible Wi-Fi adapter such as the Vgate iCar Pro. It only reads: it can't change anything in the car.") }
                Steps {
                    items: [
                        qsTr("Plug the adapter into the OBD-II socket, under the dashboard on the driver's side."),
                        qsTr("Turn the ignition ON. The engine can stay off; start it only when you want live data from a running engine."),
                        qsTr("Close other OBD apps (Car Scanner, Torque), on the phone too: a Wi-Fi adapter takes one connection at a time."),
                        qsTr("Join the adapter's Wi-Fi (usually \"V-LINK\", no password). This computer has no internet while it's connected; that's normal."),
                        qsTr("Press Connect. The first time, macOS asks to let Obdaryn find devices on the local network: allow it."),
                    ]
                }
                Para { text: qsTr("No car nearby? Try the demo car, or replay a recording: every screen works with both."); color: Theme.textMuted }
            }

            Section {
                id: situations
                title: qsTr("Three common situations")

                Subheading { text: qsTr("The check-engine light is on") }
                Steps {
                    items: [
                        qsTr("Connect with the ignition ON. The Overview shows the light and how many codes are stored, pending or permanent."),
                        qsTr("Open Trouble codes and select a code: what it means, likely causes and symptoms, whether it matters for the ITP, and a rough repair cost."),
                        qsTr("Look at the Freeze frame: the engine's state at the moment the fault was stored (temperature, speed, load) often narrows down the cause."),
                        qsTr("Other warning lights (ABS, airbag) come from other modules: All modules reads them."),
                        qsTr("Fix the cause before you clear anything. Clearing only turns the light off, and it erases the freeze frame: see What clearing codes really does, below."),
                    ]
                }

                Subheading { text: qsTr("Before the ITP") }
                Steps {
                    items: [
                        qsTr("Open Readiness. It says whether the car is ready for the emissions check, and which self-tests haven't finished yet."),
                        qsTr("Self-tests reset whenever codes are cleared or the battery is disconnected. If some haven't finished, drive normally for a few days, usually 50–150 km of mixed driving, and check again."),
                        qsTr("Read test results shows the numbers behind the self-tests, each next to its limit. A result close to its limit points to a part that's wearing out, before the light comes on."),
                        qsTr("Never clear codes right before an inspection: the car fails the emissions check until the self-tests have run again."),
                    ]
                }

                Subheading { text: qsTr("Checking a used car") }
                Steps {
                    items: [
                        //: %1 is the keyboard shortcut for Save report…, e.g. ⌘S
                        qsTr("Ask the seller to let you connect with the ignition ON, then choose Save report… (%1). The report holds everything Obdaryn read. Under Codes last cleared it gives the distance, warm-ups and engine hours since the codes were erased, and marks a recent clearing (not every car reports this). Normal after a repair; on a car for sale, ask why.").arg(keySave.nativeText),
                        qsTr("Unfinished self-tests on Readiness point the same way: codes cleared, or the battery disconnected, recently."),
                        qsTr("On Vehicle info, the monitor counters say how often each emission self-test has finished. Clearing codes doesn't reset them, so low numbers on a high-mileage car hint at a recent reset of the engine computer."),
                        qsTr("Run All modules too: airbag and ABS codes don't show on the Trouble codes screen."),
                    ]
                }
            }

            Section {
                id: supported
                title: qsTr("Supported cars")
                Para { text: qsTr("Every car with a standard OBD-II socket works: in the EU, petrol cars from 2001 and diesels from 2004; in the US, every car from 1996. On all of them Obdaryn reads trouble codes, readiness, the freeze frame, self-test results, live data and vehicle info, and clears codes when you ask.") }
                Para { text: qsTr("For these brands it knows more, from data that comes with the app:") }
                BrandRows { items: App.supportedCars }
                Para {
                    text: qsTr("Any other brand gets everything standard, and an all-module scan at the standard OBD-II addresses. Module addresses and manufacturer values come from public and community sources; the ones not yet confirmed on a real car are marked as such where they appear.")
                    color: Theme.textMuted
                }
            }

            Section {
                id: states
                title: qsTr("What to do in which car state")
                Rows {
                    items: [
                        { label: qsTr("Ignition ON, engine off"), text: qsTr("Read trouble codes, the freeze frame, readiness and self-test results, vehicle info, and scan all modules. The only state in which codes can be cleared.") },
                        { label: qsTr("Engine running, parked"), text: qsTr("Everything above except clearing, plus meaningful live data: temperatures, fuel trims, charging voltage.") },
                        { label: qsTr("Driving"), text: qsTr("Live data, charts, the trip computer and recording a session. A passenger watches the screen, never the driver.") },
                        { label: qsTr("Not connected"), text: qsTr("Replay or chart recordings, export their data as CSV, and look through saved trips.") },
                    ]
                }
                Para { text: qsTr("With the ignition ON and the engine off, the car drains its battery. Keep such sessions under 20–30 minutes, or start the engine. Obdaryn shows the battery voltage on the Overview."); color: Theme.textMuted }
            }

            Section {
                id: clearing
                title: qsTr("What clearing codes really does")
                Para { text: qsTr("Clearing is the only thing Obdaryn does that changes anything in the car, and only after you confirm with the engine off. It doesn't repair anything:") }
                Bullets {
                    items: [
                        qsTr("The warning light goes off, but comes back if the fault is still there, sometimes after a few drives."),
                        qsTr("The freeze frame is erased. Read it, or save a report, first."),
                        qsTr("Every readiness monitor resets. The car fails the ITP emissions check until it has been driven enough, usually 50–150 km of mixed driving over a few days. Never clear codes right before an inspection."),
                        qsTr("Permanent codes stay. They clear themselves once the car has re-tested the system and found it fixed."),
                    ]
                }
            }

            Section {
                id: screens
                title: qsTr("The screens")
                // In the order of the sidebar; the first nine have a shortcut each.
                Rows {
                    items: [
                        { label: qsTr("Overview"), hint: page.screenKey(1), text: qsTr("The check-engine light, readiness, battery, codes and the main live values at a glance. Save report… makes a PDF or web page to share with a buyer or a mechanic.") },
                        { label: qsTr("Trouble codes"), hint: page.screenKey(2), text: qsTr("Codes from the engine and transmission, each explained: what it means, likely causes, whether it matters for the ITP.") },
                        { label: qsTr("All modules"), hint: page.screenKey(3), text: qsTr("Asks ABS, airbag, body and the other modules for their codes, using the module list of your car's brand. Search every address finds modules the list doesn't know (about a minute, ignition on).") },
                        { label: qsTr("Readiness"), hint: page.screenKey(4), text: qsTr("Which self-tests have finished since codes were last cleared. Read test results shows the self-test results (Mode 06) with their limits: a result close to its limit points to a part that's wearing out.") },
                        { label: qsTr("Freeze frame"), hint: page.screenKey(5), text: qsTr("The sensor values saved when a fault was stored.") },
                        { label: qsTr("Live data"), hint: page.screenKey(6), text: qsTr("Every value the car reports, with its recent history. Pin values to the Overview. On Hyundai and Kia cars, Hyundai values (or Kia values) lists what the car's modules report beyond the standard: choose the model, then Find values. These definitions come from the OBDb community and aren't checked on your car.") },
                        { label: qsTr("Charts"), hint: page.screenKey(7), text: qsTr("Up to six values over time, one chart each on a shared time axis, live or from a recording. Compare two recordings to see a drive before and after a repair. Hover, or focus the charts and use the arrow keys, to read every value at one moment.") },
                        { label: qsTr("Trip"), hint: page.screenKey(8), text: qsTr("Distance, fuel and consumption. On cars without an air-flow sensor, enter the engine size. Calibrate the fuel estimate with two fill-ups, and set a fuel price to see the cost.") },
                        { label: qsTr("Vehicle info"), hint: page.screenKey(9), text: qsTr("The VIN and what it tells, software versions, the modules that answer, and the monitor counters: how often each emission self-test finished. Clearing codes doesn't reset those, so low numbers on a high-mileage car hint at a recent reset.") },
                        { label: qsTr("Adapter log"), text: qsTr("What the adapter supports, how fast it answers, and every command and answer, for troubleshooting.") },
                        { label: qsTr("Help, Settings"), text: qsTr("This page; language, appearance, units (metric, UK, US), and the update check (off until you turn it on).") },
                    ]
                }

                Subheading { text: qsTr("Recording and replaying") }
                Para { text: qsTr("Press Record in the sidebar while connected. Obdaryn saves everything the car says to ~/Documents/Obdaryn/Recordings. On the connect screen, Replay a recording plays it back as if the car were there, and CSV exports its live data. Charts can show a recording, or compare two. Recordings include the VIN, so check them before sharing.") }
            }

            Section {
                id: shortcuts
                title: qsTr("Keyboard shortcuts")
                Rows {
                    labelWidth: 120
                    // Recording and replay have their shortcut in the macOS menu bar only;
                    // a key this system has no standard for (Settings on Windows) is left out.
                    items: [
                        //: %1 and %2 are keyboard shortcuts, e.g. "⌘1 to ⌘9"
                        { label: qsTr("%1 to %2").arg(page.screenKey(1)).arg(page.screenKey(9)), text: qsTr("Open a screen, in the order of the sidebar") },
                        { label: keyScan.nativeText, text: qsTr("Scan the car again") },
                        { label: keySave.nativeText, text: qsTr("Save a report") },
                        { label: page.mac ? keyRecord.nativeText : "", text: qsTr("Start or stop recording") },
                        { label: page.mac ? keyReplay.nativeText : "", text: qsTr("Replay a recording") },
                        { label: keySettings.nativeText, text: qsTr("Settings") },
                        { label: keyHelp.nativeText, text: qsTr("Help") },
                    ].filter(row => row.label.length > 0)
                }
                Para {
                    visible: page.mac
                    text: qsTr("The Car menu also has Scan All Modules, Read Self-Test Results and Clear Trouble Codes…, which asks for confirmation first.")
                    color: Theme.textMuted
                }
            }

            Section {
                id: trouble
                title: qsTr("When something doesn't work")
                Rows {
                    items: [
                        { label: qsTr("Can't reach the adapter"), text: qsTr("Check that this computer is on the adapter's Wi-Fi; macOS sometimes jumps back to your usual network. On macOS 15 and later, allow Obdaryn under System Settings → Privacy & Security → Local Network.") },
                        { label: qsTr("The adapter refuses"), text: qsTr("Another app is connected to it, often a phone app. Close it and connect again.") },
                        { label: qsTr("The car isn't answering"), text: qsTr("Turn the ignition ON. If you switched it off, Obdaryn picks up again by itself when it's back on.") },
                        { label: qsTr("The connection drops"), text: qsTr("The adapter may have fallen asleep or the Wi-Fi changed. Obdaryn reconnects by itself; if it gives up, turn the ignition off and on, then press Connect again.") },
                        { label: qsTr("A module shows \"Not found\""), text: qsTr("Your model may not have it, or uses another address. Addresses marked \"unconfirmed\" come from community lists. Try Search every address.") },
                        { label: qsTr("Live data is slow"), text: qsTr("Cheap adapters and older cars answer slowly. Pin fewer values to the Overview; pinned and charted values refresh first.") },
                        { label: qsTr("A code came back"), text: qsTr("The fault is still there. Clearing only turns the light off; the cause needs fixing.") },
                    ]
                }
            }

            Section {
                id: words
                title: qsTr("Words you'll see")
                Rows {
                    items: [
                        { label: qsTr("Check-engine light (MIL)"), text: qsTr("The engine warning lamp, turned on by the engine computer for faults that affect emissions.") },
                        { label: qsTr("Trouble code (DTC)"), text: qsTr("A five-character code such as P0420: P powertrain, C chassis, B body, U network.") },
                        { label: qsTr("Stored, pending, permanent"), text: qsTr("Stored: confirmed. Pending: seen once, stored if it happens again. Permanent: can't be cleared by a tool, clears itself once fixed.") },
                        { label: qsTr("Freeze frame"), text: qsTr("A snapshot of sensor values taken when a code was stored.") },
                        { label: qsTr("Readiness monitors"), text: qsTr("Self-tests of the emission systems. Incomplete monitors can fail an emissions inspection.") },
                        { label: qsTr("Self-test results (Mode 06)"), text: qsTr("The numbers behind the monitors, each with the limits the car judges it by.") },
                        { label: qsTr("ITP"), text: qsTr("The periodic technical inspection in Romania, which includes an emissions check.") },
                        { label: qsTr("VIN"), text: qsTr("The car's 17-character serial number.") },
                    ]
                }
            }

            Section {
                id: safety
                title: qsTr("Privacy and safety")
                Bullets {
                    items: [
                        qsTr("Obdaryn sends nothing about you or your car online. It talks to the adapter and, only if you turn on Check for updates in Settings, asks obdaryn.eu once a day for the newest version number."),
                        qsTr("Recordings and reports stay on this computer and include the VIN. Check them before sharing."),
                        qsTr("A safety guard checks every command and refuses anything that could write to, code, reset or flash a module. The only change it allows is clearing trouble codes, after you confirm, with the engine off."),
                        qsTr("Code explanations are guidance from public sources. Confirm with a workshop before replacing parts."),
                    ]
                }
            }

            // ---- About -------------------------------------------------------
            Rectangle { Layout.fillWidth: true; Layout.topMargin: Theme.s7; implicitHeight: 1; color: Theme.hairline }
            Para {
                id: about
                Layout.topMargin: Theme.s4
                Layout.bottomMargin: Theme.s7
                readonly property string url: "https://github.com/liviu-hariton/obdaryn"
                //: %1 = version, %2 = a link to the project page
                text: qsTr("Obdaryn %1 is free and open-source software (GPL-3.0). Source code and the full guide: %2")
                      .arg(App.appVersion)
                      .arg("<a href=\"" + url + "\">github.com/liviu-hariton/obdaryn</a>")
                textFormat: Text.StyledText
                color: Theme.textMuted
                font.pixelSize: Theme.fontSmall
                linkColor: Theme.blue
                onLinkActivated: link => Qt.openUrlExternally(link)
                HoverHandler { cursorShape: about.hoveredLink.length ? Qt.PointingHandCursor : Qt.ArrowCursor }
            }
        }
    }
}
