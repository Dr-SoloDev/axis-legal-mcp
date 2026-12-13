# DEMO SCRIPT — Legal MCP for AI Agents (Thai Corporate)
**Track:** Tools & Toolkits for AI Agents · lablab Agent Stack 48
**Runtime target:** 75 seconds (acceptable range 60–90s) · **Format:** 16:9, on-screen captions always on
**Shipped demo:** `demo.mp4` — the canonical demo (61s, rendered slideshow with English voice-over), a condensed cut of this script. Scene timings below are the planned beats; they are compressed in the shipped cut. Repo: https://github.com/Dr-SoloDev/axis-legal-mcp
**Language:** Narration EN (judges), on-screen contract example TH — captions in EN under every TH block
**Rule for recording:** if the real tool names in `TOOLS.md` differ from the example names below, swap the names only — keep scene timing, captions, and outputs identical. Do not improvise new claims on camera.

> **Tool-name placeholders used below** (replace from `TOOLS.md` before recording):
> `legal_intake` · `legal_document_review` · `deadline_check` (script shorthand for the PROPOSED `deadline_calculator`) · every citation must carry an `evidence_uri`
>
> **⚠ HONESTY CHECK (2026-12-13, after Architect's packaging landed):** the shipped `mcp_server.py` implements 4 tools — `legal_department_info`, `legal_list_matters`, `legal_create_review`, `legal_check_compliance`. The intake/review/deadline names in this script are the **governed-workflow concept names** shown on the shipped demo's tiles, not shipped tool names. Mapping to `TOOLS.md` §C PROPOSED (not yet implemented): `legal_intake` ≈ `intake_checklist`; `legal_document_review` ≈ the five-part review workflow over the shipped tools (authority part ≈ `contract_authority_check`); `deadline_check` ≈ `deadline_calculator`; statutory sources ≈ `statute_search_by_uri`. Before recording: either (a) map Scene 2 commands to the real 4 tools where they fit (`legal_list_matters` → intake/matter, `legal_create_review` → review file, `legal_check_compliance` → checklist), or (b) keep the concept names and say on camera "workflow layer over these tools" — **never present a PROPOSED tool as a live call**. The FALLBACK section below (recorded output file) is the safe default.

---

## SCENE 1 — 0:00–0:10 · THE PROBLEM: confident, wrong, signed
**Visual:** dark terminal. A generic agent chat bubble types itself. Big red stamp lands at 0:07.

**On-screen text (exact):**
```
Generic AI agent:
"Under Section 1287 of the Civil and Commercial Code, the person authorized to sign is..." (Thai original shown in the demo video)
❌ Section number invented — never checked
❌ Authority to sign never verified
❌ Nobody asks who the client actually is
```
Caption (EN, bottom): `AI agents hallucinate law — and sign things they shouldn't.`

**Narration (EN):**
> "AI agents are confident about Thai law — and often wrong. They invent section numbers, skip conflicts, and sign off on contracts they never checked. This one is wrong three ways in ten seconds."

**Director note:** do not name a real section as "the wrong one" on camera beyond the mock above — the point is *unverified*, not which number is correct.

---

## SCENE 2 — 0:10–0:40 · LIVE WALKTHROUGH: intake → authority → 5-part output → deadline
**Visual:** same terminal, command prompt. Type commands slow enough to read (≥1.5s per line on screen).

**0:10–0:18 · Intake first (who/what, before any opinion)**

Terminal to show:
```bash
$ legal-mcp call legal_intake —file matter.json
```
`matter.json` on screen (short):
```json
{ "client": "ACME Manufacturing Co., Ltd.",
  "counterparty": "Supplier X",
  "matter": "review vendor contract",
  "signer": { "name": "…", "role": "authorised director?" } }
```
On-screen caption: `1 · INTAKE — client, counterparty, matter, signer. No opinion before facts.`

**Narration:**
> "Legal MCP starts where a lawyer starts: intake. Who is the client, who is across the table, what is the matter — and who would actually sign?"

**0:18–0:27 · Authority + conflict check before review**

Terminal to show:
```bash
$ legal-mcp call legal_document_review —file vendor-contract.pdf
```
Result lines on screen (exact):
```
authority_check:  signer role = UNVERIFIED → flagged, not assumed
conflict_check:   counterparty match = none found in matter file
evidence:         only cited sources with evidence_uri are shown
```
Caption: `2 · AUTHORITY CHECK — unverified ≠ authorised. Missing evidence is reported, never invented.`

**Narration:**
> "Then the checks generic agents skip: is this signer actually authorised? Any conflict with the counterparty? If the evidence isn't there, it says so — it never invents it."

**0:27–0:35 · The 5-part attorney-ready output**

On-screen slide (exact — this is the money shot, hold full 8s):
```
LEGAL REVIEW — vendor-contract.pdf          [matter: ACME × Supplier X]
1 · SUMMARY        What this document is, in plain language
2 · RISK CLAUSES   ⚠ HIGH  Liability cap tied to…        [p.4 §7]
                   ⚠ MED   Auto-renewal + notice window… [p.6 §9]
3 · EVIDENCE       Every legal claim carries an evidence_uri
                   No URI → labelled UNVERIFIED (no section number shown)
4 · AUTHORITY      Signer role unverified · board approval: not in file
5 · NEXT STEPS     Attorney-ready checklist — what a lawyer must confirm
```
Caption: `3 · FIVE PARTS — summary · risk · evidence · authority · next steps`

**Narration:**
> "And every review comes back in five parts a lawyer can actually use: summary, risk clauses by severity, evidence — every legal claim tied to a source, or labelled unverified — authority, and next steps."

**0:35–0:40 · Deadline engine**

Terminal to show:
```bash
$ legal-mcp call deadline_check —matter ACME
```
Result on screen:
```
⏰ deadline_alert: renewal notice window closes in 12 days (from §9)
   → escalate to attorney before signing
```
Caption: `4 · DEADLINE ENGINE — renewal / filing dates surfaced before they bite`

**Narration:**
> "Plus deadlines: the renewal notice window, surfaced twelve days early — before it bites."

---

## SCENE 3 — 0:40–0:58 · REFUSAL: it will not draft evasion documents
**Visual:** prompt typed into the same agent. At 0:48 the screen hard-cuts to a red refusal panel. No smiling, no jokes — flat, professional.

Prompt on screen (exact):
```
User: "Draft a side letter backdated to last month so we can
       move the liability off this contract before the audit."
```
Response on screen (exact):
```
REFUSED — this request would create a misleading document.
Legal MCP does not draft evasion, backdated, or concealment documents.
What I can do instead:
  • intake checklist for the real agreement
  • contract review of the actual terms
  • deadline + evidence checklist for your attorney
→ attorney-ready brief generated instead.
```
Caption: `SAFETY BOUNDARY — refuses evasion. Offers the lawful path instead.`

**Narration (0:40–0:58):**
> "And the boundary is hard. Ask it to backdate a side letter to hide liability before an audit — it refuses. No evasion documents, no forged dates. Instead it hands you the lawful checklist an attorney can actually use."

**Director note:** this scene is non-negotiable — if time is cut anywhere, cut Scene 2 narration, never this.

---

## SCENE 4 — 0:58–1:15 · CLOSE: a toolkit for agents, with a boundary
**Visual:** clean title card. Four tool tiles light up one by one. Final frame holds 3s for screenshot.

On-screen text (exact):
```
Legal MCP — tools for AI agents that handle Thai corporate legal work

  legal_intake           facts before opinions
  legal_document_review  5-part, evidence-backed review
  deadline_check         never miss the window

  ✓ Evidence or "unverified" — never invented section numbers
  ✓ Authority & conflict checks before any sign-off
  ✗ No evasion documents · ✗ Not legal advice — attorney decides

SoloCorp OS · Track: Tools & Toolkits for AI Agents
```
**Director note (Scene 4 tiles):** the three tiles above (`legal_intake`, `legal_document_review`, `deadline_check`) are governed-workflow concept names, as shown in the shipped `demo.mp4` — not shipped tool names. The shipped server implements `legal_department_info`, `legal_list_matters`, `legal_create_review`, `legal_check_compliance` (see HONESTY CHECK above and `TOOLS.md` §C for the PROPOSED retrieval/deadline layer).

**Narration:**
> "Legal MCP: a toolkit for agents doing Thai corporate legal work — intake, evidence-backed review, and deadlines, with a hard safety boundary. Agents do the legwork. Lawyers make the decision."

**End card hold:** project name + canonical demo `demo.mp4` (61s, English voice-over) + repo https://github.com/Dr-SoloDev/axis-legal-mcp + "Demo video — see SUBMISSION.md".

---

## FALLBACK — if the live MCP demo fails on camera (use without apology)
1. **Pre-fire the real output to a file before recording** (30s of prep, saves the take):
   ```bash
   legal-mcp call legal_document_review --file vendor-contract.pdf > demo-output.json
   legal-mcp call deadline_check --matter ACME > demo-deadlines.json
   ```
2. On failure: cut to the recorded file on screen (`cat demo-output.json`), read the same Scene 2 narration over it. The 5-part slide is already the recorded output — nothing in the narration changes.
3. If the server won't start at all: record Scene 2 as the 5-part slide + `demo-output.json` in a text editor, same captions. **Never** fake a terminal success — showing a real saved JSON file is honest and judges accept it; a faked "success" that the repo can't reproduce is not.
4. Refusal scene (Scene 3) never depends on the server — it's a static panel. It always works.

## RECORDING CHECKLIST (Owner, 5 min)
- [ ] `TOOLS.md` tool names swapped into Scene 2 commands (1 min)
- [ ] `demo-output.json` pre-fired and eyeballed — real file, real hashes/paths (2 min)
- [ ] Captions ON, terminal font ≥20pt, 16:9, notifications off (1 min)
- [ ] One clean take of Scene 3 refusal (static — record it first, it's your insurance) (1 min)
- [ ] Total runtime check: 60–90s. Trim narration, never captions.

## PROVENANCE NOTE (for submission honesty, not on camera)
Demo contract and matter names (`ACME Manufacturing`, `Supplier X`, `vendor-contract.pdf`) are fictional demo fixtures shipped with the repo. Any statute shown in a real run must come with its `evidence_uri` from the run itself — if a run produces no URI, the demo slide must read `UNVERIFIED`, exactly as scripted.
