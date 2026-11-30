#!/usr/bin/env python3
"""Bangun file Excel UR pack (gaya header dokumen Waterfall) dari ur-pack.json.

Pakai:  python3 scripts/build_ur_xlsx.py output/ur-pack.json
Hasil:  output/UR-Pack-<KODE>.xlsx
"""
import json
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.drawing.image import Image as XLImage
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

GRAY = PatternFill("solid", fgColor="D9D9D9")
HEAD = PatternFill("solid", fgColor="C6E0B4")
NG = PatternFill("solid", fgColor="FFC7CE")
OK = PatternFill("solid", fgColor="C6EFCE")
MAN = PatternFill("solid", fgColor="FFEB9C")
THIN = Side(style="thin", color="808080")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")


def header_block(ws, p, doc_name, title, ncols):
    """Blok header 3 baris seperti template dokumen UR."""
    pr = p["project"]
    rows = [
        ["Phase", pr["phase"], "Project Name", pr["name"], "Version", pr["version"]],
        ["Block Name", pr["block"], "Function Name", "-", "Created", f"{pr['created']} / {pr['created_by']}"],
        ["Document Name", doc_name, "Title", title, "Updated", "-"],
    ]
    for r, row in enumerate(rows, start=1):
        for c, val in enumerate(row, start=1):
            cell = ws.cell(row=r, column=c, value=val)
            cell.border = BOX
            if c % 2 == 1:
                cell.fill = GRAY
                cell.font = Font(bold=True)
    ws.cell(row=4, column=1, value="DRAF AI - wajib direview IS/User sebelum approval SH sampai DH. Data fiktif.").font = Font(italic=True, color="C00000")
    return 6


def table(ws, start_row, headers, rows, widths=None):
    for c, h in enumerate(headers, start=1):
        cell = ws.cell(row=start_row, column=c, value=h)
        cell.fill, cell.font, cell.border, cell.alignment = HEAD, Font(bold=True), BOX, WRAP
    for r, row in enumerate(rows, start=start_row + 1):
        for c, val in enumerate(row, start=1):
            cell = ws.cell(row=r, column=c, value=val)
            cell.border, cell.alignment = BOX, WRAP
    for c, w in enumerate(widths or [18] * len(headers), start=1):
        ws.column_dimensions[get_column_letter(c)].width = w
    ws.freeze_panes = ws.cell(row=start_row + 1, column=1)
    return start_row + len(rows) + 2


