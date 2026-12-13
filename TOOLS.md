# Legal MCP — TOOLS.md

> สถานะ: **EXISTING** = มีในโค้ด repo นี้แล้ว · **PROPOSED** = เสนอใหม่ ยังไม่ implement
> กฎร่วมของทุก tool: `requires_human_review: true` — ไม่ tool ใดอนุมัติ/ลงนาม/ให้คำแนะนำขั้นสุดท้ายแทนมนุษย์
> (ตาม docstring เดิมที่ `axis_mcp/departments/legal_mcp.py:1-2`)

## A. EXISTING — axis_mcp Legal department

ไฟล์: `axis_mcp/departments/legal_mcp.py`

| Tool | Purpose | Inputs | Outputs | อ้างอิง |
|:-----|:--------|:-------|:--------|:--------|
| `legal_department_info` | คืน head/specialists/scope/data root ของ Legal + runtime freshness | — | JSON: `head{id:legal-tulya,…}`, `specialists[]`, `data_root: legal_vault/reviews/`, `requires_human_review` | `legal_mcp.py:29` |
| `legal_list_matters` | รายการเรื่องกฎหมาย (records only) | `limit:int=10` | JSON: `matters[{matter_id,name,status}]`, `count` | `legal_mcp.py:50` |
| `legal_create_review` | สร้างไฟล์ review request (template; **never approves**) ลง `legal_vault/reviews/REVIEW-<slug>.md` | `title:str`, `brief:str=""` | JSON: `path`, `sha256`, error `invalid_title`/`write_out_of_bounds` | `legal_mcp.py:69` |
| `legal_check_compliance` | บันทึก checklist; ทุก item = `requires_human_review` | `items_csv:str` (comma-separated) | JSON: `checklist[{item,verdict}]`, `count`; error `empty_items` | `legal_mcp.py:112` |

Specialists ที่ประกาศใน `legal_department_info` (`legal_mcp.py:39-41`):
`compliance-auditor` (SOC 2/ISO 27001/HIPAA/PCI-DSS) ·
`legal-document-review` (contract review, risk) ·
`legal-client-intake` (screening, conflict check) — เป็นบทบาทใน profile ไม่ใช่ tool แยก

## B. EXISTING — legal_vault MCP server (template vault)

ไฟล์: `legal_vault/mcp_server/server.py` · templates ไทย 8 ชุดใน `legal_vault/templates/`
(nda-mutual, nda-one-way, customer-agreement, consulting-agreement,
advisor-agreement-fast, ip-assignment, privacy-policy-pdpa, terms-of-service — โครงสร้าง dir เท่านั้น ไม่ได้เปิดเนื้อหาในรอบนี้)

| Tool | Purpose | Inputs | Outputs | อ้างอิง |
|:-----|:--------|:-------|:--------|:--------|
| `list_documents` | รายการ template ใน vault พร้อม metadata | `status_filter:str="approved"`, `doc_type_filter:str="all"` | `dict` summaries (filter: `status_filter="all"` รวม draft) | `server.py:38` |
| `search_documents` | ค้น template ด้วย keyword/use-case/framework/jurisdiction (ไทย/อังกฤษ) | `query:str`, `use_case?`, `framework?`, `jurisdiction?`, `status_filter="approved"` | `dict` ผลค้น (title, use_cases, frameworks, body match) | `server.py:58` |
| `get_document` | ดึง template ไทยฉบับเต็ม + metadata (+USAGE guide) | `doc_id:str`, `include_usage_guide:bool=True`, `include_us_reference:bool=False` | `dict` full text; **ต้องเช็ค `counsel_warning` — ถ้าไม่ null ต้องให้ทนายภายนอกตรวจ** | `server.py:88` |

## C. PROPOSED — retrieval / งานองค์กรไทย (ยังไม่ implement)

