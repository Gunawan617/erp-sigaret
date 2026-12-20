frappe.query_reports["Laporan Rekap Gaji Borongan"] = {
    filters: [
        { fieldname: "dari_tanggal", label: __("Dari Tanggal"), fieldtype: "Date" },
        { fieldname: "sampai_tanggal", label: __("Sampai Tanggal"), fieldtype: "Date" },
        {
            fieldname: "jenis_pekerjaan",
            label: __("Jenis Pekerjaan"),
            fieldtype: "Select",
            options: "\nLinting\nGunting\nPacking\nSortir\nIkat Slop/Bal"
        }
    ]
};
