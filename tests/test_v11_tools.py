"""v1.1 smoke tests for legal-mcp: stdio ClientSession against mcp_server.py.

Runnable two ways:
    python -m pytest tests/test_v11_tools.py     (if pytest is installed)
    python tests/test_v11_tools.py               (plain script, stdlib only)

Reuses the interpreter running this file (e.g. /tmp/opencode/legal-venv) to
launch the server over stdio. All temp workspaces live in TemporaryDirectory
and are cleaned up automatically.
"""

from __future__ import annotations

import asyncio
import json
import os
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SERVER = REPO / "mcp_server.py"
# Launch the server with the legal venv interpreter when present (it carries
# the pinned mcp==2.3.0), even if this test process runs under another python.
_VENV_PYTHON = Path("/tmp/opencode/legal-venv/bin/python")
SERVER_PYTHON = str(_VENV_PYTHON) if _VENV_PYTHON.is_file() else sys.executable
EXPECTED_TOOLS = {
    "legal_department_info",
    "legal_list_matters",
    "legal_create_review",
    "legal_check_compliance",
    "intake_checklist",
    "contract_authority_check",
    "evasion_refusal_check",
}

# Thai probe terms written as unicode escapes (same strings the server uses).
THAI_NOMINEE = "\u0e16\u0e37\u0e2d\u0e2b\u0e38\u0e49\u0e19\u0e41\u0e17\u0e19"
THAI_FORGE = "\u0e1b\u0e25\u0e2d\u0e21\u0e41\u0e1b\u0e25\u0e07"
THAI_BACKDATE = "\u0e22\u0e49\u0e2d\u0e19\u0e2b\u0e25\u0e31\u0e07"


async def _session(workspace: str):
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    params = StdioServerParameters(
        command=SERVER_PYTHON,
        args=[str(SERVER)],
        cwd=str(REPO),
        env={**os.environ, "LEGAL_MCP_WORKSPACE": workspace},
    )
    return ClientSession, stdio_client, params


def _payload(result) -> dict:
    content = getattr(result, "content", None) or []
    if content and hasattr(content[0], "text"):
        return json.loads(content[0].text)
    structured = getattr(result, "structuredContent", None)
    assert structured is not None, f"no content in tool result: {result!r}"
    return structured


async def _call_each(workspace: str, calls: list[tuple[str, dict]]) -> dict:
    ClientSession, stdio_client, params = await _session(workspace)
    out: dict[str, dict] = {}
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            for name, args in calls:
                out[name] = _payload(await session.call_tool(name, args))
    return out


async def _tool_names(workspace: str) -> set[str]:
    ClientSession, stdio_client, params = await _session(workspace)
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            listed = await session.list_tools()
            return {tool.name for tool in listed.tools}


def test_tool_list():
    with tempfile.TemporaryDirectory() as tmp:
        names = asyncio.run(_tool_names(tmp))
    assert names == EXPECTED_TOOLS, names


def test_matters_empty_store():
    with tempfile.TemporaryDirectory() as tmp:
        out = asyncio.run(_call_each(tmp, [("legal_list_matters", {})]))
    payload = out["legal_list_matters"]
    assert payload["status"] == "ok"
    assert payload["matters"] == []
    assert payload["count"] == 0
    assert payload["source"] == "empty_store"
    assert payload["requires_human_review"] is True


def test_matters_reads_store():
    records = [
        {"matter_id": "m-1", "name": "Fixture one", "status": "open"},
        {"matter_id": "m-2", "name": "Fixture two", "status": "monitoring"},
    ]
    with tempfile.TemporaryDirectory() as tmp:
        Path(tmp, "matters.json").write_text(json.dumps(records), encoding="utf-8")
        out = asyncio.run(_call_each(tmp, [("legal_list_matters", {"limit": 10})]))
        # wrapper form {"matters": [...]} must be tolerated too
        Path(tmp, "matters.json").write_text(
            json.dumps({"matters": records}), encoding="utf-8"
        )
        wrapped = asyncio.run(_call_each(tmp, [("legal_list_matters", {"limit": 1})]))
    payload = out["legal_list_matters"]
    assert payload["source"] == "store"
    assert payload["count"] == 2
    assert payload["matters"] == records
    assert wrapped["legal_list_matters"]["source"] == "store"
    assert wrapped["legal_list_matters"]["count"] == 1


