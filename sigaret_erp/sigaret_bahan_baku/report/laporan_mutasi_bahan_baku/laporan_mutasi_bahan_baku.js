frappe.query_reports["Laporan Mutasi Bahan Baku"] = {
    filters: [
        { fieldname: "dari_tanggal", label: __("Dari Tanggal"), fieldtype: "Date" },
        { fieldname: "sampai_tanggal", label: __("Sampai Tanggal"), fieldtype: "Date" }
    ]
};
