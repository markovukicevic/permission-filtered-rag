import sys

from app import server


def test_server_binds_to_loopback_and_uses_requested_port(monkeypatch):
    calls = {}

    def capture_run(api, **kwargs):
        calls["api"] = api
        calls.update(kwargs)

    monkeypatch.setattr(sys, "argv", ["app.server", "--port", "8123"])
    monkeypatch.setattr(server.uvicorn, "run", capture_run)

    server.main()

    assert calls["host"] == "127.0.0.1"
    assert calls["port"] == 8123
    assert calls["api"].title == "Permission-Filtered Contract Demo"
