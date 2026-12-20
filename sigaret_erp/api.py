"""Whitelisted API endpoints untuk dashboard, laporan cukai, & ekspor CSV Sigaret ERP v2.0."""

from __future__ import annotations

import frappe
from frappe import _
from frappe.utils import flt

from sigaret_erp.utils.calculations import calculate_kuota_golongan_status, convert_batang_to_units
from sigaret_erp.utils.exsis_export import generate_ck4c_csv


@frappe.whitelist()
def get_dashboard_summary(dari_tanggal: str | None = None, sampai_tanggal: str | None = None):
    """Ringkasan KPI pabrik rokok: produksi, reject, saldo pita cukai, upah borongan, penundaan, dan sales canvas."""
    filters_prod = {"docstatus": 1}
    if dari_tanggal and sampai_tanggal:
        filters_prod["tanggal"] = ["between", [dari_tanggal, sampai_tanggal]]

    produksi = frappe.get_all(
        "Produksi Harian",
        filters=filters_prod,
        fields=["sum(hasil_baik_batang) as total_baik", "sum(reject_batang) as total_reject"],
    )
    total_baik = flt(produksi[0].total_baik) if produksi else 0
    total_reject = flt(produksi[0].total_reject) if produksi else 0

    pita_rows = frappe.get_all(
        "Stok Pita Cukai",
        filters={"aktif": 1},
        fields=["sum(saldo_keping) as total_keping", "sum(saldo_batang) as total_batang"],
    )
    saldo_keping = flt(pita_rows[0].total_keping) if pita_rows else 0
    saldo_batang_cukai = flt(pita_rows[0].total_batang) if pita_rows else 0

    filters_payroll = {"docstatus": 1}
    if dari_tanggal and sampai_tanggal:
        filters_payroll["tanggal"] = ["between", [dari_tanggal, sampai_tanggal]]
    upah_rows = frappe.get_all(
        "Log Kerja Borongan",
        filters=filters_payroll,
        fields=["sum(total_upah_bersih) as total_upah"],
    )
    total_upah = flt(upah_rows[0].total_upah) if upah_rows else 0

    penundaan_rows = frappe.get_all(
        "Penundaan Cukai",
        filters={"docstatus": 1, "status_pelunasan": ["!=", "Lunas"]},
        fields=["sum(sisa_tagihan) as total_hutang_cukai"],
    )
    total_hutang_cukai = flt(penundaan_rows[0].total_hutang_cukai) if penundaan_rows else 0

    canvas_rows = frappe.get_all(
        "Nota Penjualan Canvas",
        filters=filters_payroll,
        fields=["sum(total_tagihan) as omzet_canvas", "sum(sisa_piutang) as piutang_canvas"],
    )
    omzet_canvas = flt(canvas_rows[0].omzet_canvas) if canvas_rows else 0
    piutang_canvas = flt(canvas_rows[0].piutang_canvas) if canvas_rows else 0

    return {
        "total_produksi_batang": total_baik,
        "total_reject_batang": total_reject,
        "saldo_pita_keping": saldo_keping,
        "saldo_pita_batang": saldo_batang_cukai,
        "total_upah_borongan": total_upah,
        "total_hutang_penundaan_cukai": total_hutang_cukai,
        "omzet_sales_canvas": omzet_canvas,
        "piutang_sales_canvas": piutang_canvas,
    }


@frappe.whitelist()
def tarik_ringkasan_ck4c(bulan: int, tahun: int):
    rows = frappe.db.sql(
        """
        SELECT
            ph.merek_sigaret,
            SUM(ph.hasil_baik_batang) AS total_batang,
            SUM(ph.reject_batang) AS total_reject_batang
        FROM `tabProduksi Harian` ph
        WHERE ph.docstatus = 1
          AND MONTH(ph.tanggal) = %s
          AND YEAR(ph.tanggal) = %s
        GROUP BY ph.merek_sigaret
        ORDER BY ph.merek_sigaret
        """,
        (int(bulan), int(tahun)),
        as_dict=True,
    )

    result = []
    for row in rows:
        merek = frappe.get_doc("Master Merek Sigaret", row.merek_sigaret)
        conv = convert_batang_to_units(
            row.total_batang,
            merek.isi_per_bungkus or 12,
            merek.bungkus_per_slop or 10,
            merek.slop_per_bal or 20,
        )
        nilai_cukai = round(flt(row.total_batang) * flt(merek.tarif_cukai_per_batang), 2)
        result.append(
            {
                "merek_sigaret": row.merek_sigaret,
                "jenis_sigaret": merek.jenis_sigaret,
                "golongan": merek.golongan,
                "total_batang": flt(row.total_batang),
                "total_bungkus": conv.bungkus,
                "tarif_per_batang": flt(merek.tarif_cukai_per_batang),
                "nilai_cukai": nilai_cukai,
            }
        )
    return result


