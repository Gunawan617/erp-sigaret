frappe.query_reports["Laporan HPP Produksi"] = {
    filters: [
        { fieldname: "dari_tanggal", label: __("Dari Tanggal"), fieldtype: "Date" },
        { fieldname: "sampai_tanggal", label: __("Sampai Tanggal"), fieldtype: "Date" },
        { fieldname: "biaya_bahan_override", label: __("Estimasi Biaya Bahan/Kemasan"), fieldtype: "Currency" }
    ]
};
