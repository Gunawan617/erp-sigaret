import frappe
from frappe import _
from frappe.utils import flt


def execute(filters=None):
    filters = filters or {}
    return get_columns(), get_data(filters)


def get_columns():
    return [
        {"fieldname": "merek_sigaret", "label": _("Merek"), "fieldtype": "Link", "options": "Master Merek Sigaret", "width": 145},
        {"fieldname": "jenis_sigaret", "label": _("Jenis"), "fieldtype": "Data", "width": 75},
        {"fieldname": "golongan", "label": _("Golongan"), "fieldtype": "Data", "width": 80},
        {"fieldname": "saldo_awal_batang", "label": _("Saldo Awal (Btg)"), "fieldtype": "Float", "width": 130},
        {"fieldname": "produksi_batang", "label": _("Produksi (Btg)"), "fieldtype": "Float", "width": 125},
        {"fieldname": "reject_batang", "label": _("Reject (Btg)"), "fieldtype": "Float", "width": 110},
        {"fieldname": "pengeluaran_batang", "label": _("Keluar (Btg)"), "fieldtype": "Float", "width": 120},
        {"fieldname": "saldo_batang", "label": _("Saldo Akhir (Btg)"), "fieldtype": "Float", "width": 130},
        {"fieldname": "nilai_cukai_produksi", "label": _("Nilai Cukai Produksi (Rp)"), "fieldtype": "Currency", "width": 165},
    ]


def get_data(filters):
    date_cond = ""
    values = {}
    if filters.get("dari_tanggal"):
        date_cond += " AND tanggal >= %(dari_tanggal)s"
        values["dari_tanggal"] = filters["dari_tanggal"]
    if filters.get("sampai_tanggal"):
        date_cond += " AND tanggal <= %(sampai_tanggal)s"
        values["sampai_tanggal"] = filters["sampai_tanggal"]

    mereks = frappe.get_all(
        "Master Merek Sigaret",
        fields=["name", "jenis_sigaret", "golongan", "item_code", "tarif_cukai_per_batang", "isi_per_bungkus"],
        order_by="name asc",
    )

    result = []
    for m in mereks:
        saldo_awal = 0.0
        if filters.get("dari_tanggal"):
            prev_prod = frappe.db.sql(
                """
                SELECT COALESCE(SUM(hasil_baik_batang), 0) AS qty
                FROM `tabProduksi Harian`
                WHERE docstatus = 1 AND merek_sigaret = %(merek)s AND tanggal < %(dari_tanggal)s
                """,
                {"merek": m.name, "dari_tanggal": filters["dari_tanggal"]},
                as_dict=True,
            )[0]
            prev_out = 0.0
            if m.item_code:
                prev_dn = frappe.db.sql(
                    """
                    SELECT COALESCE(SUM(dni.stock_qty), 0) AS qty
                    FROM `tabDelivery Note Item` dni
                    INNER JOIN `tabDelivery Note` dn ON dn.name = dni.parent
                    WHERE dn.docstatus = 1 AND dni.item_code = %(item_code)s AND dn.posting_date < %(dari_tanggal)s
                    """,
                    {"item_code": m.item_code, "dari_tanggal": filters["dari_tanggal"]},
                    as_dict=True,
                )[0]
                prev_out = flt(prev_dn.qty) * flt(m.isi_per_bungkus or 12)
            saldo_awal = round(flt(prev_prod.qty) - prev_out, 2)

        prod = frappe.db.sql(
            f"""
            SELECT COALESCE(SUM(hasil_baik_batang), 0) AS baik, COALESCE(SUM(reject_batang), 0) AS reject
            FROM `tabProduksi Harian`
            WHERE docstatus = 1 AND merek_sigaret = %(merek)s {date_cond}
            """,
            {**values, "merek": m.name},
            as_dict=True,
        )[0]

        pengeluaran_batang = 0.0
        if m.item_code:
            dn_cond = ""
            if filters.get("dari_tanggal"):
                dn_cond += " AND dn.posting_date >= %(dari_tanggal)s"
            if filters.get("sampai_tanggal"):
                dn_cond += " AND dn.posting_date <= %(sampai_tanggal)s"
            dn = frappe.db.sql(
                f"""
                SELECT COALESCE(SUM(dni.stock_qty), 0) AS qty
                FROM `tabDelivery Note Item` dni
                INNER JOIN `tabDelivery Note` dn ON dn.name = dni.parent
                WHERE dn.docstatus = 1 AND dni.item_code = %(item_code)s {dn_cond}
                """,
                {**values, "item_code": m.item_code},
                as_dict=True,
            )[0]
            pengeluaran_batang = flt(dn.qty) * flt(m.isi_per_bungkus or 12)

        baik = flt(prod.baik)
        reject = flt(prod.reject)
        result.append(
            {
                "merek_sigaret": m.name,
                "jenis_sigaret": m.jenis_sigaret,
                "golongan": m.golongan,
                "saldo_awal_batang": saldo_awal,
                "produksi_batang": baik,
                "reject_batang": reject,
                "pengeluaran_batang": pengeluaran_batang,
                "saldo_batang": round(saldo_awal + baik - pengeluaran_batang, 2),
                "nilai_cukai_produksi": round(baik * flt(m.tarif_cukai_per_batang), 2),
            }
        )
    return result
