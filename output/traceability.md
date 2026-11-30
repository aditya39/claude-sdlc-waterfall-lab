# Traceability Machine Downtime Monitoring (DEMO FIKTIF)

| Function ID | Nama | Tipe | Langkah BPF | Outline | Screen Image | Tabel | Interface | FP | Task PU | IFT | BCT | Status | Celah |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MDM-S01 | Dashboard OEE per Line | Screen | 1.4 | Ya | Ya | - | IF-02 | 7.2 | 3 | 10 | BCT-01, BCT-02, BCT-03 | OK | - |
| MDM-S02 | Master Mesin dan Line | Screen | 1.2 | Ya | Ya | m_line, m_machine | - | 6.8 | 3 | 10 | BCT-01, BCT-02, BCT-03 | OK | - |
| MDM-S03 | Input Alasan Downtime | Screen | 3.2 | Ya | Ya | t_downtime_event, t_repair_ticket | - | 5.8 | 3 | 11 | BCT-01, BCT-02 | OK | - |
| MDM-S04 | Rencana Produksi per Shift | Screen | 1.3 | Ya | Ya | t_production_plan | - | 5.2 | 3 | 12 | BCT-01, BCT-02, BCT-03 | OK | - |
| MDM-S05 | Tiket Perbaikan | Screen | 4.1 | Ya | Ya | t_repair_ticket | - | 6.2 | 3 | 9 | BCT-01 | OK | - |
| MDM-S06 | Master Alasan Downtime | Screen | - | Ya | Ya | m_downtime_reason | - | 6.2 | 3 | 10 | - | OK | - |
| MDM-B01 | Ambil Data Mesin OPC UA | Batch | 2.1 | Ya | - | t_machine_status | IF-01 | 6.0 | 3 | 7 | BCT-01, BCT-02, BCT-03 | OK | - |
| MDM-B02 | Notifikasi Downtime | Batch | 2.3 | Ya | - | t_downtime_event | IF-03 | 5.5 | 3 | 7 | BCT-01, BCT-02 | OK | - |
| MDM-B03 | Hitung OEE per Shift | Batch | 2.4 | Ya | - | t_oee_shift | - | 6.0 | 3 | 7 | BCT-01, BCT-02, BCT-03 | OK | - |
| MDM-B04 | Kirim Rekap Downtime ke ERP | Batch | 2.5 | Ya | - | - | IF-04 | 5.0 | 3 | 5 | BCT-01, BCT-02, BCT-03 | OK | - |
| MDM-R01 | Laporan Downtime Harian | Report | 1.5 | Ya | - | - | - | 5.3 | 3 | 6 | BCT-01, BCT-02, BCT-03 | OK | - |

## Go/No-Go per fase

| Fase | Item | Status | Keterangan |
|---|---|---|---|
| UR | Go/No-Go dokumen UR | OK | 13 OK, 0 NG, 1 manual |
| DR/PU | Setiap fungsi punya task DR dan PU | OK | 11/11 fungsi |
| ST | Jumlah IFT memenuhi target FP | OK | 11/11 fungsi |
| ST | Setiap jalur BPF punya BCT | OK | 3 skenario |
| UT/TR | Sign-off user dan approval SH sampai DH | BELUM | Selalu manual: diisi setelah UT dijalankan |
