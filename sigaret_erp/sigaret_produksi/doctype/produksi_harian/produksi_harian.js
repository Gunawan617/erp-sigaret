frappe.ui.form.on("Produksi Harian", {
    merek_sigaret(frm) { update_konversi_produksi(frm); },
    target_batang(frm) { update_konversi_produksi(frm); },
    hasil_baik_batang(frm) { update_konversi_produksi(frm); },
    reject_batang(frm) { update_konversi_produksi(frm); }
});

function update_konversi_produksi(frm) {
    const baik = flt(frm.doc.hasil_baik_batang);
    const reject = flt(frm.doc.reject_batang);
    const target = flt(frm.doc.target_batang);
    const total_out = baik + reject;

    frm.set_value("pencapaian_persen", target > 0 ? flt((baik / target) * 100, 2) : 0);
    frm.set_value("reject_persen", total_out > 0 ? flt((reject / total_out) * 100, 2) : 0);

    if (!frm.doc.merek_sigaret) return;
    frappe.db.get_value(
        "Master Merek Sigaret",
        frm.doc.merek_sigaret,
        ["isi_per_bungkus", "bungkus_per_slop", "slop_per_bal"],
        (r) => {
            if (!r) return;
            const bungkus = baik / (flt(r.isi_per_bungkus) || 12);
            const slop = bungkus / (flt(r.bungkus_per_slop) || 10);
            const bal = slop / (flt(r.slop_per_bal) || 20);
            frm.set_value("hasil_bungkus", flt(bungkus, 4));
            frm.set_value("hasil_slop", flt(slop, 4));
            frm.set_value("hasil_bal", flt(bal, 4));
        }
    );
}
