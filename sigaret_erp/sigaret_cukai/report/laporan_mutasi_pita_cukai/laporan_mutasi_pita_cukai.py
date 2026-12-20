import frappe
from frappe import _
from frappe.utils import flt

MASUK_TYPES = {"Terima dari KPPBC", "Saldo Awal"}


def execute(filters=None):
    filters = filters or {}
    return get_columns(), get_data(filters)


def get_columns():
    return [
        {"fieldname": "tanggal", "label": _("Tanggal"), "fieldtype": "Date", "width": 100},
        {"fieldname": "name", "label": _("No. Mutasi"), "fieldtype": "Link", "options": "Mutasi Pita Cukai", "width": 140},
        {"fieldname": "jenis_transaksi", "label": _("Jenis Transaksi"), "fieldtype": "Data", "width": 145},
        {"fieldname": "stok_pita_cukai", "label": _("Seri Pita"), "fieldtype": "Link", "options": "Stok Pita Cukai", "width": 165},
        {"fieldname": "merek_sigaret", "label": _("Merek"), "fieldtype": "Link", "options": "Master Merek Sigaret", "width": 115},
        {"fieldname": "saldo_awal_keping", "label": _("Saldo Awal"), "fieldtype": "Float", "width": 100},
        {"fieldname": "masuk_keping", "label": _("Masuk (Keping)"), "fieldtype": "Float", "width": 110},
        {"fieldname": "keluar_keping", "label": _("Keluar (Keping)"), "fieldtype": "Float", "width": 110},
        {"fieldname": "saldo_akhir_keping", "label": _("Saldo Akhir"), "fieldtype": "Float", "width": 105},
        {"fieldname": "nilai_cukai", "label": _("Nilai Cukai (Rp)"), "fieldtype": "Currency", "width": 140},
    ]


def get_data(filters):
    saldo_awal_map = {}
    if filters.get("dari_tanggal"):
        cond_prev = ["docstatus = 1", "tanggal < %(dari_tanggal)s"]
        vals_prev = {"dari_tanggal": filters["dari_tanggal"]}
        if filters.get("stok_pita_cukai"):
            cond_prev.append("stok_pita_cukai = %(stok_pita_cukai)s")
            vals_prev["stok_pita_cukai"] = filters["stok_pita_cukai"]
        prev_rows = frappe.db.sql(
            f"""
            SELECT stok_pita_cukai, jenis_transaksi, qty_keping
            FROM `tabMutasi Pita Cukai`
            WHERE {" AND ".join(cond_prev)}
            """,
            vals_prev,
            as_dict=True,
        )
        for p in prev_rows:
            delta = flt(p.qty_keping) if p.jenis_transaksi in MASUK_TYPES else -flt(p.qty_keping)
            saldo_awal_map[p.stok_pita_cukai] = round(saldo_awal_map.get(p.stok_pita_cukai, 0.0) + delta, 4)

    conditions = ["docstatus = 1"]
    values = {}
    if filters.get("dari_tanggal"):
        conditions.append("tanggal >= %(dari_tanggal)s")
        values["dari_tanggal"] = filters["dari_tanggal"]
    if filters.get("sampai_tanggal"):
        conditions.append("tanggal <= %(sampai_tanggal)s")
        values["sampai_tanggal"] = filters["sampai_tanggal"]
    if filters.get("stok_pita_cukai"):
        conditions.append("stok_pita_cukai = %(stok_pita_cukai)s")
        values["stok_pita_cukai"] = filters["stok_pita_cukai"]

    rows = frappe.db.sql(
        f"""
        SELECT tanggal, name, jenis_transaksi, stok_pita_cukai, merek_sigaret,
               qty_keping, nilai_cukai
        FROM `tabMutasi Pita Cukai`
        WHERE {" AND ".join(conditions)}
        ORDER BY tanggal ASC, creation ASC
        """,
        values,
        as_dict=True,
    )

    running = dict(saldo_awal_map)
    for r in rows:
        awal = running.get(r.stok_pita_cukai, 0.0)
        if r.jenis_transaksi in MASUK_TYPES:
            masuk, keluar = flt(r.qty_keping), 0.0
        else:
            masuk, keluar = 0.0, flt(r.qty_keping)
        akhir = round(awal + masuk - keluar, 4)
        running[r.stok_pita_cukai] = akhir
        r["saldo_awal_keping"] = awal
        r["masuk_keping"] = masuk
        r["keluar_keping"] = keluar
        r["saldo_akhir_keping"] = akhir
    return rows
