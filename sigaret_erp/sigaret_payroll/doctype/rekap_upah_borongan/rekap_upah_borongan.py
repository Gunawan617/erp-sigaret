import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt

from sigaret_erp.utils.validators import validate_period_range


class RekapUpahBorongan(Document):
    def validate(self):
        try:
            validate_period_range(self.dari_tanggal, self.sampai_tanggal)
        except ValueError as exc:
            frappe.throw(str(exc))

        if not self.details:
            frappe.throw(_("Minimal 1 baris karyawan wajib diisi."))

        total = 0.0
        for row in self.details:
            diterima = (
                flt(row.upah_borongan)
                + flt(row.premi_hadir)
                + flt(row.tunjangan_lain)
                - flt(row.potongan_kasbon)
                - flt(row.potongan_lain)
            )
            row.total_diterima = round(max(diterima, 0.0), 2)
            total += row.total_diterima

        self.total_karyawan = len(self.details)
        self.total_payroll = round(total, 2)

    @frappe.whitelist()
    def tarik_log_borongan(self):
        from sigaret_erp.api import tarik_rekap_borongan

        rows = tarik_rekap_borongan(str(self.dari_tanggal), str(self.sampai_tanggal))
        self.set("details", [])
        for r in rows:
            kasbon = self._find_active_kasbon(r["employee"])
            self.append(
                "details",
                {
                    "employee": r["employee"],
                    "nama_karyawan": r.get("nama_karyawan") or "",
                    "total_qty": flt(r.get("total_qty")),
                    "total_reject": flt(r.get("total_reject")),
                    "upah_borongan": flt(r.get("upah_borongan")),
                    "potongan_kasbon": kasbon["potongan"],
                    "kasbon_ref": kasbon["ref"],
                },
            )
        self.validate()
        return len(rows)

    def _find_active_kasbon(self, employee: str):
        if not frappe.db.exists("DocType", "Kasbon Pekerja"):
            return {"potongan": 0.0, "ref": None}
        k = frappe.get_all(
            "Kasbon Pekerja",
            filters={"employee": employee, "docstatus": 1, "status_lunas": ["!=", "Lunas"]},
            fields=["name", "potongan_per_periode", "sisa_kasbon"],
            order_by="tanggal_pinjam asc",
            limit=1,
        )
        if not k:
            return {"potongan": 0.0, "ref": None}
        row = k[0]
        cicilan = flt(row.potongan_per_periode) or flt(row.sisa_kasbon)
        return {"potongan": round(min(cicilan, flt(row.sisa_kasbon)), 2), "ref": row.name}

    def on_submit(self):
        self._apply_kasbon_deduction(direction=1)
        settings = frappe.get_cached_doc("Sigaret Settings") if frappe.db.exists("DocType", "Sigaret Settings") else None
        if (
            settings
            and settings.get("auto_push_additional_salary")
            and self.komponen_gaji
            and frappe.db.exists("DocType", "Additional Salary")
        ):
            self._push_additional_salary()

    def on_cancel(self):
        self._apply_kasbon_deduction(direction=-1)
        for row in self.details or []:
            if row.additional_salary_ref and frappe.db.exists("Additional Salary", row.additional_salary_ref):
                add_sal = frappe.get_doc("Additional Salary", row.additional_salary_ref)
                if add_sal.docstatus == 1:
                    add_sal.cancel()

    def _apply_kasbon_deduction(self, direction: int):
        for row in self.details or []:
            if not row.kasbon_ref or flt(row.potongan_kasbon) <= 0:
                continue
            if not frappe.db.exists("Kasbon Pekerja", row.kasbon_ref):
                continue
            k = frappe.get_doc("Kasbon Pekerja", row.kasbon_ref)
            new_paid = max(flt(k.jumlah_terbayar) + (flt(row.potongan_kasbon) * direction), 0.0)
            new_paid = min(new_paid, flt(k.jumlah_kasbon))
            sisa = round(flt(k.jumlah_kasbon) - new_paid, 2)
            status = "Lunas" if sisa <= 0 else ("Sebagian" if new_paid > 0 else "Belum Lunas")
            k.db_set("jumlah_terbayar", round(new_paid, 2))
            k.db_set("sisa_kasbon", sisa)
            k.db_set("status_lunas", status)

    def _push_additional_salary(self):
        for row in self.details:
            if flt(row.total_diterima) <= 0:
                continue
            add_sal = frappe.new_doc("Additional Salary")
            add_sal.employee = row.employee
            add_sal.salary_component = self.komponen_gaji
            add_sal.amount = flt(row.total_diterima)
            add_sal.payroll_date = self.tanggal_bayar or self.sampai_tanggal
            add_sal.insert(ignore_permissions=True)
            add_sal.submit()
            row.db_set("additional_salary_ref", add_sal.name)
