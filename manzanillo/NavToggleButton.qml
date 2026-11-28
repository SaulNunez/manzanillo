import QtQuick
import QtQuick.Window
import QtQuick.Controls

// Hamburger button that shows/hides the navigation sidebar, at every window width:
// on a wide window it docks/undocks the sidebar, on a narrow one it opens the overlay.
// Pages are separate files and can't see the drawer's id, so it goes through the
// window's toggleDrawer()/drawerOpen (see Main.qml).
ToolButton {
    id: navToggleButton

    readonly property bool drawerOpen: Window.window ? Window.window.drawerOpen : false

    text: navToggleButton.drawerOpen ? qsTr("Hide navigation") : qsTr("Show navigation")
    display: AbstractButton.IconOnly
    icon.name: "open-menu-symbolic"
    Accessible.name: navToggleButton.text
    ToolTip.visible: hovered
    ToolTip.text: navToggleButton.text
    onClicked: Window.window.toggleDrawer()
}
