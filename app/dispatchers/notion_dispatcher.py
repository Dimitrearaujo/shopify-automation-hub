"""
notion_dispatcher.py — Cria/atualiza uma linha em um Notion Database a
partir de um evento Shopify (pedido criado, pago, etc).

Se NOTION_API_KEY / NOTION_DATABASE_ID nao estiverem configurados, roda em
modo "dry run" e apenas retorna o payload que seria enviado — util para
testes e para demonstrar o fluxo sem uma conta Notion real.
"""

import os
from typing import Any

import httpx

NOTION_API_URL = "https://api.notion.com/v1/pages"
NOTION_VERSION = "2022-06-28"


def build_order_page(order: dict[str, Any]) -> dict[str, Any]:
    """Monta o payload de criacao de pagina no formato da API do Notion."""
    database_id = os.environ.get("NOTION_DATABASE_ID", "")
    return {
        "parent": {"database_id": database_id},
        "properties": {
            "Pedido": {"title": [{"text": {"content": f"#{order['order_number']}"}}]},
            "Cliente": {"rich_text": [{"text": {"content": order.get("customer_name", "N/A")}}]},
            "Total": {"number": float(order.get("total_price", 0))},
            "Status": {"select": {"name": order.get("financial_status", "pending")}},
        },
    }


def dispatch_order_to_notion(order: dict[str, Any]) -> dict[str, Any]:
    """
    Envia o pedido para o Notion. Retorna dict com 'dry_run': True quando
    as credenciais nao estao configuradas (permite testar o fluxo sem custo).
    """
    api_key = os.environ.get("NOTION_API_KEY")
    database_id = os.environ.get("NOTION_DATABASE_ID")
    payload = build_order_page(order)

    if not api_key or not database_id:
        return {"dry_run": True, "payload": payload}

    response = httpx.post(
        NOTION_API_URL,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Notion-Version": NOTION_VERSION,
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=10.0,
    )
    response.raise_for_status()
    return {"dry_run": False, "notion_response": response.json()}
