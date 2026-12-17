import pytest

BASE = "https://sauce-demo.myshopify.com"

def add(api, item_id, qty=1):
    return api.post(f"{BASE}/cart/add.js",
                    json={"items": [{"id": item_id, "quantity": qty}]}, timeout=10)

def test_product_success_and_schema(api):
    r = api.get(f"{BASE}/products/grey-jacket.js", timeout=10)
    assert r.status_code == 200
    assert {"id", "title", "price", "variants"} <= r.json().keys()

def test_product_not_found(api):
    r = api.get(f"{BASE}/products/no-such-item.js", timeout=10)
    assert r.status_code == 404

def test_add_success_and_schema(api, variant_id):
    r = add(api, variant_id)
    assert r.status_code == 200
    assert {"id", "quantity", "price"} <= r.json()["items"][0].keys()

def test_add_invalid_id(api):
    r = add(api, 1)
    assert 400 <= r.status_code < 500

def test_change_success_and_schema(api, variant_id):
    add(api, variant_id).raise_for_status()
    r = api.post(f"{BASE}/cart/change.js",
                 json={"id": str(variant_id), "quantity": 2}, timeout=10)
    assert r.status_code == 200
    assert {"items", "item_count", "total_price"} <= r.json().keys()
    assert r.json()["item_count"] == 2

def test_change_invalid_item(api):
    r = api.post(f"{BASE}/cart/change.js",
                 json={"id": "invalid", "quantity": 1}, timeout=10)
    assert 400 <= r.status_code < 500

def test_search_success_and_schema(api):
    r = api.get(f"{BASE}/search/suggest.json",
                params={"q": "jacket", "resources[type]": "product"}, timeout=10)
    assert r.status_code == 200
    assert "products" in r.json()["resources"]["results"]

def test_search_invalid_type(api):
    r = api.get(f"{BASE}/search/suggest.json",
                params={"q": "jacket", "resources[type]": "banana"}, timeout=10)
    assert 400 <= r.status_code < 500

def test_product_response_time(api):
    r = api.get(f"{BASE}/products/grey-jacket.js", timeout=10)
    assert r.elapsed.total_seconds() < 2

@pytest.mark.xfail(strict=True, raises=AssertionError,
                   reason="BUG: no limit on cart quantity")
def test_huge_quantity_rejected(api, variant_id):
    r = add(api, variant_id, 1_000_000)
    assert 400 <= r.status_code < 500