#!/usr/bin/env python3
"""Cek konsistensi UR pack, meniru Go/No-Go checklist (versi demo).

Pakai:  python3 scripts/check_ur_pack.py output/ur-pack.json
Hasil:  output/go-nogo-check.md dan output/go-nogo-check.json
Exit code 1 jika ada item NG.
"""
import json
import sys
from pathlib import Path


def run_checks(p):
    fn_ids = {f["id"] for f in p["functions"]}
    fn_by_id = {f["id"]: f for f in p["functions"]}
    steps = p["bpf"]["steps"]
    step_ids = {s["id"] for s in steps}
    lanes = {l["id"]: l for l in p["bpf"]["lanes"]}
    outlines = {o["function_id"] for o in p["outlines"]}
    systems = {s["name"] for s in p["systems"]}
    results = []

    def add(group, check, problems, manual=False):
        status = "MANUAL" if manual else ("OK" if not problems else "NG")
        results.append({"group": group, "check": check, "status": status, "problems": problems})

    # --- Go/No-Go: Business Process Flow ---
    add("BPF", "Dokumen BPF ada dan punya langkah", [] if steps else ["BPF kosong"])
    add("BPF", "BPF ditandatangani sampai level DH", [], manual=True)
    add("BPF", "PIC tiap lane terdefinisi",
        [f"Lane {lid} belum punya PIC" for lid, l in lanes.items() if not l.get("pic")])
    add("BPF", "Proses manual dan sistem dibedakan (tiap langkah sistem punya Function ID)",
        [f"Langkah {s['id']} '{s['label']}' bertipe sistem tapi tanpa Function ID"
         for s in steps if s["kind"] == "system" and not s.get("function_id")])
    bad_flow = [f"Alur {a} -> {b} merujuk langkah yang tidak ada"
                for a, b, _ in p["bpf"]["flows"] if a not in step_ids or b not in step_ids]
    bad_lane = [f"Langkah {s['id']} memakai lane '{s['lane']}' yang tidak terdaftar"
                for s in steps if s["lane"] not in lanes]
    add("BPF", "Alur dan lane valid", bad_flow + bad_lane)

    # --- Go/No-Go: Function ---
    master_tables = [t for t in p["data"]["tables"] if t["kind"] == "master"]
    add("Function", "Semua master data punya maintenance screen",
        [f"Tabel master {t['name']} tidak dikelola oleh Screen mana pun"
         for t in master_tables
         if not any(fn_by_id.get(m, {}).get("type") == "Screen" for m in t.get("maintained_by", []))])
    add("Function", "Proses sistem di BPF punya Function Outline (dokumen UISS di fase DR)",
        [f"{s['function_id']} (langkah {s['id']}) belum punya outline"
         for s in steps if s.get("function_id") and s["function_id"] not in outlines])
    outline_by_id = {o["function_id"]: o for o in p["outlines"]}
    scr = [f for f in p["functions"] if f["type"] == "Screen"]
    no_img = [f for f in scr if "screen" not in outline_by_id.get(f["id"], {})]
    if scr and len(no_img) == len(scr):
        results.append({"group": "Function", "check": "Setiap Screen punya Screen Image (spesifikasi layar di Function Outline)",
                        "status": "BELUM", "problems": ["Screen Image belum dibuat (dikerjakan di Hari 2 dengan /screen-image)"]})
    else:
        add("Function", "Setiap Screen punya Screen Image (spesifikasi layar di Function Outline)",
            [f"{f['id']} {f['name']} belum punya spesifikasi layar (outlines[].screen)" for f in no_img])
    matrix = p["roles"]["matrix"]
    add("Function", "Approval Matrix dan Role Access Matrix didefinisikan",
        [f"{f['id']} belum ada di role access matrix"
         for f in p["functions"] if f["type"] in ("Screen", "Report") and f["id"] not in matrix])

    # --- Konsistensi antar dokumen ---
    add("Konsistensi", "Function ID di BPF ada di Function List",
        [f"Langkah {s['id']} merujuk {s['function_id']} yang tidak ada di Function List"
         for s in steps if s.get("function_id") and s["function_id"] not in fn_ids])
    used_in_bpf = {s.get("function_id") for s in steps}
    add("Konsistensi", "Setiap fungsi di Function List muncul di BPF",
        [f"{f['id']} {f['name']} tidak muncul di BPF"
         for f in p["functions"] if f["id"] not in used_in_bpf and f["type"] != "Screen"]
        + [f"{f['id']} {f['name']} tidak muncul di BPF (screen pendukung, cek apakah perlu)"
           for f in p["functions"] if f["id"] not in used_in_bpf and f["type"] == "Screen"
           and not any(f["id"] in t.get("maintained_by", []) for t in master_tables)])
    report_ids = {r["function_id"] for r in p["reports"]}
    add("Konsistensi", "Report List sama dengan fungsi bertipe Report",
        [f"{f['id']} bertipe Report tapi tidak ada di Report List"
         for f in p["functions"] if f["type"] == "Report" and f["id"] not in report_ids]
        + [f"Report List memuat {r} yang tidak ada di Function List" for r in report_ids - fn_ids])
    add("Konsistensi", "Interface List merujuk fungsi dan sistem yang ada",
        [f"{i['id']} merujuk fungsi {i['function_id']} yang tidak ada"
         for i in p["interfaces"] if i["function_id"] not in fn_ids]
        + [f"{i['id']} merujuk sistem '{i['related_system']}' yang tidak ada di System Relation"
           for i in p["interfaces"] if i["related_system"] not in systems])
    table_names = {t["name"] for t in p["data"]["tables"]}
    add("Konsistensi", "Relasi data merujuk tabel yang ada",
        [f"Relasi {a} - {b} merujuk tabel yang tidak ada"
         for a, b, _ in p["data"]["relations"] if a not in table_names or b not in table_names])
    return results


def to_markdown(p, results):
    lines = [f"# Go/No-Go Check (demo) - {p['project']['name']}", "",
             "| Grup | Item | Status | Catatan |", "|---|---|---|---|"]
    for r in results:
        note = "; ".join(r["problems"]) if r["problems"] else (
            "Perlu tanda tangan manusia" if r["status"] == "MANUAL" else "-")
        lines.append(f"| {r['group']} | {r['check']} | {r['status']} | {note} |")
    ng = sum(r["status"] == "NG" for r in results)
    lines += ["", f"**Ringkasan:** {len(results)} item, {ng} NG, {sum(r['status'] == 'BELUM' for r in results)} belum, "
              f"{sum(r['status'] == 'MANUAL' for r in results)} perlu cek manual."]
    return "\n".join(lines) + "\n"


def main():
    src = Path(sys.argv[1] if len(sys.argv) > 1 else "output/ur-pack.json")
    p = json.loads(src.read_text())
    results = run_checks(p)
    tag = src.stem.replace("ur-pack", "") if src.stem.startswith("ur-pack") else f"-{src.stem}"
    out_md = src.with_name(f"go-nogo-check{tag}.md")
    out_json = out_md.with_suffix(".json")
    out_md.write_text(to_markdown(p, results))
    out_json.write_text(json.dumps(results, ensure_ascii=False, indent=2))
    for r in results:
        print(f"[{r['status']:6}] {r['group']:11} {r['check']}")
        for prob in r["problems"]:
            print(f"           - {prob}")
    print(f"\nTulis: {out_md}")
    sys.exit(1 if any(r["status"] == "NG" for r in results) else 0)


if __name__ == "__main__":
    main()
