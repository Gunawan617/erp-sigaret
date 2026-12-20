import frappe
from frappe import _


def execute(filters=None):
    filters = filters or {}
    return get_columns(), get_data(filters)


def get_columns():
    return [
        {"fieldname": "employee", "label": _("Karyawan"), "fieldtype": "Link", "options": "Employee", "width": 130},
        {"fieldname": "nama_karyawan", "label": _("Nama Karyawan"), "fieldtype": "Data", "width": 180},
        {"fieldname": "jenis_pekerjaan", "label": _("Pekerjaan"), "fieldtype": "Data", "width": 120},
        {"fieldname": "total_hasil", "label": _("Total Hasil"), "fieldtype": "Float", "width": 115},
        {"fieldname": "total_reject", "label": _("Total Reject"), "fieldtype": "Float", "width": 110},
        {"fieldname": "total_upah_kotor", "label": _("Upah Kotor (Rp)"), "fieldtype": "Currency", "width": 140},
        {"fieldname": "total_potongan", "label": _("Pot. Reject (Rp)"), "fieldtype": "Currency", "width": 135},
        {"fieldname": "total_upah_bersih", "label": _("Upah Bersih (Rp)"), "fieldtype": "Currency", "width": 150},
    ]


def get_data(filters):
    conditions = ["h.docstatus = 1"]
    values = {}
    if filters.get("dari_tanggal"):
        conditions.append("h.tanggal >= %(dari_tanggal)s")
        values["dari_tanggal"] = filters["dari_tanggal"]
    if filters.get("sampai_tanggal"):
        conditions.append("h.tanggal <= %(sampai_tanggal)s")
        values["sampai_tanggal"] = filters["sampai_tanggal"]
    if filters.get("jenis_pekerjaan"):
        conditions.append("h.jenis_pekerjaan = %(jenis_pekerjaan)s")
        values["jenis_pekerjaan"] = filters["jenis_pekerjaan"]

    return frappe.db.sql(
        f"""
        SELECT
            d.employee,
            MAX(d.nama_karyawan) AS nama_karyawan,
            h.jenis_pekerjaan,
            SUM(d.hasil_qty) AS total_hasil,
            SUM(d.reject_qty) AS total_reject,
            SUM(d.upah_kotor) AS total_upah_kotor,
            SUM(d.potongan_reject) AS total_potongan,
            SUM(d.upah_bersih) AS total_upah_bersih
        FROM `tabLog Kerja Borongan Detail` d
        INNER JOIN `tabLog Kerja Borongan` h ON h.name = d.parent
        WHERE {" AND ".join(conditions)}
        GROUP BY d.employee, h.jenis_pekerjaan
        ORDER BY d.employee ASC
        """,
        values,
        as_dict=True,
    )
