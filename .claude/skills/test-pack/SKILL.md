---
name: test-pack
description: Generate a test pack from UR documents for Waterfall ST/UT - IFT cases per Function ID (screens, batch, report, role access), BCT scenarios from every BPF path, N-BCT from NFR, User Test scenarios - and compare test counts with FP-based targets. Use for "test case dari UR", "IFT BCT", "skenario UT", "target jumlah test".
---

# Test pack (ST dan UT)

## Langkah
1. Jalankan `python3 scripts/build_pu_plan.py <file>` (perlu FP) lalu `python3 scripts/build_test_pack.py <file>`.
2. Buka sheet `Target vs Aktual`. Untuk setiap fungsi NG (aktual di bawah target), tambahkan kasus uji yang bermakna (batas data, error interface, data ganda, hak akses), bukan sekadar menambah jumlah. Simpan tambahan ke `output/ift-extra.csv` (kolom `function_id,kind,step,expected`; aturan yang belum ditetapkan ditulis "menunggu jawaban Qn"), lalu jalankan ulang `build_test_pack.py` sampai `Target vs Aktual` OK, dan jelaskan alasannya di `output/ift-extra.md`.
3. Review BCT: setiap jalur BPF (cabang keputusan) harus punya satu skenario. Tandai jalur yang tidak masuk akal secara bisnis.
4. Untuk prototype atau sistem yang bisa dibuka di browser, jalankan IFT terpilih secara agentic (Claude in Chrome atau Playwright) dan catat hasil aktual serta defect (Test ID, langkah, hasil, screenshot).
5. User Test tetap dijalankan dan ditandatangani user. Claude hanya menyiapkan skenario dan merekap hasil.
