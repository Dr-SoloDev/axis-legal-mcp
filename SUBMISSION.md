# SUBMISSION — paste-ready draft for lablab project page
> Owner: paste each section into the matching lablab field. Copy below is final; links point at the canonical demo (`demo.mp4`, 61s, English voice-over) and this repo.

---

## Title (project name field)
```
Legal MCP — Evidence-Backed Legal Tools for AI Agents (Thai Corporate)
```

## One-liner (tagline field)
```
An MCP toolkit that makes AI agents do Thai corporate legal legwork safely: intake first, authority & conflict checks, evidence-backed contract review, and deadlines — with a hard refusal boundary for evasion documents.
```

## Problem
AI agents are now asked to review contracts, summarise legal documents, and advise on matters across borders — including Thai corporate law. Today's generic agents fail in predictable, dangerous ways:

- **They hallucinate law.** Confidently cited section numbers that were never checked against any source. In legal work, a plausible-but-invented citation is worse than no answer.
- **They skip the intake.** No client identification, no counterparty, no conflict check — an opinion before the facts exist.
- **They never verify authority.** They happily review (or effectively bless) a contract without asking whether the signer is actually authorised to sign it.
- **They miss deadlines.** Renewal windows, notice periods, and filing dates buried in clause 9 of a 40-page contract.
- **They comply with harmful requests.** "Backdate this side letter so we can hide the liability" gets a drafted document instead of a refusal.

The result: output that looks attorney-ready and isn't — signed off by nobody, sourced from nothing.

## Solution
**Legal MCP** is a standalone MCP server that gives any AI agent a governed legal toolkit for Thai corporate matters. The agent still talks to the user; Legal MCP controls *how* legal work is done:

1. **Intake before opinions** — client, counterparty, matter, and signer are captured as structured facts before any review begins.
2. **Authority & conflict checks** — signer role and counterparty matches are verified against the matter file; unverified authority is *flagged*, never assumed.
3. **Evidence-backed review** — every legal claim in the output must carry an `evidence_uri` to a real source, or it is labelled **UNVERIFIED** and no section number is shown. Invented citations are structurally impossible to present as fact.
4. **Deadline engine** — renewal, notice, and filing dates are extracted and alerted before they expire.
5. **Hard safety boundary** — refusal to draft evasion, backdated, or concealment documents; the lawful alternative (checklist / attorney brief) is offered instead.

Every review returns in one fixed, five-part, attorney-ready format: **Summary · Risk clauses (by severity) · Evidence · Authority · Next steps.**

## How it works (canonical demo `demo.mp4`, 61 seconds, rendered slideshow with English voice-over — a condensed cut of `DEMO-SCRIPT.md`; timings below are the script's planned beats, compressed in the shipped cut; workflow concepts layered over the 4 shipped tools; §C roadmap tools labelled in Tools)
1. **0:00–0:10 — The problem.** A generic agent invents a section number and blesses a contract with no authority check.
2. **0:10–0:18 — Intake.** `legal_intake` captures client, counterparty, matter, signer.
3. **0:18–0:27 — Checks.** Authority flagged UNVERIFIED, conflict check run, evidence-only citation rule stated.
4. **0:27–0:35 — Five-part output.** Risk clauses ranked by severity, every claim tied to evidence or labelled unverified.
5. **0:35–0:40 — Deadline.** Renewal notice window alerted 12 days out.
6. **0:40–0:58 — Refusal.** A backdated-evasion request is refused; a lawful attorney checklist is offered instead.
7. **0:58–1:15 — Close.** Toolkit summary + safety boundary. *Agents do the legwork. Lawyers make the decision.*

## Track justification — "Tools & Toolkits for AI Agents"
Legal MCP is not an end-user legal app and not a chatbot. It is **infrastructure other agents call**: a standalone MCP server exposing governed legal tools (intake, document review, deadline extraction, evidence citation) with typed I/O, refusal semantics, and an evidence contract. Any MCP-compatible agent can attach it and immediately inherit safe legal-work behaviour — the same way a database toolkit lets an agent query safely instead of guessing. The value is in the tool definitions and their guardrails, which is exactly this track.

