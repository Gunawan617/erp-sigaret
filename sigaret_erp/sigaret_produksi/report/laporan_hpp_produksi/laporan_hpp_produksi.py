import frappe
from frappe import _
from frappe.utils import flt

from sigaret_erp.utils.calculations import calculate_hpp_per_batang


def execute(filters=None):
    filters = filters or {}
    return get_columns(), get_data(filters)


def get_columns():
    return [
        {"fieldname": "merek_sigaret", "label": _("Merek"), "fieldtype": "Link", "options": "Master Merek Sigaret", "width": 140},
        {"fieldname": "total_batang", "label": _("Produksi (Batang)"), "fieldtype": "Float", "width": 135},
        {"fieldname": "biaya_cukai", "label": _("Biaya Cukai (Rp)"), "fieldtype": "Currency", "width": 145},
        {"fieldname": "biaya_borongan", "label": _("Biaya Borongan (Rp)"), "fieldtype": "Currency", "width": 145},
        {"fieldname": "biaya_bahan_est", "label": _("Bahan/Kemasan (Rp)"), "fieldtype": "Currency", "width": 145},
        {"fieldname": "total_hpp", "label": _("Total HPP (Rp)"), "fieldtype": "Currency", "width": 145},
        {"fieldname": "hpp_per_batang", "label": _("HPP / Batang"), "fieldtype": "Currency", "width": 115},
        {"fieldname": "hpp_per_bungkus", "label": _("HPP / Bungkus"), "fieldtype": "Currency", "width": 120},
    ]


def get_data(filters):
    cond = ""
    values = {}
    if filters.get("dari_tanggal"):
        cond += " AND tanggal >= %(dari_tanggal)s"
        values["dari_tanggal"] = filters["dari_tanggal"]
    if filters.get("sampai_tanggal"):
        cond += " AND tanggal <= %(sampai_tanggal)s"
        values["sampai_tanggal"] = filters["sampai_tanggal"]

    mereks = frappe.get_all(
        "Master Merek Sigaret",
        fields=["name", "tarif_cukai_per_batang", "isi_per_bungkus"],
        order_by="name asc",
    )
    rows = []
    for m in mereks:
        prod = frappe.db.sql(
            f"""
            SELECT COALESCE(SUM(hasil_baik_batang), 0) AS total_batang
            FROM `tabProduksi Harian`
            WHERE docstatus = 1 AND merek_sigaret = %(merek)s {cond}
            """,
            {**values, "merek": m.name},
            as_dict=True,
        )[0]
        total_batang = flt(prod.total_batang)
        if total_batang <= 0:
            continue

        bor = frappe.db.sql(
            f"""
            SELECT COALESCE(SUM(total_upah_bersih), 0) AS upah
            FROM `tabLog Kerja Borongan`
            WHERE docstatus = 1 AND merek_sigaret = %(merek)s {cond}
            """,
            {**values, "merek": m.name},
            as_dict=True,
        )[0]

        biaya_cukai = round(total_batang * flt(m.tarif_cukai_per_batang), 2)
        biaya_borongan = flt(bor.upah)
        biaya_bahan_est = flt(filters.get("biaya_bahan_override") or 0)
        hpp = calculate_hpp_per_batang(
            biaya_bahan_baku=biaya_bahan_est,
            biaya_kemasan=0,
            biaya_cukai=biaya_cukai,
            biaya_tenaga_kerja=biaya_borongan,
            biaya_overhead=0,
            total_batang=total_batang,
            isi_per_bungkus=int(m.isi_per_bungkus or 12),
        )
        rows.append(
            {
                "merek_sigaret": m.name,
                "total_batang": total_batang,
                "biaya_cukai": biaya_cukai,
                "biaya_borongan": biaya_borongan,
                "biaya_bahan_est": biaya_bahan_est,
                "total_hpp": hpp["total_biaya"],
                "hpp_per_batang": hpp["hpp_per_batang"],
                "hpp_per_bungkus": hpp["hpp_per_bungkus"],
            }
        )
    return rows
