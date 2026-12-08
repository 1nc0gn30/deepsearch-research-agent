<div align="center">

# DeepSearch Research Agent & Studio

</div>

<p align="center">Zero-dependency research pipeline with query planning, source extraction, citation graphs, and a local web UI.</p>

<p align="center">
<a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square" alt="MIT"></a>
<a href="package.json"><img src="https://img.shields.io/badge/version-2.7.0-blue.svg?style=flat-square" alt="version"></a>
<a href="pyproject.toml"><img src="https://img.shields.io/badge/python-3.9+-3776AB.svg?style=flat-square" alt="python"></a>
<a href="pyproject.toml"><img src="https://img.shields.io/badge/dependencies-0-green.svg?style=flat-square" alt="deps"></a>
</p>

| Version | Server default | CLI entry | MCP tools |
| --- | --- | --- | --- |
| `2.7.0` | `127.0.0.1:8122` | `deepsearch` | 7 |

## 30-Second Quickstart

```bash
git clone https://github.com/1nc0gn30/deepsearch-research-agent.git
cd deepsearch-research-agent
python3 server.py --host 127.0.0.1 --port 8122
# open http://127.0.0.1:8122
```

```bash
npm start          # same as above (package.json)
deepsearch plan "eBPF packet filtering" --depth quick --json
deepsearch research "ML-DSA signatures" --depth deep --format markdown
```

## How It Works

```mermaid
flowchart LR
    Q[plan: query angles] --> F[fetch: SSRF-guarded extract]
    F --> S[corroborate + synthesize facts]
    S --> G[evidence graph: TrustRank + cycle check]
    G --> R[export: md / html / json / bibtex]
    R --> UI[Studio UI + REST on :8122]
```

## CLI / API

| Type | Command / Route | Purpose |
| --- | --- | --- |
| CLI | `deepsearch research <topic> [--depth] [--format]` | Run full pipeline, render report |
| CLI | `deepsearch plan <topic> [--depth] [--json]` | List sub-queries and angles |
| CLI | `deepsearch fetch <url> [--raw] [--timeout]` | Fetch URL, extract text |
| CLI | `deepsearch corroborate <sources> [--claim] [--json]` | Score claim agreement |
| CLI | `deepsearch provenance [--sources] [--trace] [--export-svg]` | Graph analysis (`graph` alias) |
| CLI | `deepsearch serve [--host] [--port]` | Start Studio + REST (`server.py`) |
| CLI | `deepsearch mcp [--tools]` | Start MCP server over stdio |
| CLI | `deepsearch platform [--no-network] [--json]` | Diagnostics (`doctor` alias) |
| CLI | `deepsearch-research-agent-tui --once [--json]` | Braille citation-DAG TUI (`bin/`) |
| `GET` | `/health`, `/api/health`, `/api/stats`, `/api/diagnostics` | Health, metrics, diagnostics |
| `GET` | `/api/mcp/config` | MCP configs for Claude/Cursor/Cline/Zed |
| `POST` | `/api/plan`, `/api/research`, `/api/fetch` | Plan, research, fetch |
| `POST` | `/api/corroborate`, `/api/export`, `/api/export-bundle` | Validate, convert, ZIP bundle |
| `GET/POST` | `/api/evidence-graph` (`/api/provenance`) | Graph analysis + SVG |

## Verify

```bash
PYTHONPATH=src python3 -m pytest -q
node --test tests/test_frontend_engine.mjs
```

<details>
<summary>Repository tree</summary>

```
.
├── bin/deepsearch-research-agent  # CLI wrapper (also: deepsearch)
├── bin/deepsearch-research-agent-tui  # Braille DAG TUI
├── bin/deepsearch.js              # node entry
├── server.py                      # launcher → src/.../ui_server.py (:8122)
├── src/deepsearch_research_agent/
│   ├── cli.py  planner.py  crawler.py  url_guard.py
│   ├── synthesizer.py  evidence_graph.py  contradiction_detector.py
│   ├── report_engine.py  ui_server.py  mcp_server.py  compat.py
├── tests/                         # pytest + test_frontend_engine.mjs
├── examples/  public/  electron/  docs/  scripts/
├── package.json  pyproject.toml  setup.py  Makefile
└── LICENSE (MIT)
```

</details>

## License

MIT — see [LICENSE](LICENSE). By Neal Frazier Tech ([@1nc0gn30](https://github.com/1nc0gn30)) / [NullAI Platform](https://nullai.tech).
