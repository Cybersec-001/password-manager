"""The vault database is created and kept owner-only."""
import os
import stat
import sys
import types

# The module imports tkinter for its window; stub it where it is absent, as the
# other tests here do.
for _name in ("tkinter", "tkinter.messagebox", "tkinter.ttk"):
    sys.modules.setdefault(_name, types.ModuleType(_name))

import pytest

import password_manager as pm


@pytest.fixture()
def vault(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(pm, "DB_FILE", str(tmp_path / "passwords.db"))
    return tmp_path


def mode_of(path):
    return stat.S_IMODE(os.stat(path).st_mode)


def test_new_database_is_owner_only(vault):
    pm.init_db()
    assert mode_of(vault / "passwords.db") == 0o600


def test_a_loose_database_is_tightened(vault):
    path = vault / "passwords.db"
    pm.init_db()
    os.chmod(path, 0o644)
    assert mode_of(path) == 0o644
    pm.list_entries()
    assert mode_of(path) == 0o600


def test_entries_still_round_trip(vault):
    pm.init_db()
    key = pm.Fernet.generate_key()
    pm.store_entry("mail.example", "me", "s3cret-value", key)
    assert pm.read_entry("mail.example", key) == ("me", "s3cret-value")
    assert pm.list_entries() == [("mail.example", "me")]
    assert mode_of(vault / "passwords.db") == 0o600
