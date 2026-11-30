#!/usr/bin/env python3
"""Ubah ur-pack.json menjadi dokumen SVG Canvas Composer untuk Miro MCP.

Pakai:  python3 scripts/build_miro_svg.py output/ur-pack.json
Hasil:  output/miro-board.svg  (kirim isinya ke tool canvas_create_from_svg)
"""
import json
import sys
from pathlib import Path
from xml.sax.saxutils import escape


def esc(s):
    return escape(str(s), {'"': "&quot;"})


def nid(step_id):
    return "n" + step_id.replace(".", "_")


def bpf_mermaid(p):
    fn = {f["id"]: f for f in p["functions"]}
    out = ["flowchart LR",
           "    classDef sys fill:#FFE86D,stroke:#CBB333,color:#574900",
           "    classDef man fill:#DDDDD8,stroke:#A8A8A0,color:#434339",
           "    classDef dec fill:#9CE6FF,stroke:#4FB1D3,color:#1C4657",
           "    classDef term fill:#B3E65F,stroke:#84AC43,color:#2F440B"]
    for lane in p["bpf"]["lanes"]:
        out.append(f'    subgraph {lane["id"]} ["{lane["name"]} (PIC: {lane["pic"]})"]')
        for s in [s for s in p["bpf"]["steps"] if s["lane"] == lane["id"]]:
            label = f'[{s["timing"]}] {s["label"]}'
            if s["kind"] == "system":
                label = f'{s["function_id"]}<br/>{label}'
                out.append(f'        {nid(s["id"])}["{label}"]:::sys')
            elif s["kind"] == "manual":
                out.append(f'        {nid(s["id"])}["Manual<br/>{label}"]:::man')
            elif s["kind"] == "decision":
                out.append(f'        {nid(s["id"])}{{{{"{s["label"]}"}}}}:::dec')
            else:
                out.append(f'        {nid(s["id"])}(["{s["label"]}"]):::term')
        out.append("    end")
    for a, b, lbl in p["bpf"]["flows"]:
        out.append(f"    {nid(a)} -->|{lbl}| {nid(b)}" if lbl else f"    {nid(a)} --> {nid(b)}")
    return "\n".join(out)


def sysrel_mermaid(p):
    ids = {s["name"]: f"s{i}" for i, s in enumerate(p["systems"])}
    out = ["flowchart LR",
           "    classDef new fill:#FFE86D,stroke:#CBB333,color:#574900",
           "    classDef local fill:#DDDDD8,stroke:#A8A8A0,color:#434339",
           "    classDef global fill:#A0C4FB,stroke:#6A8BBF,color:#14315E"]
    for s in p["systems"]:
        cls = {"New": "new", "Local": "local", "Global": "global"}[s["scope"]]
        out.append(f'    {ids[s["name"]]}["<b>{s["name"]}</b><br/>{s["scope"]}"]:::{cls}')
    target = ids[next(s["name"] for s in p["systems"] if s["scope"] == "New")]
    for i in p["interfaces"]:
        other = ids[i["related_system"]]
        lbl = f'{i["id"]} {i["name"]} ({i["frequency"]})'
        out.append(f"    {other} -->|{lbl}| {target}" if i["direction"] == "IN" else f"    {target} -->|{lbl}| {other}")
    return "\n".join(out)


def erd_mermaid(p):
    out = ["erDiagram"]
    for t in p["data"]["tables"]:
        out.append(f'    {t["name"]} {{')
        for c in t["columns"]:
            parts = c.split()
            key = f" {parts[1]}" if len(parts) > 1 else ""
            out.append(f"        string {parts[0]}{key}")
        out.append("    }")
    for a, b, lbl in p["data"]["relations"]:
        out.append(f'    {a} ||--o{{ {b} : "{lbl}"')
    return "\n".join(out)


def html_table(headers, rows, select_cols=None):
    select_cols = select_cols or {}
    th = "".join(
        f'<th data-type="select" data-options="{esc(select_cols[h])}">{esc(h)}</th>' if h in select_cols
        else (f'<th data-role="title">{esc(h)}</th>' if i == 0 else f"<th>{esc(h)}</th>")
        for i, h in enumerate(headers))
    body = "".join("<tr>" + "".join(f"<td>{esc(v)}</td>" for v in r) + "</tr>" for r in rows)
    return f"<table><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table>"


def frame(fid, x, y, w, h, title, desc, inner):
    return (f'<g id="{fid}" transform="translate({x},{y})" data-frame="{esc(title)}">\n'
            f'<rect data-type="frame" x="0" y="0" width="{w}" height="{h}" fill="#ffffff" data-title="{esc(title)}" />\n'
            f'<textArea id="{fid}_d" x="64" y="64" width="{w - 128}" font-family="noto_sans" font-size="33" fill="#595959">{desc}</textArea>\n'
            f"{inner}\n</g>")


