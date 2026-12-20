frappe.query_reports["Laporan Penundaan Cukai"] = {
    filters: [
        {
            fieldname: "status_pelunasan",
            label: __("Status Pelunasan"),
            fieldtype: "Select",
            options: "\nBelum Lunas\nSebagian\nLunas"
        }
    ]
};
