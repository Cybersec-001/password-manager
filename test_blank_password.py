"""A password of spaces alone is refused instead of stored."""
import sys
import types

for _name in ("tkinter", "tkinter.messagebox", "tkinter.ttk"):
    sys.modules.setdefault(_name, types.ModuleType(_name))

import os
import tempfile
import unittest

import password_manager as pm


class BlankPasswordTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old_key, self.old_db = pm.KEY_FILE, pm.DB_FILE
        pm.KEY_FILE = os.path.join(self.tmp.name, "secret.key")
        pm.DB_FILE = os.path.join(self.tmp.name, "passwords.db")
        self.key = pm.load_key()
        pm.init_db()

    def tearDown(self):
        pm.KEY_FILE, pm.DB_FILE = self.old_key, self.old_db
        self.tmp.cleanup()

    def test_spaces_alone_are_refused(self):
        with self.assertRaises(ValueError):
            pm.store_entry("example.com", "alice", "    ", self.key)
        self.assertEqual(pm.list_entries(), [])

    def test_an_empty_password_is_still_refused(self):
        with self.assertRaises(ValueError):
            pm.store_entry("example.com", "alice", "", self.key)

    def test_spaces_inside_a_real_password_are_kept(self):
        pm.store_entry("example.com", "alice", "pass word 1", self.key)
        self.assertEqual(pm.read_entry("example.com", self.key), ("alice", "pass word 1"))