def build(p, checks):
    parts = []
    pr = p["project"]
    parts.append(f'<text id="ttl" x="0" y="80" font-family="noto_sans" font-size="67" font-weight="bold" fill="#1a1a1a">UR Pack: {esc(pr["name"])}</text>')
    parts.append(f'<textArea id="sub" x="0" y="140" width="4000" font-family="noto_sans" font-size="33" fill="#595959">Fase {esc(pr["phase"])} | Block {esc(pr["block"])} | Versi {esc(pr["version"])} | Approval: {esc(" sampai ".join(pr["approval_chain"]))}. Semua data fiktif.</textArea>')

    # Baris 1: BPF
    parts.append(frame("f01", 0, 300, 4400, 2400, "01 Business Process Flow",
                       "<b>BPF swimlane.</b> Kuning = proses sistem dengan Function ID, abu = manual, biru = keputusan. [D-1]/[D] = timing.",
                       f'<foreignObject id="bpf" x="64" y="200" width="1600" height="900" data-type="diagram" data-title="BPF {esc(pr["code"])}">\n{esc(bpf_mermaid(p))}\n</foreignObject>'))

    # Baris 2: Function List + Report List | System Relation
    y2 = 3020
    fl_rows = [[f["id"], f["name"], f["type"], f["actor"], f["summary"]] for f in p["functions"]]
    rl_rows = [[r["function_id"], r["name"], r["format"], r["user"], r["frequency"]] for r in p["reports"]]
    parts.append(frame("f02", 0, y2, 2600, 1700, "02 Function List dan 09 Report List",
                       "<b>Function List.</b> Satu baris = satu Function ID. Report List diambil dari fungsi bertipe Report.",
                       f'<foreignObject id="fl" x="64" y="200" width="2400" height="800" data-type="table" data-title="Function List">'
                       f'{html_table(["Function ID", "Nama Fungsi", "Tipe", "Pengguna", "Ringkasan"], fl_rows, {"Tipe": "Screen:blue, Batch:violet, Report:orange"})}</foreignObject>\n'
                       f'<foreignObject id="rl" x="64" y="1200" width="2400" height="300" data-type="table" data-title="Report List">'
                       f'{html_table(["Function ID", "Nama Laporan", "Format", "Pengguna", "Frekuensi"], rl_rows)}</foreignObject>'))
    parts.append(frame("f05", 2920, y2, 2900, 1700, "05 System Relation",
                       "<b>System Relation.</b> Kuning = sistem baru, abu = Local, biru = Global. Label panah = Interface ID.",
                       f'<foreignObject id="sr" x="64" y="200" width="1600" height="900" data-type="diagram" data-title="System Relation">\n{esc(sysrel_mermaid(p))}\n</foreignObject>'))

    # Baris 3: Data (ERD) | Interface List
    y3 = 5040
    parts.append(frame("f04", 0, y3, 2600, 2200, "04 Data",
                       "<b>Data.</b> Tabel master (m_) dan transaksi (t_) beserta relasinya.",
                       f'<foreignObject id="erd" x="64" y="200" width="1600" height="900" data-type="diagram" data-title="ERD">\n{esc(erd_mermaid(p))}\n</foreignObject>'))
    if_rows = [[i["id"], i["name"], i["related_system"], i["direction"], i["type"], i["frequency"], i["timing"], i["tool"], i["function_id"]]
               for i in p["interfaces"]]
    parts.append(frame("f05b", 2920, y3, 2900, 1100, "05 Interface List",
                       "<b>Interface List.</b> Format kolom mengikuti template Interface List (IN/OUT, type, timing, tool).",
                       f'<foreignObject id="ifl" x="64" y="200" width="2700" height="600" data-type="table" data-title="Interface List">'
                       f'{html_table(["Interface ID", "Nama", "Related System", "IN/OUT", "Interface Type", "Frekuensi", "Timing", "Scheduler/Tool", "Function ID"], if_rows, {"IN/OUT": "IN:cyan, OUT:light_orange"})}</foreignObject>'))

    # Baris 4: Klarifikasi | Go/No-Go
    y4 = 7560
    stickies = []
    for k, q in enumerate(p["questions"]):
        x = 64 + (k % 3) * 400
        y = 200 + (k // 3) * 280 + (k % 2) * 10
        stickies.append(f'<rect id="q{k}" data-type="sticky" x="{x}" y="{y}" width="350" height="228" data-color="light_yellow" data-content="{esc(q["id"] + ": " + q["question"])}" />')
    stickies.append('<rect id="qa" data-type="sticky-stack" x="1300" y="200" width="245" height="193" data-title="Jawaban user" data-color="light_green" data-shape="rectangle" data-content="" />')
    parts.append(frame("f99", 0, y4, 2600, 1100, "Klarifikasi untuk User",
                       "<b>Pertanyaan terbuka.</b> Dibahas dengan user sebelum UR di-approve. Tempel jawaban dengan sticky hijau.",
                       "\n".join(stickies)))
    gn_rows = [[c["check"], c["group"], c["status"], "; ".join(c["problems"]) or "-"] for c in checks]
    parts.append(frame("f98", 2920, y4, 2900, 1100, "Go/No-Go Check (otomatis)",
                       "<b>Go/No-Go.</b> Hasil cek konsistensi otomatis. MANUAL = tetap perlu tanda tangan manusia.",
                       f'<foreignObject id="gng" x="64" y="200" width="2700" height="700" data-type="table" data-title="Go/No-Go Check">'
                       f'{html_table(["Item", "Grup", "Status", "Catatan"], gn_rows, {"Status": "OK:green, NG:red, MANUAL:yellow, BELUM:light_orange"})}</foreignObject>'))
    return "<svg>\n" + "\n\n".join(parts) + "\n</svg>\n"


def main():
    sys.path.insert(0, str(Path(__file__).parent))
    from check_ur_pack import run_checks

    src = Path(sys.argv[1] if len(sys.argv) > 1 else "output/ur-pack.json")
    p = json.loads(src.read_text())
    out = src.with_name("miro-board" + src.stem.replace("ur-pack", "") + ".svg")
    out.write_text(build(p, run_checks(p)))
    print(f"Tulis: {out} ({out.stat().st_size} byte)")


if __name__ == "__main__":
    main()
