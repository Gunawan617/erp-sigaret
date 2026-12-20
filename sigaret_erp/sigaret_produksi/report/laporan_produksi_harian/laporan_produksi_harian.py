import frappe
from frappe import _


def execute(filters=None):
    filters = filters or {}
    return get_columns(), get_data(filters)


def get_columns():
    return [
        {"fieldname": "tanggal", "label": _("Tanggal"), "fieldtype": "Date", "width": 100},
        {"fieldname": "name", "label": _("No. Produksi"), "fieldtype": "Link", "options": "Produksi Harian", "width": 140},
        {"fieldname": "shift", "label": _("Shift"), "fieldtype": "Data", "width": 80},
        {"fieldname": "jenis_produksi", "label": _("Jenis"), "fieldtype": "Data", "width": 70},
        {"fieldname": "merek_sigaret", "label": _("Merek"), "fieldtype": "Link", "options": "Master Merek Sigaret", "width": 130},
        {"fieldname": "target_batang", "label": _("Target (Btg)"), "fieldtype": "Float", "width": 110},
        {"fieldname": "hasil_baik_batang", "label": _("Baik (Btg)"), "fieldtype": "Float", "width": 110},
        {"fieldname": "reject_batang", "label": _("Reject (Btg)"), "fieldtype": "Float", "width": 105},
        {"fieldname": "hasil_bungkus", "label": _("Bungkus"), "fieldtype": "Float", "width": 95},
        {"fieldname": "pencapaian_persen", "label": _("Capaian %"), "fieldtype": "Percent", "width": 95},
        {"fieldname": "reject_persen", "label": _("Reject %"), "fieldtype": "Percent", "width": 90},
    ]


def get_data(filters):
    conditions = ["docstatus = 1"]
    values = {}
    if filters.get("dari_tanggal"):
        conditions.append("tanggal >= %(dari_tanggal)s")
        values["dari_tanggal"] = filters["dari_tanggal"]
    if filters.get("sampai_tanggal"):
        conditions.append("tanggal <= %(sampai_tanggal)s")
        values["sampai_tanggal"] = filters["sampai_tanggal"]
    if filters.get("merek_sigaret"):
        conditions.append("merek_sigaret = %(merek_sigaret)s")
        values["merek_sigaret"] = filters["merek_sigaret"]

    return frappe.db.sql(
        f"""
        SELECT tanggal, name, shift, jenis_produksi, merek_sigaret,
               target_batang, hasil_baik_batang, reject_batang,
               hasil_bungkus, pencapaian_persen, reject_persen
        FROM `tabProduksi Harian`
        WHERE {" AND ".join(conditions)}
        ORDER BY tanggal DESC, shift ASC
        """,
        values,
        as_dict=True,
    )
