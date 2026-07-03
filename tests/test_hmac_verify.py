import base64
import hashlib
import hmac
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.hmac_verify import verify_shopify_hmac

SECRET = "test-secret-123"


def _sign(body: bytes, secret: str = SECRET) -> str:
    return base64.b64encode(hmac.new(secret.encode(), body, hashlib.sha256).digest()).decode()


def test_assinatura_valida_e_aceita():
    body = b'{"order_number": 1001}'
    signature = _sign(body)
    assert verify_shopify_hmac(body, signature, SECRET) is True


def test_assinatura_invalida_e_rejeitada():
    body = b'{"order_number": 1001}'
    assert verify_shopify_hmac(body, "assinatura-forjada", SECRET) is False


def test_corpo_alterado_apos_assinar_e_rejeitado():
    original = b'{"order_number": 1001}'
    signature = _sign(original)
    adulterado = b'{"order_number": 9999}'
    assert verify_shopify_hmac(adulterado, signature, SECRET) is False


def test_sem_header_e_rejeitado():
    body = b'{"order_number": 1001}'
    assert verify_shopify_hmac(body, "", SECRET) is False


def test_sem_secret_configurado_e_rejeitado():
    body = b'{"order_number": 1001}'
    signature = _sign(body)
    assert verify_shopify_hmac(body, signature, "") is False
