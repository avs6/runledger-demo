# runledger-demo

Demo material for [RunLedger](https://github.com/avs6/runledger-community): scenario
simulations, hands-on labs and live traffic generators. Nothing here is part of the
product. Everything drives a normal RunLedger install the way a real integrator would.

## The demo setup

1. **Start RunLedger** from its own repository:

   ```bash
   cd ../runledger-community
   docker compose up -d
   ```

2. **Finish `/setup`.** Open the dashboard (http://localhost:3201), and create the platform
   admin and first workspace on the one-time setup page. The demo never creates accounts
   behind the product's back.

3. **Drive traffic through public APIs only:** the gateway, the SDK, `/ingest`, OTLP and
   MCP, signed in as that admin or with workspace API keys it mints. The demo never
   writes to the database and never calls internal endpoints (`/admin/*`, `/internal/*`,
   the admin secret).

```bash
python -m venv .venv && . .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Whole cluster: orgs, workspaces, runs, routes, budgets, outcomes, alerts (2-3 minutes)
python simulate/full_simulate.py --admin-email you@example.com --admin-password '...'
python simulate/full_simulate.py --scenario-set all --traffic-multiplier 5

# Quick two-org REST seed
python simulate/seed_demo.py

# Live traffic for a LocalAI / homelab setup (state in .localai-runledger.json)
python traffic/bootstrap_runledger_org.py
python traffic/generate_agent_traffic.py --workspace PythonAgents --source python
python traffic/generate_otlp_traffic.py --workspace OpenWebUI --source openwebui
python traffic/inject_mcp_configs.py      # points Claude Desktop / Codex at `runledger mcp-bridge`
```

## Layout

| Folder | What is in it |
|--------|---------------|
| [`simulate/`](simulate) | `full_simulate.py` (scenario engine runner), `seed_demo.py`, `demo_scenario.py` (the canonical orgs and users), `cleanup.py`, and [`scenarios/`](simulate/scenarios) (the engine `_base.py` and the Ollama scenarios). |
| [`labs/`](labs/README.md) | Hands-on workbook, sales-engineering walkthrough, guided demo scenarios, lab agents (`labs/agents/`) and sample prompts, datasets and policies. |
| [`traffic/`](traffic) | LocalAI / homelab org bootstrap, synthetic agent and OTLP traffic, MCP config injection. |
| [`configs/`](configs) | Pricing for the simulated (mostly local Ollama) models, imported through the pricing API. |
| [`docs/homelab.md`](docs/homelab.md) | The homelab walkthrough (continuous traffic loops, logins). |

## Resetting

The simplest reset is in the RunLedger checkout: `docker compose down -v`, then `/setup`
again. `simulate/full_simulate.py` never resets anything unless you pass `--clean`
(truncate data tables, keep logins and pricing) or `--hard-clean` (wipe every volume).

Those flags, and `simulate/cleanup.py` itself, are the one exception to "no database
writes": they wipe a throwaway **local** stack with `docker compose exec` inside its own
containers. They refuse a non-local API URL or a remote Docker daemon, and `cleanup.py`
needs `--yes`:

```bash
python simulate/cleanup.py --runledger-dir ../runledger-community --yes
python simulate/full_simulate.py --clean --runledger-dir ../runledger-community
```

## History

This repository was split out of `runledger-community` with `git filter-repo`, keeping the
commits that touched these files (their old homes were `scripts/core/`, `scripts/scenarios/`,
`scripts/labs/`, `scripts/localai/`, `scripts/configs/` and `DEMO.md`). API keys and local
paths that appeared in that history were redacted.

Verification of the product lives in the product repo (`tests/e2e/`, `make verify`), and
its operator tools in `scripts/ops/`.
