"""Toolbars use the desktop's header colour (KDE's [Colors:Header]), like the titlebar."""
import pytest
from PySide6.QtDBus import QDBusVariant
from PySide6.QtGui import QColor

from header_colors import BACKGROUND_KEY, HEADER_NAMESPACE, HeaderColors, parse_kde_rgb
from qml_helpers import find, find_item, open_detail, settle, show_page

HEADER_BG = QColor(41, 44, 48)
HEADER_FG = QColor(252, 252, 252)


@pytest.mark.parametrize("value, expected", [
    ("41,44,48", QColor(41, 44, 48)),
    (" 1, 2, 3 ", QColor(1, 2, 3)),
    ("1,2,3,128", QColor(1, 2, 3, 128)),
    (QDBusVariant("41,44,48"), QColor(41, 44, 48)),
])
def test_parse_kde_rgb(value, expected):
    assert parse_kde_rgb(value) == expected


@pytest.mark.parametrize("value", ["", "#292c30", "1,2", "1,2,3,4,5", "a,b,c", "1,2,300", None, 7])
def test_parse_kde_rgb_rejects_malformed_values(value):
    assert parse_kde_rgb(value) is None


def test_portal_updates_only_for_header_namespace(qapp):
    colors = HeaderColors(connect_portal=False)
    colors.set_colors(HEADER_BG, HEADER_FG)
    changes = []
    colors.changed.connect(lambda: changes.append(colors.background))

    colors._on_setting_changed("org.kde.kdeglobals.Colors:Window", BACKGROUND_KEY, QDBusVariant("1,2,3"))
    assert changes == []
    colors._on_setting_changed(HEADER_NAMESPACE, BACKGROUND_KEY, QDBusVariant("1,2,3"))
    assert changes == [QColor(1, 2, 3)]
    colors._on_setting_changed(HEADER_NAMESPACE, BACKGROUND_KEY, QDBusVariant("garbage"))
    assert not colors.available


def activate(window, qtbot):
    window.requestActivate()
    qtbot.waitUntil(window.isActive)


def fill(window, toolbar_name):
    return find_item(find(window, toolbar_name), "flatToolBarFill").property("color")


def test_without_header_colours_toolbars_use_the_window_colour(main_window, qtbot):
    window = main_window.window
    activate(window, qtbot)
    expected = window.property("color")  # Main.qml: palette.window
    assert fill(window, "containersPageToolBar") == expected
    assert fill(window, "navHeaderStrip") == expected


def test_toolbar_and_sidebar_strip_use_the_header_colours(main_window, header_colors, qtbot):
    window = main_window.window
    header_colors.set_colors(HEADER_BG, HEADER_FG)
    activate(window, qtbot)
    assert fill(window, "containersPageToolBar") == HEADER_BG
    assert fill(window, "navHeaderStrip") == HEADER_BG
    title = find(window, "pageToolBarTitle")
    assert title.property("color") == HEADER_FG


def test_header_colour_changes_apply_live(main_window, header_colors, qtbot):
    window = main_window.window
    header_colors.set_colors(HEADER_BG, HEADER_FG)
    activate(window, qtbot)
    header_colors.set_colors(QColor(10, 20, 30), HEADER_FG)
    assert fill(window, "containersPageToolBar") == QColor(10, 20, 30)


def test_detail_page_toolbar_uses_the_header_colour(main_window, header_colors, qtbot):
    window = main_window.window
    header_colors.set_colors(HEADER_BG, HEADER_FG)
    stack = open_detail(main_window, qtbot, 2, "volumeStack", "openVolumeDetail", ["data", False])
    settle(stack, qtbot)
    toggle = find(window, "volumeDetailNavToggle")
    toolbar = toggle.parentItem()
    while not toolbar.metaObject().className().startswith("FlatToolBar"):
        toolbar = toolbar.parentItem()
    assert find_item(toolbar, "flatToolBarFill").property("color") == HEADER_BG


@pytest.mark.parametrize("index, toolbar_name", [
    (0, "containersPageToolBar"),
    (1, "imagesPageToolBar"),
    (3, "settingsPageToolBar"),  # no actions
])
def test_sidebar_strip_is_as_tall_as_every_page_toolbar(main_window, qtbot, index, toolbar_name):
    window = main_window.window
    show_page(main_window, qtbot, index)
    strip = find(window, "navHeaderStrip")
    toolbar = find(window, toolbar_name)
    assert strip.height() > 0
    assert strip.height() == toolbar.height()
