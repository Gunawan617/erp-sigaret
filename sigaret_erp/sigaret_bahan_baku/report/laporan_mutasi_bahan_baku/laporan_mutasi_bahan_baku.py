import frappe
from frappe import _
from frappe.utils import flt


def execute(filters=None):
    filters = filters or {}
    return get_columns(), get_data(filters)


def get_columns():
    return [
        {"fieldname": "item_code", "label": _("Item Bahan Baku"), "fieldtype": "Link", "options": "Item", "width": 170},
        {"fieldname": "jenis_bahan", "label": _("Jenis"), "fieldtype": "Data", "width": 120},
        {"fieldname": "masuk_kg", "label": _("Penerimaan (Kg)"), "fieldtype": "Float", "width": 135},
        {"fieldname": "pakai_blending_kg", "label": _("Dipakai Blending (Kg)"), "fieldtype": "Float", "width": 150},
        {"fieldname": "selisih_kg", "label": _("Saldo Pergerakan (Kg)"), "fieldtype": "Float", "width": 150},
        {"fieldname": "nilai_beli", "label": _("Nilai Pembelian (Rp)"), "fieldtype": "Currency", "width": 160},
    ]


def get_data(filters):
    values = {}
    cond_in = ""
    cond_out = ""
    if filters.get("dari_tanggal"):
        cond_in += " AND h.tanggal_terima >= %(dari_tanggal)s"
        cond_out += " AND h.tanggal >= %(dari_tanggal)s"
        values["dari_tanggal"] = filters["dari_tanggal"]
    if filters.get("sampai_tanggal"):
        cond_in += " AND h.tanggal_terima <= %(sampai_tanggal)s"
        cond_out += " AND h.tanggal <= %(sampai_tanggal)s"
        values["sampai_tanggal"] = filters["sampai_tanggal"]

    masuk = frappe.db.sql(
        f"""
        SELECT d.item_code, MAX(d.jenis_bahan) AS jenis_bahan,
               SUM(d.netto_kg) AS masuk_kg, SUM(d.subtotal) AS nilai_beli
        FROM `tabPenerimaan Tembakau Item` d
        INNER JOIN `tabPenerimaan Tembakau` h ON h.name = d.parent
        WHERE h.docstatus = 1 {cond_in}
        GROUP BY d.item_code
        """,
        values,
        as_dict=True,
    )

    keluar = frappe.db.sql(
        f"""
        SELECT d.item_code, MAX(d.jenis_bahan) AS jenis_bahan,
               SUM(d.berat_kg) AS pakai_kg
        FROM `tabRacikan Blending Item` d
        INNER JOIN `tabRacikan Blending` h ON h.name = d.parent
        WHERE h.docstatus = 1 {cond_out}
        GROUP BY d.item_code
        """,
        values,
        as_dict=True,
    )

    merged = {}
    for r in masuk:
        merged[r.item_code] = {
            "item_code": r.item_code,
            "jenis_bahan": r.jenis_bahan,
            "masuk_kg": flt(r.masuk_kg),
            "pakai_blending_kg": 0.0,
            "nilai_beli": flt(r.nilai_beli),
        }
    for r in keluar:
        entry = merged.setdefault(
            r.item_code,
            {
                "item_code": r.item_code,
                "jenis_bahan": r.jenis_bahan,
                "masuk_kg": 0.0,
                "pakai_blending_kg": 0.0,
                "nilai_beli": 0.0,
            },
        )
        entry["pakai_blending_kg"] = flt(r.pakai_kg)

    rows = []
    for item_code in sorted(merged.keys()):
        row = merged[item_code]
        row["selisih_kg"] = round(row["masuk_kg"] - row["pakai_blending_kg"], 4)
        rows.append(row)
    return rows
