frappe.ui.form.on("Laporan Produksi CK4C", {
    refresh(frm) {
        if (frm.doc.docstatus === 0) {
            frm.add_custom_button(__("Tarik Data Produksi"), () => {
                if (!frm.doc.bulan || !frm.doc.tahun) {
                    frappe.msgprint(__("Pilih Bulan dan Tahun terlebih dahulu."));
                    return;
                }
                frm.call("tarik_data_produksi").then(r => {
                    frm.refresh_field("items");
                    frm.refresh_fields(["total_batang", "total_bungkus", "total_nilai_cukai"]);
                    frappe.show_alert({ message: __("{0} merek berhasil ditarik.", [r.message || 0]), indicator: "green" });
                });
            }, __("Aksi Cukai"));
        }
        if (!frm.is_new()) {
            frm.add_custom_button(__("Export CSV Bea Cukai"), () => {
                window.open(`/api/method/sigaret_erp.api.export_ck4c_csv?docname=${encodeURIComponent(frm.doc.name)}`);
            }, __("Aksi Cukai"));
        }
    }
});
