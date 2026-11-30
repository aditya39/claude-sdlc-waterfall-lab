#!/usr/bin/env python3
"""Bangun Screen Image (wireframe HTML) untuk setiap fungsi Screen dari ur-pack.json.

Pakai:  python3 scripts/build_screens.py output/ur-pack.json [--png]
Hasil:  output/screens/<FUNCTION-ID>.html   (dibuka di browser, link antar layar jalan)
        output/screens/miro/<FUNCTION-ID>.html (versi Miro: link memakai nama layar)
        output/screens/<FUNCTION-ID>.png    (dengan --png, butuh Google Chrome)

Spesifikasi layar diambil dari outlines[].screen:
  layout: dashboard | list | form
  filters, kpis, cards, columns, rows, fields, buttons, links, list_title
"""
import html
import json
import subprocess
import sys
from pathlib import Path

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
E = html.escape

STATUS_COLOR = [("Running", "bg-emerald-100 text-emerald-800 border-emerald-300"),
                ("Stop", "bg-red-100 text-red-800 border-red-300"),
                ("Alarm", "bg-amber-100 text-amber-800 border-amber-300")]


def status_cls(text):
    for key, cls in STATUS_COLOR:
        if text.startswith(key):
            return cls
    return "bg-slate-100 text-slate-700 border-slate-300"


def href(target, miro):
    return target if miro else f"{target}.html"


def btn(label, spec, miro, primary=False):
    target = spec.get("links", {}).get(label)
    cls = ("bg-slate-900 text-white" if primary else "bg-white text-slate-800 border border-slate-300")
    base = f'class="inline-flex items-center rounded-md px-4 py-2 text-sm font-semibold {cls}"'
    if target:
        return f'<a href="{href(target, miro)}" {base}>{E(label)}</a>'
    return f'<span {base}>{E(label)}</span>'


def table(cols, rows):
    th = "".join(f'<th class="px-3 py-2 text-left font-semibold">{E(c)}</th>' for c in cols)
    body = ""
    for r in rows:
        tds = ""
        for c, v in zip(cols, r):
            if c in ("Status",):
                tds += f'<td class="px-3 py-2"><span class="rounded border px-2 py-0.5 text-xs {status_cls(v)}">{E(v)}</span></td>'
            else:
                tds += f'<td class="px-3 py-2">{E(v)}</td>'
        body += f'<tr class="border-t border-slate-200">{tds}</tr>'
    return (f'<table class="w-full text-sm"><thead class="bg-slate-100 text-slate-600">'
            f'<tr>{th}</tr></thead><tbody>{body}</tbody></table>')


def filters(spec):
    if not spec.get("filters"):
        return ""
    items = "".join(f'<div class="flex flex-col gap-1"><span class="text-xs text-slate-500">{E(f)}</span>'
                    f'<span class="h-9 w-48 rounded-md border border-slate-300 bg-white"></span></div>' for f in spec["filters"])
    return f'<div class="flex flex-wrap items-end gap-4 rounded-lg bg-white p-4 shadow-sm">{items}</div>'


def body_for(spec, miro):
    lay = spec["layout"]
    parts = [filters(spec)]
    if lay == "dashboard":
        kpis = "".join(f'<div class="rounded-lg bg-white p-4 shadow-sm"><div class="text-xs text-slate-500">{E(k)}</div>'
                       f'<div class="mt-1 text-3xl font-bold text-slate-900">{E(v)}</div></div>' for k, v in spec.get("kpis", []))
        parts.append(f'<div class="grid grid-cols-4 gap-4">{kpis}</div>')
        cards = "".join(f'<div class="rounded-lg border p-3 {status_cls(s)}"><div class="text-sm font-semibold">{E(n)}</div>'
                        f'<div class="text-xs">{E(s)}</div></div>' for n, s in spec.get("cards", []))
        parts.append(f'<div><div class="mb-2 text-sm font-semibold text-slate-700">Status mesin</div>'
                     f'<div class="grid grid-cols-6 gap-3">{cards}</div></div>')
        parts.append(f'<div class="rounded-lg bg-white p-4 shadow-sm"><div class="mb-2 text-sm font-semibold text-slate-700">Downtime aktif</div>'
                     f'{table(spec["columns"], spec["rows"])}</div>')
    elif lay == "list":
        parts.append(f'<div class="rounded-lg bg-white p-4 shadow-sm">{table(spec["columns"], spec["rows"])}</div>')
    elif lay == "form":
        left = ""
        if spec.get("columns"):
            left = (f'<div class="rounded-lg bg-white p-4 shadow-sm"><div class="mb-2 text-sm font-semibold text-slate-700">'
                    f'{E(spec.get("list_title", "Daftar"))}</div>{table(spec["columns"], spec["rows"])}</div>')
        fields = ""
        for label, kind, hint in spec.get("fields", []):
            if kind == "checkbox":
                ctl = f'<span class="inline-flex items-center gap-2 text-sm"><span class="h-4 w-4 rounded border border-slate-400"></span>{E(hint)}</span>'
            elif kind == "textarea":
                ctl = '<span class="block h-20 rounded-md border border-slate-300 bg-white"></span>'
            else:
                ctl = (f'<span class="flex h-9 items-center justify-between rounded-md border border-slate-300 bg-white px-3 text-sm text-slate-500">'
                       f'{E(hint)}{"<span>&#9662;</span>" if kind == "select" else ""}</span>')
            fields += f'<label class="flex flex-col gap-1"><span class="text-xs font-semibold text-slate-600">{E(label)}</span>{ctl}</label>'
        form = f'<div class="rounded-lg bg-white p-6 shadow-sm"><div class="grid gap-4">{fields}</div></div>'
        parts.append(f'<div class="grid grid-cols-2 gap-6">{left}{form}</div>' if left else form)
    return "\n".join(p for p in parts if p)


