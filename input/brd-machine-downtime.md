# BRD (ringkas) - Machine Downtime Monitoring (MDM)

> DATA FIKTIF untuk demo training. Bukan proyek, sistem, atau data perusahaan mana pun.

## 1. Latar belakang
Di Line Assembly A (fiktif) ada sekitar 50 mesin. Saat ini downtime mesin dicatat manual oleh
Team Leader di kertas checksheet, lalu direkap Group Leader di Excel keesokan harinya.
Akibatnya:
- Downtime baru diketahui terlambat (rata-rata 15-20 menit setelah mesin berhenti).
- Alasan downtime sering tidak diisi atau tidak seragam.
- OEE per shift dihitung manual, butuh sekitar 2 jam per hari.

## 2. Tujuan
1. Status mesin terlihat real-time di dashboard.
2. Team Leader mendapat notifikasi otomatis saat mesin berhenti lebih dari 5 menit.
3. Alasan downtime diisi dengan kategori standar 4M (Man, Machine, Method, Material).
4. OEE per shift dihitung otomatis dan laporan harian bisa diunduh dalam Excel.
5. Rekap downtime harian dikirim ke ERP untuk perhitungan biaya.

## 3. Pengguna
| Peran | Kebutuhan |
|---|---|
| Group Leader (GL) | Mengatur master mesin dan rencana produksi, memantau dashboard OEE, mengunduh laporan |
| Team Leader (TL) | Menerima notifikasi, mengecek mesin di genba, mengisi alasan downtime |
| Maintenance | Menerima dan menutup tiket perbaikan |
| Section Head (SH) | Melihat dashboard dan laporan |
| Admin IT | Mengelola master alasan downtime dan hak akses |

## 4. Proses yang diinginkan (garis besar)
- H-1 (D-1): GL memperbarui master mesin (target cycle time) dan rencana produksi per shift.
- Hari H (D): sistem membaca status mesin dari OPC UA Server setiap 5 detik (lewat Node-RED).
  Jika mesin berhenti lebih dari 5 menit, sistem mengirim notifikasi ke TL.
  TL mengecek ke genba, lalu mengisi alasan downtime. Jika perlu perbaikan, TL membuat tiket
  untuk Maintenance. Maintenance menutup tiket setelah selesai.
- Akhir shift: sistem menghitung OEE per shift. GL me-review dashboard dan mengunduh laporan.
- Pukul 23:00: sistem mengirim rekap downtime harian ke ERP (file CSV).

## 5. Kebutuhan non-fungsional
- Dashboard tampil kurang dari 3 detik.
- Keterlambatan data mesin ke dashboard maksimal 10 detik.
- Sistem berjalan 24 jam (3 shift).
- Data disimpan 2 tahun.
- Login memakai SSO perusahaan; hak akses per peran.

## 6. Di luar cakupan
- Kontrol mesin (sistem hanya membaca data, tidak menulis ke PLC).
- Aplikasi mobile native.
