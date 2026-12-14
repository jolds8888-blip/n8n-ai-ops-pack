<div align="center">

<p align="center">
  <img src="assets/hero-banner.png" alt="n8n-ai-ops-pack Hero Banner" width="100%" />
</p>

<h1>🤖 n8n AI Ops Pack</h1>

<p>
  <strong>Production n8n AI Workflows (Lead Triage, Root-Cause Incident Bot, Daily KPI Briefing) + Zero-Dependency Python Schema Validator &amp; HMAC Simulator</strong>
</p>

<p>
  <a href="https://t.me/dmitry_vac"><img src="https://img.shields.io/badge/Telegram-10b981?style=for-the-badge&logo=telegram&logoColor=white" alt="Telegram"></a>
  <a href="#-60-second-quickstart"><img src="https://img.shields.io/badge/Quickstart-Zero_Deps-06b6d4?style=for-the-badge" alt="Quickstart"></a>
  <a href="https://github.com/jolds8888-blip/n8n-ai-ops-pack/actions"><img src="https://img.shields.io/badge/CI-Schema_%2B_Unit_Tests-0284c7?style=for-the-badge&logo=githubactions&logoColor=white" alt="CI Status"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-f59e0b?style=for-the-badge" alt="MIT License"></a>
</p>

</div>

---

## 🎯 Why This Repository Exists

Sharing raw `.json` n8n workflows usually leads to broken node links, accidentally committed API tokens, and no local way to test webhooks end-to-end.

**`n8n-ai-ops-pack`** pairs three production AI automation templates with a pure Python CLI toolkit:

1. **3 Ready-to-Import n8n AI Workflows (`workflows/`):** built to stay 100% secret-free using `$env` variables and compatible directly with [`n8n-go-webhook-relay`](https://github.com/jolds8888-blip/n8n-go-webhook-relay).
2. **Automated Schema &amp; Leak Validator (`tools/n8n_ops_cli.py validate`):** verifies every `connections` edge references an existing node and blocks commits containing accidental API keys or bot tokens.
3. **HMAC-SHA256 Webhook Simulator (`tools/n8n_ops_cli.py simulate`):** generates `X-Relay-Signature` + `X-Idempotency-Key` test traffic against your Go relay or local n8n instance without external tools.

---

## 📊 Included Workflows &amp; CLI Validator

<p align="center">
  <img src="assets/code-card-preview.png" alt="n8n AI Ops Pack CLI Validator" width="92%" />
</p>

| Workflow / Tool | Trigger / Entry | What It Automates |
| :--- | :--- | :--- |
| [`01-ai-lead-triage-telegram.json`](workflows/01-ai-lead-triage-telegram.json) | `POST /webhook/ai-lead-triage` | Classifies incoming leads via OpenAI-compatible LLM JSON mode and routes high-priority inquiries to Telegram |
| [`02-log-incident-root-cause.json`](workflows/02-log-incident-root-cause.json) | `POST /webhook/ops-incident` | Sends stack traces through an LLM diagnostician and delivers a 2-line root cause + fix command to Telegram |
| [`03-daily-kpi-briefing.json`](workflows/03-daily-kpi-briefing.json) | `Cron (09:00 Daily)` | Queries `n8n-go-webhook-relay` `/metrics` and dispatches a crisp daily delivery &amp; DLQ health digest to Telegram |
| [`tools/n8n_ops_cli.py`](tools/n8n_ops_cli.py) | Python 3.10+ CLI | `validate` (graph + secret hygiene), `graph` (Mermaid export), `simulate` (HMAC-SHA256 webhook sender) |

---

## 🏗️ End-to-End Integration with `n8n-go-webhook-relay`

```mermaid
flowchart LR
    A["🧪 CLI Simulator / Live Client\nX-Relay-Signature"] --> B["⚡ n8n-go-webhook-relay\nHMAC + Dedupe + DLQ"]
    B -->|"POST /webhook/ai-lead-triage"| C["🤖 LLM Intent Classifier\n$env.LLM_API_KEY"]
    C -->|"High Priority"| D["📱 Telegram Hot Lead Alert"]
    C -->|"Normal"| E["📱 Telegram Digest"]
```

---

## ⚡ 60-Second Quickstart

```bash
git clone git@github.com:jolds8888-blip/n8n-ai-ops-pack.git
cd n8n-ai-ops-pack

# 1. Validate all workflow JSON files & secret hygiene
python3 tools/n8n_ops_cli.py validate workflows

# 2. Export a Mermaid diagram of any workflow
python3 tools/n8n_ops_cli.py graph workflows/01-ai-lead-triage-telegram.json

# 3. Fire an HMAC-signed test event at your local n8n-go-webhook-relay
python3 tools/n8n_ops_cli.py simulate \
  --url http://localhost:8088/webhook/ai-lead-triage \
  --secret "$RELAY_HMAC_SECRET"
```

---

## 🤝 Custom n8n &amp; AI Automation Engineering

> Need bespoke **n8n AI workflows, LLM lead routers, automated reporting bots, or reliable webhook infrastructure**?
> Connect via the **[Telegram](https://t.me/dmitry_vac)** button or explore all repositories by **John** on [@jolds8888-blip](https://github.com/jolds8888-blip).
