"""Each test gets an own, empty folder for the user's files. No test makes a sound."""
import pytest

from vibenchime import config


@pytest.fixture(autouse=True)
def home(tmp_path, monkeypatch):
    for name, file in {"CONFIG": "config.json", "LOG": "log.txt", "LOCK": "lock", "LAST": "last.json"}.items():
        monkeypatch.setattr(config, name, tmp_path / file)
    monkeypatch.setattr(config, "HOME", tmp_path)
    monkeypatch.setenv("CHIME_HOME", str(tmp_path))
    return tmp_path
