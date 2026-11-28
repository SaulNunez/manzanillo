# This Python file uses the following encoding: utf-8
"""The desktop's "header" colours (the titlebar/toolbar colour set of KDE colour schemes).

Qt's palette has no header role, so toolbars painted with ``palette.window`` don't
match the titlebar above them on Plasma. KDE publishes its colour scheme through the
XDG Settings portal (``org.kde.kdeglobals.<group>`` namespaces), which also works
inside the snap and signals changes, so read ``[Colors:Header]`` from there. Where
the portal or the namespace isn't there (GNOME, other desktops) ``available`` stays
false and the QML keeps using the window colour.
"""
from PySide6.QtCore import SLOT, Property, QObject, Signal, Slot
from PySide6.QtDBus import (
    QDBusConnection,
    QDBusMessage,
    QDBusPendingCallWatcher,
    QDBusVariant,
)
from PySide6.QtGui import QColor

PORTAL_SERVICE = "org.freedesktop.portal.Desktop"
PORTAL_PATH = "/org/freedesktop/portal/desktop"
SETTINGS_INTERFACE = "org.freedesktop.portal.Settings"
HEADER_NAMESPACE = "org.kde.kdeglobals.Colors:Header"
BACKGROUND_KEY = "BackgroundNormal"
FOREGROUND_KEY = "ForegroundNormal"
PORTAL_TIMEOUT_MS = 2000


def parse_kde_rgb(value):
    """``"41,44,48"`` (kdeglobals' colour format, optionally with alpha) -> QColor, else None."""
    if isinstance(value, QDBusVariant):
        value = value.variant()
    if not isinstance(value, str):
        return None
    parts = value.split(",")
    if len(parts) not in (3, 4):
        return None
    try:
        channels = [int(part.strip()) for part in parts]
    except ValueError:
        return None
    if any(not 0 <= channel <= 255 for channel in channels):
        return None
    return QColor(*channels)


class HeaderColors(QObject):
    changed = Signal()

    def __init__(self, parent=None, connect_portal=True):
        super().__init__(parent)
        self._colors = {BACKGROUND_KEY: None, FOREGROUND_KEY: None}
        self._watchers = set()
        if connect_portal:
            self._connect_portal()

    @Property(bool, notify=changed)
    def available(self):
        return all(color is not None for color in self._colors.values())

    @Property(QColor, notify=changed)
    def background(self):
        return self._colors[BACKGROUND_KEY] or QColor()

    @Property(QColor, notify=changed)
    def foreground(self):
        return self._colors[FOREGROUND_KEY] or QColor()

    def set_colors(self, background, foreground):
        """Set both colours (QColor or None) and notify; used by the portal handlers and tests."""
        self._colors = {BACKGROUND_KEY: background, FOREGROUND_KEY: foreground}
        self.changed.emit()

    # --- portal ---

    def _connect_portal(self):
        bus = QDBusConnection.sessionBus()
        if not bus.isConnected():
            return
        bus.connect(PORTAL_SERVICE, PORTAL_PATH, SETTINGS_INTERFACE, "SettingChanged",
                    self, SLOT("_on_setting_changed(QString,QString,QDBusVariant)"))
        # Asynchronous, so a missing or slow portal never delays startup.
        for key in (BACKGROUND_KEY, FOREGROUND_KEY):
            message = QDBusMessage.createMethodCall(
                PORTAL_SERVICE, PORTAL_PATH, SETTINGS_INTERFACE, "ReadOne")
            message.setArguments([HEADER_NAMESPACE, key])
            watcher = QDBusPendingCallWatcher(bus.asyncCall(message, PORTAL_TIMEOUT_MS), self)
            watcher.finished.connect(lambda w, key=key: self._on_read_finished(key, w))
            self._watchers.add(watcher)

    def _on_read_finished(self, key, watcher):
        self._watchers.discard(watcher)
        watcher.deleteLater()
        if watcher.isError():
            return
        arguments = watcher.reply().arguments()
        if arguments:
            self._update(key, arguments[0])

    @Slot(str, str, QDBusVariant)
    def _on_setting_changed(self, namespace, key, value):
        if namespace == HEADER_NAMESPACE and key in self._colors:
            self._update(key, value)

    def _update(self, key, value):
        color = parse_kde_rgb(value)
        current = self._colors[key]
        if (color is None) != (current is None) or (color is not None and color != current):
            self._colors[key] = color
            self.changed.emit()
