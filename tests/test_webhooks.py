import base64
import hashlib
import hmac
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

os.environ["SHOPIFY_WEBHOOK_SECRET"] = "test-secret-123"
os.environ.pop("NOTION_API_KEY", None)
os.environ.pop("SLACK_WEBHOOK_URL", None)
os.environ.pop("KLAVIYO_API_KEY", None)

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
SECRET = "test-secret-123"
PAYLOADS_DIR = Path(__file__).resolve().parents[1] / "data" / "sample_payloads"


def _load_payload(name: str) -> bytes:
    return (PAYLOADS_DIR / name).read_bytes()


def _sign(body: bytes) -> str:
    return base64.b64encode(hmac.new(SECRET.encode(), body, hashlib.sha256).digest()).decode()


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_orders_create_com_assinatura_valida_roda_em_dry_run():
    body = _load_payload("order_create.json")
    response = client.post(
        "/webhooks/orders/create",
        content=body,
        headers={"X-Shopify-Hmac-Sha256": _sign(body), "Content-Type": "application/json"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["order_number"] == 1001
    assert data["notion"]["dry_run"] is True


def test_orders_create_com_assinatura_invalida_e_rejeitado():
    body = _load_payload("order_create.json")
    response = client.post(
        "/webhooks/orders/create",
        content=body,
        headers={"X-Shopify-Hmac-Sha256": "invalida", "Content-Type": "application/json"},
    )
    assert response.status_code == 401


def test_orders_paid_dispara_slack_e_klaviyo_em_dry_run():
    body = _load_payload("order_paid.json")
    response = client.post(
        "/webhooks/orders/paid",
        content=body,
        headers={"X-Shopify-Hmac-Sha256": _sign(body), "Content-Type": "application/json"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["slack"]["dry_run"] is True
    assert data["klaviyo"]["dry_run"] is True


def test_inventory_update_abaixo_do_limite_dispara_slack():
    body = _load_payload("inventory_update.json")
    payload = json.loads(body)
    assert payload["available"] <= 5

    response = client.post(
        "/webhooks/inventory/update",
        content=body,
        headers={"X-Shopify-Hmac-Sha256": _sign(body), "Content-Type": "application/json"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["slack"]["dry_run"] is True


def test_inventory_update_acima_do_limite_nao_dispara_slack():
    payload = {"sku": "TESTE-OK", "title": "Produto com estoque OK", "available": 100}
    body = json.dumps(payload).encode()

    response = client.post(
        "/webhooks/inventory/update",
        content=body,
        headers={"X-Shopify-Hmac-Sha256": _sign(body), "Content-Type": "application/json"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "skipped" in data["slack"]
