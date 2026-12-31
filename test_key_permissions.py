"""An existing key file is tightened to owner-only when it is loaded."""
import os
import stat
import sys
import tempfile
import types
import unittest

for _name in ("tkinter", "tkinter.messagebox", "tkinter.ttk"):
    sys.modules.setdefault(_name, types.ModuleType(_name))

import password_manager as pm


class KeyPermissionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old_key, self.old_db = pm.KEY_FILE, pm.DB_FILE
        pm.KEY_FILE = os.path.join(self.tmp.name, "secret.key")
        pm.DB_FILE = os.path.join(self.tmp.name, "passwords.db")

    def tearDown(self):
        pm.KEY_FILE, pm.DB_FILE = self.old_key, self.old_db
        self.tmp.cleanup()

    def mode(self):
        return stat.S_IMODE(os.stat(pm.KEY_FILE).st_mode)

    def test_a_new_key_is_owner_only(self):
        pm.load_key()
        self.assertEqual(self.mode(), 0o600)

    def test_a_loose_key_is_tightened_and_kept(self):
        key = pm.load_key()
        os.chmod(pm.KEY_FILE, 0o644)
        self.assertEqual(self.mode(), 0o644)
        self.assertEqual(pm.load_key(), key)
        self.assertEqual(self.mode(), 0o600)
