"""
slack_dispatcher.py — Envia notificacao para um canal Slack via Incoming
Webhook quando um evento relevante da Shopify acontece (pedido pago,
estoque baixo, etc).
"""

import os
from typing import Any

import httpx


def build_order_message(order: dict[str, Any]) -> dict[str, Any]:
    return {
        "text": (
            f":moneybag: Novo pedido pago — #{order['order_number']}\n"
            f"Cliente: {order.get('customer_name', 'N/A')}\n"
            f"Total: {order.get('currency', 'USD')} {order.get('total_price', '0')}"
        )
    }


def build_low_stock_message(item: dict[str, Any]) -> dict[str, Any]:
    return {
        "text": (
            f":warning: Estoque baixo — {item.get('title', 'produto')}\n"
            f"Quantidade restante: {item.get('available', 0)}"
        )
    }


def dispatch_to_slack(message: dict[str, Any]) -> dict[str, Any]:
    """
    Posta a mensagem no Incoming Webhook do Slack configurado em SLACK_WEBHOOK_URL.
    Sem a variavel configurada, roda em modo dry run (retorna o payload sem enviar).
    """
    webhook_url = os.environ.get("SLACK_WEBHOOK_URL")

    if not webhook_url:
        return {"dry_run": True, "payload": message}

    response = httpx.post(webhook_url, json=message, timeout=10.0)
    response.raise_for_status()
    return {"dry_run": False, "status_code": response.status_code}
