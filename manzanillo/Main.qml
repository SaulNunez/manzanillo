import QtQuick
import QtQuick.Window
import QtQuick.Controls
import QtQuick.Layouts

ApplicationWindow {
    width: 800
    height: 600
    // Smallest size at which every page, toolbar and dialog still fits: toolbars
    // overflow their actions into a menu and dialogs shrink to the window, but
    // below this the content panes themselves stop being usable.
    minimumWidth: 360
    minimumHeight: 480
    visible: true
    title: qsTr("Manzanillo")
    // Window.color is a plain canvas fill, independent of the Controls palette
    // system - it defaults to white and won't follow dark mode on its own,
    // even though individual controls (which read palette.* directly) do.
    // Every Frame/Rectangle in the app that doesn't paint its own opaque
    // background shows this color through, so it has to track the palette too.
    color: palette.window
    // Controls with no explicit size inherit body text from here, so they too
    // follow the system font live (see TypeScale).
    font.pointSize: TypeScale.body

    // Read once here rather than via the LayoutMirroring attached property on Drawer/StackLayout
    // below - LayoutMirroring only attaches to Items and Windows, not Popups (Drawer).
    readonly property bool rtl: Qt.application.layoutDirection === Qt.RightToLeft

    // Below this width there isn't enough room for a permanently-docked 180px sidebar
    // plus a usable content pane (see the responsiveness guidance: minimum layout width
    // 240px, collapse secondary content below it). Below the breakpoint the Drawer
    // becomes a collapsible overlay instead of a persistent sidebar.
    readonly property int narrowBreakpoint: 600
    readonly property bool narrow: width < narrowBreakpoint

    // Exposed so each page's own ToolBar can host the nav-toggle button itself
    // instead of a separate bar - pages are separate files and can't see
    // navDrawer's id directly, but Window.window.<property> works from anywhere.
    property alias drawerOpen: navDrawer.visible

    // On a wide window the user can hide the docked sidebar with the hamburger
    // button; this remembers that choice so widening the window back past the
    // breakpoint doesn't re-open a sidebar they closed.
    property bool navCollapsed: false

    function toggleDrawer() {
        if (!narrow)
            navCollapsed = navDrawer.visible
        navDrawer.visible ? navDrawer.close() : navDrawer.open()
    }

    // Crossing the breakpoint (a window resize) docks/undocks the sidebar at once;
    // only the hamburger button slides it.
    onNarrowChanged: {
        navDrawer.animate = false
        if (narrow) {
            navDrawer.close()
        } else if (!navCollapsed) {
            navDrawer.open()
        }
        navDrawer.animate = true
    }

    LayoutMirroring.enabled: rtl
    LayoutMirroring.childrenInherit: true

    Drawer {
        id: navDrawer
        objectName: "navDrawer"
        width: 180
        height: parent.height
        edge: rtl ? Qt.RightEdge : Qt.LeftEdge
        modal: narrow
        interactive: narrow
        // Docked, the drawer must not claim Esc/outside presses: an open popup with
        // CloseOnEscape blocks every window Shortcut outside it (e.g. Ctrl+F).
        closePolicy: narrow ? (Popup.CloseOnEscape | Popup.CloseOnPressOutside) : Popup.NoAutoClose

        // Slide in/out when the user toggles it, but appear already docked at
        // startup, and never animate with the Reduce motion setting on.
        // (A zero duration rather than a disabled Transition: a disabled one leaves
        // the drawer where it was instead of finishing the open/close.)
        property bool animate: false
        readonly property int slideDuration: animate && !apiClient.reduceMotion ? 200 : 0
        enter: Transition {
            NumberAnimation { property: "position"; to: 1.0; duration: navDrawer.slideDuration; easing.type: Easing.OutCubic }
        }
        exit: Transition {
            NumberAnimation { property: "position"; to: 0.0; duration: navDrawer.slideDuration; easing.type: Easing.OutCubic }
        }

        Component.onCompleted: {
            if (!narrow && !navCollapsed)
                open()
            animate = true
        }

        // Header-coloured strip above the menu, so the header reads as one bar across
        // the whole window under the titlebar. FlatToolBar keeps it as tall as the page toolbars.
        FlatToolBar {
            id: navHeaderStrip
            objectName: "navHeaderStrip"
            anchors.top: parent.top
            anchors.left: parent.left
            anchors.right: parent.right
        }

        ListView {
            id: nav
            objectName: "navList"
            anchors.top: navHeaderStrip.bottom
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.bottom: parent.bottom
            clip: true
            topMargin: 6
            bottomMargin: 6
            spacing: 2
            model: [
                { label: qsTr("Containers"), icon: "package-x-generic" },
                { label: qsTr("Images"), icon: "media-optical" },
                { label: qsTr("Volumes"), icon: "drive-harddisk" },
                { label: qsTr("Settings"), icon: "preferences-system" }
            ]
            currentIndex: 0
            // Rounded "pill" rows inset from the drawer edges: the current section is
            // filled with the accent colour (the style draws its text and icon in
            // highlightedText), hovered/pressed rows get a faint accent tint, and
            // keyboard focus shows a ring.
            delegate: ItemDelegate {
                id: navItem
                objectName: "navItem_" + index
                width: nav.width
                leftInset: 6
                rightInset: 6
                leftPadding: 14
                rightPadding: 14
                text: modelData.label
                icon.name: modelData.icon
                display: AbstractButton.TextBesideIcon
                highlighted: ListView.isCurrentItem
                background: Rectangle {
                    radius: 6
                    color: navItem.highlighted
                        ? navItem.palette.highlight
                        : Qt.alpha(navItem.palette.highlight, navItem.down ? 0.3 : (navItem.hovered ? 0.15 : 0))
                    border.width: navItem.visualFocus ? 2 : 0
                    border.color: navItem.highlighted ? navItem.palette.highlightedText : navItem.palette.highlight
                }
                onClicked: {
                    nav.currentIndex = index
                    // Collapsed/overlay mode: picking a section should close the drawer,
                    // same as any mobile-style navigation drawer. Persistent mode leaves
                    // it open since it never closes there.
                    if (narrow) {
                        navDrawer.close()
                    }
                }
            }
        }
    }

    StackLayout {
        anchors.fill: parent
        // Docked, the content gives up exactly the part of the sidebar that's on
        // screen, so it slides along with the drawer as it opens and closes.
        readonly property real dockedWidth: narrow ? 0 : navDrawer.position * navDrawer.width
        anchors.leftMargin: rtl ? 0 : dockedWidth
        anchors.rightMargin: rtl ? dockedWidth : 0
        currentIndex: nav.currentIndex

        ContainersPage {}
        ImagesPage {}
        VolumesPage {}
        SettingsPage {}
    }
}
