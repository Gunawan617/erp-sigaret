"""
Setup otomatis Workflow approval berjenjang untuk dokumen Bea Cukai (CK-1 & CK-4C).
Dipanggil dari `sigaret_erp.setup.install.after_install`.
"""

from __future__ import annotations

import frappe


WORKFLOW_STATES = [
    ("Draft", "Warning"),
    ("Menunggu Persetujuan", "Info"),
    ("Disetujui", "Success"),
    ("Ditolak", "Danger"),
]

WORKFLOW_ACTIONS = ["Ajukan", "Setujui", "Tolak", "Kembalikan ke Draft"]


def setup_workflows():
    for state_name, style in WORKFLOW_STATES:
        if not frappe.db.exists("Workflow State", state_name):
            frappe.get_doc({"doctype": "Workflow State", "workflow_state_name": state_name, "style": style}).insert(
                ignore_permissions=True
            )

    for action_name in WORKFLOW_ACTIONS:
        if not frappe.db.exists("Workflow Action Master", action_name):
            frappe.get_doc({"doctype": "Workflow Action Master", "workflow_action_name": action_name}).insert(
                ignore_permissions=True
            )

    _ensure_approval_workflow("Approval CK1", "Pemesanan Pita Cukai CK1")
    _ensure_approval_workflow("Approval CK4C", "Laporan Produksi CK4C")


def _ensure_approval_workflow(workflow_name: str, document_type: str):
    if frappe.db.exists("Workflow", workflow_name):
        return
    if not frappe.db.exists("DocType", document_type):
        return

    wf = frappe.get_doc(
        {
            "doctype": "Workflow",
            "workflow_name": workflow_name,
            "document_type": document_type,
            "is_active": 1,
            "workflow_state_field": "workflow_state",
            "states": [
                {"state": "Draft", "doc_status": "0", "allow_edit": "Sigaret Cukai"},
                {"state": "Menunggu Persetujuan", "doc_status": "0", "allow_edit": "Direktur Pabrik"},
                {"state": "Disetujui", "doc_status": "1", "allow_edit": "Direktur Pabrik"},
                {"state": "Ditolak", "doc_status": "0", "allow_edit": "Sigaret Cukai"},
            ],
            "transitions": [
                {
                    "state": "Draft",
                    "action": "Ajukan",
                    "next_state": "Menunggu Persetujuan",
                    "allowed": "Sigaret Cukai",
                },
                {
                    "state": "Menunggu Persetujuan",
                    "action": "Setujui",
                    "next_state": "Disetujui",
                    "allowed": "Direktur Pabrik",
                },
                {
                    "state": "Menunggu Persetujuan",
                    "action": "Tolak",
                    "next_state": "Ditolak",
                    "allowed": "Direktur Pabrik",
                },
                {
                    "state": "Ditolak",
                    "action": "Kembalikan ke Draft",
                    "next_state": "Draft",
                    "allowed": "Sigaret Cukai",
                },
            ],
        }
    )
    wf.insert(ignore_permissions=True)
