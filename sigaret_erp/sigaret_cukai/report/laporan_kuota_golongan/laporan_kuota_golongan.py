import frappe
from frappe import _
from frappe.utils import flt

from sigaret_erp.utils.calculations import calculate_kuota_golongan_status


def execute(filters=None):
    filters = filters or {}
    return get_columns(), get_data(filters)


def get_columns():
    return [
        {"fieldname": "tahun_anggaran", "label": _("Tahun"), "fieldtype": "Int", "width": 75},
        {"fieldname": "jenis_sigaret", "label": _("Jenis"), "fieldtype": "Data", "width": 80},
        {"fieldname": "golongan", "label": _("Golongan"), "fieldtype": "Data", "width": 85},
        {"fieldname": "batas_max_batang", "label": _("Batas Maks (Batang)"), "fieldtype": "Float", "width": 160},
        {"fieldname": "realisasi_batang", "label": _("Realisasi (Batang)"), "fieldtype": "Float", "width": 150},
        {"fieldname": "sisa_kuota_batang", "label": _("Sisa Kuota (Batang)"), "fieldtype": "Float", "width": 150},
        {"fieldname": "persen_terpakai", "label": _("Terpakai (%)"), "fieldtype": "Percent", "width": 105},
        {"fieldname": "status", "label": _("Status"), "fieldtype": "Data", "width": 175},
    ]


def get_data(filters):
    f = {"aktif": 1}
    if filters.get("tahun_anggaran"):
        f["tahun_anggaran"] = int(filters["tahun_anggaran"])

    kuotas = frappe.get_all(
        "Kuota Produksi Golongan",
        filters=f,
        fields=["tahun_anggaran", "jenis_sigaret", "golongan", "batas_max_batang", "ambang_peringatan_persen"],
        order_by="tahun_anggaran desc, jenis_sigaret asc",
    )
    rows = []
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
            (k.tahun_anggaran, k.jenis_sigaret, k.golongan),
            as_dict=True,
        )[0]
        res = calculate_kuota_golongan_status(
            flt(prod.total), flt(k.batas_max_batang), flt(k.ambang_peringatan_persen or 80)
        )
        rows.append(
            {
                "tahun_anggaran": k.tahun_anggaran,
                "jenis_sigaret": k.jenis_sigaret,
                "golongan": k.golongan,
                "batas_max_batang": flt(k.batas_max_batang),
                "realisasi_batang": flt(prod.total),
                "sisa_kuota_batang": res["sisa_kuota_batang"],
                "persen_terpakai": res["persen_terpakai"],
                "status": res["status"],
            }
        )
    return rows
