import frappe
from frappe import _


def execute(filters=None):
    filters = filters or {}
    return get_columns(), get_data(filters)


def get_columns():
    return [
        {"fieldname": "salesman", "label": _("Salesman"), "fieldtype": "Link", "options": "Employee", "width": 140},
        {"fieldname": "jumlah_nota", "label": _("Jumlah Nota"), "fieldtype": "Int", "width": 100},
        {"fieldname": "total_penjualan", "label": _("Total Penjualan (Rp)"), "fieldtype": "Currency", "width": 160},
        {"fieldname": "total_dibayar", "label": _("Total Diterima (Rp)"), "fieldtype": "Currency", "width": 160},
        {"fieldname": "total_piutang", "label": _("Sisa Piutang (Rp)"), "fieldtype": "Currency", "width": 160},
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

    return frappe.db.sql(
        f"""
        SELECT
            salesman,
            COUNT(*) AS jumlah_nota,
            SUM(total_tagihan) AS total_penjualan,
            SUM(jumlah_dibayar) AS total_dibayar,
            SUM(sisa_piutang) AS total_piutang
        FROM `tabNota Penjualan Canvas`
        WHERE {" AND ".join(conditions)}
        GROUP BY salesman
        ORDER BY total_penjualan DESC
        """,
        values,
        as_dict=True,
    )
