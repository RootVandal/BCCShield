"""Pages and our own scripts/styles must be revalidated by the browser: without a cache header a returning visitor
got a new page with an old cached script (seen on the live demo on 2026-12-09)."""
from fastapi.testclient import TestClient

from app.main import app


def test_pages_and_assets_are_revalidated():
    with TestClient(app) as c:
        for path in ("/client", "/static/js/client.js", "/static/css/bcc.css", "/static/js/demo.js"):
            r = c.get(path)
            assert r.status_code == 200, path
            assert r.headers.get("cache-control") == "no-cache", path
        etag = c.get("/static/js/client.js").headers["etag"]
        assert c.get("/static/js/client.js", headers={"If-None-Match": etag}).status_code == 304


def test_client_page_links_versioned_assets():
    with TestClient(app) as c:
        html = c.get("/client").text
        for name in ("client.js", "demo.js", "bcc.css"):
            assert f"{name}?v=" in html, name
