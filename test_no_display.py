"""Running without a display says so instead of raising a Tcl traceback."""
import sys
import types

for _name in ("tkinter", "tkinter.messagebox", "tkinter.ttk"):
    sys.modules.setdefault(_name, types.ModuleType(_name))

import os
import tempfile
import unittest
from unittest import mock

import password_manager as pm


class NoDisplayTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old_key, self.old_db = pm.KEY_FILE, pm.DB_FILE
        pm.KEY_FILE = os.path.join(self.tmp.name, "secret.key")
        pm.DB_FILE = os.path.join(self.tmp.name, "passwords.db")

    def tearDown(self):
        pm.KEY_FILE, pm.DB_FILE = self.old_key, self.old_db
        self.tmp.cleanup()

    def test_a_missing_display_is_explained(self):
        fake_tk = mock.MagicMock()
        fake_tk.TclError = RuntimeError
        fake_tk.Tk.side_effect = RuntimeError("no display name and no $DISPLAY environment variable")
        with mock.patch.object(pm, "tk", fake_tk):
            with self.assertRaises(SystemExit) as caught:
                pm.main()
        message = str(caught.exception)
        self.assertIn("Could not open a window", message)
        self.assertIn("graphical display", message)

    def test_a_window_that_opens_is_used(self):
        fake_tk = mock.MagicMock()
        fake_tk.TclError = RuntimeError
        manager = mock.MagicMock()
        with mock.patch.object(pm, "tk", fake_tk), mock.patch.object(pm, "PasswordManager", manager):
            pm.main()
        manager.assert_called_once()
        fake_tk.Tk.return_value.mainloop.assert_called_once()
