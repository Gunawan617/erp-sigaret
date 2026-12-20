import unittest

from sigaret_erp.utils.calculations import (
    calculate_aging_loss,
    calculate_downtime_oee,
    calculate_efisiensi_produksi,
    calculate_fee_mandor,
    calculate_hpp_per_batang,
    calculate_kuota_golongan_status,
    calculate_netto_berat,
    calculate_nilai_cukai,
    calculate_penundaan_jatuh_tempo,
    calculate_pita_cukai_from_keping,
    calculate_pph21_ter_estimasi,
    calculate_regu_borongan_split,
    calculate_rekonsiliasi_mandor,
    calculate_rework_yield,
    calculate_susut_blending,
    calculate_upah_borongan,
    convert_batang_to_units,
    convert_units_to_batang,
    validate_pita_merek_compatibility,
)
from sigaret_erp.utils.exsis_export import generate_ck4c_csv, generate_mutasi_pita_csv
from sigaret_erp.utils.validators import is_valid_nppbkc, validate_period_range


class TestSigaretCalculations(unittest.TestCase):
    def test_convert_batang_to_units_skt12(self):
        res = convert_batang_to_units(2400, isi_per_bungkus=12, bungkus_per_slop=10, slop_per_bal=20)
        self.assertEqual(res.batang, 2400)
        self.assertEqual(res.bungkus, 200)
        self.assertEqual(res.slop, 20)
        self.assertEqual(res.bal, 1)

    def test_convert_units_to_batang(self):
        batang = convert_units_to_batang(bungkus=5, slop=2, bal=1, isi_per_bungkus=16, bungkus_per_slop=10, slop_per_bal=20)
        self.assertEqual(batang, 3600)

    def test_calculate_netto_berat(self):
        self.assertEqual(calculate_netto_berat(125.5, 5.25), 120.25)
        with self.assertRaises(ValueError):
            calculate_netto_berat(10, 12)

    def test_calculate_susut_blending(self):
        res = calculate_susut_blending(100, 96.5)
        self.assertEqual(res["susut_kg"], 3.5)
        self.assertEqual(res["susut_persen"], 3.5)
        self.assertEqual(res["yield_persen"], 96.5)

    def test_calculate_aging_loss(self):
        res = calculate_aging_loss(1000, 970, umur_hari=90)
        self.assertEqual(res["susut_kg"], 30.0)
        self.assertEqual(res["susut_persen"], 3.0)
        self.assertEqual(res["susut_per_bulan_persen"], 1.0)

    def test_calculate_rework_yield(self):
        res = calculate_rework_yield(50, 42.5)
        self.assertEqual(res["waste_kg"], 7.5)
        self.assertEqual(res["yield_persen"], 85.0)

    def test_calculate_nilai_cukai(self):
        res = calculate_nilai_cukai(1200, 122, ppn_ht_persen=9.9, hje_per_bungkus=15000, isi_per_bungkus=12)
        self.assertEqual(res["nilai_cukai"], 146400.0)
        self.assertEqual(res["nilai_ppn_ht"], 148500.0)

    def test_calculate_pita_cukai_from_keping(self):
        res = calculate_pita_cukai_from_keping(240, keping_per_lembar=120, isi_per_bungkus=12)
        self.assertEqual(res["qty_lembar"], 2.0)
        self.assertEqual(res["qty_batang"], 2880.0)

    def test_calculate_kuota_golongan_status(self):
        self.assertEqual(calculate_kuota_golongan_status(300, 500)["status"], "Aman")
        self.assertEqual(calculate_kuota_golongan_status(420, 500)["status"], "Peringatan Mendekati Batas")
        self.assertEqual(calculate_kuota_golongan_status(510, 500)["status"], "Melebihi Batas Golongan")

    def test_calculate_upah_borongan(self):
        res = calculate_upah_borongan(4500, 500, 45000, "Ribu Batang", 5000)
        self.assertEqual(res["upah_bersih"], 177500.0)

    def test_calculate_regu_borongan_split_exact_sum(self):
        shares = calculate_regu_borongan_split(100000, [50, 30, 20])
        self.assertEqual(shares, [50000.0, 30000.0, 20000.0])
        odd_shares = calculate_regu_borongan_split(100000, [1, 1, 1])
        self.assertEqual(sum(odd_shares), 100000.0)

    def test_calculate_pph21_ter_estimasi(self):
        self.assertEqual(calculate_pph21_ter_estimasi(4500000, "A")["pph21_estimasi"], 0.0)
        res = calculate_pph21_ter_estimasi(8000000, "A")
        self.assertEqual(res["tarif_persen"], 1.5)
        self.assertEqual(res["pph21_estimasi"], 120000.0)

    def test_calculate_hpp_per_batang(self):
        res = calculate_hpp_per_batang(100000, 50000, 120000, 30000, 20000, total_batang=1000, isi_per_bungkus=12)
        self.assertEqual(res["total_biaya"], 320000.0)
        self.assertEqual(res["hpp_per_batang"], 320.0)
        self.assertEqual(res["hpp_per_bungkus"], 3840.0)

    def test_calculate_efisiensi_produksi(self):
        res = calculate_efisiensi_produksi(10000, 9500, 500)
        self.assertEqual(res["pencapaian_persen"], 95.0)
        self.assertEqual(res["reject_persen"], 5.0)

    def test_calculate_downtime_oee(self):
        res = calculate_downtime_oee(480, 48, output_aktual_batang=43200, kapasitas_ideal_per_menit=100, output_reject_batang=432)
        self.assertEqual(res["run_time_menit"], 432.0)
        self.assertEqual(res["availability_persen"], 90.0)
        self.assertEqual(res["performance_persen"], 100.0)
        self.assertEqual(res["quality_persen"], 99.0)
        self.assertEqual(res["oee_persen"], 89.1)

    def test_calculate_penundaan_jatuh_tempo(self):
        self.assertEqual(calculate_penundaan_jatuh_tempo("2026-12-30", "2026-12-01")["status_jatuh_tempo"], "Aktif")
        self.assertEqual(calculate_penundaan_jatuh_tempo("2026-12-05", "2026-12-01")["status_jatuh_tempo"], "Segera Jatuh Tempo")
        self.assertEqual(calculate_penundaan_jatuh_tempo("2026-11-30", "2026-12-01")["status_jatuh_tempo"], "Terlambat / Jatuh Tempo")

    def test_exsis_csv_exports(self):
        ck4c = generate_ck4c_csv(
            {"nppbkc": "0123.1.1.045", "kppbc": "Kudus", "no_ck4c": "CK4C-1", "bulan": 12, "tahun": 2026},
            [{"merek_sigaret": "SKT12", "jenis_sigaret": "SKT", "golongan": "III", "total_batang": 1200, "total_bungkus": 100, "tarif_per_batang": 122, "nilai_cukai": 146400}],
        )
        self.assertIn("NPPBKC;KPPBC;NO_CK4C", ck4c)
        self.assertIn("SKT12", ck4c)

        mut = generate_mutasi_pita_csv(
            [{"tanggal": "2026-12-01", "name": "MPC-1", "jenis_transaksi": "Dipakai Produksi", "stok_pita_cukai": "PC-2026-I", "merek_sigaret": "SKT12", "referensi_dokumen": "PRD-1", "qty_lembar": 1, "qty_keping": 120, "qty_batang": 1440, "nilai_cukai": 175680}]
        )
        self.assertIn("MPC-1", mut)

    def test_calculate_fee_mandor(self):
        self.assertEqual(calculate_fee_mandor(15000, 2000, "Ribu Batang"), 30000.0)
        self.assertEqual(calculate_fee_mandor(500, 10, "Batang"), 5000.0)

    def test_calculate_rekonsiliasi_mandor(self):
        res_ok = calculate_rekonsiliasi_mandor(10.0, 2.0, standar_gram_per_batang=1.6, hasil_batang_aktual=5000)
        self.assertEqual(res_ok["tembakau_terpakai_kg"], 8.0)
        self.assertEqual(res_ok["estimasi_hasil_batang"], 5000.0)
        self.assertEqual(res_ok["status_rekonsiliasi"], "Sesuai")

        res_kurang = calculate_rekonsiliasi_mandor(10.0, 2.0, standar_gram_per_batang=1.6, hasil_batang_aktual=4500)
        self.assertEqual(res_kurang["status_rekonsiliasi"], "Selisih Kurang")
        self.assertEqual(res_kurang["selisih_batang"], -500.0)

    def test_validate_pita_merek_compatibility(self):
        self.assertEqual(
            validate_pita_merek_compatibility("SKT", "III", 12, "SKT", "III", 12),
            [],
        )
        errs = validate_pita_merek_compatibility("SKT", "III", 12, "SKM", "II", 16)
        self.assertEqual(len(errs), 3)

    def test_validators(self):
        self.assertTrue(is_valid_nppbkc("0123.1.1.045"))
        self.assertFalse(is_valid_nppbkc(""))
        validate_period_range("2026-12-01", "2026-12-31")
        with self.assertRaises(ValueError):
            validate_period_range("2026-12-31", "2026-12-01")


if __name__ == "__main__":
    unittest.main()
