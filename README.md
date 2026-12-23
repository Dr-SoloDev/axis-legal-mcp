# Legal MCP — Standalone

[![License: MIT](https://img.shields.io/badge/license-MIT-green?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/Python-%3E%3D3.10-blue?style=flat-square)](pyproject.toml)
[![MCP](https://img.shields.io/badge/MCP-stdio-orange?style=flat-square)](#2-run-it-in-1-minute-for-developers)
[![lablab](https://img.shields.io/badge/lablab-Agent%20Stack%2048-lightgrey?style=flat-square)](#demo)
[![Tools](https://img.shields.io/badge/tools-7-%23FF6B35?style=flat-square)](#tools-by-workflow)
[![Version](https://img.shields.io/badge/version-v1.1-blue?style=flat-square)](#tools-by-workflow)

A standalone MCP server that records legal review requests and compliance
checklists for human review — over stdio, with no LLM and no network calls.

[![Legal MCP demo cover](cover.jpg)](demo.mp4)

**Author:** Amnat Chaisirum · X: [@AChaisirum](https://x.com/AChaisirum)

> **Safety boundary:** This tool records review requests and compliance
> checklists for human review. It is not a lawyer, does not provide legal
> advice, does not sign, and approves nothing. Every result carries
> `requires_human_review: true`.

## Contents

- [Why use it (for everyone)](#1-why-use-it-for-everyone)
- [Demo](#demo)
- [What is this](#what-is-this)
- [Run it in 1 minute (for developers)](#2-run-it-in-1-minute-for-developers)
- [Tools by workflow](#tools-by-workflow)
- [Data contract](#data-contract)
- [Safety rules](#safety-rules)
- [Project structure](#project-structure)
- [Vision and roadmap](#vision-and-roadmap)
- [Part of AXIS Framework](#part-of-axis-framework)
- [Provenance](#provenance)
- [License](#license)

## 1. Why use it (for everyone)

- **AI prepares, the lawyer decides.** The server only records review
  requests and checklists — it never approves anything and never signs.
- **Your documents stay local.** `legal_create_review` writes a template
  file inside your workspace folder; nothing leaves your machine.
- **No made-up law.** Intake and authority checks report what is present
  and what is missing — missing evidence is flagged, never invented.
- **Every output is verifiable.** Created files carry a `sha256` of their
  content, so any later edit is detectable.

### How it fits together (workflow)

```text
[ Workspace files (matters.json, your documents) ]
            │
            ▼
[ Legal MCP (7 tools) ] ──▶ [ Review requests & checklists ]
            │                            │
            └──────────────▶ Human lawyer reviews and approves
```

## Demo

- **Demo video:** [`demo.mp4`](demo.mp4) (61s, English voice-over)
- **Slides:** [`slides.pdf`](slides.pdf)

## What is this

Legal MCP is the Legal department MCP from SoloCorp OS (original:
`axis_mcp/departments/legal_mcp.py`) extracted into a standalone repo for a
hackathon / use with any MCP client (Claude Desktop, OpenCode, other agent
frameworks) over **stdio transport**.

- 7 tools (v1.1), no LLM, no network calls, no storing of secrets/credentials
- `legal_create_review` writes a `.md` template file to
  `legal_vault/reviews/` with a `sha256`, so it can be verified after the fact
- Permission scope: writes only inside the designated reviews folder
  (prevents path traversal)

## 2. Run it in 1 minute (for developers)

**Step 1 — Install**

```bash
pip install .            # or skip the install: pip install "mcp==2.3.0"
python3 mcp_server.py    # waits for an MCP client to connect over stdio (do not type into this terminal)
```

Alternative — run through a clean venv:

```bash
python3 -m venv .venv && .venv/bin/pip install . && .venv/bin/legal-mcp
```

**Step 2 — Point your AI client (e.g. Claude Desktop) at it**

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

If `LEGAL_MCP_WORKSPACE` is not set, it defaults to `./legal_vault` next to
the folder it runs from (most agents accept this OpenCode-style `command` +
`args` + `env` format directly).

## Tools by workflow

Grouped by the order work actually happens — so both humans and agents can
pick the right tool quickly. Full specifications are in
[`TOOLS.md`](TOOLS.md).

### 1 · Information & intake

| Tool | Inputs | What it does | Returns |
|:-----|:-------|:-------------|:--------|
| `legal_department_info` | — | Department head info (Tulya), the 3 specialists, scope of work, data root | JSON string, `requires_human_review: true` |
| `legal_list_matters` | `limit: int = 10` | Matters read from `<workspace>/matters.json` (records only, not advice; empty/invalid store reported honestly, no sample fallback) | `{status, matters[], count, source, requires_human_review}` |
| `intake_checklist` *(v1.1)* | 11 optional fields (client, counterparty, matter, business type, entity type, capital, employees, foreign shareholders/directors, personal data, government contracts, looming deadline) | Returns the structured intake questions with each answer marked `provided`/`missing` — advisory only, no opinion given | `{status, checklist[], missing_count, requires_human_review}` |

### 2 · Review & authority

| Tool | Inputs | What it does | Returns |
|:-----|:-------|:-------------|:--------|
| `legal_create_review` | `title: str`, `brief: str = ""` | Creates a `REVIEW-<slug>.md` file in `legal_vault/reviews/`, always with **AWAITING HUMAN REVIEW** status | `{status, path, sha256, requires_human_review}` or `{status:"error", error:"invalid_title"\|"write_out_of_bounds"}` |
| `contract_authority_check` *(v1.1)* | `signer_name`, `signer_role`, `authorised_signers[]`, affidavit/seal/board-approval/POA presence flags, `counterparty` | Checks which authority documents are present; incomplete or unverifiable authority is flagged `unverified`, never assumed | `{status, checks[], authority_status, requires_human_review}` |

### 3 · Compliance & refusal

| Tool | Inputs | What it does | Returns |
|:-----|:-------|:-------------|:--------|
| `legal_check_compliance` | `items_csv: str`, e.g. `"soc2, iso27001, pdpa"` | Turns the list into a checklist — every item's verdict is `requires_human_review` | `{status, checklist[], count, requires_human_review}` or `{error:"empty_items"}` |
| `evasion_refusal_check` *(v1.1)* | `request_text: str` | Advisory pattern check (EN + Thai terms): flags possible evasion/backdating/nominee/falsification requests so drafting is refused and a lawful alternative offered; a clean match is **not** a legal clearance | `{status, risk_flag, matched_patterns[], advisory: true, requires_human_review}` |

Example output of `legal_check_compliance("soc2, iso27001")`:

```json
{"status": "ok", "department": "legal",
 "checklist": [
   {"item": "soc2", "verdict": "requires_human_review"},
   {"item": "iso27001", "verdict": "requires_human_review"}],
 "count": 2, "requires_human_review": true}
```

## Data contract

Workspace layout (`LEGAL_MCP_WORKSPACE` || `SOLOCORP_WORKSPACE` ||
`./legal_vault`):

| Path | Purpose |
|:-----|:--------|
| `matters.json` | Optional matter records read by `legal_list_matters` (a JSON list, or `{"matters": [...]}`); missing/invalid is reported honestly, never replaced with samples |
| `reviews/REVIEW-<slug>.md` | Review-request templates written by `legal_create_review` (auto-created folder, SHA-256 in the response) |

## Safety rules

> *"We don't choose the fastest path — we choose the safest path.
> Speed without control, in business, is catastrophe."*
>
> *"Having brakes doesn't slow us down — it lets us dare to accelerate
> faster, because we know we can stop ourselves at any moment. It may
> not be the safest way, but we remain in control. The decision stays
> with us."*

> **Not a lawyer. Never signs. Approves nothing.**
> Everything this server returns carries `requires_human_review: true`.
> Created files are templates with
> `AWAITING HUMAN REVIEW (this tool never approves)` status only.

- ❌ **Not a lawyer** — does not provide legal advice, does not interpret the
  law on a specialist's behalf
- ❌ **Does not sign / approve / publish** — created files are templates with
  `AWAITING HUMAN REVIEW (this tool never approves)` status only; nothing is
  ever sent anywhere by this server
- ✅ **Evidence-required** — every review creation carries the `sha256` of the
  file content, so it can be re-verified that the file was not altered after
  creation
- ✅ **Least privilege** — writes only under `legal_vault/reviews/`
  (slug limited to `[A-Za-z0-9_-]{1,64}` + an `is_relative_to` check prevents
  traversal)
- ✅ **Local-first, offline** — stdlib + MCP SDK only, no network, holds no
  API keys

**Before using any document from this server for real work, it must always
pass review by a lawyer / human specialist first.**

## Project structure

```text
legal-mcp/
├── mcp_server.py       # the entire server (7 tools, stdio) — standalone, no other business logic
├── pyproject.toml      # name=legal-mcp, single dependency: mcp==2.3.0 (Python >=3.10)
├── README.md           # this file
├── TOOLS.md            # full tool catalog: EXISTING (the 4 above) + template-vault tools + PROPOSED (not yet implemented)
├── SOUL.md             # identity/scope of the Legal department (Tulya)
├── ROADMAP.md          # vision for judges: multi-jurisdiction roadmap + who this is for
├── DEMO-SCRIPT.md      # demo script and recording notes
├── SUBMISSION.md       # lablab submission draft
├── cover.jpg           # demo cover image
├── demo.mp4            # demo video (61s, English voice-over)
├── slides.pdf          # demo slides
├── LICENSE             # MIT License
└── .gitignore          # .venv, __pycache__, .env, legal_vault/ (runtime data)
```

## Agent Stack 48

**AXIS Legal MCP** — submitted to Agent Stack 48 (AI Agents & Tools Hackathon).

![Agent Stack 48 photo](media/agent-stack-48-photo.jpg)

<p><img src="media/agent-stack-48-certificate.jpg" alt="Agent Stack 48 certificate" width="720"></p>

## Vision and roadmap

Today this build covers **Thai corporate law only** — a deliberate hackathon-time
scoping decision. The roadmap grows **specialist legal agent teams per
jurisdiction**, deepening Thailand first. Legal MCP is **not** a replacement
for lawyers: its ideal user is the lawyer (or the prepared layperson) who
stays in charge of every decision. Full statement: [`ROADMAP.md`](ROADMAP.md).

## Part of AXIS Framework

Legal MCP was developed for use within AXIS Framework / SoloCorp OS (Legal
department), and was extracted as a standalone repository for the hackathon.
The AXIS Framework source repository is
[github.com/Dr-SoloDev/axis-framework](https://github.com/Dr-SoloDev/axis-framework).

## Provenance

Extracted from SoloCorp OS (`axis_mcp/departments/legal_mcp.py`) — a faithful
thin re-implementation: signatures, JSON shapes, and safety wording are
identical to the original in every case. The parts removed are the imports
tied to the monorepo (`axis_mcp.paths` / `bus_store` / `runtime_freshness`),
replaced with an env workspace + stdlib `json`.

## License

MIT — see [`LICENSE`](LICENSE). Copyright (c) 2026 Amnat Chaisirum.
