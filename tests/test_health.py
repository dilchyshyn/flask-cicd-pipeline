from app.main import app


def test_health_returns_ok(monkeypatch):
    monkeypatch.delenv("APP_VERSION", raising=False)

    response = app.test_client().get("/health")

    assert response.status_code == 200
    assert response.get_json() == {"status": "ok", "version": "dev"}


def test_health_reports_deployed_version(monkeypatch):
    monkeypatch.setenv("APP_VERSION", "1.2.3")

    response = app.test_client().get("/health")

    assert response.get_json()["version"] == "1.2.3"
