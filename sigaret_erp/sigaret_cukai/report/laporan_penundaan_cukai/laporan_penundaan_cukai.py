import frappe
from frappe import _

from sigaret_erp.utils.calculations import calculate_penundaan_jatuh_tempo


def execute(filters=None):
    filters = filters or {}
    return get_columns(), get_data(filters)


def get_columns():
    return [
        {"fieldname": "name", "label": _("Dokumen"), "fieldtype": "Link", "options": "Penundaan Cukai", "width": 140},
        {"fieldname": "ck1_ref", "label": _("Ref. CK-1"), "fieldtype": "Link", "options": "Pemesanan Pita Cukai CK1", "width": 135},
        {"fieldname": "no_billing_djbc", "label": _("Billing DJBC"), "fieldtype": "Data", "width": 140},
        {"fieldname": "tanggal_jatuh_tempo", "label": _("Jatuh Tempo"), "fieldtype": "Date", "width": 105},
        {"fieldname": "sisa_hari", "label": _("Sisa Hari"), "fieldtype": "Int", "width": 85},
        {"fieldname": "nilai_tagihan", "label": _("Tagihan (Rp)"), "fieldtype": "Currency", "width": 145},
        {"fieldname": "sisa_tagihan", "label": _("Sisa Tagihan (Rp)"), "fieldtype": "Currency", "width": 145},
        {"fieldname": "status_pelunasan", "label": _("Pelunasan"), "fieldtype": "Data", "width": 110},
        {"fieldname": "status_jatuh_tempo", "label": _("Status Tempo"), "fieldtype": "Data", "width": 150},
    ]


def get_data(filters):
    f = {"docstatus": 1}
    if filters.get("status_pelunasan"):
        f["status_pelunasan"] = filters["status_pelunasan"]

    rows = frappe.get_all(
        "Penundaan Cukai",
        filters=f,
        fields=["name", "ck1_ref", "no_billing_djbc", "tanggal_jatuh_tempo", "nilai_tagihan", "sisa_tagihan", "status_pelunasan"],
        order_by="tanggal_jatuh_tempo asc",
    )
    for r in rows:
        if r.status_pelunasan == "Lunas":
            r["sisa_hari"] = 0
            r["status_jatuh_tempo"] = "Lunas"
        elif r.tanggal_jatuh_tempo:
            cek = calculate_penundaan_jatuh_tempo(str(r.tanggal_jatuh_tempo))
            r["sisa_hari"] = cek["sisa_hari"]
            r["status_jatuh_tempo"] = cek["status_jatuh_tempo"]
    return rows
