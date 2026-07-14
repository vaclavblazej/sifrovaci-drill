"""Tests for the progress export/import CLI."""

import json

import pytest

import sifry.__main__ as cli


@pytest.fixture
def progress_path(tmp_path, monkeypatch):
    path = tmp_path / "data" / "progress.json"
    monkeypatch.setattr(cli, "default_path", lambda: path)
    return path


def test_export(progress_path, tmp_path):
    progress_path.parent.mkdir(parents=True)
    progress_path.write_text('{"principles": {"morse": {"level": 5}}}')
    target = tmp_path / "zaloha.json"
    cli.export_progress(target)
    assert json.loads(target.read_text())["principles"]["morse"]["level"] == 5


def test_export_without_progress_fails(progress_path, tmp_path):
    with pytest.raises(SystemExit):
        cli.export_progress(tmp_path / "zaloha.json")


def test_import_creates_progress_and_backup(progress_path, tmp_path):
    progress_path.parent.mkdir(parents=True)
    progress_path.write_text('{"principles": {"morse": {"level": 2}}}')
    source = tmp_path / "zaloha.json"
    source.write_text('{"principles": {"morse": {"level": 9}}}')
    cli.import_progress(source)
    assert json.loads(progress_path.read_text())["principles"]["morse"]["level"] == 9
    backup = progress_path.with_suffix(".json.bak")
    assert json.loads(backup.read_text())["principles"]["morse"]["level"] == 2


def test_import_rejects_invalid_files(progress_path, tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text("not json")
    with pytest.raises(SystemExit):
        cli.import_progress(bad)
    bad.write_text('{"foo": 1}')
    with pytest.raises(SystemExit):
        cli.import_progress(bad)
