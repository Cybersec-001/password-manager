"""Deleting a saved account: the data layer and the button's glue."""
import sys
import types

# The glue under test never opens a window; stub tkinter where it is absent.
for _name in ("tkinter", "tkinter.messagebox", "tkinter.ttk"):
    sys.modules.setdefault(_name, types.ModuleType(_name))

import os
import tempfile
import unittest
from unittest import mock

import password_manager as pm


class DeleteEntryTests(unittest.TestCase):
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

    def test_delete_removes_only_that_site(self):
        pm.store_entry("keep.example", "me", "one", self.key)
        pm.store_entry("drop.example", "me", "two", self.key)
        self.assertTrue(pm.delete_entry("drop.example"))
        self.assertIsNone(pm.read_entry("drop.example", self.key))
        self.assertEqual(pm.read_entry("keep.example", self.key), ("me", "one"))

    def test_delete_reports_when_there_was_nothing_to_remove(self):
        self.assertFalse(pm.delete_entry("never-saved.example"))

    def test_delete_ignores_surrounding_spaces(self):
        pm.store_entry("spaced.example", "me", "pw", self.key)
        self.assertTrue(pm.delete_entry("  spaced.example  "))
        self.assertEqual(pm.list_entries(), [])

    def build(self):
        fake_tk = mock.MagicMock()
        fake_ttk = mock.MagicMock()
        fake_ttk.Entry.side_effect = lambda *a, **k: mock.MagicMock()
        fake_ttk.Treeview.side_effect = lambda *a, **k: mock.MagicMock(
            **{"get_children.return_value": []})
        fake_mb = mock.MagicMock()
        for target, fake in (("tk", fake_tk), ("ttk", fake_ttk), ("messagebox", fake_mb)):
            patcher = mock.patch.object(pm, target, fake)
            patcher.start()
            self.addCleanup(patcher.stop)
        lister = mock.patch.object(pm, "list_entries", return_value=[])
        lister.start()
        self.addCleanup(lister.stop)
        gui = pm.PasswordManager(mock.MagicMock(), self.key)
        gui.search.get.return_value = ""
        return gui, fake_mb

    def test_button_deletes_after_a_confirmed_prompt(self):
        pm.store_entry("example.com", "alice", "s3cret", self.key)
        gui, fake_mb = self.build()
        fake_mb.askyesno.return_value = True
        gui.fields["Site"].get.return_value = "example.com"
        gui.delete()
        self.assertIsNone(pm.read_entry("example.com", self.key))
        gui.status.set.assert_any_call("Deleted the entry for example.com.")

    def test_a_declined_prompt_keeps_the_entry(self):
        pm.store_entry("example.com", "alice", "s3cret", self.key)
        gui, fake_mb = self.build()
        fake_mb.askyesno.return_value = False
        gui.fields["Site"].get.return_value = "example.com"
        gui.delete()
        self.assertEqual(pm.read_entry("example.com", self.key), ("alice", "s3cret"))

    def test_blank_site_asks_for_one_instead_of_deleting(self):
        gui, fake_mb = self.build()
        gui.fields["Site"].get.return_value = "   "
        gui.delete()
        fake_mb.askyesno.assert_not_called()
        gui.status.set.assert_any_call("Select an account or type its site to delete.")
