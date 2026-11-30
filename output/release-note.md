# Release Note (draf) - MDM versi 1.0

> Draf contoh solusi Hari 5. Data fiktif. Semua item bertanda **[?]** perlu dikonfirmasi.

## Fungsi yang dirilis
| Function ID | Nama | Tipe |
|---|---|---|
| MDM-S01 | Dashboard OEE per Line | Screen |
| MDM-S02 | Master Mesin dan Line | Screen |
| MDM-S03 | Input Alasan Downtime | Screen |
| MDM-S04 | Rencana Produksi per Shift | Screen |
| MDM-S05 | Tiket Perbaikan | Screen |
| MDM-S06 | Master Alasan Downtime | Screen |
| MDM-B01 | Ambil Data Mesin OPC UA | Batch |
| MDM-B02 | Notifikasi Downtime | Batch |
| MDM-B03 | Hitung OEE per Shift | Batch |
| MDM-B04 | Kirim Rekap Downtime ke ERP | Batch |
| MDM-R01 | Laporan Downtime Harian | Report |

## Interface
- IF-01 Status Mesin (IN, OPC UA, setiap 5 detik, hanya baca)
- IF-02 Login SSO (IN, API)
- IF-03 Notifikasi Downtime (OUT, API)
- IF-04 Rekap Downtime Harian ke ERP (OUT, file CSV, 23:00) **[?] format dan folder interface (Q5)**

## Change over
1. Checksheet kertas tetap dipakai paralel selama Trial (TR) **[?] berapa hari**.
2. Master mesin, line, dan alasan downtime diisi sebelum go-live.
3. Data checksheet lama **[?] dimigrasi atau tidak (Q4)**.

## Rollback
- Jika MDM tidak stabil: kembali ke checksheet kertas; batch B04 dihentikan agar ERP tidak menerima data ganda.
- Data yang sudah tercatat di MDM diekspor ke Excel sebelum rollback.

## Menunggu tanda tangan
- [ ] Hasil User Test (user)
- [ ] Approval rilis: SH, DpH, DH
