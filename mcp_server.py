"""Standalone Legal MCP server (stdio) — SoloCorp OS, extracted for hackathon.

Faithful thin re-implementation of ``axis_mcp/departments/legal_mcp.py`` (4 tools,
same signatures / JSON shapes / safety wording). The original imports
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
                "name": "ตุลย์ (Tulya)",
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
    """List legal matters with status summary (records only, not advice)."""
    matters = [
        {
            "matter_id": "legal-001",
            "name": "AXIS trademark clearance",
            "status": "open",
        },
        {
            "matter_id": "legal-002",
            "name": "FLUX Kommunity license review",
            "status": "open",
        },
        {
            "matter_id": "legal-003",
            "name": "Publish gate policy",
            "status": "monitoring",
        },
    ][:limit]
    return _as_json(
        {
            "status": "ok",
            "department": "legal",
            "matters": matters,
            "count": len(matters),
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


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
