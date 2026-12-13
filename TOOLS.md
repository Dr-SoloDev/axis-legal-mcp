# Legal MCP — TOOLS.md

> Status: **EXISTING** = already in this repo's code · **PROPOSED** = newly proposed, not yet implemented
> Common rule for every tool: `requires_human_review: true` — no tool approves/signs/gives final advice in place of a human
> (per the original docstring at `axis_mcp/departments/legal_mcp.py:1-2`)
>
> **Shipped in this standalone repo (v1.1):** `mcp_server.py` implements the 7 tools in §A over stdio (no LLM, no network calls). §B describes a template-vault server in the origin monorepo that is **not shipped in this repo**. §C tools are PROPOSED only.
> **Canonical demo:** `demo.mp4` (61s, English voice-over) at https://github.com/Dr-SoloDev/axis-legal-mcp — script in `DEMO-SCRIPT.md`.

## A. EXISTING — axis_mcp Legal department (shipped here as `mcp_server.py`, v1.1)

Origin file: `axis_mcp/departments/legal_mcp.py` · Shipped standalone equivalent: `mcp_server.py` (same tool names/signatures for the original 4, plus the 3 v1.1 tools below)

| Tool | Purpose | Inputs | Outputs | Reference |
|:-----|:--------|:-------|:--------|:----------|
| `legal_department_info` | Returns the Legal head/specialists/scope/data root + runtime freshness | — | JSON: `head{id:legal-tulya,…}`, `specialists[]`, `data_root: legal_vault/reviews/`, `requires_human_review` | `legal_mcp.py:29` |
| `legal_list_matters` | List of legal matters (records only), read from the workspace matters store at `<workspace>/matters.json` — **no more hard-coded sample matters** | `limit:int=10` | JSON: `status`, `department`, `matters[]`, `count`, `source: store\|empty_store\|invalid_store`, `requires_human_review: true` | `legal_mcp.py:50` (store-backed in v1.1) |
| `legal_create_review` | Creates a review request file (template; **never approves**) into `legal_vault/reviews/REVIEW-<slug>.md` | `title:str`, `brief:str=""` | JSON: `path`, `sha256`, error `invalid_title`/`write_out_of_bounds` | `legal_mcp.py:69` |
| `legal_check_compliance` | Records a checklist; every item = `requires_human_review` | `items_csv:str` (comma-separated) | JSON: `checklist[{item,verdict}]`, `count`; error `empty_items` | `legal_mcp.py:112` |
| `intake_checklist` | Advisory intake structure check: records which intake fields were provided in this call and which are missing (v1.1) | All optional: `client`, `counterparty`, `matter`, `business_type`, `juristic_person_type`, `registered_capital`, `employee_count`, `foreign_shareholders_or_directors`, `personal_data_processing`, `government_contract`, `looming_deadline` | JSON: `checklist[{id, question, answer, state: provided\|missing}]`, `missing_count`, `requires_human_review: true` | v1.1, shipped in `mcp_server.py` (§A) |
| `contract_authority_check` | Advisory signing-authority structure check: records the signer, the authorised-signers list, and which authority documents are asserted present (v1.1) | `signer_name`, `signer_role`, `authorised_signers[]`, `affidavit_in_file`, `company_seal_present`, `board_approval_in_file`, `power_of_attorney_present`, `counterparty` | JSON: `checks[]`, `authority_status: documented_for_review\|unverified`, `requires_human_review: true` — never a verdict of approved/binding/authorised | v1.1, shipped in `mcp_server.py` (§A) |
| `evasion_refusal_check` | Advisory evasion-pattern check on a request text (v1.1) | `request_text` | JSON: `risk_flag: possible_evasion\|no_pattern_match`, `matched_patterns[]`, `advisory: true`, `requires_human_review: true` | v1.1, shipped in `mcp_server.py` (§A) |

### v1.1 guardrails (every new tool)

