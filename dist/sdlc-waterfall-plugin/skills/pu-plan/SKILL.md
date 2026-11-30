---
name: pu-plan
description: Turn an approved UR pack into a DR/PU plan - rough Function Point and Man-Month estimate per Function ID, ordered backlog (UISS, coding, unit test) with dependencies, CSV for Notion, then pick one Function ID and implement it with Plan Mode. Use for "estimasi FP", "backlog dari Function List", "rencana PU".
---

# Rencana DR/PU dari UR pack

## Langkah
1. Pastikan UR pack lolos `python3 scripts/check_ur_pack.py <file>` (tidak ada NG).
2. Jalankan `python3 scripts/build_pu_plan.py <file>`. Hasil: `PU-Plan-<KODE>.xlsx`, `backlog-<KODE>.csv`, `pu-plan.json`.
3. Jelaskan ke user: FP di sini perkiraan kasar untuk latihan; MM = FP / productivity. Tanyakan angka productivity standar mereka, lalu simpan di `estimation.productivity` pada JSON dan jalankan ulang.
4. Review urutan backlog: master data dulu, batch input, lalu layar transaksi dan laporan. Usulkan perubahan jika dependensi kurang tepat.
5. Jika user meminta implementasi satu fungsi: masuk Plan Mode, buat rencana dari Function Outline + Screen Image fungsi itu, tunggu persetujuan, baru tulis kode dan unit test. Sebut Function ID di nama file atau komentar agar bisa dilacak.
