# Shopify Automation Hub

[![CI](https://github.com/Dimitrearaujo/shopify-automation-hub/actions/workflows/ci.yml/badge.svg)](https://github.com/Dimitrearaujo/shopify-automation-hub/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110%2B-teal)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

Webhook receiver em **FastAPI** que processa eventos da Shopify (pedidos, pagamentos, estoque) e dispara ações automaticamente em **Notion, Slack e Klaviyo** — o stack de e-commerce mais comum em lojas DACH/UK.

## O que ele faz

```
Shopify dispara webhook
        │
Verificação HMAC-SHA256 (X-Shopify-Hmac-Sha256)
        │
   ┌────┴────┬──────────────┐
orders/create  orders/paid   inventory/update
   │              │              │
 Notion      Slack + Klaviyo   Slack (se estoque < limite)
(registro    (notificação +    (alerta de reposição)
 do pedido)   evento p/ email
              marketing)
```

| Evento Shopify | Endpoint | Ação disparada |
|---|---|---|
| `orders/create` | `POST /webhooks/orders/create` | Cria registro no Notion (pipeline de pedidos) |
| `orders/paid` | `POST /webhooks/orders/paid` | Notifica no Slack + evento "Placed Order" no Klaviyo (dispara automação de pós-compra) |
| `inventory_levels/update` | `POST /webhooks/inventory/update` | Alerta no Slack quando estoque cai abaixo do limite |

## Segurança

Todo webhook é validado via HMAC-SHA256 (`app/hmac_verify.py`) usando o shared secret do app Shopify, comparando em tempo constante (`hmac.compare_digest`) para evitar timing attacks. Requisições sem assinatura válida retornam `401` antes de qualquer dispatcher ser executado.

## Quick Start

```bash
git clone https://github.com/Dimitrearaujo/shopify-automation-hub.git
cd shopify-automation-hub
pip install -r requirements.txt
cp .env.example .env  # configure SHOPIFY_WEBHOOK_SECRET + credenciais dos dispatchers

uvicorn app.main:app --port 8002
```

Sem `NOTION_API_KEY` / `SLACK_WEBHOOK_URL` / `KLAVIYO_API_KEY` configurados, cada dispatcher roda em **modo dry run** — retorna o payload que seria enviado sem precisar de conta real, o que permite testar o fluxo inteiro (inclusive via `data/sample_payloads/`) sem estar conectado a uma loja Shopify de verdade.

## Estrutura

```
shopify-automation-hub/
├── app/
│   ├── main.py                     <- Endpoints dos webhooks
│   ├── hmac_verify.py              <- Verificação de assinatura Shopify
│   └── dispatchers/
│       ├── notion_dispatcher.py    <- Cria página no Notion
│       ├── slack_dispatcher.py     <- Notifica no Slack (Incoming Webhook)
│       └── klaviyo_dispatcher.py   <- Evento de e-commerce no Klaviyo
├── data/sample_payloads/           <- Payloads mock (formato real da Shopify)
├── tests/
│   ├── test_hmac_verify.py
│   └── test_webhooks.py
└── .env.example
```

## Testes

```bash
pytest tests/ -v
```

Cobre: assinatura válida aceita, assinatura forjada/corpo adulterado rejeitados, os 3 webhooks em modo dry run, e a lógica de limite de estoque baixo.

## Por que esse stack

Notion, Slack e Klaviyo aparecem repetidamente nas integrações pedidas por lojas Shopify de médio porte — esse hub mostra o padrão de arquitetura (webhook seguro → roteamento por evento → dispatcher por serviço) que se estende facilmente para qualquer outro destino (ERP, planilha, CRM).

## Licença

MIT — use livremente em produção.

---

<details>
<summary>🇺🇸 English</summary>

# Shopify Automation Hub

[![CI](https://github.com/Dimitrearaujo/shopify-automation-hub/actions/workflows/ci.yml/badge.svg)](https://github.com/Dimitrearaujo/shopify-automation-hub/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110%2B-teal)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

A **FastAPI** webhook receiver that processes Shopify events (orders, payments, inventory) and automatically triggers actions in **Notion, Slack and Klaviyo** — the most common e-commerce stack for DACH/UK stores.

## What it does

```
Shopify fires a webhook
        │
HMAC-SHA256 verification (X-Shopify-Hmac-Sha256)
        │
   ┌────┴────┬──────────────┐
orders/create  orders/paid   inventory/update
   │              │              │
 Notion      Slack + Klaviyo   Slack (if stock < threshold)
(order       (notification +   (restock alert)
 record)      email marketing
              event)
```

| Shopify event | Endpoint | Triggered action |
|---|---|---|
| `orders/create` | `POST /webhooks/orders/create` | Creates a record in Notion (order pipeline) |
| `orders/paid` | `POST /webhooks/orders/paid` | Notifies Slack + fires a "Placed Order" event in Klaviyo (triggers post-purchase automation) |
| `inventory_levels/update` | `POST /webhooks/inventory/update` | Alerts Slack when stock drops below the threshold |

## Security

Every webhook is validated via HMAC-SHA256 (`app/hmac_verify.py`) using the Shopify app's shared secret, compared in constant time (`hmac.compare_digest`) to avoid timing attacks. Requests without a valid signature return `401` before any dispatcher runs.

## Quick Start

```bash
git clone https://github.com/Dimitrearaujo/shopify-automation-hub.git
cd shopify-automation-hub
pip install -r requirements.txt
cp .env.example .env  # configure SHOPIFY_WEBHOOK_SECRET + dispatcher credentials

uvicorn app.main:app --port 8002
```

Without `NOTION_API_KEY` / `SLACK_WEBHOOK_URL` / `KLAVIYO_API_KEY` configured, each dispatcher runs in **dry run mode** — it returns the payload that would be sent without needing a real account, which lets you test the whole flow (including via `data/sample_payloads/`) without being connected to an actual Shopify store.

## Structure

```
shopify-automation-hub/
├── app/
│   ├── main.py                     <- Webhook endpoints
│   ├── hmac_verify.py              <- Shopify signature verification
│   └── dispatchers/
│       ├── notion_dispatcher.py    <- Creates a page in Notion
│       ├── slack_dispatcher.py     <- Notifies Slack (Incoming Webhook)
│       └── klaviyo_dispatcher.py   <- E-commerce event in Klaviyo
├── data/sample_payloads/           <- Mock payloads (real Shopify format)
├── tests/
│   ├── test_hmac_verify.py
│   └── test_webhooks.py
└── .env.example
```

## Tests

```bash
pytest tests/ -v
```

Covers: valid signature accepted, forged signature/tampered body rejected, the 3 webhooks in dry run mode, and the low-stock threshold logic.

## Why this stack

Notion, Slack and Klaviyo show up repeatedly in the integrations requested by mid-size Shopify stores — this hub shows the architecture pattern (secure webhook → event routing → per-service dispatcher) that easily extends to any other destination (ERP, spreadsheet, CRM).

## License

MIT — use freely in production.

</details>

---

**Feito por [Dimitre Araújo](https://github.com/Dimitrearaujo) — CD Tech**