- Every response from every tool in §A carries `requires_human_review: true`.
- `intake_checklist`, `contract_authority_check`, and `evasion_refusal_check` are advisory pattern/structure checks, not legal conclusions. Output state describes what was provided or matched in the call; it does not decide the underlying legal question.
- `intake_checklist`: `state: missing` means the field was not provided in this call. It is a prompt to collect the information, not a finding about the client or matter.
- `contract_authority_check`: `authority_status: documented_for_review` is returned **only** when a signer is named **and** that signer is in `authorised_signers[]` **and** at least 1 authority document (affidavit in file or power of attorney present) is present; otherwise `authority_status: unverified`. This tool is **never** a verdict of approved/binding/authorised. It verifies that the documents asserted in the inputs are present — it does not verify legal validity, authenticity, or currency. An attorney must verify the signer against the current affidavit before relying on it.
- `evasion_refusal_check`: if `risk_flag: possible_evasion`, refuse drafting and offer a lawful alternative instead. If `risk_flag: no_pattern_match`, that is **not** a legal clearance — it only means no listed pattern matched this text.
- `legal_list_matters` (changed in v1.1): now reads `<workspace>/matters.json` instead of returning hard-coded sample matters. `source: store` = matters came from the store, `empty_store` = the store supplied no matters, `invalid_store` = the store could not be read as valid matters data. The hard-coded samples are gone.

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

## C. PROPOSED — retrieval / deadline work (not yet implemented)

> These 2 tools are the gaps that SOUL.md (§6–§7) depends on — implement them as a retrieval/deadline layer separate from the department tools above
> Never implement these tools to "adjudicate" by themselves: return evidence + status for a human to decide

| Tool (PROPOSED) | Purpose | Inputs | Outputs (intended) |
|:----------------|:--------|:-------|:-------------------|
| `statute_search_by_uri` | Search Thai statutory text by URI/subject category; return the in-force version (SOUL §6) — the foundation of every `[n]` | `uri:str` (e.g. statute structure/category), `as_of_date:str?`, `jurisdiction:str="TH"` | `[{uri, title, version, effective_date, retrieved_at, full_text_ref}]` or `UNVERIFIED_VERSION` if conflicting/not found — **must never return invented section numbers** |
| `deadline_calculator` | Calculate the end date from a trigger per SOUL §7 (8 rows) + business-day calendar | `trigger_date:str`, `trigger_type:str`, `day_type: calendar\|business`, `period:str`, `source_uri:str` | `{end_date, end_time?, channel?, buffer_warnings[], inputs{…}, source[n]}` or `OVERDUE`; 100% reproducible from inputs |

## D. Gaps still missing (missing)

- No retrieval layer for real Thai statutory text yet (statute URI corpus) — `[n]` in SOUL.md are therefore structural references awaiting mapping to real URIs; `statute_search_by_uri` (§C) remains proposed for this reason
- No deadline calculator / business-day calendar yet — deadline handling is still workflow-level (manual table in SOUL §7) until `deadline_calculator` (§C) is implemented; do not treat manual dates as computed results
- `legal_list_matters` is now store-backed (`<workspace>/matters.json`, v1.1): it returns whatever the workspace store holds — `source: empty_store` means no matters are available from the store and `source: invalid_store` means the store did not provide valid matters data. It no longer falls back to hard-coded sample matters, so an empty or invalid store surfaces as empty/invalid rather than as sample records
- `contract_authority_check` (v1.1) works from caller-supplied inputs (signer name/role, authorised-signers list, and document-presence flags). It does not itself read company affidavit/articles/seal files and does not verify that any document is legally valid; an attorney must verify the signer against the current affidavit
- `intake_checklist` and `evasion_refusal_check` (v1.1) are advisory structure/pattern checks only (see §A guardrails) — a complete intake checklist or `no_pattern_match` is not a legal conclusion or clearance
- Template contents in `legal_vault/templates/*/th.md` were not opened this round (directory structure only, per instructions) — `get_document` is the proper entry point instead of raw reading

---
*Sources (origin SoloCorp OS monorepo): `profiles/13-legal/SOUL.md` (original — Tulya, 12 years/PDPA/licensing) ·
`axis_mcp/departments/legal_mcp.py` · `legal_vault/mcp_server/server.py` ·
structure of `legal_vault/{templates,reviews,LEGAL.md}` — §B/origin paths above are not shipped in this standalone repo; the shipped server is `mcp_server.py` (§A, v1.1: the original 4 tools plus `intake_checklist`, `contract_authority_check`, and `evasion_refusal_check`, with `legal_list_matters` now reading `<workspace>/matters.json`). Canonical demo: `demo.mp4` (61s, English voice-over) at https://github.com/Dr-SoloDev/axis-legal-mcp*
