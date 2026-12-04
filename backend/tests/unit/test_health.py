"""Unit tests for M0 backend health endpoint, config, and EN/KO i18n parity."""

from fastapi.testclient import TestClient

from lolmate.i18n import STRINGS, get_text
from lolmate.main import create_app


def test_health_default_en() -> None:
    client = TestClient(create_app())
    response = client.get("/api/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["lang"] == "en"
    assert payload["riot_policy_mode"] == "post_game_only"
    assert payload["ai_model"] == "gemini-flash-lite-latest"
    assert payload["message"] == get_text("status_ready", "en")


def test_health_korean() -> None:
    client = TestClient(create_app())
    response = client.get("/api/health", params={"lang": "ko"})
    assert response.status_code == 200
    payload = response.json()
    assert payload["lang"] == "ko"
    assert payload["message"] == get_text("status_ready", "ko")


def test_health_invalid_lang_rejected() -> None:
    client = TestClient(create_app())
    response = client.get("/api/health", params={"lang": "fr"})
    assert response.status_code == 422


def test_i18n_en_ko_key_parity() -> None:
    assert set(STRINGS["en"].keys()) == set(STRINGS["ko"].keys())
    for key in STRINGS["en"]:
        assert STRINGS["en"][key].strip()
        assert STRINGS["ko"][key].strip()
