from sifry.settings import Settings, load_settings, save_settings


def test_defaults_when_missing(tmp_path):
    assert load_settings(tmp_path / "settings.json") == Settings()


def test_roundtrip(tmp_path):
    path = tmp_path / "settings.json"
    save_settings(Settings(session_tasks=20, min_accuracy=0.8), path)
    assert load_settings(path) == Settings(session_tasks=20, min_accuracy=0.8)


def test_invalid_values_fall_back_to_defaults(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text('{"session_tasks": 999, "min_accuracy": 0.1}', encoding="utf-8")
    assert load_settings(path) == Settings()


def test_corrupt_file_falls_back_to_defaults(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text("not json", encoding="utf-8")
    assert load_settings(path) == Settings()
