// SPDX-License-Identifier: GPL-3.0-or-later
//
// Settings: language, appearance, motion, demo options, about.
import QtQuick
import QtQuick.Controls.Basic as C
import QtQuick.Layouts
import Obdaryn

Item {
    id: page

    C.ScrollView {
        id: scroll
        anchors.fill: parent
        contentWidth: availableWidth

        ColumnLayout {
            width: Math.min(Theme.readingMaxWidth, scroll.availableWidth - 2 * Theme.s6)
            x: (scroll.availableWidth - width) / 2
            spacing: Theme.s6

            PageHeader {
                Layout.fillWidth: true
                Layout.topMargin: Theme.s5
                title: qsTr("Settings")
            }

            component SettingRow: RowLayout {
                property alias label: labelText.text
                property alias description: descText.text
                default property alias control: slot.data
                Layout.fillWidth: true
                spacing: Theme.s5
                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 2
                    Text {
                        id: labelText
                        Layout.fillWidth: true
                        color: Theme.text
                        font.family: Theme.sans
                        font.pixelSize: Theme.fontBody
                        font.weight: Font.Medium
                    }
                    Text {
                        id: descText
                        Layout.fillWidth: true
                        visible: text.length > 0
                        color: Theme.textMuted
                        font.family: Theme.sans
                        font.pixelSize: Theme.fontSmall
                        wrapMode: Text.WordWrap
                    }
                }
                Item {
                    id: slot
                    implicitWidth: children.length ? children[0].implicitWidth : 0
                    implicitHeight: children.length ? children[0].implicitHeight : 0
                }
            }

            ColumnLayout {
                Layout.fillWidth: true
                spacing: Theme.s4
                SectionTitle { text: qsTr("General") }
                SettingRow {
                    label: qsTr("Language")
                    description: qsTr("Switches the whole app, trouble-code explanations included.")
                    // The languages this build ships, each named in its own
                    // language. A few fit side by side like Appearance; past
                    // three, a list keeps the row from growing off the page.
                    Loader {
                        sourceComponent: App.languages.length <= 3 ? languageSegments : languageList
                    }
                    Component {
                        id: languageSegments
                        Segmented {
                            model: App.languages
                            value: App.language
                            onPicked: v => App.setLanguage(v)
                        }
                    }
                    Component {
                        id: languageList
                        Dropdown {
                            implicitWidth: 220
                            implicitHeight: 32 // the height of the segmented rows around it
                            model: App.languages
                            value: App.language
                            Accessible.name: qsTr("Language")
                            onPicked: v => App.setLanguage(v)
                        }
                    }
                }
                SettingRow {
                    label: qsTr("Appearance")
                    description: qsTr("Dark is easier on the eyes in the car at night.")
                    Segmented {
                        model: [{ value: "system", label: qsTr("System") }, { value: "light", label: qsTr("Light") },
                                { value: "dark", label: qsTr("Dark") }]
                        value: Theme.settings.appearance
                        onPicked: v => Theme.settings.appearance = v
                    }
                }
                SettingRow {
                    label: qsTr("Units")
                    description: qsTr("How distances, speeds, temperatures, pressures and fuel are shown. Exports stay metric.")
                    Segmented {
                        model: [{ value: "metric", label: qsTr("Metric") }, { value: "uk", label: qsTr("UK") },
                                { value: "us", label: qsTr("US") }]
                        value: App.units
                        onPicked: v => App.units = v
                    }
                }
                ToggleSwitch {
                    Layout.fillWidth: true
                    text: qsTr("Check for updates")
                    description: qsTr("Once a day, Obdaryn asks obdaryn.eu for the number of the newest version. Nothing about you or your car is sent, and nothing is installed: you download an update yourself.")
                    checked: App.updates.automatic
                    onToggled: App.updates.automatic = checked
                }
                ToggleSwitch {
                    Layout.fillWidth: true
                    text: qsTr("Reduce motion")
                    description: qsTr("Skip the start-up light check and other animations.")
                    checked: Theme.settings.reduceMotion
                    onToggled: Theme.settings.reduceMotion = checked
                }
            }

            ColumnLayout {
                // Not only while Ready: with the ignition off the car doesn't answer,
                // and the switch must stay reachable to turn it back on.
                visible: App.demoMode && App.connectionState !== App.Disconnected
                Layout.fillWidth: true
                spacing: Theme.s4
                SectionTitle { text: qsTr("Demo car") }
                ToggleSwitch {
                    Layout.fillWidth: true
                    text: qsTr("Engine running")
                    description: qsTr("Turn the simulated engine off to try clearing codes. Obdaryn refuses while it runs, as with a real car.")
                    checked: App.demoEngineRunning
                    onToggled: App.demoEngineRunning = checked
                }
                ToggleSwitch {
                    Layout.fillWidth: true
                    text: qsTr("Ignition on")
                    description: qsTr("Turn the ignition off and the car stops answering, as when you switch a real car off. Obdaryn waits and picks up again by itself when it's back on.")
                    checked: App.demoIgnitionOn
                    onToggled: App.demoIgnitionOn = checked
                }
            }

            ColumnLayout {
                Layout.fillWidth: true
                spacing: Theme.s3
                SectionTitle { text: qsTr("About") }
                Text {
                    Layout.fillWidth: true
                    text: qsTr("Obdaryn %1 · free and open-source software under the GNU GPL v3 or later.").arg(App.appVersion)
                    color: Theme.text
                    font.family: Theme.sans
                    font.pixelSize: Theme.fontBody
                    wrapMode: Text.WordWrap
                }
                RowLayout {
                    Layout.fillWidth: true
                    spacing: Theme.s3
                    AppButton {
                        visible: !App.updates.available
                        iconName: "refresh-cw"
                        text: App.updates.checking ? qsTr("Checking…") : qsTr("Check for updates")
                        enabled: !App.updates.checking
                        onClicked: App.updates.check(true)
                    }
                    AppButton {
                        visible: App.updates.available
                        variant: "primary"
                        iconName: "file-down"
                        text: qsTr("Download Obdaryn %1").arg(App.updates.latestVersion)
                        onClicked: Qt.openUrlExternally(App.updates.downloadUrl)
                    }
                    Text {
                        Layout.fillWidth: true
                        visible: App.updates.available
                        text: qsTr("Opens obdaryn.eu. Install it over this one; your settings and recordings stay.")
                        color: Theme.textMuted
                        font.family: Theme.sans
                        font.pixelSize: Theme.fontSmall
                        wrapMode: Text.WordWrap
                    }
                }
                RowLayout {
                    Layout.fillWidth: true
                    spacing: Theme.s3
                    Icon { name: "shield-check"; color: Theme.green; size: 18; Layout.alignment: Qt.AlignTop }
                    Text {
                        Layout.fillWidth: true
                        text: qsTr("Read-only by design. A safety guard checks every command and refuses anything that could write to, code, reset or flash a module in your car. The only change Obdaryn can make is clearing trouble codes, and only after you confirm.")
                        color: Theme.textMuted
                        font.family: Theme.sans
                        font.pixelSize: Theme.fontBody
                        lineHeight: 1.3
                        wrapMode: Text.WordWrap
                    }
                }
                Text {
                    Layout.fillWidth: true
                    text: qsTr("Trouble-code descriptions: %1 codes from %2.").arg(App.dtcDatabaseSize).arg(App.dtcAttribution)
                    color: Theme.textFaint
                    font.family: Theme.sans
                    font.pixelSize: Theme.fontSmall
                    wrapMode: Text.WordWrap
                }
                Text {
                    Layout.fillWidth: true
                    text: qsTr("Fonts: Inter and JetBrains Mono (SIL Open Font License). Icons: Lucide (ISC).")
                    color: Theme.textFaint
                    font.family: Theme.sans
                    font.pixelSize: Theme.fontSmall
                    wrapMode: Text.WordWrap
                }
            }
            Item { Layout.preferredHeight: Theme.s6 }
        }
    }
}
