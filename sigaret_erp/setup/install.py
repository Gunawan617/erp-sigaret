"""
Script setup otomatis setelah `bench --site <site> install-app sigaret_erp`.
Membuat Role, UOM, Item Group, Template Gudang, Kuota Golongan default,
Salary Component borongan, dan Workflow approval Bea Cukai.
"""

from __future__ import annotations

import datetime

import frappe

from sigaret_erp.setup.workflows import setup_workflows


SIGARET_UOMS = [
    ("Batang", 1),
    ("Bungkus", 1),
    ("Slop", 1),
    ("Pres", 1),
    ("Bal", 1),
    ("Karton", 1),
    ("Lembar Pita", 1),
    ("Keping", 1),
    ("Kg", 0),
    ("Gram", 0),
]

SIGARET_ITEM_GROUPS = [
    "Tembakau",
    "Cengkeh",
    "Saos & Perasa",
    "Bahan Penolong Sigaret",
    "Kemasan Sigaret",
    "Pita Cukai",
    "Sparepart Mesin SKM",
    "Barang Setengah Jadi Sigaret",
    "Barang Jadi Sigaret",
]

SIGARET_ROLES = [
    "Sigaret Admin",
    "Sigaret Gudang",
    "Sigaret Produksi",
    "Sigaret Cukai",
    "Sigaret Payroll",
    "Sigaret QC",
    "Sigaret Teknisi",
    "Sigaret Sales",
    "Direktur Pabrik",
]

SIGARET_WAREHOUSES = [
    ("Gudang Tembakau", 0),
    ("Gudang Aging Tembakau", 0),
    ("Gudang Cengkeh & Saos", 0),
    ("Gudang Kemasan Sigaret", 0),
    ("Gudang Sparepart SKM", 0),
    ("Ruang Blending (WIP)", 0),
    ("Ruang Linting & Packing (WIP)", 0),
    ("Gudang Rework (Cut Filler)", 0),
    ("Gudang Pita Cukai", 0),
    ("Gudang Barang Jadi Sigaret", 0),
    ("Gudang Mobil Canvas", 0),
    ("Gudang Reject & Rusak", 0),
]

DEFAULT_KUOTA_GOLONGAN = [
    ("SKT", "III", 0, 500_000_000),
    ("SKT", "II", 500_000_000, 2_000_000_000),
    ("SKM", "II", 0, 3_000_000_000),
    ("SPM", "II", 0, 3_000_000_000),
]


def after_install():
    create_roles()
    create_uoms()
    create_item_groups()
    create_default_warehouses()
    create_default_salary_component()
    create_default_kuota_golongan()
    setup_workflows()
    frappe.db.commit()


def create_roles():
    for role_name in SIGARET_ROLES:
        if not frappe.db.exists("Role", role_name):
            frappe.get_doc({"doctype": "Role", "role_name": role_name, "desk_access": 1}).insert(
                ignore_permissions=True
            )


def create_uoms():
    for uom_name, must_be_whole in SIGARET_UOMS:
        if not frappe.db.exists("UOM", uom_name):
            frappe.get_doc(
                {"doctype": "UOM", "uom_name": uom_name, "must_be_whole_number": must_be_whole}
            ).insert(ignore_permissions=True)


def create_item_groups():
    parent = "All Item Groups"
    if not frappe.db.exists("Item Group", parent):
        return
    for group_name in SIGARET_ITEM_GROUPS:
        if not frappe.db.exists("Item Group", group_name):
            frappe.get_doc(
                {
                    "doctype": "Item Group",
                    "item_group_name": group_name,
                    "parent_item_group": parent,
                    "is_group": 0,
                }
            ).insert(ignore_permissions=True)


def create_default_warehouses():
    company = frappe.defaults.get_global_default("company") or frappe.db.get_value("Company", {}, "name")
    if not company:
        return
    parent_wh = frappe.db.get_value("Warehouse", {"company": company, "is_group": 1}, "name")
    if not parent_wh:
        return
    for wh_name, is_group in SIGARET_WAREHOUSES:
        if not frappe.db.exists("Warehouse", {"warehouse_name": wh_name, "company": company}):
            frappe.get_doc(
                {
                    "doctype": "Warehouse",
                    "warehouse_name": wh_name,
                    "company": company,
                    "parent_warehouse": parent_wh,
                    "is_group": is_group,
                }
            ).insert(ignore_permissions=True)


def create_default_salary_component():
    if not frappe.db.exists("DocType", "Salary Component"):
        return
    if not frappe.db.exists("Salary Component", "Upah Borongan Sigaret"):
        frappe.get_doc(
            {
                "doctype": "Salary Component",
                "salary_component": "Upah Borongan Sigaret",
                "salary_component_abbr": "UBS",
                "type": "Earning",
            }
        ).insert(ignore_permissions=True)


def create_default_kuota_golongan():
    if not frappe.db.exists("DocType", "Kuota Produksi Golongan"):
        return
    tahun = datetime.date.today().year
    for jenis, gol, b_min, b_max in DEFAULT_KUOTA_GOLONGAN:
        name = f"KQ-{tahun}-{jenis}-{gol}"
        if not frappe.db.exists("Kuota Produksi Golongan", name):
            frappe.get_doc(
                {
                    "doctype": "Kuota Produksi Golongan",
                    "tahun_anggaran": tahun,
                    "jenis_sigaret": jenis,
                    "golongan": gol,
                    "batas_min_batang": b_min,
                    "batas_max_batang": b_max,
                    "ambang_peringatan_persen": 80,
                    "aktif": 1,
                }
            ).insert(ignore_permissions=True)
