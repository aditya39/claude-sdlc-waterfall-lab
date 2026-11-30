#!/usr/bin/env python3
"""Day 4 - Test pack dari dokumen UR: IFT per fungsi, BCT per jalur BPF, skenario User Test (UT).

Pakai:  python3 scripts/build_test_pack.py output/ur-pack.json
        (jalankan build_pu_plan.py dulu agar target jumlah test memakai FP)
Hasil:  output/Test-Pack-<KODE>.xlsx, output/test-pack.json
Kasus tambahan: output/ift-extra.csv (kolom function_id,kind,step,expected) ikut dihitung bila ada.

Aturan dari deck PMO: jumlah test item minimal sebesar target, dan target sebanding dengan FP.
Faktor di bawah adalah CONTOH; ganti dengan standar kualitas yang berlaku.
"""
import json
import math
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

IFT_PER_FP = 1.0   # contoh: target IFT = ceil(FP x 1.0)
HEAD = PatternFill("solid", fgColor="C6E0B4")
NG = PatternFill("solid", fgColor="FFC7CE")
OK = PatternFill("solid", fgColor="C6EFCE")


def ift_cases(p, f, o):
    cases = []
    s = o.get("screen", {})
    add = lambda kind, step, exp: cases.append({"function_id": f["id"], "kind": kind, "step": step, "expected": exp})
    if f["type"] == "Screen":
        add("Tampil", f"Buka {f['name']} sebagai {f['actor'].split(',')[0].strip()}", "Layar tampil sesuai Screen Image, data terisi")
        for flt in s.get("filters", []):
            add("Filter", f"Isi filter {flt} lalu cari", f"Hanya data yang cocok dengan {flt} yang tampil")
        for fld in s.get("fields", []):
            add("Validasi", f"Kosongkan atau isi salah field {fld[0]} lalu simpan", "Muncul pesan validasi, data tidak tersimpan")
        for b in s.get("buttons", []):
            add("Tombol", f"Klik {b}", f"Aksi {b} berjalan sesuai Function Outline")
        for role, perm in p["roles"]["matrix"].get(f["id"], {}).items():
            if perm == "-":
                add("Hak akses", f"Login sebagai {role} lalu buka layar", "Akses ditolak")
            elif perm == "V":
                add("Hak akses", f"Login sebagai {role}", "Hanya bisa melihat, tombol ubah tidak aktif")
    elif f["type"] == "Batch":
        add("Trigger", f"Jalankan sesuai trigger ({o['timing']})", "Batch berjalan dan tercatat di log")
        add("Normal", "Jalankan dengan data input normal", "Output terbentuk sesuai Function Outline")
        add("Data kosong", "Jalankan tanpa data input", "Batch selesai tanpa error, output kosong")
        add("Gagal interface", "Putuskan sistem tujuan atau sumber", "Error tercatat, ada retry atau notifikasi")
        add("Ulang", "Jalankan dua kali untuk periode yang sama", "Tidak ada data ganda")
    else:
        add("Normal", f"Unduh {f['name']} dengan data", "File terbentuk, kolom sesuai Report List")
        add("Data kosong", f"Unduh {f['name']} tanpa data", "File terbentuk dengan keterangan tidak ada data")
        add("Hak akses", "Unduh sebagai peran tanpa akses", "Akses ditolak")
    return cases


def bpf_paths(p):
    steps = {s["id"]: s for s in p["bpf"]["steps"]}
    nxt = {}
    for a, b, lbl in p["bpf"]["flows"]:
        nxt.setdefault(a, []).append((b, lbl))
    start = next(s["id"] for s in p["bpf"]["steps"] if s["kind"] == "start")
    paths = []

    def walk(node, path, conds):
        if node in path:  # jalur berputar balik: tetap jadi skenario, berhenti di titik ulang
            paths.append((path, conds + [f"kembali ke {steps[node]['label']}"]))
            return
        path = path + [node]
        if steps[node]["kind"] == "end" or node not in nxt:
            paths.append((path, conds)); return
        for b, lbl in nxt[node]:
            walk(b, path, conds + ([f"{steps[node]['label']} = {lbl}"] if lbl else []))
    walk(start, [], [])
    return paths, steps


def load_extra(path):
    """Kasus IFT tambahan buatan reviewer/Claude: CSV dengan kolom function_id,kind,step,expected."""
    import csv
    if not path.exists():
        return {}
    extra = {}
    with open(path, newline="") as fh:
        for r in csv.DictReader(fh):
            extra.setdefault(r["function_id"], []).append({"function_id": r["function_id"], "kind": r.get("kind", "Tambahan"),
                                                          "step": r["step"], "expected": r["expected"]})
    return extra


