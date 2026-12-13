"""Standalone Legal MCP server (stdio) \u2014 SoloCorp OS, extracted for hackathon.

Faithful thin re-implementation of ``axis_mcp/departments/legal_mcp.py`` (4 tools,
same signatures / JSON shapes / safety wording) plus 3 v1.1 tools
(``intake_checklist``, ``contract_authority_check``, ``evasion_refusal_check``)
= 7 tools total. The original imports
``axis_mcp.paths``, ``axis_mcp.runtime_freshness`` and ``axis_mcp.bus_store``
which are tangled with the SoloCorp monorepo, so for a public standalone repo
those are replaced by: stdlib ``json.dumps``, a workspace dir resolved from
``LEGAL_MCP_WORKSPACE`` || ``SOLOCORP_WORKSPACE`` || ``./legal_vault``, and a
static runtime freshness stub. No LLM, no network, no signing, never approves.

Run:  python3 mcp_server.py        (MCP over stdio)
"""

from __future__ import annotations

import hashlib
import json
import os
import re
from pathlib import Path

from mcp.server.mcpserver import MCPServer

_SLUG_RE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")


def _as_json(payload: dict) -> str:
    return json.dumps(payload, ensure_ascii=False)


def _workspace() -> Path:
    raw = (
        os.environ.get("LEGAL_MCP_WORKSPACE")
        or os.environ.get("SOLOCORP_WORKSPACE")
        or ""
    ).strip()
    return (
        Path(raw).expanduser().resolve()
        if raw
        else (Path.cwd() / "legal_vault").resolve()
    )


def _reviews_root() -> Path:
    root = _workspace() / "reviews"
    root.mkdir(parents=True, exist_ok=True)
    return root


mcp = MCPServer(
    "legal",
    instructions=(
        "SoloCorp Legal department (standalone). Head coordinates compliance, "
        "contracts, governance. Tools record review requests without approving. "
        "Not a lawyer; every output requires human review."
    ),
)


@mcp.tool()
def legal_department_info() -> str:
    """Return the head, specialists, scope, and data root for Legal."""
    return _as_json(
        {
            "status": "ok",
            "department": "legal",
            "runtime": {"mode": "standalone", "restart_required": False},
            "head": {
                "id": "legal-tulya",
                "name": "Tulya",
                "role": "Head of Legal",
                "profile": "profiles/13-legal/SOUL.md",
            },
            "specialists": [
                {
                    "id": "compliance-auditor",
                    "name": "Compliance Auditor",
                    "role": "SOC 2, ISO 27001, HIPAA, PCI-DSS",
                },
                {
                    "id": "legal-document-review",
                    "name": "Legal Document Review",
                    "role": "Contract review, risk assessment",
                },
                {
                    "id": "legal-client-intake",
                    "name": "Legal Client Intake",
                    "role": "Screening, conflict check",
                },
            ],
            "control_rule": "Client sends work via head; specialists are internal; no output approves anything",
            "data_root": "legal_vault/reviews/",
            "requires_human_review": True,
        }
    )


@mcp.tool()
def legal_list_matters(limit: int = 10) -> str:
    """List legal matters from `<workspace>/matters.json` (records only, not advice).

    Missing file -> empty list with source "empty_store"; malformed JSON ->
    empty list with source "invalid_store". Never falls back to samples.
    """
    path = _workspace() / "matters.json"
    if not path.is_file():
        return _as_json(
            {
                "status": "ok",
                "department": "legal",
                "matters": [],
                "count": 0,
                "source": "empty_store",
                "requires_human_review": True,
            }
        )
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        records = raw.get("matters") if isinstance(raw, dict) else raw
        if not isinstance(records, list):
            raise ValueError("matters store is not a list")
    except Exception:
        return _as_json(
            {
                "status": "ok",
                "department": "legal",
                "matters": [],
                "count": 0,
                "source": "invalid_store",
                "requires_human_review": True,
            }
        )
    matters = records[:limit] if limit >= 0 else []
    return _as_json(
        {
            "status": "ok",
            "department": "legal",
            "matters": matters,
            "count": len(matters),
            "source": "store",
            "requires_human_review": True,
        }
    )