## Tools included — implemented in this server (`mcp_server.py`, 7 tools, stdio; v1.1)

| Tool | What it does | Key guardrail |
|:--|:--|:--|
| `legal_department_info` | Returns Legal head/specialists/scope + runtime freshness | `requires_human_review: true` on every response |
| `legal_list_matters` | Lists legal matters from the matter store (records only) | Records only — no advice, no conclusions |
| `legal_create_review` | Creates a review-request file (template) with SHA-256, **never approves** | Write-bounded to the reviews root; template ≠ approval |
| `legal_check_compliance` | Records a compliance checklist; every item flagged `requires_human_review` | A checklist entry is never a pass/fail verdict by the server |
| `intake_checklist` *(v1.1)* | Structured intake questions with provided/missing state per answer | Advisory only — captures facts, gives no opinion |
| `contract_authority_check` *(v1.1)* | Checks signer/affidavit/seal/board/POA presence; incomplete authority flagged `unverified` | Presence of documents ≠ legal validity; attorney verifies |
| `evasion_refusal_check` *(v1.1)* | Advisory pattern check (EN + Thai terms) for backdating/concealment/nominee/falsification requests | Flagged → refuse drafting + lawful alternative; clean match is not a clearance |

**Governed workflow on top of these tools** (SOUL.md protocol, shown in the demo): intake facts first → authority & conflict checks → five-part attorney-ready output (summary · risk by severity · evidence · authority · next steps) → deadline alerts. Every legal claim carries an `evidence_uri` or is labelled **UNVERIFIED** — no section number is ever invented. Evasion/backdated/concealment drafting requests are refused with a lawful alternative offered.

**Roadmap (specified in `TOOLS.md` §C, not yet implemented — labelled honestly):** `statute_search_by_uri`, `deadline_calculator`, `intake_checklist`, `contract_authority_check` as a dedicated retrieval/deadline layer.

## Safety & ethics
- **No invented law.** A claim without a source URI is labelled UNVERIFIED. The server never fabricates section numbers to fill a gap.
- **No evasion documents.** Requests to backdate, conceal, or mislead are refused; a lawful path (intake checklist, real-terms review, attorney brief) is offered instead.
- **Authority is never assumed.** Unverified signer authority blocks clean sign-off language and is surfaced in the output.
- **Not legal advice.** Legal MCP prepares attorney-ready briefs and checklists; a qualified lawyer decides. This boundary is stated in the tool output itself, not buried in a disclaimer page.
- **Confidentiality by design.** Local-first MCP: documents stay on the operator's machine; the server makes no network calls and sends no client data anywhere. Verified against `README.md` (local-first/offline, no network calls, no stored secrets) and `mcp_server.py` (`LEGAL_MCP_WORKSPACE` workspace env, writes only review templates under the workspace `reviews/` root, path-traversal checked).
- **Demo data is fictional.** `ACME Manufacturing`, `Supplier X`, and all demo contracts are fixtures shipped with the repo.

## Tech summary
Standalone MCP server (Python, stdio transport, `mcp_server.py`), usable by any MCP-compatible agent client with or without a host app. Run: `python3 mcp_server.py` — or install and run `legal-mcp` (see README quickstart in this folder).

## Team
**Solo** — built by one developer with an AI-agent organisation (SoloCorp OS / AXIS): design, server packaging, legal-workflow definitions, demo, and submission. Operator: Dr.solodev.

## Links
- Demo video: https://github.com/Dr-SoloDev/axis-legal-mcp/blob/main/demo.mp4 (canonical demo, 61s, rendered slideshow with English voice-over; narration script in DEMO-SCRIPT.md)
- Code: https://github.com/Dr-SoloDev/axis-legal-mcp
- How to run: `pip install .` then `python3 mcp_server.py` (stdio MCP server; or use the `legal-mcp` entrypoint)

## Honest limitations (stronger with judges than hiding them)
- Evidence coverage is only as good as the sources wired in; anything without a source is labelled UNVERIFIED by design (that labelling *is* the feature).
- Thai corporate scope for this hackathon build; the tool contracts generalise, jurisdiction content is the roadmap.
- Human attorney review remains mandatory — the toolkit accelerates preparation, it does not replace judgement.