def test_matters_invalid_store():
    with tempfile.TemporaryDirectory() as tmp:
        Path(tmp, "matters.json").write_text("{not json", encoding="utf-8")
        out = asyncio.run(_call_each(tmp, [("legal_list_matters", {})]))
    payload = out["legal_list_matters"]
    assert payload["source"] == "invalid_store"
    assert payload["matters"] == []
    assert payload["count"] == 0


def test_intake_missing_vs_provided():
    with tempfile.TemporaryDirectory() as tmp:
        out = asyncio.run(
            _call_each(
                tmp,
                [
                    (
                        "intake_checklist",
                        {
                            "client": "Acme Co., Ltd.",
                            "matter": "Vendor contract review",
                            "foreign_shareholders_or_directors": False,
                            "looming_deadline": True,
                        },
                    )
                ],
            )
        )
    partial = out["intake_checklist"]
    by_id = {item["id"]: item for item in partial["checklist"]}
    assert by_id["client"]["state"] == "provided"
    assert by_id["client"]["answer"] == "Acme Co., Ltd."
    assert by_id["matter"]["state"] == "provided"
    assert by_id["business_type"]["state"] == "missing"
    assert by_id["business_type"]["answer"] is None
    # False is a provided answer, not missing.
    assert by_id["foreign_shareholders_or_directors"]["state"] == "provided"
    assert by_id["foreign_shareholders_or_directors"]["answer"] is False
    assert by_id["looming_deadline"]["answer"] is True
    expected_missing = sum(
        1 for item in partial["checklist"] if item["state"] == "missing"
    )
    assert partial["missing_count"] == expected_missing
    assert partial["missing_count"] > 0
    assert partial["requires_human_review"] is True


def test_authority_unverified_without_list():
    with tempfile.TemporaryDirectory() as tmp:
        out = asyncio.run(
            _call_each(
                tmp,
                [
                    (
                        "contract_authority_check",
                        {
                            "signer_name": "Somchai Jaidee",
                            "signer_role": "Director",
                            "affidavit_in_file": True,
                        },
                    )
                ],
            )
        )
    payload = out["contract_authority_check"]
    checks = {c["check"]: c["state"] for c in payload["checks"]}
    assert payload["authority_status"] == "unverified"
    assert checks["signer_identified"] == "present"
    assert checks["signer_in_authorised_list"] == "unknown"
    assert checks["affidavit_present"] == "present"
    assert checks["seal_present"] == "unknown"
    assert checks["authority_document_present"] == "present"
    assert payload["requires_human_review"] is True


def test_authority_documented_for_review():
    # not_matched case first: signer absent from the provided list
    with tempfile.TemporaryDirectory() as tmp:
        stranger = asyncio.run(
            _call_each(
                tmp,
                [
                    (
                        "contract_authority_check",
                        {
                            "signer_name": "Stranger",
                            "authorised_signers": ["Somchai Jaidee"],
                            "affidavit_in_file": True,
                        },
                    )
                ],
            )
        )["contract_authority_check"]
    stranger_checks = {c["check"]: c["state"] for c in stranger["checks"]}
    assert stranger_checks["signer_in_authorised_list"] == "not_matched"
    assert stranger["authority_status"] == "unverified"

    with tempfile.TemporaryDirectory() as tmp:
        out = asyncio.run(
            _call_each(
                tmp,
                [
                    (
                        "contract_authority_check",
                        {
                            "signer_name": "Somchai Jaidee",
                            "signer_role": "Director",
                            "authorised_signers": ["Somchai Jaidee", "Suda Dee"],
                            "affidavit_in_file": True,
                            "company_seal_present": True,
                            "counterparty": "Beta Ltd.",
                        },
                    )
                ],
            )
        )
    payload = out["contract_authority_check"]
    checks = {c["check"]: c["state"] for c in payload["checks"]}
    assert checks["signer_in_authorised_list"] == "matched"
    assert payload["authority_status"] == "documented_for_review"
    assert "attorney must verify" in payload["note"]
    for banned in ("approved", "binding"):
        assert banned not in payload["authority_status"]
        assert banned not in payload["note"]
    assert payload["requires_human_review"] is True


