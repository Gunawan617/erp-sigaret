import json
import py_compile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
APP_DIR = ROOT / "sigaret_erp"


class TestAppIntegrity(unittest.TestCase):
    def test_all_python_files_compile(self):
        py_files = sorted(APP_DIR.rglob("*.py"))
        self.assertGreater(len(py_files), 60)
        for path in py_files:
            py_compile.compile(str(path), doraise=True)

    def test_all_json_files_valid(self):
        json_files = sorted(APP_DIR.rglob("*.json"))
        self.assertGreaterEqual(len(json_files), 55)
        for path in json_files:
            data = json.loads(path.read_text(encoding="utf-8"))
            self.assertIn("doctype", data, f"Missing 'doctype' in {path}")
            self.assertIn("name", data, f"Missing 'name' in {path}")

    def test_doctypes_have_controllers_and_init(self):
        doctype_jsons = sorted(APP_DIR.rglob("doctype/*/*.json"))
        # v2.1 total: 46 + Tembakau Turun Mandor + Kasbon Pekerja = 48 DocTypes
        self.assertEqual(len(doctype_jsons), 48, f"Expected 48 DocTypes (incl. child tables), got {len(doctype_jsons)}")
        for json_path in doctype_jsons:
            data = json.loads(json_path.read_text(encoding="utf-8"))
            self.assertEqual(data["doctype"], "DocType")
            self.assertTrue(len(data["fields"]) > 0)
            self.assertTrue((json_path.parent / "__init__.py").exists(), f"Missing __init__.py in {json_path.parent}")
            self.assertTrue(json_path.with_suffix(".py").exists(), f"Missing controller .py for {json_path}")

    def test_reports_complete(self):
        report_jsons = sorted(APP_DIR.rglob("report/*/*.json"))
        self.assertEqual(len(report_jsons), 10)
        for json_path in report_jsons:
            self.assertTrue(json_path.with_suffix(".py").exists(), f"Missing report .py for {json_path}")
            self.assertTrue(json_path.with_suffix(".js").exists(), f"Missing report .js for {json_path}")

    def test_print_formats_complete(self):
        pf_jsons = sorted(APP_DIR.rglob("print_format/*/*.json"))
        self.assertEqual(len(pf_jsons), 5)
        for json_path in pf_jsons:
            data = json.loads(json_path.read_text(encoding="utf-8"))
            self.assertEqual(data["doctype"], "Print Format")
            self.assertTrue(len(data.get("html", "")) > 50)

    def test_client_scripts_present(self):
        expected_js = [
            "penerimaan_tembakau.js",
            "racikan_blending.js",
            "produksi_harian.js",
            "pemesanan_pita_cukai_ck1.js",
            "laporan_produksi_ck4c.js",
            "mutasi_pita_cukai.js",
            "log_kerja_borongan.js",
            "rekap_upah_borongan.js",
            "tembakau_turun_mandor.js",
            "kasbon_pekerja.js",
            "aging_tembakau.js",
            "rework_reject.js",
            "log_downtime_mesin.js",
            "log_kerja_regu_borongan.js",
            "nota_penjualan_canvas.js",
            "dokumen_cukai_ck5.js",
        ]
        found = {p.name for p in APP_DIR.rglob("doctype/*/*.js")}
        for name in expected_js:
            self.assertIn(name, found, f"Missing client script {name}")

    def test_workspace_links_resolve(self):
        ws_path = APP_DIR / "sigaret_core" / "workspace" / "sigaret_erp" / "sigaret_erp.json"
        ws = json.loads(ws_path.read_text(encoding="utf-8"))

        known_doctypes = {
            json.loads(p.read_text(encoding="utf-8"))["name"]
            for p in APP_DIR.rglob("doctype/*/*.json")
        }
        known_reports = {
            json.loads(p.read_text(encoding="utf-8"))["name"]
            for p in APP_DIR.rglob("report/*/*.json")
        }

        for link in ws["links"]:
            if link.get("type") != "Link":
                continue
            target = link["link_to"]
            if link["link_type"] == "DocType":
                self.assertIn(target, known_doctypes, f"Workspace links unknown DocType: {target}")
            elif link["link_type"] == "Report":
                self.assertIn(target, known_reports, f"Workspace links unknown Report: {target}")


if __name__ == "__main__":
    unittest.main()
