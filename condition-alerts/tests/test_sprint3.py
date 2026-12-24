def test_page_shells(client):
    for path in ("/assets", "/alerts", "/work-orders", "/sensor-health", "/detection"):
        response = client.get(path)
        assert response.status_code == 200
        for part in (b"<header>", b"<nav", b"<main", b"<footer"):
            assert part in response.data


def test_day27(client):
    assert b'id="assets-table"' in client.get("/assets").data


def test_day28(client):
    html = client.get("/alerts").data
    assert b'id="status-filter"' in html
    assert b'id="refresh-alerts" type="button"' in html


def test_headers_and_labels(client):
    html = client.get("/alerts").data.decode()
    assert html.count("<th ") == html.count('scope="col"') > 0
    assert 'for="status-filter"' in html


def test_scripts_are_served(client):
    for name in ("api", "ui", "alerts"):
        assert client.get(f"/static/js/{name}.js").status_code == 200
