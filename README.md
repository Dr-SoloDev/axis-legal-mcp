# ⚖️ Legal MCP — Standalone

> **SoloCorp OS · แผนกกฎหมาย (ตุลย์) แยกเป็นเซิร์ฟเวอร์ MCP ตัวเดียว รันได้ด้วยตัวเอง**
>
> เครื่องมือนี้ **บันทึกคำขอตรวจทาน** และ **เช็คลิสต์ compliance** ให้มนุษย์ตรวจ —
> มัน **ไม่ใช่ทนาย ไม่ให้คำปรึกษากฎหมายทางกฎหมาย ไม่เซ็น และไม่อนุมัติอะไรทั้งสิ้น**
> ทุกผลลัพธ์มี `requires_human_review: true`

## นี่คืออะไร

Legal MCP คือ department MCP ของ SoloCorp OS (ต้นฉบับ: `axis_mcp/departments/legal_mcp.py`)
ที่แยกออกมาเป็น repo standalone สำหรับ hackathon / ใช้งานกับ MCP client ตัวใดก็ได้
(Claude Desktop, OpenCode, agent framework อื่น ๆ) ผ่าน **stdio transport**

- 4 tools, ไม่มี LLM, ไม่มี network call, ไม่มีเก็บ secret/credential
- `legal_create_review` เขียนไฟล์ `.md` template ลง `legal_vault/reviews/` พร้อม `sha256` ให้ตรวจย้อนหลังได้
- ขอบเขตสิทธิ์: เขียนได้เฉพาะภายในโฟลเดอร์ reviews ที่กำหนด (กัน path traversal)

## ติดตั้งและรัน (3 คำสั่ง)

```bash
pip install .            # หรือไม่ติดตั้งก็ได้: pip install "mcp==2.3.0"
python3 mcp_server.py    # รอ MCP client เชื่อมต่อทาง stdio (อย่าพิมพ์ใส่เทอร์มินัลนี้)
```

ทางเลือก — รันผ่าน venv สะอาด:

```bash
python3 -m venv .venv && .venv/bin/pip install . && .venv/bin/legal-mcp
```

## ให้ AI agent เรียกใช้ (MCP client config)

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

`LEGAL_MCP_WORKSPACE` ไม่ตั้งค่า = ใช้ `./legal_vault` ข้างโฟลเดอร์ที่รัน
(agent ส่วนใหญ่ใช้รูปแบบ OpenCode: `command` + `args` + `env` แบบนี้ได้ตรง ๆ)

## Tools

| Tool | พารามิเตอร์ | ทำอะไร | คืนค่า |
|:--|:--|:--|:--|
| `legal_department_info` | — | ข้อมูลหัวหน้าแผนก (ตุลย์), ผู้เชี่ยวชาญ 3 คน, ขอบเขตงาน, data root | JSON string, `requires_human_review: true` |
| `legal_list_matters` | `limit: int = 10` | รายการเรื่องกฎหมายปัจจุบัน (records เท่านั้น ไม่ใช่คำแนะนำ) | `{status, matters[], count, requires_human_review}` |
| `legal_create_review` | `title: str`, `brief: str = ""` | สร้างไฟล์ `REVIEW-<slug>.md` ใน `legal_vault/reviews/` สถานะ **AWAITING HUMAN REVIEW** เสมอ | `{status, path, sha256, requires_human_review}` หรือ `{status:"error", error:"invalid_title"\|"write_out_of_bounds"}` |
| `legal_check_compliance` | `items_csv: str` เช่น `"soc2, iso27001, pdpa"` | แปลงรายการเป็นเช็คลิสต์ — ทุกข้อ verdict = `requires_human_review` | `{status, checklist[], count, requires_human_review}` หรือ `{error:"empty_items"}` |

ตัวอย่างผลลัพธ์ของ `legal_check_compliance("soc2, iso27001")`:

```json
{"status": "ok", "department": "legal",
 "checklist": [
   {"item": "soc2", "verdict": "requires_human_review"},
   {"item": "iso27001", "verdict": "requires_human_review"}],
 "count": 2, "requires_human_review": true}
```

## ขอบเขตความปลอดภัย (Safety boundary)

- ❌ **ไม่ใช่ทนาย** — ไม่ให้คำปรึกษากฎหมาย, ไม่ตีความกฎหมายแทนผู้เชี่ยวชาญ
- ❌ **ไม่เซ็น / ไม่อนุมัติ / ไม่ publish** — ไฟล์ที่สร้างขึ้นเป็น template
  สถานะ `AWAITING HUMAN REVIEW (this tool never approves)` เท่านั้น
- ✅ **Evidence-required** — ทุกการสร้าง review มี `sha256` ของเนื้อไฟล์กำกับ
  ตรวจซ้ำได้ว่าไฟล์ไม่ถูกแก้หลังสร้าง
- ✅ **Least privilege** — เขียนได้เฉพาะใต้ `legal_vault/reviews/`
  (slug จำกัด `[A-Za-z0-9_-]{1,64}` + เช็ค `is_relative_to` กัน traversal)
- ✅ **Local-first, offline** — stdlib + MCP SDK เท่านั้น ไม่มี network, ไม่ถือ API key

**ก่อนใช้เอกสารใด ๆ จากเซิร์ฟเวอร์นี้จริง ต้องผ่านการตรวจโดยทนาย/ผู้เชี่ยวชาญมนุษย์ก่อนเสมอ**

## โครงสร้างโปรเจกต์

```
legal-mcp/
├── mcp_server.py    # เซิร์ฟเวอร์ทั้งหมด (4 tools, stdio) — standalone, ไม่มี business logic อื่น
├── pyproject.toml   # name=legal-mcp, dependency เดียว: mcp==2.3.0 (Python >=3.10)
├── README.md        # ไฟล์นี้
├── TOOLS.md         # tool catalog เต็ม: EXISTING (4 ตัวด้านบน) + template-vault tools + PROPOSED (ยังไม่ implement)
├── SOUL.md          # ตัวตน/ขอบเขตของแผนกกฎหมาย (ตุลย์)
└── .gitignore       # .venv, __pycache__, .env, legal_vault/ (runtime data)
```

## ที่มา

แยกจาก SoloCorp OS (`axis_mcp/departments/legal_mcp.py`) — เป็น faithful thin
re-implementation: signature, JSON shape และข้อความด้านความปลอดภัยเหมือนต้นฉบับทุกตัว
ส่วนที่ตัดออกคือ import ที่ผูกกับ monorepo (`axis_mcp.paths` / `bus_store` /
`runtime_freshness`) แทนด้วย env workspace + stdlib `json`
