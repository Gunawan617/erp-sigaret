frappe.ui.form.on("Mutasi Pita Cukai", {
    stok_pita_cukai(frm) { cek_saldo_mutasi(frm); },
    qty_keping(frm) { cek_saldo_mutasi(frm); }
});

function cek_saldo_mutasi(frm) {
    if (!frm.doc.stok_pita_cukai) return;
    frappe.db.get_value("Stok Pita Cukai", frm.doc.stok_pita_cukai, ["saldo_keping", "isi_kemasan", "keping_per_lembar", "tarif_per_batang"], (r) => {
        if (!r) return;
        const keping = flt(frm.doc.qty_keping);
        const batang = keping * (flt(r.isi_kemasan) || 12);
        const lembar = keping / (flt(r.keping_per_lembar) || 120);
        frm.set_value("qty_lembar", flt(lembar, 4));
        frm.set_value("qty_batang", flt(batang, 2));
        frm.set_value("nilai_cukai", flt(batang * flt(r.tarif_per_batang), 2));
        frm.set_intro(__("Saldo pita saat ini: {0} keping", [r.saldo_keping || 0]), "blue");
    });
}
