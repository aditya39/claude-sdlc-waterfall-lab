#!/usr/bin/env python3
"""Day 3 - Rencana DR/PU dari ur-pack.json: estimasi Function Point (FP) dan Man-Month (MM), plus backlog.

Pakai:  python3 scripts/build_pu_plan.py output/ur-pack.json
Hasil:  output/PU-Plan-<KODE>.xlsx, output/backlog-<KODE>.csv (bisa di-import ke Notion), output/pu-plan.json

PERHATIAN: rumus FP di sini PERKIRAAN KASAR untuk latihan, bukan perhitungan FP resmi.
MM = FP / productivity per tipe (cara yang sama dengan lembar Function List di deck PMO).
Ganti angka productivity dengan standar vendor/tim IT yang berlaku lewat "estimation" di ur-pack.json.
"""
import csv
import json
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

DEFAULT_PRODUCTIVITY = {"Screen": 4.2, "Batch": 4.6, "Report": 4.6}  # contoh, ganti sesuai standar
HEAD = PatternFill("solid", fgColor="C6E0B4")


def fp_of(f, outline):
    """Perkiraan FP kasar dari jumlah elemen di Function Outline."""
    s = outline.get("screen", {})
    if f["type"] == "Screen":
        n = len(s.get("fields", [])) + len(s.get("columns", [])) + len(s.get("buttons", [])) + len(s.get("filters", []))
        base = {"list": 4.0, "form": 3.5, "dashboard": 5.0}.get(s.get("layout"), 4.0)
        return round(base + 0.25 * n, 1)
    if f["type"] == "Batch":
        io = [i for i in outline.get("items", []) if i.startswith(("Input", "Output"))]
        return round(4.0 + 0.5 * sum(len(i.split(",")) for i in io), 1)
    return round(3.5 + 0.2 * len(outline.get("items", [""])[0].split(",")), 1)


def build(p):
    prod = {**DEFAULT_PRODUCTIVITY, **p.get("estimation", {}).get("productivity", {})}
    outl = {o["function_id"]: o for o in p["outlines"]}
    masters = {m for t in p["data"]["tables"] if t["kind"] == "master" for m in t["maintained_by"]}
    est, tasks = [], []
    # urutan: maintenance master dulu, lalu batch input, lalu sisanya
    order = sorted(p["functions"], key=lambda f: (0 if f["id"] in masters else 1 if f["type"] == "Batch" else 2, f["id"]))
    for f in order:
        fp = fp_of(f, outl.get(f["id"], {}))
        mm = round(fp / prod[f["type"]], 2)
        est.append({"function_id": f["id"], "name": f["name"], "type": f["type"], "fp": fp,
                    "productivity": prod[f["type"]], "mm": mm, "priority": f["priority"]})
        dep = [m for m in masters if m != f["id"]] if f["id"] not in masters else []
        for k, (phase, what, share) in enumerate([("DR", "UISS / detail design", 0.25), ("PU", "Coding", 0.55), ("PU", "Unit test", 0.20)]):
            tasks.append({"task_id": f"{f['id']}-{k + 1}", "function_id": f["id"], "phase": phase,
                          "task": f"{what}: {f['name']}", "mm": round(mm * share, 2),
                          "depends_on": ", ".join(dep) if k == 1 and dep else (f"{f['id']}-{k}" if k else ""),
                          "status": "Todo"})
    return est, tasks, prod


def main():
    src = Path(sys.argv[1] if len(sys.argv) > 1 else "output/ur-pack.json")
    p = json.loads(src.read_text())
    code = p["project"]["code"]
    est, tasks, prod = build(p)
    out = src.parent
    (out / "pu-plan.json").write_text(json.dumps({"estimate": est, "backlog": tasks, "productivity": prod}, ensure_ascii=False, indent=2))
    with open(out / f"backlog-{code}.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(tasks[0].keys()))
        w.writeheader(); w.writerows(tasks)
    wb = Workbook()
    ws = wb.active; ws.title = "Estimasi FP-MM"
    ws.append(["PERKIRAAN KASAR untuk latihan. Productivity contoh: " + ", ".join(f"{k} {v}" for k, v in prod.items())])
    ws["A1"].font = Font(italic=True, color="C00000")
    ws.append(["Function ID", "Nama", "Tipe", "FP", "Productivity", "MM", "Prioritas"])
    for e in est:
        ws.append([e["function_id"], e["name"], e["type"], e["fp"], e["productivity"], e["mm"], e["priority"]])
    ws.append(["TOTAL", "", "", round(sum(e["fp"] for e in est), 1), "", round(sum(e["mm"] for e in est), 2), ""])
    ws2 = wb.create_sheet("Backlog")
    ws2.append(["Task ID", "Function ID", "Fase", "Task", "MM", "Depends on", "Status"])
    for t in tasks:
        ws2.append(list(t.values()))
    for sh in (ws, ws2):
        row = 2 if sh is ws else 1
        for c in sh[row]:
            c.fill, c.font = HEAD, Font(bold=True)
        for col, wdt in zip("ABCDEFG", [14, 34, 10, 40, 12, 22, 10]):
            sh.column_dimensions[col].width = wdt
    wb.save(out / f"PU-Plan-{code}.xlsx")
    print(f"Fungsi: {len(est)}  Total FP: {sum(e['fp'] for e in est):.1f}  Total MM: {sum(e['mm'] for e in est):.2f}  Task: {len(tasks)}")
    print(f"Tulis: {out / f'PU-Plan-{code}.xlsx'}, {out / f'backlog-{code}.csv'}, {out / 'pu-plan.json'}")


if __name__ == "__main__":
    main()
