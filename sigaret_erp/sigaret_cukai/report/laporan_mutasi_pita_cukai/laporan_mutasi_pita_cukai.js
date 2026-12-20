frappe.query_reports["Laporan Mutasi Pita Cukai"] = {
    filters: [
        { fieldname: "dari_tanggal", label: __("Dari Tanggal"), fieldtype: "Date" },
        { fieldname: "sampai_tanggal", label: __("Sampai Tanggal"), fieldtype: "Date" },
        { fieldname: "stok_pita_cukai", label: __("Stok Pita Cukai"), fieldtype: "Link", options: "Stok Pita Cukai" }
    ]
};
