import QtQuick
import QtQuick.Controls

// Quick Start/Stop action for a container row, shown as an icon: Stop while running,
// Start otherwise, and disabled ("Working...") while this container's own action is in
// flight. The text stays set for screen readers and the hover tooltip.
Button {
    id: startStopButton
    required property string containerId
    required property string containerState
    required property bool busy

    readonly property bool running: startStopButton.containerState === "running"

    text: startStopButton.busy
        ? qsTr("Working...")
        : (startStopButton.running ? qsTr("Stop") : qsTr("Start"))
    display: AbstractButton.IconOnly
    icon.name: startStopButton.running ? "media-playback-stop" : "media-playback-start"
    Accessible.name: startStopButton.text
    ToolTip.visible: hovered
    ToolTip.text: startStopButton.text
    enabled: !startStopButton.busy
    onClicked: startStopButton.running
        ? apiClient.stopContainer(startStopButton.containerId)
        : apiClient.startContainer(startStopButton.containerId)
}
