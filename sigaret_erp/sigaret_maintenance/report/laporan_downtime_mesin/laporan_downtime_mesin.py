import frappe
from frappe import _


def execute(filters=None):
    filters = filters or {}
    return get_columns(), get_data(filters)


def get_columns():
    return [
        {"fieldname": "mesin", "label": _("Mesin"), "fieldtype": "Link", "options": "Mesin Produksi", "width": 140},
        {"fieldname": "total_kejadian", "label": _("Kejadian"), "fieldtype": "Int", "width": 85},
        {"fieldname": "total_rencana", "label": _("Rencana (Menit)"), "fieldtype": "Float", "width": 125},
        {"fieldname": "total_downtime", "label": _("Downtime (Menit)"), "fieldtype": "Float", "width": 130},
        {"fieldname": "avg_availability", "label": _("Avg Availability %"), "fieldtype": "Percent", "width": 130},
        {"fieldname": "avg_oee", "label": _("Avg OEE %"), "fieldtype": "Percent", "width": 110},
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
            mesin,
            COUNT(*) AS total_kejadian,
            SUM(waktu_rencana_menit) AS total_rencana,
            SUM(downtime_menit) AS total_downtime,
            ROUND(AVG(availability_persen), 2) AS avg_availability,
            ROUND(AVG(oee_persen), 2) AS avg_oee
        FROM `tabLog Downtime Mesin`
        WHERE {" AND ".join(conditions)}
        GROUP BY mesin
        ORDER BY total_downtime DESC
        """,
        values,
        as_dict=True,
    )
