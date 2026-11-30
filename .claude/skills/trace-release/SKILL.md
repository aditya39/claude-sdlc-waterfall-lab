---
name: trace-release
description: Build a cross-phase traceability matrix (Function ID to BPF, outline, Screen Image, tables, interfaces, PU tasks, IFT, BCT) and a per-phase Go/No-Go summary, then draft release notes and a go-live checklist for TR/IP. Use for "traceability", "Go/No-Go per fase", "release note", "checklist go-live".
---

# Traceability dan rilis (TR/IP)

## Langkah
1. Jalankan berurutan: `check_ur_pack.py`, `build_pu_plan.py`, `build_test_pack.py`, lalu `python3 scripts/build_trace.py <file>`.
2. Baca `output/traceability.md`. Untuk setiap baris NG atau BELUM, jelaskan celahnya dan langkah yang perlu diambil di fase mana.
3. Jika user meminta, susun `output/release-note.md`: ringkasan fungsi yang dirilis (Function ID), perubahan data atau interface, langkah migrasi dan change over, rencana rollback, serta daftar yang masih menunggu tanda tangan.
4. Ingatkan: item "Sign-off user dan approval SH sampai DH" selalu manual. Jangan menandainya OK.