@frappe.whitelist()
def export_ck4c_csv(docname: str):
    """Download CSV Laporan Produksi CK-4C (format tabular siap olah ExSIS/CEISA)."""
    doc = frappe.get_doc("Laporan Produksi CK4C", docname)
    csv_text = generate_ck4c_csv(
        header={
            "nppbkc": doc.nppbkc,
            "kppbc": doc.kppbc,
            "no_ck4c": doc.no_ck4c or doc.name,
            "bulan": doc.bulan,
            "tahun": doc.tahun,
        },
        items=[row.as_dict() for row in doc.items],
    )
    frappe.local.response.filename = f"{doc.name}.csv"
    frappe.local.response.filecontent = csv_text
    frappe.local.response.type = "download"


@frappe.whitelist()
def cek_status_kuota_golongan(tahun_anggaran: int):
    kuotas = frappe.get_all(
        "Kuota Produksi Golongan",
        filters={"tahun_anggaran": int(tahun_anggaran), "aktif": 1},
        fields=["jenis_sigaret", "golongan", "batas_max_batang", "ambang_peringatan_persen"],
    )
    out = []
    for k in kuotas:
        prod = frappe.db.sql(
            """
            SELECT COALESCE(SUM(ph.hasil_baik_batang), 0) AS total
            FROM `tabProduksi Harian` ph
            INNER JOIN `tabMaster Merek Sigaret` m ON m.name = ph.merek_sigaret
            WHERE ph.docstatus = 1
              AND YEAR(ph.tanggal) = %s
              AND m.jenis_sigaret = %s
              AND m.golongan = %s
            """,
            (int(tahun_anggaran), k.jenis_sigaret, k.golongan),
            as_dict=True,
        )[0]
        res = calculate_kuota_golongan_status(
            flt(prod.total), flt(k.batas_max_batang), flt(k.ambang_peringatan_persen or 80)
        )
        out.append({**k, "realisasi_batang": flt(prod.total), **res})
    return out


@frappe.whitelist()
def tarik_rekap_borongan(dari_tanggal: str, sampai_tanggal: str):
    """
    Gabungkan upah borongan individu (Log Kerja Borongan),
    upah kelompok/regu (Log Kerja Regu Borongan), dan fee mandor.
    """
    if dari_tanggal > sampai_tanggal:
        frappe.throw(_("Tanggal mulai tidak boleh lebih besar dari tanggal akhir."))

    merged: dict[str, dict] = {}

    def _add(emp: str, nama: str, qty: float, reject: float, upah: float):
        if not emp:
            return
        entry = merged.setdefault(
            emp,
            {
                "employee": emp,
                "nama_karyawan": nama or "",
                "total_qty": 0.0,
                "total_reject": 0.0,
                "upah_borongan": 0.0,
            },
        )
        if nama and not entry["nama_karyawan"]:
            entry["nama_karyawan"] = nama
        entry["total_qty"] = round(entry["total_qty"] + flt(qty), 4)
        entry["total_reject"] = round(entry["total_reject"] + flt(reject), 4)
        entry["upah_borongan"] = round(entry["upah_borongan"] + flt(upah), 2)

    indiv_rows = frappe.db.sql(
        """
        SELECT
            d.employee,
            MAX(d.nama_karyawan) AS nama_karyawan,
            SUM(d.hasil_qty) AS total_qty,
            SUM(d.reject_qty) AS total_reject,
            SUM(d.upah_bersih) AS upah_borongan
        FROM `tabLog Kerja Borongan Detail` d
        INNER JOIN `tabLog Kerja Borongan` h ON h.name = d.parent
        WHERE h.docstatus = 1
          AND h.tanggal BETWEEN %s AND %s
        GROUP BY d.employee
        """,
        (dari_tanggal, sampai_tanggal),
        as_dict=True,
    )
    for r in indiv_rows:
        _add(r.employee, r.nama_karyawan, r.total_qty, r.total_reject, r.upah_borongan)

    if frappe.db.exists("DocType", "Log Kerja Regu Borongan"):
        regu_rows = frappe.db.sql(
            """
            SELECT
                d.employee,
                MAX(d.nama_karyawan) AS nama_karyawan,
                SUM(d.bagian_upah) AS upah_borongan
            FROM `tabLog Kerja Regu Detail` d
            INNER JOIN `tabLog Kerja Regu Borongan` h ON h.name = d.parent
            WHERE h.docstatus = 1
              AND h.tanggal BETWEEN %s AND %s
            GROUP BY d.employee
            """,
            (dari_tanggal, sampai_tanggal),
            as_dict=True,
        )
        for r in regu_rows:
            _add(r.employee, r.nama_karyawan, 0.0, 0.0, r.upah_borongan)

    # Tambahkan insentif fee mandor dari Log Kerja Borongan
    mandor_rows = frappe.db.sql(
        """
        SELECT mandor AS employee, SUM(total_fee_mandor) AS fee
        FROM `tabLog Kerja Borongan`
        WHERE docstatus = 1
          AND mandor IS NOT NULL AND mandor != ''
          AND total_fee_mandor > 0
          AND tanggal BETWEEN %s AND %s
        GROUP BY mandor
        """,
        (dari_tanggal, sampai_tanggal),
        as_dict=True,
    )
    for m in mandor_rows:
        nama_m = frappe.db.get_value("Employee", m.employee, "employee_name") or ""
        _add(m.employee, nama_m, 0.0, 0.0, m.fee)

    return [merged[k] for k in sorted(merged.keys())]
