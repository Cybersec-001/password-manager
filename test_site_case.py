"""A site is the same site whatever its letter case."""
import sys
import types

for _name in ("tkinter", "tkinter.messagebox", "tkinter.ttk"):
    sys.modules.setdefault(_name, types.ModuleType(_name))

import os
import tempfile
import unittest

import password_manager as pm


class SiteCaseTests(unittest.TestCase):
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

    def test_an_entry_is_found_whatever_case_is_typed(self):
        pm.store_entry("Example.com", "alice", "s3cret", self.key)
        self.assertEqual(pm.read_entry("example.com", self.key), ("alice", "s3cret"))
        self.assertEqual(pm.read_entry("EXAMPLE.COM", self.key), ("alice", "s3cret"))

    def test_saving_a_case_variant_updates_instead_of_duplicating(self):
        pm.store_entry("Example.com", "alice", "first", self.key)
        pm.store_entry("example.com", "alice", "second", self.key)
        self.assertEqual(pm.list_entries(), [("Example.com", "alice")])
        self.assertEqual(pm.read_entry("example.com", self.key), ("alice", "second"))

    def test_the_overwrite_check_sees_a_case_variant(self):
        pm.store_entry("Example.com", "alice", "s3cret", self.key)
        self.assertTrue(pm.site_exists("example.COM"))

    def test_delete_ignores_case(self):
        pm.store_entry("Example.com", "alice", "s3cret", self.key)
        self.assertTrue(pm.delete_entry("example.com"))
        self.assertEqual(pm.list_entries(), [])

    def test_two_different_sites_are_still_two_entries(self):
        pm.store_entry("one.example", "alice", "a", self.key)
        pm.store_entry("two.example", "alice", "b", self.key)
        self.assertEqual(len(pm.list_entries()), 2)
