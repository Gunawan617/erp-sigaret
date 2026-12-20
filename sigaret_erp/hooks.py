app_name = "sigaret_erp"
app_title = "Sigaret ERP"
app_publisher = "Sigaret ERP Team"
app_description = (
    "ERP lengkap Pabrik Rokok Sigaret (SKT/SKM) terintegrasi ERPNext v15: "
    "Bahan Baku, Blending, Aging, Produksi, QC, Rework, Maintenance SKM, "
    "Pita Cukai & Bea Cukai (CK-1/2/3/4C/5, LACK, Penundaan, Kuota Golongan), "
    "Payroll & Regu Borongan, serta Distribusi/Sales Canvas."
)
app_email = "admin@sigaret-erp.local"
app_license = "mit"
required_apps = ["erpnext"]

after_install = "sigaret_erp.setup.install.after_install"

doc_events = {
    "Purchase Receipt": {
        "on_submit": "sigaret_erp.utils.erpnext_integration.on_purchase_receipt_submit",
        "on_cancel": "sigaret_erp.utils.erpnext_integration.on_purchase_receipt_cancel",
    },
    "Delivery Note": {
        "validate": "sigaret_erp.utils.erpnext_integration.validate_delivery_note_cukai",
        "on_submit": "sigaret_erp.utils.erpnext_integration.on_delivery_note_submit",
    },
    "Stock Entry": {
        "validate": "sigaret_erp.utils.erpnext_integration.validate_stock_entry_cukai",
    },
}

scheduler_events = {
    "daily": [
        "sigaret_erp.utils.erpnext_integration.check_low_pita_cukai_balance",
        "sigaret_erp.utils.erpnext_integration.check_penundaan_cukai_due",
        "sigaret_erp.utils.erpnext_integration.check_kuota_golongan_warning",
    ]
}

fixtures = [
    {
        "dt": "Role",
        "filters": [
            [
                "name",
                "in",
                [
                    "Sigaret Admin",
                    "Sigaret Gudang",
                    "Sigaret Produksi",
                    "Sigaret Cukai",
                    "Sigaret Payroll",
                    "Sigaret QC",
                    "Sigaret Teknisi",
                    "Sigaret Sales",
                    "Direktur Pabrik",
                ],
            ]
        ],
    }
]