def build(p, checks, src_dir=Path('output')):
    wb = Workbook()
    lanes = {l["id"]: l["name"] for l in p["bpf"]["lanes"]}
    fn = {f["id"]: f for f in p["functions"]}

    ws = wb.active
    ws.title = "00 Index"
    r = header_block(ws, p, "UR Pack Index", "Daftar dokumen UR", 6)
    docs = [
        ("01 Business Operation", "01 BPF", "Langkah BPF, lane, timing, manual/sistem"),
        ("02 Function List", "02 Function List", "Screen, Batch, Report dengan Function ID"),
        ("03 Functional Requirement", "03 Function Outline + 03 Screen Image", "Objective, operation flow, item, dan gambar layar"),
        ("04 Data", "04 Data", "Tabel master/transaksi dan relasi"),
        ("05 System Relation", "05 System Relation", "Sistem terkait dan Interface List"),
        ("06 Data Migration", "-", "Belum dibuat: lihat pertanyaan Q4"),
        ("06 System Change Over", "-", "Belum dibuat: perlu rencana cut-over dari checksheet kertas"),
        ("07 System Requirement", "07 NFR", "Kebutuhan non-fungsional"),
        ("08 Code Design", "-", "Mengikuti standar tim (di luar demo)"),
        ("09 Report List", "09 Report List", "Daftar laporan"),
        ("Pendukung", "Role Matrix", "Role access matrix"),
        ("Pendukung", "Klarifikasi", "Pertanyaan terbuka untuk user"),
        ("Pendukung", "Go-NoGo Check", "Hasil cek otomatis konsistensi"),
    ]
    table(ws, r, ["Folder UR", "Sheet", "Isi"], docs, [28, 22, 70])

    ws = wb.create_sheet("01 BPF")
    r = header_block(ws, p, "Business Flow", "Business Process Flow (tabel langkah)", 7)
    rows = [[s["id"], s["timing"], lanes.get(s["lane"], s["lane"]),
             {"system": "Sistem", "manual": "Manual", "decision": "Keputusan", "start": "Start", "end": "End"}[s["kind"]],
             s["label"], s.get("function_id", ""), fn.get(s.get("function_id"), {}).get("name", "")]
            for s in p["bpf"]["steps"]]
    r = table(ws, r, ["No", "Timing", "Person/System", "Jenis", "Aktivitas", "Function ID", "Nama Fungsi"], rows,
              [8, 9, 18, 12, 48, 14, 32])
    flows = [[a, b, lbl] for a, b, lbl in p["bpf"]["flows"]]
    table(ws, r, ["Dari", "Ke", "Kondisi"], flows)
    pic = [[l["name"], l.get("pic", "")] for l in p["bpf"]["lanes"]]
    table(ws, r + len(flows) + 2, ["Lane", "PIC"], pic)

    ws = wb.create_sheet("02 Function List")
    r = header_block(ws, p, "Function List", "Function List", 7)
    rows = []
    for t in ("Screen", "Batch", "Report"):
        for f in [f for f in p["functions"] if f["type"] == t]:
            rows.append([f["id"], f["name"], f["type"], f["summary"], f["actor"], f["priority"]])
    table(ws, r, ["Function ID", "Nama Fungsi", "Tipe", "Summary of Function", "Pengguna", "Prioritas"], rows,
          [14, 30, 10, 60, 16, 10])

    ws = wb.create_sheet("03 Function Outline")
    r = header_block(ws, p, "Functional Requirement", "Function Outline", 6)
    rows = [[o["function_id"], fn[o["function_id"]]["name"], fn[o["function_id"]]["type"], o["objective"],
             o["timing"], o["operation_flow"], "\n".join(f"- {i}" for i in o["items"])] for o in p["outlines"]]
    table(ws, r, ["Function ID", "Nama", "Tipe", "Objective", "Waktu pakai", "Operation Flow",
                  "Item (tombol / input-output / trigger)"], rows, [14, 26, 9, 36, 18, 40, 48])

    shots = src_dir / "screens"
    ws = wb.create_sheet("03 Screen Image")
    r = header_block(ws, p, "Functional Requirement", "3) Screen Image dan 4) Screen Functionality", 6)
    ws.column_dimensions["A"].width = 16
    ws.column_dimensions["B"].width = 60
    for o in p["outlines"]:
        f = fn[o["function_id"]]
        if f["type"] != "Screen":
            continue
        ws.cell(row=r, column=1, value=f"{f['id']} {f['name']}").font = Font(bold=True, size=12)
        png = shots / f"{f['id']}.png"
        if "screen" in o and png.exists():
            img = XLImage(str(png))
            img.width, img.height = 720, 450
            ws.add_image(img, f"A{r + 1}")
            r += 25
        else:
            ws.cell(row=r + 1, column=1, value="(Screen Image belum dibuat: jalankan build_screens.py --png)").font = Font(italic=True, color="C00000")
            r += 3
        btns = o.get("screen", {}).get("buttons", [])
        table(ws, r, ["Tombol", "Fungsi"], [[b, ""] for b in btns] or [["-", "-"]], [16, 60])
        r += max(len(btns), 1) + 3

    ws = wb.create_sheet("04 Data")
    r = header_block(ws, p, "Data", "Daftar Tabel", 5)
    rows = [[t["name"], t["kind"], t["description"], ", ".join(t["maintained_by"]), "\n".join(t["columns"])]
            for t in p["data"]["tables"]]
    r = table(ws, r, ["Tabel", "Jenis", "Deskripsi", "Dikelola oleh", "Kolom utama"], rows, [22, 12, 36, 22, 32])
    table(ws, r, ["Tabel A", "Tabel B", "Relasi"], p["data"]["relations"])

    ws = wb.create_sheet("05 System Relation")
    r = header_block(ws, p, "System Relation", "1. System Relation  2. Interface List", 12)
    r = table(ws, r, ["Sistem", "Scope (New/Local/Global)", "Deskripsi"],
              [[s["name"], s["scope"], s["description"]] for s in p["systems"]], [24, 22, 40])
    rows = [[i["id"], i["name"], i["description"], i["related_system"], i["direction"], i["type"], i["frequency"],
             i["timing"], i["tool"], i["volume"], i["function_id"]] for i in p["interfaces"]]
    table(ws, r, ["Interface ID", "Nama", "Deskripsi", "Related System", "IN/OUT", "Interface Type", "Frekuensi",
                  "Timing", "Scheduler/Tool", "Volume", "Function ID"], rows,
          [12, 22, 34, 22, 8, 12, 14, 10, 14, 18, 12])

    ws = wb.create_sheet("07 NFR")
    r = header_block(ws, p, "System Requirement", "Non-functional Requirement", 3)
    table(ws, r, ["Kategori", "Kebutuhan", "Target"], [[n["category"], n["requirement"], n["target"]] for n in p["nfr"]],
          [18, 34, 56])

    ws = wb.create_sheet("09 Report List")
    r = header_block(ws, p, "Report List", "Report List", 6)
    table(ws, r, ["Function ID", "Nama Laporan", "Format", "Pengguna", "Frekuensi", "Pemicu"],
          [[x["function_id"], x["name"], x["format"], x["user"], x["frequency"], x["trigger"]] for x in p["reports"]],
          [14, 30, 10, 14, 12, 30])

    ws = wb.create_sheet("Role Matrix")
    r = header_block(ws, p, "Role Access Matrix", "Role Access Matrix (C=Create R=Read U=Update D=Delete V=View)", 7)
    roles = p["roles"]["roles"]
    rows = [[fid, fn.get(fid, {}).get("name", "?")] + [m.get(role, "-") for role in roles]
            for fid, m in p["roles"]["matrix"].items()]
    table(ws, r, ["Function ID", "Nama"] + roles, rows, [14, 30] + [13] * len(roles))

    ws = wb.create_sheet("Klarifikasi")
    r = header_block(ws, p, "Clarification", "Pertanyaan terbuka untuk user", 4)
    table(ws, r, ["No", "Pertanyaan", "Terkait", "Jawaban user"],
          [[q["id"], q["question"], q["related"], ""] for q in p["questions"]], [6, 70, 22, 40])

    ws = wb.create_sheet("Go-NoGo Check")
    r = header_block(ws, p, "Go/No-Go Check", "Hasil cek otomatis (demo)", 4)
    rows = [[c["group"], c["check"], c["status"], "; ".join(c["problems"]) or "-"] for c in checks]
    table(ws, r, ["Grup", "Item", "Status", "Catatan"], rows, [14, 60, 10, 70])
    for i, c in enumerate(checks, start=r + 1):
        ws.cell(row=i, column=3).fill = {"OK": OK, "NG": NG, "MANUAL": MAN, "BELUM": MAN}[c["status"]]
    return wb


def main():
    sys.path.insert(0, str(Path(__file__).parent))
    from check_ur_pack import run_checks

    src = Path(sys.argv[1] if len(sys.argv) > 1 else "output/ur-pack.json")
    p = json.loads(src.read_text())
    wb = build(p, run_checks(p), src.parent)
    suffix = src.stem.replace("ur-pack", "")
    out = src.with_name(f"UR-Pack-{p['project']['code']}{suffix}.xlsx")
    wb.save(out)
    print(f"Tulis: {out}  ({len(wb.sheetnames)} sheet: {', '.join(wb.sheetnames)})")


if __name__ == "__main__":
    main()
