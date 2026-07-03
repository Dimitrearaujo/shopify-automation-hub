"""
main.py — Webhook receiver para eventos da Shopify.

Cada evento e verificado via HMAC (app/hmac_verify.py) antes de disparar
qualquer acao, e depois roteado para um ou mais dispatchers (Notion, Slack,
Klaviyo). Rodar local:

    uvicorn app.main:app --port 8002

Simular um webhook (dry run, sem credenciais reais configuradas):

    curl -X POST http://localhost:8002/webhooks/orders/paid \\
      -H "Content-Type: application/json" \\
      -H "X-Shopify-Hmac-Sha256: <assinatura>" \\
      --data @data/sample_payloads/order_paid.json
"""

import os

from fastapi import FastAPI, HTTPException, Request

from app.dispatchers.klaviyo_dispatcher import dispatch_order_event
from app.dispatchers.notion_dispatcher import dispatch_order_to_notion
from app.dispatchers.slack_dispatcher import (
    build_low_stock_message,
    build_order_message,
    dispatch_to_slack,
)
from app.hmac_verify import verify_shopify_hmac

app = FastAPI(title="Shopify Automation Hub")

LOW_STOCK_THRESHOLD = 5


async def _verify_request(request: Request) -> dict:
    body = await request.body()
    hmac_header = request.headers.get("X-Shopify-Hmac-Sha256", "")
    secret = os.environ.get("SHOPIFY_WEBHOOK_SECRET", "")

    if not verify_shopify_hmac(body, hmac_header, secret):
        raise HTTPException(status_code=401, detail="Assinatura HMAC invalida")

    import json

    return json.loads(body)


@app.post("/webhooks/orders/create")
async def orders_create(request: Request):
    order = await _verify_request(request)
    notion_result = dispatch_order_to_notion(order)
    return {"event": "orders/create", "order_number": order["order_number"], "notion": notion_result}


@app.post("/webhooks/orders/paid")
async def orders_paid(request: Request):
    order = await _verify_request(request)
    slack_result = dispatch_to_slack(build_order_message(order))
    klaviyo_result = dispatch_order_event(order)
    return {
        "event": "orders/paid",
        "order_number": order["order_number"],
        "slack": slack_result,
        "klaviyo": klaviyo_result,
    }


@app.post("/webhooks/inventory/update")
async def inventory_update(request: Request):
    item = await _verify_request(request)
    result = {"event": "inventory/update", "sku": item.get("sku")}

    if item.get("available", 0) <= LOW_STOCK_THRESHOLD:
        result["slack"] = dispatch_to_slack(build_low_stock_message(item))
    else:
        result["slack"] = {"skipped": "acima do limite de estoque baixo"}

    return result


@app.get("/health")
def health():
    return {"status": "ok"}
