---
name: screen-image
description: Add Screen Image (rough screen layout) to every Screen function in a UR pack JSON, render clickable HTML wireframes and PNGs, put them into the UR Excel, and optionally onto a Miro board as images. Use for "Screen Image", "Function Outline layar", "wireframe dari Function List", or "UI ke Miro".
---

# Screen Image (Function Outline bagian 3 dan 4)

Fase UR di SDLC Waterfall meminta setiap Screen punya **Screen Image** (gambar kasar layar dari sudut pandang user) dan **Screen Functionality** (daftar tombol). Detail UI final tetap di UISS fase DR.

## Langkah
1. Baca file UR pack JSON yang ditunjuk user. Untuk setiap fungsi bertipe `Screen`, isi `outlines[].screen`:
   - `layout`: `dashboard`, `list`, atau `form`
   - `filters`, `columns`, `rows` (2-3 baris data fiktif yang realistis), `fields` (`[label, select|text|number|date|textarea|checkbox, hint]`), `buttons`, `links` (tombol ke Function ID lain), `kpis`/`cards` untuk dashboard.
   - Tombol harus konsisten dengan `items` di outline. Jangan menambah fitur yang tidak ada di BRD.
2. Jalankan `python3 scripts/check_ur_pack.py <file>` sampai item "Setiap Screen punya Screen Image" OK.
3. Jalankan `python3 scripts/build_screens.py <file> --png`, lalu `python3 scripts/build_ur_xlsx.py <file>` (sheet `03 Screen Image`).
4. (Opsional, Miro) Minta konfirmasi user dulu. Buat frame "03 Screen Image" di board, lalu unggah setiap `output/screens/<ID>.png` dengan `image_get_upload_url` (PUT file PNG) dan `image_create`, tersusun grid 3 kolom. Prototype interaktif Miro (prototyping container) tidak tersedia di semua paket; kalau ditolak, cukup pakai gambar.
5. Ringkas: layar yang dibuat, tombol per layar, dan apa yang masih harus diputuskan di UISS (validasi, pesan error).
