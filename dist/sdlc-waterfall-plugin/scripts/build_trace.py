#!/usr/bin/env python3
"""Day 5 - Traceability matrix lintas fase dan ringkasan Go/No-Go per fase.

Pakai:  python3 scripts/build_trace.py output/ur-pack.json
        (jalankan build_pu_plan.py dan build_test_pack.py dulu)
Hasil:  output/Traceability-<KODE>.xlsx, output/traceability.md
"""
import json
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

sys.path.insert(0, str(Path(__file__).parent))
from check_ur_pack import run_checks  # noqa: E402

HEAD = PatternFill("solid", fgColor="C6E0B4")
FILL = {"OK": PatternFill("solid", fgColor="C6EFCE"), "NG": PatternFill("solid", fgColor="FFC7CE"),
        "BELUM": PatternFill("solid", fgColor="FFEB9C")}


def main():
    src = Path(sys.argv[1] if len(sys.argv) > 1 else "output/ur-pack.json")
    out = src.parent
    p = json.loads(src.read_text())
    plan = json.loads((out / "pu-plan.json").read_text()) if (out / "pu-plan.json").exists() else {"estimate": [], "backlog": []}
    test = json.loads((out / "test-pack.json").read_text()) if (out / "test-pack.json").exists() else {"ift": [], "bct": [], "target": []}
    outl = {o["function_id"]: o for o in p["outlines"]}
    fp = {e["function_id"]: e["fp"] for e in plan["estimate"]}
    target = {t["function_id"]: t for t in test["target"]}
    rows = []
    for f in p["functions"]:
        fid = f["id"]
        bpf = [s["id"] for s in p["bpf"]["steps"] if s.get("function_id") == fid]
        tables = [t["name"] for t in p["data"]["tables"] if fid in t["maintained_by"]]
        ifs = [i["id"] for i in p["interfaces"] if i["function_id"] == fid]
        tasks = [t for t in plan["backlog"] if t["function_id"] == fid]
        ift = [c for c in test["ift"] if c["function_id"] == fid]
        bct = [b["test_id"] for b in test["bct"] if fid in b["functions"].split(", ")]
        screen = "Ya" if "screen" in outl.get(fid, {}) else ("-" if f["type"] != "Screen" else "Tidak")
        gaps = []
        if not bpf and not tables: gaps.append("tidak ada di BPF")
        if fid not in outl: gaps.append("tanpa outline")
        if screen == "Tidak": gaps.append("tanpa Screen Image")
        if not tasks: gaps.append("belum ada task PU")
        if not ift: gaps.append("belum ada IFT")
        if target.get(fid, {}).get("status") == "NG": gaps.append("IFT di bawah target")
        status = "OK" if not gaps else ("BELUM" if not tasks or not ift else "NG")
        rows.append([fid, f["name"], f["type"], ", ".join(bpf) or "-", "Ya" if fid in outl else "Tidak", screen,
                     ", ".join(tables) or "-", ", ".join(ifs) or "-", fp.get(fid, ""), len(tasks), len(ift),
                     ", ".join(bct) or "-", status, "; ".join(gaps) or "-"])
    ur = run_checks(p)
    phases = [
        ["UR", "Go/No-Go dokumen UR", "OK" if not any(c["status"] == "NG" for c in ur) else "NG",
         f"{sum(c['status'] == 'OK' for c in ur)} OK, {sum(c['status'] == 'NG' for c in ur)} NG, {sum(c['status'] == 'MANUAL' for c in ur)} manual"],
        ["DR/PU", "Setiap fungsi punya task DR dan PU", "OK" if all(r[9] for r in rows) else "BELUM", f"{sum(1 for r in rows if r[9])}/{len(rows)} fungsi"],
        ["ST", "Jumlah IFT memenuhi target FP", "OK" if test["target"] and all(t["status"] == "OK" for t in test["target"]) else "BELUM",
         f"{sum(t['status'] == 'OK' for t in test['target'])}/{len(test['target'])} fungsi"],
        ["ST", "Setiap jalur BPF punya BCT", "OK" if test["bct"] else "BELUM", f"{len(test['bct'])} skenario"],
        ["UT/TR", "Sign-off user dan approval SH sampai DH", "BELUM", "Selalu manual: diisi setelah UT dijalankan"],
    ]
    wb = Workbook(); ws = wb.active; ws.title = "Traceability"
    hdr = ["Function ID", "Nama", "Tipe", "Langkah BPF", "Outline", "Screen Image", "Tabel", "Interface", "FP", "Task PU",
           "IFT", "BCT", "Status", "Celah"]
    ws.append(hdr)
    for r in rows:
        ws.append(r)
    for c in ws[1]:
        c.fill, c.font = HEAD, Font(bold=True)
    for i, r in enumerate(rows, 2):
        ws.cell(row=i, column=13).fill = FILL[r[12]]
    for col, w in zip("ABCDEFGHIJKLMN", [12, 30, 9, 12, 9, 12, 22, 10, 6, 8, 6, 26, 9, 36]):
        ws.column_dimensions[col].width = w
    ws2 = wb.create_sheet("Go-NoGo per Fase")
    ws2.append(["Fase", "Item", "Status", "Keterangan"])
    for r in phases:
        ws2.append(r)
    for c in ws2[1]:
        c.fill, c.font = HEAD, Font(bold=True)
    for i, r in enumerate(phases, 2):
        ws2.cell(row=i, column=3).fill = FILL.get(r[2], FILL["BELUM"])
    for col, w in zip("ABCD", [8, 44, 10, 44]):
        ws2.column_dimensions[col].width = w
    code = p["project"]["code"]
    wb.save(out / f"Traceability-{code}.xlsx")
    md = ["# Traceability " + p["project"]["name"], "", "| " + " | ".join(hdr) + " |", "|" + "---|" * len(hdr)]
    md += ["| " + " | ".join(str(x) for x in r) + " |" for r in rows]
    md += ["", "## Go/No-Go per fase", "", "| Fase | Item | Status | Keterangan |", "|---|---|---|---|"]
    md += ["| " + " | ".join(r) + " |" for r in phases]
    (out / "traceability.md").write_text("\n".join(md) + "\n")
    print(f"Fungsi: {len(rows)}  OK: {sum(r[12] == 'OK' for r in rows)}  Belum/NG: {sum(r[12] != 'OK' for r in rows)}")
    for r in phases:
        print(f"[{r[2]:5}] {r[0]:5} {r[1]} ({r[3]})")
    print(f"Tulis: {out / f'Traceability-{code}.xlsx'}, {out / 'traceability.md'}")


if __name__ == "__main__":
    main()
