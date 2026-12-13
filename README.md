# ⚖️ Legal MCP — Standalone

**Author:** Amnat Chaisirum · X: [@AChaisirum](https://x.com/AChaisirum)

> **SoloCorp OS · Legal department (Tulya) split into a single standalone MCP server**
>
> This tool **records review requests** and **compliance checklists** for human review —
> it **is not a lawyer, does not provide legal advice, does not sign, and approves nothing at all**
> Every result carries `requires_human_review: true`

## What is this

Legal MCP is the Legal department MCP from SoloCorp OS (original: `axis_mcp/departments/legal_mcp.py`)
extracted into a standalone repo for a hackathon / use with any MCP client
(Claude Desktop, OpenCode, other agent frameworks) over **stdio transport**

- 4 tools, no LLM, no network calls, no storing of secrets/credentials
- `legal_create_review` writes a `.md` template file to `legal_vault/reviews/` with a `sha256` so it can be verified after the fact
- Permission scope: writes only inside the designated reviews folder (prevents path traversal)

## Install and run (3 commands)

```bash
pip install .            # or skip the install: pip install "mcp==2.3.0"
python3 mcp_server.py    # waits for an MCP client to connect over stdio (do not type into this terminal)
```

Alternative — run through a clean venv:

```bash
python3 -m venv .venv && .venv/bin/pip install . && .venv/bin/legal-mcp
```

## Let an AI agent call it (MCP client config)

```json
{
  "mcpServers": {
    "legal": {
      "command": "python3",
      "args": ["/absolute/path/to/legal-mcp/mcp_server.py"],
      "env": {
        "LEGAL_MCP_WORKSPACE": "/absolute/path/to/legal-mcp/legal_vault"
      }
    }
  }
}
```

If `LEGAL_MCP_WORKSPACE` is not set, it defaults to `./legal_vault` next to the folder it runs from
(most agents accept this OpenCode-style `command` + `args` + `env` format directly)

## Tools

| Tool | Parameters | What it does | Returns |
|:--|:--|:--|:--|
| `legal_department_info` | — | Department head info (Tulya), the 3 specialists, scope of work, data root | JSON string, `requires_human_review: true` |
| `legal_list_matters` | `limit: int = 10` | Current legal matters list (records only, not advice) | `{status, matters[], count, requires_human_review}` |
| `legal_create_review` | `title: str`, `brief: str = ""` | Creates a `REVIEW-<slug>.md` file in `legal_vault/reviews/`, always with **AWAITING HUMAN REVIEW** status | `{status, path, sha256, requires_human_review}` or `{status:"error", error:"invalid_title"\|"write_out_of_bounds"}` |
| `legal_check_compliance` | `items_csv: str` e.g. `"soc2, iso27001, pdpa"` | Turns the list into a checklist — every item's verdict is `requires_human_review` | `{status, checklist[], count, requires_human_review}` or `{error:"empty_items"}` |

Example output of `legal_check_compliance("soc2, iso27001")`:

```json
{"status": "ok", "department": "legal",
 "checklist": [
   {"item": "soc2", "verdict": "requires_human_review"},
   {"item": "iso27001", "verdict": "requires_human_review"}],
 "count": 2, "requires_human_review": true}
```

## Safety boundary

- ❌ **Not a lawyer** — does not provide legal advice, does not interpret the law on a specialist's behalf
- ❌ **Does not sign / approve / publish** — created files are templates with
  `AWAITING HUMAN REVIEW (this tool never approves)` status only
- ✅ **Evidence-required** — every review creation carries the `sha256` of the file content,
  so it can be re-verified that the file was not altered after creation
- ✅ **Least privilege** — writes only under `legal_vault/reviews/`
  (slug limited to `[A-Za-z0-9_-]{1,64}` + an `is_relative_to` check prevents traversal)
- ✅ **Local-first, offline** — stdlib + MCP SDK only, no network, holds no API keys

**Before using any document from this server for real work, it must always pass review by a lawyer / human specialist first**

## Project structure

```
legal-mcp/
├── mcp_server.py    # the entire server (4 tools, stdio) — standalone, no other business logic
├── pyproject.toml   # name=legal-mcp, single dependency: mcp==2.3.0 (Python >=3.10)
├── README.md        # this file
├── TOOLS.md         # full tool catalog: EXISTING (the 4 above) + template-vault tools + PROPOSED (not yet implemented)
├── SOUL.md          # identity/scope of the Legal department (Tulya)
├── ROADMAP.md       # vision for judges: multi-jurisdiction roadmap + who this is for
├── LICENSE          # MIT License
└── .gitignore       # .venv, __pycache__, .env, legal_vault/ (runtime data)
```

## Vision and roadmap (for reviewers)
Today this build covers **Thai corporate law only** — a deliberate hackathon-time
scoping decision. The roadmap grows **specialist legal agent teams per
jurisdiction**, deepening Thailand first. Legal MCP is **not** a replacement
for lawyers: its ideal user is the lawyer (or the prepared layperson) who
stays in charge of every decision. Full statement: [`ROADMAP.md`](ROADMAP.md).

## Provenance

Extracted from SoloCorp OS (`axis_mcp/departments/legal_mcp.py`) — a faithful thin
re-implementation: signatures, JSON shapes, and safety wording are identical to the original in every case.
The parts removed are the imports tied to the monorepo (`axis_mcp.paths` / `bus_store` /
`runtime_freshness`), replaced with an env workspace + stdlib `json`
