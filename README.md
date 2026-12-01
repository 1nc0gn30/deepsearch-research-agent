<div align="center">
  <img src="assets/hero-banner.svg" alt="DeepSearch Research Agent &amp; Studio v2.7.0 Banner" width="100%" />
</div>

# DeepSearch Research Agent & Studio (`v2.7.0`)

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Dependencies: Zero](https://img.shields.io/badge/dependencies-0-success.svg)](pyproject.toml)
[![Zoth Studio Dossier](https://img.shields.io/badge/Zoth%20Studio-Dossier-D4AF37.svg)](https://zoth.nullai.tech/tools/deepsearch-research-agent)

Zero-dependency multi-source deep research agent, Tree-of-Thought query planner, directed citation-provenance graph analyzer, cross-source contradiction detector, and dual-theme DeepSearch Studio built on the Python 3.9+ standard library. Ships with a hardened loopback REST + Web UI server on `127.0.0.1:8122`, a unified ZothOS CLI (`deepsearch-research-agent` / `deepsearch`), a Unicode `U+2800` Braille citation-DAG TUI, and a JSON-RPC 2.0 Model Context Protocol (MCP) server exposing 7 tools.

Engineered by Neal Frazier Tech ([`@1nc0gn30`](https://github.com/1nc0gn30)) • [NullAI Platform](https://nullai.tech).

---

## What It Does

- **5-Stage Deterministic Pipeline**: Tree-of-Thought query decomposition (`planner.py`) → SSRF-guarded extraction (`crawler.py` + `url_guard.py`) → fact/metric synthesis (`synthesizer.py`) → directed citation provenance DAG with DFS circular-citation detection & TrustRank authority (`evidence_graph.py`) + contradiction auditing (`contradiction_detector.py`) → multi-format report rendering (`report_engine.py`).
- **Dual-Theme DeepSearch Studio (`127.0.0.1:8122`)**: Editorial Ivory Light Mode and Obsidian Gold Dark Mode with interactive citation-graph node lineage inspection, real-time `:8122/api/*` integration, and deterministic in-browser offline fallback.
- **Hardened Local Security**: Loopback `Host` allowlist (`403`), exact-port CORS (`:8122` and Zoth Studio `:3000` only), all 4 security headers + strict zero-egress CSP, `1 MiB` `POST` body cap (`413`), SSRF + `file://` URL guard, XSS-escaped SVG/HTML renderers, and sanitized attachment headers.
- **100% Free & Open Access**: Zero paywalls, zero telemetry, full Markdown / HTML / JSON / BibTeX / ZIP export unlocked by default.

---

## Quickstart

```bash
git clone https://github.com/1nc0gn30/deepsearch-research-agent.git
cd deepsearch-research-agent
python3 server.py --host 127.0.0.1 --port 8122
```

Open `http://127.0.0.1:8122` in your browser, or view the Zoth Studio v2 dossier at [`https://zoth.nullai.tech/tools/deepsearch-research-agent`](https://zoth.nullai.tech/tools/deepsearch-research-agent).

---

## ZothOS CLI, Braille TUI & MCP Commands

### CLI Subcommands (`deepsearch-research-agent` / `deepsearch`)

```bash
deepsearch-research-agent --version
deepsearch-research-agent --status --json
deepsearch-research-agent plan "Fault-tolerant logical qubit scaling" --depth deep --json
deepsearch-research-agent research "Linux eBPF zero-trust packet filtering" --depth deep --format markdown
deepsearch-research-agent research "Post-quantum ML-DSA signatures" --format bibtex
deepsearch-research-agent fetch https://example.com
deepsearch-research-agent provenance --json
deepsearch-research-agent platform --no-network --json
deepsearch-research-agent serve --host 127.0.0.1 --port 8122
```

### Unicode `U+2800` Braille Citation-DAG TUI

```bash
deepsearch-research-agent-tui --once
deepsearch-research-agent-tui --topic "Byzantine consensus quorums" --json
```

### Model Context Protocol (MCP) Server (7 Tools)

```bash
deepsearch-research-agent mcp
deepsearch-research-agent mcp --tools
```

Registered MCP tools:
- `deepsearch_plan` — Decompose a topic into prioritized angles and Boolean/adversarial sub-queries.
- `deepsearch_execute` — Execute the 5-stage synthesis pipeline (Markdown, HTML, JSON, or BibTeX).
- `deepsearch_fetch` — SSRF-guarded HTTP/HTTPS fetch and clean HTML-to-Markdown extraction.
- `deepsearch_corroborate` — Evaluate multi-source claim consensus and stance divergence.
- `deepsearch_evidence_graph` — Build citation DAGs, detect circular reporting loops, and compute TrustRank authority.
- `deepsearch_export_report` — Render structured dossiers into Markdown, XSS-escaped HTML, JSON, or BibTeX.
- `deepsearch_get_diagnostics` — Return runtime, OS capabilities, and registered MCP tools.

---

## Hardened REST API (`http://127.0.0.1:8122`)

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET`/`HEAD` | `/health`, `/api/health` | Service health status (`version: "2.7.0"`) |
| `GET`/`HEAD` | `/api/stats` | Pipeline and security guard metrics |
| `GET` | `/api/diagnostics` | Runtime environment & capability diagnostics |
| `GET` | `/api/mcp/config` | Copyable MCP configs for Claude Desktop, Cursor, Cline, and Zed |
| `POST` | `/api/plan` | Tree-of-Thought query plan generation |
| `POST` | `/api/research` | Full 5-stage research synthesis (`markdown`, `html`, `json`, `bibtex`) |
| `POST` | `/api/fetch` | SSRF-guarded URL fetch & extraction |
| `POST` | `/api/corroborate` | Multi-source claim corroboration matrix |
| `GET`/`POST` | `/api/evidence-graph` | Citation DAG analysis, cycle detection & safe SVG rendering |
| `POST` | `/api/export` | Format conversion (JSON response only; remote `output_path` blocked with `403`) |
| `POST` | `/api/export-bundle` | ZIP bundle export (`report.md`, `report.html`, `report.json`, `citations.bib`) |

---

## Testing & Verification

```bash
PYTHONPATH=src /opt/zothos-ai-env/bin/pytest -q
PYTHONPATH=src python3 -m deepsearch_research_agent.cli test
node --test tests/test_frontend_engine.mjs
```

---

## Support

DeepSearch Research Agent is 100% free and open-access software with zero paywalls. Optional community support:
- [Buy Us a Coffee (Stripe)](https://buy.stripe.com/3cIfZg27PdKo2D64Ocfw40X)
- Solana Tip: `GG2eQbVh8ut1BK6j1A2tz7pSySdLpD38BgyEhGcxdXoK`

## License

MIT License. Engineered by Neal Frazier Tech (@1nc0gn30) • NullAI Platform.
