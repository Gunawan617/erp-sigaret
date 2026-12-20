# Sigaret ERP v2.0 (ERPNext v15 Custom App)

Custom app **ERPNext v15 / Frappe v15** untuk operasional **menyeluruh (end-to-end)** pabrik rokok sigaret (**SKT / SKM / SPM**).

## 7 Modul Utama

1. **Sigaret Core** — `Sigaret Settings`, `Tarif Cukai`, `Master Merek Sigaret`, Workspace `Sigaret ERP`.
2. **Sigaret Bahan Baku** — `Penerimaan Tembakau`, `Aging Tembakau` (umur simpan & susut curing), `Racikan Blending`.
3. **Sigaret Produksi** — `Produksi Harian` (auto-mutasi pita cukai, opsional auto `Stock Entry` Manufacture, rollback `on_cancel`), `Rework Reject` (*cut filler*), `Inspeksi QC Sigaret`.
4. **Sigaret Cukai (Bea Cukai)** — `Stok Pita Cukai`, `Pemesanan Pita Cukai CK1`, `Mutasi Pita Cukai`, `Laporan Produksi CK4C` (export CSV ExSIS/CEISA), `Dokumen Cukai CK5`, `Pengembalian Pita CK2 CK3`, `Berita Acara Pemusnahan`, `Penundaan Cukai`, `Kuota Produksi Golongan`.
5. **Sigaret Payroll** — `Tarif Borongan`, `Log Kerja Borongan`, `Regu Borongan` & `Log Kerja Regu Borongan` (pembagian upah otomatis sesuai bobot anggota), `Rekap Upah Borongan` (push & rollback HRMS `Additional Salary`).
6. **Sigaret Maintenance (SKM)** — `Mesin Produksi`, `Log Downtime Mesin` (OEE/Availability %), `Work Order Perawatan`.
7. **Sigaret Distribusi** — `Muatan Canvas`, `Nota Penjualan Canvas` (tunai/tempo/konsinyasi), `Retur Tukar Guling`.

## 10 Script Reports
- `Laporan Mutasi Bahan Baku`
- `Laporan Mutasi Pita Cukai`
- `Laporan LACK BKC`
- `Laporan Kuota Golongan`
- `Laporan Penundaan Cukai`
- `Laporan Produksi Harian`
- `Laporan HPP Produksi`
- `Laporan Rekap Gaji Borongan`
- `Laporan Downtime Mesin`
- `Laporan Rekap Sales Canvas`

## 4 Print Format (PDF/Jinja) & Workflow
- `Format Cetak CK1`, `Format Cetak CK4C`, `Format Cetak Berita Acara Pemusnahan`, `Format Cetak Slip Gaji Borongan`
- Workflow approval 2 tingkat otomatis untuk `Pemesanan Pita Cukai CK1` dan `Laporan Produksi CK4C` (`setup/workflows.py`).

## Instalasi di Linux (Frappe Bench ERPNext v15)

```bash
chmod +x deploy/install_bench_linux.sh
./deploy/install_bench_linux.sh ~/frappe-bench sigaret.local
```

## Pengujian Lokal (Tanpa Server Frappe)

```bash
python -m unittest discover -s tests -v
```
# erp-sigaret