def page(p, outline, fn, screens, miro):
    spec = outline["screen"]
    code = p["project"]["code"]
    nav = ""
    for s in screens:
        active = "bg-slate-800 text-white" if s["id"] == fn["id"] else "text-slate-300"
        nav += (f'<a href="{href(s["id"], miro)}" class="block rounded-md px-3 py-2 text-sm {active}">'
                f'<span class="block text-xs opacity-70">{E(s["id"])}</span>{E(s["name"])}</a>')
    buttons = " ".join(btn(b, spec, miro, primary=i == 0) for i, b in enumerate(spec.get("buttons", [])))
    return f"""<!doctype html><html lang="id"><head><meta charset="utf-8">
<meta name="screen:name" content="{E(fn['id'])}"><meta name="device" content="desktop">
<title>{E(fn['id'])} {E(fn['name'])}</title>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans:wght@400;600;700&display=swap" rel="stylesheet">
<script src="https://cdn.tailwindcss.com"></script>
<style>body{{font-family:'Noto Sans',sans-serif}}</style></head>
<body class="w-[1440px] min-h-[900px] bg-slate-50 text-slate-800">
<div class="flex min-h-[900px]">
<aside class="w-64 shrink-0 bg-slate-900 p-4">
<div class="mb-6 px-3 text-white"><div class="text-lg font-bold">{E(code)}</div><div class="text-xs text-slate-400">{E(p['project']['name'])}</div></div>
<nav class="flex flex-col gap-1">{nav}</nav></aside>
<main class="flex flex-1 flex-col gap-5 p-8">
<div class="flex items-start justify-between">
<div><div class="text-xs font-semibold uppercase tracking-wide text-slate-500">{E(fn['id'])} · {E(fn['type'])} · Pengguna: {E(fn['actor'])}</div>
<h1 class="mt-1 text-2xl font-bold text-slate-900">{E(fn['name'])}</h1>
<p class="mt-1 text-sm text-slate-600">{E(outline['objective'])}</p></div>
<div class="flex gap-2">{buttons}</div></div>
{body_for(spec, miro)}
<div class="mt-auto rounded-md border border-dashed border-amber-400 bg-amber-50 px-4 py-2 text-xs text-amber-800">
Screen Image fase UR (draf kasar, data fiktif). Layout detail, validasi, dan pesan error ditetapkan di UISS fase DR.</div>
</main></div></body></html>"""


def main():
    src = Path(sys.argv[1] if len(sys.argv) > 1 else "output/ur-pack.json")
    p = json.loads(src.read_text())
    fn = {f["id"]: f for f in p["functions"]}
    screens = [f for f in p["functions"] if f["type"] == "Screen"]
    out = src.parent / "screens"
    (out / "miro").mkdir(parents=True, exist_ok=True)
    made, missing = [], []
    for o in p["outlines"]:
        f = fn.get(o["function_id"])
        if not f or f["type"] != "Screen":
            continue
        if "screen" not in o:
            missing.append(f["id"]); continue
        (out / f"{f['id']}.html").write_text(page(p, o, f, screens, miro=False))
        (out / "miro" / f"{f['id']}.html").write_text(page(p, o, f, screens, miro=True))
        made.append(f["id"])
    print(f"Screen Image: {', '.join(made)}")
    if missing:
        print(f"Belum punya spesifikasi layar: {', '.join(missing)}")
    if "--png" in sys.argv and Path(CHROME).exists():
        for fid in made:
            subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--window-size=1440,900",
                            "--virtual-time-budget=4000", f"--screenshot={out / (fid + '.png')}",
                            (out / f"{fid}.html").resolve().as_uri()], check=True, capture_output=True, timeout=90)
        print(f"PNG: {out}/*.png")


if __name__ == "__main__":
    main()
