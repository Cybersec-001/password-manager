"""Saving over an existing site asks first."""
import sys
import types

for _name in ("tkinter", "tkinter.messagebox", "tkinter.ttk"):
    sys.modules.setdefault(_name, types.ModuleType(_name))

import os
import tempfile
import unittest
from unittest import mock

import password_manager as pm


class OverwritePromptTests(unittest.TestCase):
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

    def build(self):
        fake_ttk = mock.MagicMock()
        fake_ttk.Entry.side_effect = lambda *a, **k: mock.MagicMock()
        fake_ttk.Treeview.side_effect = lambda *a, **k: mock.MagicMock(
            **{"get_children.return_value": []})
        fake_mb = mock.MagicMock()
        for target, fake in (("tk", mock.MagicMock()), ("ttk", fake_ttk), ("messagebox", fake_mb)):
            patcher = mock.patch.object(pm, target, fake)
            patcher.start()
            self.addCleanup(patcher.stop)
        lister = mock.patch.object(pm, "list_entries", return_value=[])
        lister.start()
        self.addCleanup(lister.stop)
        gui = pm.PasswordManager(mock.MagicMock(), self.key)
        gui.search.get.return_value = ""
        return gui, fake_mb

    def fill(self, gui, site, username, password):
        gui.fields["Site"].get.return_value = site
        gui.fields["Username"].get.return_value = username
        gui.fields["Password"].get.return_value = password

    def test_a_new_site_is_saved_without_asking(self):
        gui, fake_mb = self.build()
        self.fill(gui, "new.example", "alice", "one")
        gui.save()
        fake_mb.askyesno.assert_not_called()
        self.assertEqual(pm.read_entry("new.example", self.key), ("alice", "one"))

    def test_an_existing_site_asks_and_keeps_the_old_entry_on_no(self):
        pm.store_entry("taken.example", "alice", "old-password", self.key)
        gui, fake_mb = self.build()
        fake_mb.askyesno.return_value = False
        self.fill(gui, "taken.example", "bob", "new-password")
        gui.save()
        fake_mb.askyesno.assert_called_once()
        self.assertEqual(pm.read_entry("taken.example", self.key), ("alice", "old-password"))

    def test_an_existing_site_is_replaced_on_yes(self):
        pm.store_entry("taken.example", "alice", "old-password", self.key)
        gui, fake_mb = self.build()
        fake_mb.askyesno.return_value = True
        self.fill(gui, "taken.example", "bob", "new-password")
        gui.save()
        self.assertEqual(pm.read_entry("taken.example", self.key), ("bob", "new-password"))
