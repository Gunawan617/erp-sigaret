frappe.query_reports["Laporan Produksi Harian"] = {
    filters: [
        { fieldname: "dari_tanggal", label: __("Dari Tanggal"), fieldtype: "Date" },
        { fieldname: "sampai_tanggal", label: __("Sampai Tanggal"), fieldtype: "Date" },
        { fieldname: "merek_sigaret", label: __("Merek Sigaret"), fieldtype: "Link", options: "Master Merek Sigaret" }
    ]
};
