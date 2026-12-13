# Vision, Roadmap, and Who This Is For

> **For hackathon judges and reviewers:** this document explains where Legal MCP
> stands today, where it goes next, and — most importantly — who it is built
> for and who remains in charge.
>
> **Canonical demo:** `demo.mp4` (61s, rendered slideshow with English
> voice-over) at https://github.com/Dr-SoloDev/axis-legal-mcp — script in
> `DEMO-SCRIPT.md`, paste-ready submission copy in `SUBMISSION.md`.

## Where we are today

This hackathon build is intentionally scoped to **Thai corporate law only**.
That constraint was a delivery decision, not a design limit: with a
submission deadline measured in hours, one jurisdiction done properly —
with evidence rules, authority checks, and a hard refusal boundary — beats
a shallow tour of many jurisdictions.

## Roadmap: from one jurisdiction to specialist legal agent teams

After the hackathon, the project grows along a clear path — **domain by
domain, jurisdiction by jurisdiction**:

1. **Deepen Thailand first.** Wire the statute-retrieval layer
   (`statute_search_by_uri`, specified in `TOOLS.md` §C PROPOSED — not yet
   implemented), the deadline calculator (`deadline_calculator`), and
   dedicated intake / contract-authority tools (`intake_checklist`,
   `contract_authority_check`) into the server, so every legal claim can be
   traced to a current statutory source instead of a memory snapshot.
2. **Add neighbouring jurisdictions.** Extend the same governed pattern —
   intake first, evidence-or-"unverified", authority checks, human review
   on every output — to additional countries, one legal system at a time.
3. **Grow specialist agent teams per jurisdiction.** Each new jurisdiction
   gets its own specialist legal agent team (its own SOUL charter,
   deadline engine, and escalation rules) rather than one generic
   "international law" agent. Depth per jurisdiction is the product;
   breadth is earned jurisdiction by jurisdiction.

## What this project is — and is not

**Legal MCP is not built to replace lawyers or attorneys.** It does not
sign, file, appear, or decide. Every tool response carries
`requires_human_review: true`, drafts are labelled as briefs rather than
advice, and unverified authority blocks clean sign-off language by design.

Set aside any reflexive bias against AI and look at who actually benefits
most from a legal agent team like this. The honest answer is: **legal
professionals themselves.** A lawyer who adopts this as a personal
operating assistant does not do less legal thinking — they stop spending
their scarcest hours on everything around the legal thinking:

1. **Memory on demand.** Law is vast and it moves. The agent searches
   current sources and surfaces relevant updates, so the lawyer is not
   relying on recall for what changed last month.
2. **Document legwork offloaded.** Preparing the recurring paperwork of
   legal practice — intake forms, review briefs, checklists, summaries —
   consumes enormous time and energy. The agent drafts that material;
   the lawyer edits it.
3. **A sparring partner.** The agent can role-play the opposing side in
   simulated argument and cross-examination, so a lawyer can rehearse
   and stress-test positions before a hearing.

For the general public, the same toolkit serves as a **first-pass filter**:
structured intake, a plain-language read of a contract's risk points, and
deadline spotting — *before* the final step of instructing a real lawyer.
It makes the eventual consultation shorter, cheaper, and better prepared.
It does not replace that consultation.

## The human stays in charge — that is the point

To get the maximum benefit while minimising the risk of AI error, the
human must verify every document, statement, and result the agent
produces before acting on it. That is not a workaround; it is the
intended division of labour:

- **Before:** a lawyer personally executes every step — searching,
  drafting, checking, formatting — end to end.
- **After:** the lawyer gives clear, well-specified assignments and
  performs final review of the results. The agent does the legwork;
  the lawyer makes the decision.

Pair a lawyer who actually knows the law with a legal agent team that
handles the granular, repetitive work underneath, and the combined
capability is multiplied — not diminished. That pairing, human expertise
with machine legwork and an evidence trail on everything, is the future
this project is building toward.
