def test_page_shells(client):
    for path in ("/assets", "/alerts", "/work-orders", "/sensor-health", "/detection"):
        response = client.get(path)
        assert response.status_code == 200
        for part in (b"<header>", b"<nav", b"<main", b"<footer"):
            assert part in response.data


def test_day27(client):
    assert b'id="assets-table"' in client.get("/assets").data