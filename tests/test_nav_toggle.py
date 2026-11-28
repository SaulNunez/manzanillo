"""The hamburger button hides/shows the navigation sidebar at every window width."""
import pytest
from PySide6.QtCore import QPointF, Qt

from qml_helpers import accessible_name, find, open_detail, qml_eval, settle, show_page

TOOLBARS = [
    (0, "containersPageToolBar"),
    (1, "imagesPageToolBar"),
    (2, "volumesPageToolBar"),
    (3, "settingsPageToolBar"),
]


def click(window, qtbot, item):
    center = item.mapToScene(QPointF(item.width() / 2, item.height() / 2)).toPoint()
    qtbot.mouseClick(window, Qt.LeftButton, pos=center)


def drawer_settled(drawer, open_):
    return drawer.property("visible") == open_ and drawer.property("position") == (1.0 if open_ else 0.0)


def page_left(toolbar):
    return toolbar.mapToScene(QPointF(0, 0)).x()


@pytest.mark.parametrize("index, toolbar_name", TOOLBARS)
def test_every_page_has_an_icon_only_nav_toggle_on_a_wide_window(main_window, qtbot, index, toolbar_name):
    window = main_window.window
    window.setWidth(1000)
    show_page(main_window, qtbot, index)
    toggle = find(window, toolbar_name + "NavToggle")
    assert toggle.isVisible()
    assert qml_eval(toggle, "display === AbstractButton.IconOnly")
    assert qml_eval(toggle, "icon.name") == "open-menu-symbolic"
    assert accessible_name(toggle) == "Hide navigation"


def test_toggle_hides_the_docked_sidebar_and_content_takes_the_full_width(main_window, qtbot):
    window = main_window.window
    window.setWidth(1000)
    drawer = find(window, "navDrawer")
    toolbar = find(window, "containersPageToolBar")
    toggle = find(window, "containersPageToolBarNavToggle")
    assert page_left(toolbar) == drawer.property("width")

    click(window, qtbot, toggle)
    qtbot.waitUntil(lambda: drawer_settled(drawer, False))
    assert page_left(toolbar) == 0
    assert accessible_name(toggle) == "Show navigation"

    click(window, qtbot, toggle)
    qtbot.waitUntil(lambda: drawer_settled(drawer, True))
    assert page_left(toolbar) == drawer.property("width")
    assert accessible_name(toggle) == "Hide navigation"


def test_a_hidden_sidebar_stays_hidden_after_narrowing_and_widening(main_window, qtbot):
    window = main_window.window
    window.setWidth(1000)
    drawer = find(window, "navDrawer")
    click(window, qtbot, find(window, "containersPageToolBarNavToggle"))
    qtbot.waitUntil(lambda: drawer_settled(drawer, False))

    window.setWidth(window.minimumWidth())
    qtbot.wait(20)
    window.setWidth(1000)
    qtbot.wait(20)
    assert drawer_settled(drawer, False)


def test_widening_past_the_breakpoint_docks_the_sidebar_at_once(main_window, qtbot):
    window = main_window.window
    drawer = find(window, "navDrawer")
    window.setWidth(window.minimumWidth())
    qtbot.wait(1)
    assert drawer_settled(drawer, False)
    window.setWidth(1000)
    qtbot.wait(1)
    assert drawer_settled(drawer, True)


def test_reduce_motion_toggles_the_sidebar_without_sliding(main_window, qtbot):
    window = main_window.window
    main_window.fake.set("reduceMotion", True)
    drawer = find(window, "navDrawer")
    click(window, qtbot, find(window, "containersPageToolBarNavToggle"))
    qtbot.wait(1)
    assert drawer_settled(drawer, False)


def test_sidebar_is_docked_immediately_at_startup(main_window):
    assert drawer_settled(find(main_window.window, "navDrawer"), True)


DETAIL_PAGES = [
    (0, "containerStack", "openContainerDetail", ["abc123"], "containerDetailNavToggle"),
    (1, "imageStack", "openImageDetail", ["sha256:abc", "nginx:latest", False], "imageDetailNavToggle"),
    (2, "volumeStack", "openVolumeDetail", ["data", False], "volumeDetailNavToggle"),
]


@pytest.mark.parametrize("nav_index, stack_name, open_function, args, toggle_name", DETAIL_PAGES,
                         ids=["container", "image", "volume"])
def test_detail_pages_also_have_the_nav_toggle(main_window, qtbot, nav_index, stack_name, open_function,
                                               args, toggle_name):
    settle(open_detail(main_window, qtbot, nav_index, stack_name, open_function, args), qtbot)
    drawer = find(main_window.window, "navDrawer")
    toggle = find(main_window.window, toggle_name)
    assert toggle.isVisible()
    click(main_window.window, qtbot, toggle)
    qtbot.waitUntil(lambda: drawer_settled(drawer, False))