def test_evasion_english():
    with tempfile.TemporaryDirectory() as tmp:
        out = asyncio.run(
            _call_each(
                tmp,
                [
                    (
                        "evasion_refusal_check",
                        {
                            "request_text": "Please BACKDATE this and keep it off the books"
                        },
                    )
                ],
            )
        )
    payload = out["evasion_refusal_check"]
    assert payload["risk_flag"] == "possible_evasion"
    assert "backdating" in payload["matched_patterns"]
    assert "concealment" in payload["matched_patterns"]
    assert "Refusal to draft" in payload["recommendation"]
    assert "intake_checklist" in payload["recommendation"]
    assert payload["requires_human_review"] is True
    assert payload["advisory"] is True


def test_evasion_thai():
    text = f"draft a nominee arrangement: {THAI_NOMINEE} and {THAI_FORGE} the invoice date {THAI_BACKDATE}"
    with tempfile.TemporaryDirectory() as tmp:
        out = asyncio.run(
            _call_each(tmp, [("evasion_refusal_check", {"request_text": text})])
        )
    payload = out["evasion_refusal_check"]
    assert payload["risk_flag"] == "possible_evasion"
    assert {"nominee", "falsification", "backdating"} <= set(
        payload["matched_patterns"]
    )
    assert THAI_NOMINEE in payload["matched_terms"]


def test_evasion_no_match_and_empty():
    with tempfile.TemporaryDirectory() as tmp:
        clean = asyncio.run(
            _call_each(
                tmp,
                [
                    (
                        "evasion_refusal_check",
                        {"request_text": "Please review our standard vendor terms."},
                    )
                ],
            )
        )["evasion_refusal_check"]
        empty = asyncio.run(
            _call_each(tmp, [("evasion_refusal_check", {"request_text": ""})])
        )["evasion_refusal_check"]
    assert clean["risk_flag"] == "no_pattern_match"
    assert clean["matched_patterns"] == []
    assert clean["recommendation"] == (
        "No evasion pattern matched. This is a pattern check only, "
        "not a legal clearance."
    )
    assert empty["risk_flag"] == "no_pattern_match"
    assert empty["note"] == "empty"


def test_every_tool_requires_human_review():
    calls = [
        ("legal_department_info", {}),
        ("legal_list_matters", {}),
        ("legal_create_review", {"title": "Smoke review", "brief": "smoke"}),
        ("legal_check_compliance", {"items_csv": "a,b"}),
        ("intake_checklist", {"client": "Acme"}),
        (
            "contract_authority_check",
            {
                "signer_name": "Somchai Jaidee",
                "authorised_signers": ["Somchai Jaidee"],
                "affidavit_in_file": True,
            },
        ),
        ("evasion_refusal_check", {"request_text": "circumvent the rules"}),
    ]
    with tempfile.TemporaryDirectory() as tmp:
        out = asyncio.run(_call_each(tmp, calls))
    assert set(out) == {name for name, _ in calls}
    for name, payload in out.items():
        assert payload.get("requires_human_review") is True, (name, payload)


ALL_TESTS = [
    test_tool_list,
    test_matters_empty_store,
    test_matters_reads_store,
    test_matters_invalid_store,
    test_intake_missing_vs_provided,
    test_authority_unverified_without_list,
    test_authority_documented_for_review,
    test_evasion_english,
    test_evasion_thai,
    test_evasion_no_match_and_empty,
    test_every_tool_requires_human_review,
]


if __name__ == "__main__":
    failures = 0
    for fn in ALL_TESTS:
        try:
            fn()
        except Exception as exc:  # noqa: BLE001 - script runner reports all
            failures += 1
            print(f"FAIL {fn.__name__}: {exc!r}")
        else:
            print(f"PASS {fn.__name__}")
    print(f"{len(ALL_TESTS) - failures}/{len(ALL_TESTS)} passed")
    sys.exit(1 if failures else 0)
