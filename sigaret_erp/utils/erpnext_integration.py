"""
Integrasi DocEvent antara dokumen inti ERPNext dan modul Sigaret ERP v2.0.
"""

from __future__ import annotations

import frappe
from frappe import _
from frappe.utils import flt

from sigaret_erp.utils.calculations import (
    calculate_kuota_golongan_status,
    calculate_penundaan_jatuh_tempo,
)


def on_purchase_receipt_submit(doc, method=None):
    if not frappe.db.exists("DocType", "Sigaret Settings"):
        return


def on_purchase_receipt_cancel(doc, method=None):
    return


def validate_delivery_note_cukai(doc, method=None):
    if not frappe.db.exists("DocType", "Sigaret Settings"):
        return
    settings = frappe.get_cached_doc("Sigaret Settings")
    if not settings.get("wajibkan_validasi_cukai_saat_kirim"):
        return

    for item in doc.get("items") or []:
        merek = frappe.db.get_value("Master Merek Sigaret", {"item_code": item.item_code}, "name")
        if merek and flt(item.qty) <= 0:
            frappe.throw(_("Qty pengiriman untuk merek sigaret {0} harus lebih dari 0.").format(merek))


def on_delivery_note_submit(doc, method=None):
    return


def validate_stock_entry_cukai(doc, method=None):
    if not frappe.db.exists("DocType", "Sigaret Settings"):
        return
    settings = frappe.get_cached_doc("Sigaret Settings")
    gudang_cukai = settings.get("gudang_pita_cukai")
    if not gudang_cukai:
        return

    for item in doc.get("items") or []:
        if item.s_warehouse == gudang_cukai and not doc.get("remarks"):
            frappe.msgprint(
                _("Pengeluaran dari Gudang Pita Cukai sebaiknya menyertakan referensi CK-1 atau Produksi Harian."),
                indicator="orange",
                alert=True,
            )
            break


def check_low_pita_cukai_balance():
    if not frappe.db.exists("DocType", "Stok Pita Cukai"):
        return
    batas = 500
    if frappe.db.exists("DocType", "Sigaret Settings"):
        batas = int(frappe.get_cached_doc("Sigaret Settings").get("batas_peringatan_pita_keping") or 500)
    low_items = frappe.get_all(
        "Stok Pita Cukai",
        filters=[["saldo_keping", "<=", batas], ["aktif", "=", 1]],
        fields=["name", "seri", "tahun_anggaran", "saldo_keping"],
    )
    for row in low_items:
        frappe.log_error(
            title=f"Stok Pita Cukai Menipis: {row.seri} ({row.tahun_anggaran})",
            message=f"Sisa saldo pita cukai {row.name} tinggal {row.saldo_keping} keping. Segera ajukan CK-1.",
        )


def check_penundaan_cukai_due():
    """Scheduler harian: peringatan untuk billing Penundaan Cukai yang akan / sudah jatuh tempo."""
    if not frappe.db.exists("DocType", "Penundaan Cukai"):
        return
    aktif = frappe.get_all(
        "Penundaan Cukai",
        filters={"docstatus": 1, "status_pelunasan": ["!=", "Lunas"]},
        fields=["name", "no_billing_djbc", "tanggal_jatuh_tempo", "sisa_tagihan"],
    )
    for row in aktif:
        if not row.tanggal_jatuh_tempo:
            continue
        cek = calculate_penundaan_jatuh_tempo(str(row.tanggal_jatuh_tempo))
        if cek["status_jatuh_tempo"] != "Aktif":
            frappe.log_error(
                title=f"Penundaan Cukai {cek['status_jatuh_tempo']}: {row.name}",
                message=(
                    f"Billing {row.no_billing_djbc or '-'} jatuh tempo {row.tanggal_jatuh_tempo} "
                    f"(sisa hari: {cek['sisa_hari']}), sisa tagihan Rp {row.sisa_tagihan}."
                ),
            )


def check_kuota_golongan_warning():
    """Scheduler harian: cek realisasi produksi tahunan vs batas golongan."""
    if not frappe.db.exists("DocType", "Kuota Produksi Golongan"):
        return
    rows = frappe.get_all(
        "Kuota Produksi Golongan",
        filters={"aktif": 1},
        fields=["name", "jenis_sigaret", "golongan", "tahun_anggaran", "batas_max_batang", "ambang_peringatan_persen"],
    )
    for r in rows:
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
            (r.tahun_anggaran, r.jenis_sigaret, r.golongan),
            as_dict=True,
        )[0]
        res = calculate_kuota_golongan_status(
            flt(prod.total), flt(r.batas_max_batang), flt(r.ambang_peringatan_persen or 80)
        )
        if res["status"] != "Aman":
            frappe.log_error(
                title=f"Kuota Golongan {res['status']}: {r.jenis_sigaret} Gol {r.golongan}",
                message=f"Realisasi {prod.total} batang ({res['persen_terpakai']}%) dari batas {r.batas_max_batang} batang.",
            )
