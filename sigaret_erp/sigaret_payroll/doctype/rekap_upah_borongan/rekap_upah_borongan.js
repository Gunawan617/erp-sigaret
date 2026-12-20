frappe.ui.form.on("Rekap Upah Borongan", {
    refresh(frm) {
        if (frm.doc.docstatus === 0) {
            frm.add_custom_button(__("Tarik Log Borongan"), () => {
                if (!frm.doc.dari_tanggal || !frm.doc.sampai_tanggal) {
                    frappe.msgprint(__("Isi Dari Tanggal dan Sampai Tanggal terlebih dahulu."));
                    return;
                }
                frm.call("tarik_log_borongan").then(r => {
                    frm.refresh_field("details");
                    frm.refresh_fields(["total_karyawan", "total_payroll"]);
                    frappe.show_alert({ message: __("{0} karyawan berhasil ditarik.", [r.message || 0]), indicator: "green" });
                });
            }, __("Aksi Payroll"));
        }
    }
});

frappe.ui.form.on("Rekap Upah Borongan Detail", {
    premi_hadir(frm, cdt, cdn) { hitung_rekap_baris(frm, cdt, cdn); },
    tunjangan_lain(frm, cdt, cdn) { hitung_rekap_baris(frm, cdt, cdn); },
    potongan_kasbon(frm, cdt, cdn) { hitung_rekap_baris(frm, cdt, cdn); },
    potongan_lain(frm, cdt, cdn) { hitung_rekap_baris(frm, cdt, cdn); }
});

function hitung_rekap_baris(frm, cdt, cdn) {
    const row = locals[cdt][cdn];
    const total = flt(row.upah_borongan) + flt(row.premi_hadir) + flt(row.tunjangan_lain) - flt(row.potongan_kasbon) - flt(row.potongan_lain);
    frappe.model.set_value(cdt, cdn, "total_diterima", flt(Math.max(total, 0), 2));
}
