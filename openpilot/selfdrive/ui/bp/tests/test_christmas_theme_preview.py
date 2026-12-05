"""Menu-only Christmas preference: persistence without changing the active theme."""

import time
from unittest import mock

import pyray as rl

from openpilot.common.params import Params, ParamKeyFlag, ParamKeyType
from openpilot.common.test import OpenpilotTestCase
from openpilot.selfdrive.ui.bp.tests.test_ui_classes import sized_texture
from openpilot.system.ui.lib.application import gui_app, MousePos

KEY = "BPChristmasThemePreview"


class TestChristmasThemePreview(OpenpilotTestCase):
  def setUp(self):
    from openpilot.selfdrive.ui.ui_state import ui_state

    for patch in (
      mock.patch.object(gui_app, "font", return_value=rl.Font()),
      mock.patch.object(gui_app, "texture", side_effect=sized_texture),
      mock.patch.object(ui_state, "params", Params()),
      mock.patch.object(ui_state, "add_offroad_transition_callback"),
      mock.patch("openpilot.selfdrive.ui.bp.layouts.settings.bluepilot.WifiManager"),
    ):
      patch.start()
      self.addCleanup(patch.stop)

  def test_default_and_storage_flags(self):
    params = Params()
    self.assertFalse(params.get(KEY, return_default=True))
    self.assertEqual(params.get_type(KEY), ParamKeyType.BOOL)
    params.put_bool(KEY, True, block=True)
    params.clear_all(ParamKeyFlag.CLEAR_ON_MANAGER_START | ParamKeyFlag.CLEAR_ON_ONROAD_TRANSITION | ParamKeyFlag.CLEAR_ON_OFFROAD_TRANSITION)
    self.assertTrue(params.get_bool(KEY))
    for flag in (ParamKeyFlag.PERSISTENT, ParamKeyFlag.BACKUP):
      params.put_bool(KEY, True, block=True)
      params.clear_all(flag)
      self.assertIsNone(params.get(KEY))

  def _check_menu(self, factory, control_for, state_for):
    params = Params()
    params.put("BPThemePack", "halloween_week", block=True)
    params.put_bool("BPThemeAutoSeasonal", False, block=True)
    page = factory()
    for expected in (True, False):
      control_for(page)._handle_mouse_release(MousePos(0, 0))
      deadline = time.monotonic() + 1
      while params.get_bool(KEY) != expected and time.monotonic() < deadline:
        time.sleep(0.01)
      self.assertEqual(params.get_bool(KEY), expected)
      page = factory()
      self.assertEqual(state_for(page), expected)
      self.assertEqual(params.get("BPThemePack"), "halloween_week")
      self.assertFalse(params.get_bool("BPThemeAutoSeasonal"))
      params.put_bool(KEY, not expected, block=True)
      page._update_toggles()
      self.assertEqual(state_for(page), not expected)
      params.put_bool(KEY, expected, block=True)
      page._update_toggles()

  def test_tici_toggle_persists_without_selecting_a_theme(self):
    from openpilot.selfdrive.ui.bp.layouts.settings.bluepilot import BluePilotLayout

    self._check_menu(
      BluePilotLayout, lambda page: page._christmas_theme_preview.action_item.toggle, lambda page: page._christmas_theme_preview.action_item.get_state()
    )

  def test_mici_toggle_persists_without_selecting_a_theme(self):
    from openpilot.selfdrive.ui.bp.mici.layouts.settings.visuals_mici import VisualsLayoutMici

    self._check_menu(VisualsLayoutMici, lambda page: page.christmas_theme_preview, lambda page: page.christmas_theme_preview._checked)
