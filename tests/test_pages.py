"""Sprint 3 pages: they load and have the structure the browser scripts need."""
import pytest

PAGES = {"/assets": "Assets", "/alerts": "Alerts", "/work-orders": "Work orders",
         "/sensor-health": "Sensor health", "/detection-summary": "Detection summary"}


@pytest.mark.parametrize("path,title", PAGES.items())
def test_page_uses_the_base_layout(client, path, title):
    response = client.get(path)
    html = response.get_data(as_text=True)
    assert response.status_code == 200
    for part in ('<html lang="en">', 'name="viewport"', "<header", "<nav", "<main", "<footer"):
        assert part in html
    assert f"<h1>{title}</h1>" in html
    assert html.count('aria-current="page"') == 1


def test_home_goes_to_the_asset_page(client):
    response = client.get("/")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/assets")
