"""Offline tests for static web UI serving (no real OpenAI calls)."""

from __future__ import annotations

from fastapi.testclient import TestClient

from copilot.api import create_app
from copilot.store import Store
from tests.fakes import FakeChatModel


def _client() -> TestClient:
    app = create_app(model=FakeChatModel(responses=["ok"]), store=Store(data_dir="data", today="2026-12-21"))
    return TestClient(app)


def test_web_ui_index_returns_html() -> None:
    client = _client()

    resp = client.get("/")

    assert resp.status_code == 200
    assert "text/html" in resp.headers.get("content-type", "")
    assert "QuickBasket Support Copilot" in resp.text
    assert 'id="chat-form"' in resp.text
    assert 'id="new-chat-btn"' in resp.text


def test_web_ui_static_assets_served() -> None:
    client = _client()

    css = client.get("/static/styles.css")
    js = client.get("/static/app.js")

    assert css.status_code == 200
    assert "text/css" in css.headers.get("content-type", "")
    assert ".chat-layout" in css.text

    assert js.status_code == 200
    assert "javascript" in js.headers.get("content-type", "")
    assert "fetch(" in js.text
    assert "textContent" in js.text
