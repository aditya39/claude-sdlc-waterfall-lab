# Lab SDLC Waterfall dengan Claude Code

Latihan 5 hari: setiap hari membuat **satu Skill Claude Code** yang menghasilkan dokumen untuk satu fase
SDLC Waterfall (UR, DR, PU, ST, UT, TR, IP), dari satu BRD fiktif *Machine Downtime Monitoring* (MDM).

> **Semua data fiktif.** Format dokumen meniru struktur umum SDLC Waterfall, bukan template resmi perusahaan mana pun.
> Jangan memasukkan data atau dokumen perusahaan ke repo ini.

Panduan langkah demi langkah: [`docs/Buku Panduan Peserta - Jalur SDLC Waterfall.pdf`](docs/).

## Mulai

```bash
git clone https://github.com/aditya39/claude-sdlc-waterfall-lab.git
cd claude-sdlc-waterfall-lab
python3 -m pip install --user -r requirements.txt
claude
```

Butuh: Python 3.10+, Claude Code, dan (opsional) Google Chrome untuk membuat PNG Screen Image.

## Branch per hari

| Branch | Fase | Skill | Isi solusi |
|---|---|---|---|
| `main` | - | - | Starter: BRD, CLAUDE.md, scripts, contoh skema |
| `solusi/hari-1-ur` | UR | `/ur-pack` | `ur-pack.json`, Excel UR, Go/No-Go, SVG Miro |
| `solusi/hari-2-screen-image` | UR → DR | `/screen-image` | Screen Image HTML/PNG, sheet `03 Screen Image` |
| `solusi/hari-3-pu-plan` | DR → PU | `/pu-plan` | Estimasi FP/MM, backlog CSV, prototype `MDM-S06` |
| `solusi/hari-4-test-pack` | ST → UT | `/test-pack` | IFT, BCT, N-BCT, UT, kasus tambahan, target terpenuhi |
| `solusi/hari-5-trace-release` | TR / IP | `/trace-release` | Traceability, Go/No-Go per fase, release note, plugin |

Branch solusi bersifat kumulatif: `hari-3` berisi solusi hari 1 sampai 3.

Ambil satu bagian saja dari solusi, misalnya Skill hari 2:

```bash
git checkout origin/solusi/hari-2-screen-image -- .claude/skills/screen-image
```

## Alur data

```
input/brd-machine-downtime.md
        │  /ur-pack
        ▼
output/ur-pack.json ──► Go/No-Go check ──► Excel UR (12 sheet) ──► Miro (BPF, System Relation, ERD)
        │  /screen-image ──► output/screens/*.html|png
        │  /pu-plan      ──► PU-Plan (FP, MM, backlog)
        │  /test-pack    ──► Test-Pack (IFT, BCT, N-BCT, UT)
        └  /trace-release ─► Traceability + Go/No-Go per fase
```

## Latihan cepat: Go/No-Go

```bash
python3 scripts/check_ur_pack.py contoh/ur-pack-v0.json
```

Draf ini sengaja punya satu kesalahan: tabel master `m_downtime_reason` tidak punya maintenance screen.

## Batasan

- Rumus Function Point, Man-Month, dan target jumlah test hanyalah **contoh untuk latihan**.
- Approval (User Test, SH sampai DH) selalu dilakukan manusia.