def build(p, fp, extra=None):
    extra = extra or {}
    outl = {o["function_id"]: o for o in p["outlines"]}
    ift, summary = [], []
    for f in p["functions"]:
        cases = ift_cases(p, f, outl.get(f["id"], {})) + extra.get(f["id"], [])
        for i, c in enumerate(cases, 1):
            c["test_id"] = f"IFT-{f['id']}-{i:02d}"
        ift += cases
        target = math.ceil(fp.get(f["id"], 4) * IFT_PER_FP)
        summary.append({"function_id": f["id"], "fp": fp.get(f["id"]), "target": target, "actual": len(cases),
                        "status": "OK" if len(cases) >= target else "NG"})
    paths, steps = bpf_paths(p)
    bct, ut = [], []
    for k, (path, conds) in enumerate(paths, 1):
        fids = [steps[s].get("function_id") for s in path if steps[s].get("function_id")]
        bct.append({"test_id": f"BCT-{k:02d}", "scenario": " / ".join(conds) or "Jalur utama",
                    "steps": " > ".join(steps[s]["label"] for s in path), "functions": ", ".join(fids),
                    "expected": "Data mengalir benar antar fungsi sampai langkah akhir"})
        actors = sorted({p_l["name"] for p_l in p["bpf"]["lanes"] for s in path if steps[s]["lane"] == p_l["id"] and p_l["id"] != "SYS"})
        ut.append({"test_id": f"UT-{k:02d}", "scenario": " / ".join(conds) or "Jalur utama", "users": ", ".join(actors),
                   "acceptance": "Proses bisnis selesai tanpa bantuan manual tambahan; hasil diterima user"})
    nfr = [{"test_id": f"NBCT-{i:02d}", "category": n["category"], "check": n["requirement"], "target": n["target"]}
           for i, n in enumerate(p["nfr"], 1)]
    return ift, summary, bct, ut, nfr


def sheet(wb, title, headers, rows, widths):
    ws = wb.create_sheet(title)
    ws.append(headers)
    for c in ws[1]:
        c.fill, c.font = HEAD, Font(bold=True)
    for r in rows:
        ws.append(r)
    for i, w in enumerate(widths):
        ws.column_dimensions[chr(65 + i)].width = w
    return ws


def main():
    src = Path(sys.argv[1] if len(sys.argv) > 1 else "output/ur-pack.json")
    p = json.loads(src.read_text())
    plan = src.parent / "pu-plan.json"
    fp = {e["function_id"]: e["fp"] for e in json.loads(plan.read_text())["estimate"]} if plan.exists() else {}
    ift, summary, bct, ut, nfr = build(p, fp, load_extra(src.parent / "ift-extra.csv"))
    (src.parent / "test-pack.json").write_text(json.dumps({"ift": ift, "target": summary, "bct": bct, "ut": ut, "nbct": nfr}, ensure_ascii=False, indent=2))
    wb = Workbook(); wb.remove(wb.active)
    ws = sheet(wb, "Target vs Aktual", ["Function ID", "FP", "Target IFT", "Aktual IFT", "Status"],
               [[s["function_id"], s["fp"], s["target"], s["actual"], s["status"]] for s in summary], [14, 8, 12, 12, 10])
    for i, s in enumerate(summary, 2):
        ws.cell(row=i, column=5).fill = OK if s["status"] == "OK" else NG
    sheet(wb, "IFT", ["Test ID", "Function ID", "Jenis", "Langkah", "Hasil yang diharapkan", "Hasil aktual", "OK/NG"],
          [[c["test_id"], c["function_id"], c["kind"], c["step"], c["expected"], "", ""] for c in ift], [18, 12, 12, 50, 50, 20, 8])
    sheet(wb, "BCT", ["Test ID", "Skenario", "Langkah BPF", "Fungsi", "Hasil yang diharapkan", "OK/NG"],
          [[b["test_id"], b["scenario"], b["steps"], b["functions"], b["expected"], ""] for b in bct], [10, 40, 80, 40, 40, 8])
    sheet(wb, "N-BCT", ["Test ID", "Kategori", "Yang dicek", "Target", "Hasil aktual"],
          [[n["test_id"], n["category"], n["check"], n["target"], ""] for n in nfr], [10, 16, 34, 50, 20])
    sheet(wb, "User Test", ["Test ID", "Skenario", "User", "Kriteria penerimaan", "Hasil", "Tanda tangan user"],
          [[u["test_id"], u["scenario"], u["users"], u["acceptance"], "", ""] for u in ut], [10, 40, 30, 50, 12, 20])
    out = src.parent / f"Test-Pack-{p['project']['code']}.xlsx"
    wb.save(out)
    ng = [s["function_id"] for s in summary if s["status"] == "NG"]
    print(f"IFT: {len(ift)}  BCT: {len(bct)}  N-BCT: {len(nfr)}  UT: {len(ut)}  Fungsi di bawah target: {', '.join(ng) or '-'}")
    print(f"Tulis: {out}")


if __name__ == "__main__":
    main()
