"""Generated passwords have a sane upper bound."""
import sys
import types

for _name in ("tkinter", "tkinter.messagebox", "tkinter.ttk"):
    sys.modules.setdefault(_name, types.ModuleType(_name))

import unittest

import password_manager as pm


class GenerateLengthTests(unittest.TestCase):
    def test_the_default_is_twenty_characters(self):
        self.assertEqual(len(pm.generate_password()), 20)

    def test_the_longest_allowed_length_still_works(self):
        self.assertEqual(len(pm.generate_password(pm.MAX_PASSWORD_LENGTH)),
                         pm.MAX_PASSWORD_LENGTH)

    def test_an_absurd_length_is_refused_instead_of_building_it(self):
        with self.assertRaises(ValueError):
            pm.generate_password(pm.MAX_PASSWORD_LENGTH + 1)
        with self.assertRaises(ValueError):
            pm.generate_password(10 ** 9)

    def test_zero_and_non_integers_are_still_refused(self):
        for bad in (0, -1, "20", 2.5, True):
            with self.assertRaises(ValueError):
                pm.generate_password(bad)