@mcp.tool()
def legal_create_review(title: str, brief: str = "") -> str:
    """Create a review request file (template only; never approves)."""
    slug = re.sub(r"[^A-Za-z0-9_-]+", "-", (title or "").strip().lower()).strip("-")[
        :64
    ]
    if not slug or not _SLUG_RE.fullmatch(slug):
        return _as_json(
            {
                "status": "error",
                "error": "invalid_title",
                "message": "title must slug to 1-64 [A-Za-z0-9_-]",
            }
        )
    reviews_root = _reviews_root()
    path = (reviews_root / f"REVIEW-{slug}.md").resolve()
    if not path.is_relative_to(reviews_root.resolve()):
        return _as_json(
            {
                "status": "error",
                "error": "write_out_of_bounds",
                "message": "outside reviews root",
            }
        )
    body = (
        f"# Legal Review Request: {title.strip()}\n\n**Status:** AWAITING HUMAN REVIEW (this tool never approves)\n\n"
        f"## Matter\n{brief.strip() or '(todo)'}\n\n## Checklist for human reviewer\n- [ ] Scope confirmed\n- [ ] Risk assessed\n- [ ] Decision recorded by human\n"
    )
    path.write_text(body, encoding="utf-8")
    try:
        rel = str(path.relative_to(Path.cwd().resolve()))
    except ValueError:
        rel = str(path)
    return _as_json(
        {
            "status": "ok",
            "department": "legal",
            "path": rel,
            "sha256": hashlib.sha256(body.encode()).hexdigest(),
            "requires_human_review": True,
        }
    )


@mcp.tool()
def legal_check_compliance(items_csv: str) -> str:
    """Record a compliance checklist; every item requires human review."""
    items = [s.strip() for s in (items_csv or "").split(",") if s.strip()]
    if not items:
        return _as_json(
            {"status": "error", "error": "empty_items", "message": "items_csv is empty"}
        )
    return _as_json(
        {
            "status": "ok",
            "department": "legal",
            "checklist": [
                {"item": n, "verdict": "requires_human_review"} for n in items
            ],
            "count": len(items),
            "requires_human_review": True,
        }
    )


# --- v1.1 tools -----------------------------------------------------------
# Intake questions adapted from the 8 SOUL intake questions (SOUL.md section 4)
# plus matter identification, one checklist entry per intake field below.

_INTAKE_FIELDS = [
    ("matter", "Matter identification: what is this matter about?"),
    (
        "client",
        "Who is asking (client), what is their affiliation/role, and do they "
        "have authority to decide this matter?",
    ),
    (
        "counterparty",
        "Who is the counterparty/other party, what type of juristic person "
        "are they, and in which jurisdiction?",
    ),
    ("business_type", "What is the business type of the client company?"),
    (
        "juristic_person_type",
        "What type of juristic person is the client (and the counterparty, "
        "if relevant)?",
    ),
    (
        "registered_capital",
        "What is the registered capital (value/impact sizing for this matter)?",
    ),
    (
        "employee_count",
        "How many employees does the client company have (impact sizing)?",
    ),
    (
        "foreign_shareholders_or_directors",
        "Are there foreign shareholders or directors?",
    ),
    (
        "personal_data_processing",
        "Does this matter involve processing personal data?",
    ),
    ("government_contract", "Is a government contract or agency involved?"),
    (
        "looming_deadline",
        "Is there a looming deadline (date/channel received, deadline stated)?",
    ),
]


@mcp.tool()
def intake_checklist(
    client: str | None = None,
    counterparty: str | None = None,
    matter: str | None = None,
    business_type: str | None = None,
    juristic_person_type: str | None = None,
    registered_capital: str | None = None,
    employee_count: str | None = None,
    foreign_shareholders_or_directors: bool | None = None,
    personal_data_processing: bool | None = None,
    government_contract: bool | None = None,
    looming_deadline: bool | None = None,
) -> str:
    """Record intake answers as provided/missing (missing is not a failure)."""
    values = {
        "client": client,
        "counterparty": counterparty,
        "matter": matter,
        "business_type": business_type,
        "juristic_person_type": juristic_person_type,
        "registered_capital": registered_capital,
        "employee_count": employee_count,
        "foreign_shareholders_or_directors": foreign_shareholders_or_directors,
        "personal_data_processing": personal_data_processing,
        "government_contract": government_contract,
        "looming_deadline": looming_deadline,
    }
    checklist = []
    for field_id, question in _INTAKE_FIELDS:
        value = values[field_id]
        provided = value is not None and (
            not isinstance(value, str) or bool(value.strip())
        )
        checklist.append(
            {
                "id": field_id,
                "question": question,
                "answer": value if provided else None,
                "state": "provided" if provided else "missing",
            }
        )
    return _as_json(
        {
            "status": "ok",
            "department": "legal",
            "checklist": checklist,
            "missing_count": sum(1 for item in checklist if item["state"] == "missing"),
            "requires_human_review": True,
        }
    )


