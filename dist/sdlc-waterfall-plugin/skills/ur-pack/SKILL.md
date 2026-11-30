---
name: ur-pack
description: Turn a BRD or requirement notes into a draft User Requirement (UR) pack in Waterfall-style format (BPF, Function List, Function Outline, Data, System Relation + Interface List, NFR, Report List, role matrix, clarification questions), check consistency like a Go/No-Go checklist, export to Excel, and optionally draw it on a Miro board. Use when the user asks for "UR pack", "dokumen UR", "Function List dari BRD", or "BPF ke Miro".
---

# UR Pack

Draf dokumen fase UR dari satu sumber (BRD atau catatan requirement). Hasilnya **draf**, bukan dokumen final: selalu direview IS dan user, lalu di-approve manusia (SH sampai DH).

## Langkah

1. **Baca sumber** yang diberikan user (misal `input/*.md`). Jangan mengarang fakta bisnis. Kalau informasi kurang, tulis sebagai pertanyaan di `questions`, jangan diisi tebakan.
2. **Tulis file JSON UR pack** (default `output/ur-pack.json`, atau nama lain yang diminta user) dengan struktur yang sama persis seperti contoh skema `contoh/example.json` (kasus lain; hanya contoh bentuk, jangan salin isinya). Aturan:
   - Function ID: `<KODE>-S01` (Screen), `<KODE>-B01` (Batch), `<KODE>-R01` (Report).
   - Setiap langkah BPF bertipe `system` wajib punya `function_id`. Langkah manual tidak.
   - Setiap tabel `master` wajib dikelola minimal satu Screen (`maintained_by`).
   - Setiap fungsi punya satu entri di `outlines`. Screen: daftar tombol/kolom. Batch: input, output, trigger. Report: kolom.
   - Setiap Interface merujuk `function_id` dan `related_system` yang ada di `systems`.
   - Pakai bahasa Indonesia yang singkat.
3. **Cek konsistensi**: `python3 scripts/check_ur_pack.py <file JSON>`. Kalau ada `NG`, perbaiki JSON lalu jalankan lagi sampai tidak ada `NG`. Jelaskan ke user apa yang diperbaiki.
4. **Buat Excel**: `python3 scripts/build_ur_xlsx.py <file JSON>` → `output/UR-Pack-<KODE>*.xlsx`.
5. **(Opsional) Miro**: `python3 scripts/build_miro_svg.py <file JSON>` → `output/miro-board*.svg`. Lalu dengan Miro MCP: buat board baru (minta konfirmasi user dulu), panggil `canvas_get_canvas_composer_skill` sesuai alurnya, kirim isi file SVG ke `canvas_create_from_svg`, cek `data-rendered-bounds`, lalu `board_show`.
6. **Ringkas ke user**: jumlah fungsi per tipe, hasil Go/No-Go, pertanyaan klarifikasi terbuka, dan dokumen UR yang belum dibuat (Data Migration, System Change Over, Code Design).

## Batasan

- Data rahasia (data produksi asli, dokumen bertanda tangan, nama sistem internal) tidak boleh dimasukkan tanpa izin pemilik data.
- Jangan menandai item `MANUAL` (tanda tangan) sebagai OK.
- Sistem yang dirancang hanya membaca data mesin; jangan merancang fungsi yang menulis ke PLC kecuali diminta eksplisit dan disetujui.
