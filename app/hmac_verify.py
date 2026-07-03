"""
hmac_verify.py — Valida a assinatura HMAC-SHA256 que a Shopify envia em todo
webhook (header X-Shopify-Hmac-Sha256), para garantir que o payload realmente
veio da Shopify e nao foi forjado por terceiros.

Docs: https://shopify.dev/docs/apps/build/webhooks/subscribe/verify-webhook-signature
"""

import base64
import hashlib
import hmac


def verify_shopify_hmac(body: bytes, hmac_header: str, secret: str) -> bool:
    """
    Recalcula o HMAC-SHA256 do corpo bruto da requisicao com o shared secret
    do app Shopify e compara (em tempo constante) com o header recebido.

    Args:
        body: corpo bruto (bytes) da requisicao, antes de qualquer parse
        hmac_header: valor do header X-Shopify-Hmac-Sha256
        secret: shared secret do app Shopify (SHOPIFY_WEBHOOK_SECRET)

    Returns:
        True se a assinatura bate, False caso contrario.
    """
    if not hmac_header or not secret:
        return False

    computed = base64.b64encode(
        hmac.new(secret.encode("utf-8"), body, hashlib.sha256).digest()
    ).decode("utf-8")

    return hmac.compare_digest(computed, hmac_header)