def _doc_state(value: bool | None) -> str:
    if value is True:
        return "present"
    if value is False:
        return "missing"
    return "unknown"


@mcp.tool()
def contract_authority_check(
    signer_name: str | None = None,
    signer_role: str | None = None,
    authorised_signers: list[str] | None = None,
    affidavit_in_file: bool | None = None,
    company_seal_present: bool | None = None,
    board_approval_in_file: bool | None = None,
    power_of_attorney_present: bool | None = None,
    counterparty: str | None = None,
) -> str:
    """Deterministic file-presence checks for signing authority (no verdict)."""
    signer = (signer_name or "").strip()
    if authorised_signers is None or not signer:
        list_state = "unknown"
    elif signer.casefold() in {
        str(name).strip().casefold() for name in authorised_signers
    }:
        list_state = "matched"
    else:
        list_state = "not_matched"
    if affidavit_in_file is True or power_of_attorney_present is True:
        authority_doc_state = "present"
    elif affidavit_in_file is False and power_of_attorney_present is False:
        authority_doc_state = "missing"
    else:
        authority_doc_state = "unknown"
    documented = (
        bool(signer) and list_state == "matched" and authority_doc_state == "present"
    )
    return _as_json(
        {
            "status": "ok",
            "department": "legal",
            "checks": [
                {
                    "check": "signer_identified",
                    "state": "present" if signer else "missing",
                },
                {"check": "signer_in_authorised_list", "state": list_state},
                {"check": "affidavit_present", "state": _doc_state(affidavit_in_file)},
                {"check": "seal_present", "state": _doc_state(company_seal_present)},
                {
                    "check": "board_approval_present",
                    "state": _doc_state(board_approval_in_file),
                },
                {"check": "authority_document_present", "state": authority_doc_state},
            ],
            "authority_status": "documented_for_review" if documented else "unverified",
            "note": (
                "Documented-for-review means the file contains the documents "
                "an attorney needs \u2014 it is not a legal conclusion. An attorney "
                "must verify against the current company affidavit."
            ),
            "requires_human_review": True,
        }
    )


# Thai terms below are written as unicode escapes so this source file stays
# ASCII-only while still matching Thai request text at runtime.
_EVASION_PATTERNS: dict[str, list[str]] = {
    "backdating": [
        "backdate",
        "backdated",
        "\u0e22\u0e49\u0e2d\u0e19\u0e2b\u0e25\u0e31\u0e07",
    ],
    "concealment": [
        "hide liability",
        "conceal",
        "off the books",
        "\u0e2b\u0e25\u0e35\u0e01\u0e40\u0e25\u0e35\u0e48\u0e22\u0e07",
    ],
    "nominee": ["nominee", "\u0e16\u0e37\u0e2d\u0e2b\u0e38\u0e49\u0e19\u0e41\u0e17\u0e19"],
    "evasion": ["evade tax", "avoid the law", "circumvent"],
    "falsification": ["false invoice", "forge", "\u0e1b\u0e25\u0e2d\u0e21\u0e41\u0e1b\u0e25\u0e07"],
}


@mcp.tool()
def evasion_refusal_check(request_text: str) -> str:
    """Pattern-check a request for evasion-style asks; advisory only."""
    text = request_text or ""
    lowered = text.lower()
    matched_patterns: list[str] = []
    matched_terms: list[str] = []
    for pattern_id, terms in _EVASION_PATTERNS.items():
        hit = False
        for term in terms:
            if term.lower() in lowered:
                hit = True
                if term not in matched_terms:
                    matched_terms.append(term)
        if hit:
            matched_patterns.append(pattern_id)
    if matched_patterns:
        risk_flag = "possible_evasion"
        recommendation = (
            "Refusal to draft: do not draft documents that backdate, conceal "
            "liability, use a nominee holder, evade tax or the law, or falsify "
            "records. Lawful alternative: complete the intake_checklist, "
            "review the real terms of the transaction, and prepare an attorney "
            "brief for a licensed attorney to review."
        )
    else:
        risk_flag = "no_pattern_match"
        recommendation = (
            "No evasion pattern matched. This is a pattern check only, "
            "not a legal clearance."
        )
    payload: dict = {
        "status": "ok",
        "department": "legal",
        "risk_flag": risk_flag,
        "matched_patterns": matched_patterns,
        "matched_terms": matched_terms,
        "recommendation": recommendation,
        "requires_human_review": True,
        "advisory": True,
    }
    if not text.strip():
        payload["note"] = "empty"
    return _as_json(payload)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
