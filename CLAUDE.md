# Lab SDLC Waterfall dengan Claude Code (data fiktif)

Repo latihan: Claude Code membantu menyusun dokumen setiap fase SDLC Waterfall untuk kasus fiktif
Machine Downtime Monitoring (MDM).

## Konteks SDLC
- Fase: UR → DR → PU → ST → UT → TR → IP.
- Deliverable UR: 01 Business Operation (BPF), 02 Function List, 03 Functional Requirement (Function Outline + Screen Image), 04 Data, 05 System Relation, 06 Data Migration, 06 System Change Over, 07 System Requirement, 08 Code Design, 09 Report List.
- Approval dilakukan manusia: Section Head sampai Division Head. AI hanya membuat draf.

## Konvensi
- Function ID: `<KODE>-S##` Screen, `<KODE>-B##` Batch, `<KODE>-R##` Report.
- Tabel: `m_` master, `t_` transaksi.
- Setiap master data wajib punya maintenance screen (aturan Go/No-Go).
- Sumber kebenaran: `output/ur-pack.json`. Semua dokumen lain dibuat dari file ini lewat `scripts/`.
- Bahasa dokumen: Indonesia, singkat.
- Item yang butuh tanda tangan selalu MANUAL; jangan ditandai OK.

## Perintah
- Cek Go/No-Go: `python3 scripts/check_ur_pack.py output/ur-pack.json`
- Excel UR: `python3 scripts/build_ur_xlsx.py output/ur-pack.json`
- Screen Image: `python3 scripts/build_screens.py output/ur-pack.json --png`
- SVG Miro: `python3 scripts/build_miro_svg.py output/ur-pack.json`
- Rencana PU: `python3 scripts/build_pu_plan.py output/ur-pack.json`
- Test pack: `python3 scripts/build_test_pack.py output/ur-pack.json`
- Traceability: `python3 scripts/build_trace.py output/ur-pack.json`

## Keamanan
- Semua data di repo ini fiktif. Jangan memasukkan data, dokumen, atau nama sistem internal perusahaan.
- Sistem yang dirancang hanya membaca data mesin; jangan merancang fungsi yang menulis ke PLC.
