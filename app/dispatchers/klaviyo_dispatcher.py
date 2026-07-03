"""
klaviyo_dispatcher.py — Registra um evento de e-commerce (pedido pago) no
Klaviyo para disparar automacoes de email marketing (pos-compra, upsell,
win-back).
"""

import os
from typing import Any

import httpx

KLAVIYO_EVENTS_URL = "https://a.klaviyo.com/api/events/"
KLAVIYO_REVISION = "2024-10-15"


def build_order_event(order: dict[str, Any]) -> dict[str, Any]:
    return {
        "data": {
            "type": "event",
            "attributes": {
                "metric": {"data": {"type": "metric", "attributes": {"name": "Placed Order"}}},
                "profile": {
                    "data": {
                        "type": "profile",
                        "attributes": {"email": order.get("customer_email", "")},
                    }
                },
                "properties": {
                    "OrderNumber": order["order_number"],
                    "Total": float(order.get("total_price", 0)),
                    "Currency": order.get("currency", "USD"),
                },
            },
        }
    }


def dispatch_order_event(order: dict[str, Any]) -> dict[str, Any]:
    """
    Envia o evento "Placed Order" para o Klaviyo. Sem KLAVIYO_API_KEY
    configurada, roda em modo dry run.
    """
    api_key = os.environ.get("KLAVIYO_API_KEY")
    payload = build_order_event(order)

    if not api_key:
        return {"dry_run": True, "payload": payload}

    response = httpx.post(
        KLAVIYO_EVENTS_URL,
        headers={
            "Authorization": f"Klaviyo-API-Key {api_key}",
            "revision": KLAVIYO_REVISION,
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=10.0,
    )
    response.raise_for_status()
    return {"dry_run": False, "status_code": response.status_code}