> 4 ตัวนี้คือช่องว่างที่ SOUL.md (§5–§7, §9.5) ต้องพึ่ง — implement เป็น retrieval/deadline layer แยกจาก department tools ข้างบน
> ห้าม implement ให้ tool เหล่านี้ "วินิจฉัย" เอง: คืนหลักฐาน+สถานะให้มนุษย์ตัดสิน

| Tool (PROPOSED) | Purpose | Inputs | Outputs (ตั้งใจ) |
|:----------------|:--------|:-------|:-----------------|
| `statute_search_by_uri` | ค้นตัวบทกฎหมายไทยตาม URI/หมวดเรื่อง คืนฉบับ+เวอร์ชันที่มีผล (SOUL §6) — รากฐานของ `[n]` ทุกตัว | `uri:str` (เช่น โครงสร้างกฎหมาย/หมวด), `as_of_date:str?`, `jurisdiction:str="TH"` | `[{uri, title, version, effective_date, retrieved_at, full_text_ref}]` หรือ `UNVERIFIED_VERSION` ถ้าขัดกัน/ไม่พบ — **ห้ามคืนเลขมาตราที่แต่งเอง** |
| `deadline_calculator` | คำนวณวันสิ้นสุดจาก trigger ตาม SOUL §7 (8 แถว) + ปฏิทินวันทำการ | `trigger_date:str`, `trigger_type:str`, `day_type: calendar|business`, `period:str`, `source_uri:str` | `{end_date, end_time?, channel?, buffer_warnings[], inputs{…}, source[n]}` หรือ `OVERDUE`; คำนวณซ้ำได้ 100% จาก inputs |
| `intake_checklist` | สร้าง/ตรวจ intake 8 คำถาม (SOUL §4) เป็น matter record | `matter_id?`, `answers: dict(q1..q8)` (ค่าว่างได้) | `{answered[], missing[], conflicts[], ready_for_analysis: bool}` — ถ้า `false` agent ห้ามสรุปผล |
| `contract_authority_check` | ตรวจอำนาจลงนามตาม Signature Protocol (SOUL §9.5): หนังสือรับรอง/ตรา/รายชื่อผู้มีอำนาจ/ข้อบังคับ | `company_reg_no:str`, `certificate_date:str`, `signatories:[str]`, `seal_attached:bool`, `power_of_attorney?:str` | `{checks[{item, status: ok|missing|mismatch, evidence}], binds_company: "cannot_confirm"|"appears_authorized_human_confirm"}` — ไม่คืน `approved` เด็ดขาด |

## D. ช่องว่างที่ยังขาด (missing)

- ยังไม่มี retrieval layer ของตัวบทกฎหมายไทยจริง (statute URI corpus) — `[n]` ใน SOUL.md จึงเป็นหมายอ้างอิงโครงสร้าง รอ map กับ URI จริง
- ยังไม่มี deadline calculator / ปฏิทินวันทำการ — ใช้ตาราง manual ใน SOUL §7 ไปก่อน
- `legal_list_matters` ยังคืน matters ตัวอย่าง hard-coded (`legal_mcp.py:54-56`) ไม่ได้อ่านจาก store จริง
- ยังไม่มี tool อ่าน/ตรวจไฟล์หนังสือรับรอง–ข้อบังคับ–ตราโดยอัตโนมัติ (`contract_authority_check` รับข้อมูลที่มนุษย์กรอกเท่านั้นในร่างนี้)
- ไม่ได้เปิดอ่านเนื้อหา template ใน `legal_vault/templates/*/th.md` ในรอบนี้ (อ่านเฉพาะโครงสร้าง dir ตามคำสั่ง) — `get_document` เป็นทางเข้าที่ถูกต้องแทนการอ่านดิบ

---
*ที่มา (repo): `profiles/13-legal/SOUL.md` (เดิม — ตุลย์ 12 ปี/PDPA/license) ·
`axis_mcp/departments/legal_mcp.py` · `legal_vault/mcp_server/server.py` ·
โครงสร้าง `legal_vault/{templates,reviews,LEGAL.md}` — ไม่ commit ตามคำสั่ง*
