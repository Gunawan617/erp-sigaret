frappe.ui.form.on("Pemesanan Pita Cukai CK1", {
    refresh(frm) {
        if (frm.doc.docstatus === 1 && frm.doc.status_ck1 !== "Diterima") {
            frm.add_custom_button(__("Konfirmasi Terima Pita"), () => {
                frm.call("konfirmasi_terima_pita").then(() => {
                    frappe.show_alert({ message: __("Saldo pita cukai berhasil ditambahkan."), indicator: "green" });
                    frm.reload_doc();
                });
            }, __("Aksi Cukai"));
        }
    }
});

frappe.ui.form.on("Pemesanan Pita Cukai CK1 Item", {
    qty_keping(frm, cdt, cdn) {
        const row = locals[cdt][cdn];
        if (!row.stok_pita_cukai) return;
        frappe.db.get_value(
            "Stok Pita Cukai",
            row.stok_pita_cukai,
            ["keping_per_lembar", "isi_kemasan", "tarif_per_batang", "hje_per_bungkus"],
            (r) => {
                if (!r) return;
                const lembar = flt(row.qty_keping) / (flt(r.keping_per_lembar) || 120);
                const batang = flt(row.qty_keping) * (flt(r.isi_kemasan) || 12);
                const cukai = batang * flt(r.tarif_per_batang);
                const ppn = flt(row.qty_keping) * flt(r.hje_per_bungkus) * 0.099;
                frappe.model.set_value(cdt, cdn, "qty_lembar", flt(lembar, 4));
                frappe.model.set_value(cdt, cdn, "qty_batang", flt(batang, 2));
                frappe.model.set_value(cdt, cdn, "tarif_per_batang", flt(r.tarif_per_batang));
                frappe.model.set_value(cdt, cdn, "nilai_cukai", flt(cukai, 2));
                frappe.model.set_value(cdt, cdn, "nilai_ppn_ht", flt(ppn, 2));
            }
        );
    }
});
