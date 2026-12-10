"""PWA (installable /client?mode=phone) and the offline QR code on the start page."""
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app

ROOT = Path(__file__).resolve().parent.parent


def test_qr_is_offline_svg():
    with TestClient(app) as c:
        r = c.get("/api/qr", params={"data": "https://bcc-shield.onrender.com/client?mode=phone"})
        assert r.status_code == 200
        assert r.headers["content-type"].startswith("image/svg+xml")
        assert b"<svg" in r.content and b"<path" in r.content
        # non-http data is rejected (no open redirect / arbitrary payload)
        assert c.get("/api/qr", params={"data": "javascript:alert(1)"}).status_code == 400


def test_manifest_and_service_worker():
    with TestClient(app) as c:
        m = c.get("/manifest.webmanifest")
        assert m.status_code == 200 and "manifest" in m.headers["content-type"]
        data = m.json()
        assert data["display"] == "standalone" and data["start_url"] == "/client?mode=phone"
        assert data["theme_color"] == "#0d9f6e"
        sizes = {i["sizes"] for i in data["icons"]}
        assert {"192x192", "512x512"} <= sizes
        assert any(i["purpose"] == "maskable" for i in data["icons"])

        sw = c.get("/sw.js")
        assert sw.status_code == 200 and "javascript" in sw.headers["content-type"]
        assert sw.headers.get("Service-Worker-Allowed") == "/"


def test_icons_exist():
    for name in ("icon-192.png", "icon-512.png", "icon-maskable-512.png"):
        assert (ROOT / "static" / "brand" / name).exists(), name
