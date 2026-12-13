# Legal MCP — TOOLS.md

> Status: **EXISTING** = already in this repo's code · **PROPOSED** = newly proposed, not yet implemented
> Common rule for every tool: `requires_human_review: true` — no tool approves/signs/gives final advice in place of a human
> (per the original docstring at `axis_mcp/departments/legal_mcp.py:1-2`)
>
> **Shipped in this standalone repo:** `mcp_server.py` implements the 4 tools in §A over stdio (no LLM, no network calls). §B describes a template-vault server in the origin monorepo that is **not shipped in this repo**. §C tools are PROPOSED only.
> **Canonical demo:** `demo.mp4` (61s, English voice-over) at https://github.com/Dr-SoloDev/axis-legal-mcp — script in `DEMO-SCRIPT.md`.

## A. EXISTING — axis_mcp Legal department (shipped here as `mcp_server.py`)

Origin file: `axis_mcp/departments/legal_mcp.py` · Shipped standalone equivalent: `mcp_server.py` (same 4 tool names/signatures)

| Tool | Purpose | Inputs | Outputs | Reference |
|:-----|:--------|:-------|:--------|:----------|
| `legal_department_info` | Returns the Legal head/specialists/scope/data root + runtime freshness | — | JSON: `head{id:legal-tulya,…}`, `specialists[]`, `data_root: legal_vault/reviews/`, `requires_human_review` | `legal_mcp.py:29` |
| `legal_list_matters` | List of legal matters (records only) | `limit:int=10` | JSON: `matters[{matter_id,name,status}]`, `count` | `legal_mcp.py:50` |
| `legal_create_review` | Creates a review request file (template; **never approves**) into `legal_vault/reviews/REVIEW-<slug>.md` | `title:str`, `brief:str=""` | JSON: `path`, `sha256`, error `invalid_title`/`write_out_of_bounds` | `legal_mcp.py:69` |
| `legal_check_compliance` | Records a checklist; every item = `requires_human_review` | `items_csv:str` (comma-separated) | JSON: `checklist[{item,verdict}]`, `count`; error `empty_items` | `legal_mcp.py:112` |

Specialists declared in `legal_department_info` (`legal_mcp.py:39-41`):
`compliance-auditor` (SOC 2/ISO 27001/HIPAA/PCI-DSS) ·
`legal-document-review` (contract review, risk) ·
`legal-client-intake` (screening, conflict check) — these are roles in profiles, not separate tools

## B. EXISTING (origin monorepo, NOT shipped in this repo) — legal_vault MCP server (template vault)

File: `legal_vault/mcp_server/server.py` · 8 Thai template sets in `legal_vault/templates/`
(nda-mutual, nda-one-way, customer-agreement, consulting-agreement,
advisor-agreement-fast, ip-assignment, privacy-policy-pdpa, terms-of-service — directory structure only; contents not opened this round)

| Tool | Purpose | Inputs | Outputs | Reference |
|:-----|:--------|:-------|:--------|:----------|
| `list_documents` | List templates in the vault with metadata | `status_filter:str="approved"`, `doc_type_filter:str="all"` | `dict` summaries (filter: `status_filter="all"` includes drafts) | `server.py:38` |
| `search_documents` | Search templates by keyword/use-case/framework/jurisdiction (Thai/English) | `query:str`, `use_case?`, `framework?`, `jurisdiction?`, `status_filter="approved"` | `dict` search results (title, use_cases, frameworks, body match) | `server.py:58` |
| `get_document` | Retrieve the full Thai template + metadata (+USAGE guide) | `doc_id:str`, `include_usage_guide:bool=True`, `include_us_reference:bool=False` | `dict` full text; **must check `counsel_warning` — if not null, an external lawyer must review it** | `server.py:88` |

## C. PROPOSED — retrieval / Thai corporate work (not yet implemented)

> These 4 tools are the gaps that SOUL.md (§5–§7, §9.5) depends on — implement them as a retrieval/deadline layer separate from the department tools above
> Never implement these tools to "adjudicate" by themselves: return evidence + status for a human to decide

| Tool (PROPOSED) | Purpose | Inputs | Outputs (intended) |
|:----------------|:--------|:-------|:-------------------|
| `statute_search_by_uri` | Search Thai statutory text by URI/subject category; return the in-force version (SOUL §6) — the foundation of every `[n]` | `uri:str` (e.g. statute structure/category), `as_of_date:str?`, `jurisdiction:str="TH"` | `[{uri, title, version, effective_date, retrieved_at, full_text_ref}]` or `UNVERIFIED_VERSION` if conflicting/not found — **must never return invented section numbers** |
| `deadline_calculator` | Calculate the end date from a trigger per SOUL §7 (8 rows) + business-day calendar | `trigger_date:str`, `trigger_type:str`, `day_type: calendar|business`, `period:str`, `source_uri:str` | `{end_date, end_time?, channel?, buffer_warnings[], inputs{…}, source[n]}` or `OVERDUE`; 100% reproducible from inputs |
| `intake_checklist` | Create/check the 8-question intake (SOUL §4) as a matter record | `matter_id?`, `answers: dict(q1..q8)` (empty values allowed) | `{answered[], missing[], conflicts[], ready_for_analysis: bool}` — if `false`, the agent must not conclude |
| `contract_authority_check` | Check signing authority per the Signature Protocol (SOUL §9.5): affidavit/certification/seal/authorized signatories/articles | `company_reg_no:str`, `certificate_date:str`, `signatories:[str]`, `seal_attached:bool`, `power_of_attorney?:str` | `{checks[{item, status: ok|missing|mismatch, evidence}], binds_company: "cannot_confirm"|"appears_authorized_human_confirm"}` — never returns `approved` |

## D. Gaps still missing (missing)

- No retrieval layer for real Thai statutory text yet (statute URI corpus) — `[n]` in SOUL.md are therefore structural references awaiting mapping to real URIs
- No deadline calculator / business-day calendar yet — use the manual table in SOUL §7 for now
- `legal_list_matters` still returns hard-coded sample matters (`legal_mcp.py:54-56`); it does not read from a real store
- No tool to automatically read/check company affidavit–articles–seal files (`contract_authority_check` accepts only human-entered data in this draft)
- Template contents in `legal_vault/templates/*/th.md` were not opened this round (directory structure only, per instructions) — `get_document` is the proper entry point instead of raw reading

---
*Sources (origin SoloCorp OS monorepo): `profiles/13-legal/SOUL.md` (original — Tulya, 12 years/PDPA/licensing) ·
`axis_mcp/departments/legal_mcp.py` · `legal_vault/mcp_server/server.py` ·
structure of `legal_vault/{templates,reviews,LEGAL.md}` — §B/origin paths above are not shipped in this standalone repo; the shipped server is `mcp_server.py` (§A). Canonical demo: `demo.mp4` (61s, English voice-over) at https://github.com/Dr-SoloDev/axis-legal-mcp*
