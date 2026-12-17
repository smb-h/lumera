import csv
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path

from extract import _xlsx_sheets
from ingest import run

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT.parent / "data"


def files(rows):
    return {row["source_file"]: row for row in rows if row["fact"] == "file"}


def facts(rows):
    return [row for row in rows if row["fact"] != "file"]


class IngestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = run(DATA)

    def test_data_folder_matches_shore_facts(self):
        import sys
        sys.path.insert(0, str(ROOT))
        from shore.extract import build_graph
        from graph import COLUMNS

        shore = [
            {column: row.get(column, "") for column in COLUMNS}
            for row in build_graph(DATA).facts()
        ]
        self.assertEqual(facts(self.rows), shore)
        self.assertEqual(len(shore), 211)

    def test_each_source_file_has_a_row(self):
        found = files(self.rows)
        self.assertEqual(found["ERP_export_packing_Nov2026.csv"]["value"], "112")
        self.assertEqual(found["ERP_export_packing_Nov2026.csv"]["status"], "read")
        self.assertEqual(found["Halvorsen_price_list_2026.xlsx"]["value"], "26")
        self.assertEqual(found["IMG_4471.jpg"]["status"], "read")
        self.assertEqual(found["IMG_4471.jpg"]["value"], "12")
        self.assertEqual(found["IMG_4471.json"]["value"], "0")
        self.assertEqual(found["IMG_4471.json"]["status"], "read")
        self.assertIn("IMG_4471.jpg", found["IMG_4471.json"]["source_place"])
        self.assertEqual(found["scan_20261130_0912.pdf"]["value"], "14")
        self.assertEqual(found["shift-leads-group-chat.txt"]["value"], "35")
        self.assertTrue(all(row["status"] in {"read", "refused"} for row in found.values()))

    def test_unknown_file_is_refused_and_not_guessed(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "note.bin").write_text("56238.89\n", encoding="utf-8")
            (root / "odd.csv").write_text("foo,bar\n1,2\n", encoding="utf-8")
            (root / "photo.jpg").write_bytes(b"not a photo")
            rows = run(root)
        self.assertEqual(facts(rows), [])
        found = files(rows)
        self.assertEqual(found["note.bin"]["status"], "refused")
        self.assertIn("unknown file kind", found["note.bin"]["source_place"])
        self.assertEqual(found["odd.csv"]["status"], "refused")
        self.assertIn("packing columns", found["odd.csv"]["source_place"])
        self.assertEqual(found["photo.jpg"]["status"], "refused")
        self.assertIn("no text reading", found["photo.jpg"]["source_place"])

    def test_comma_separated_packing_export_is_read(self):
        header = "Prod. order,Material,Material description,Line,Posting date,Qty,UoM,Plant batch,Entered by"
        line = "PO-1,CL-P15,Classic,A,2026-11-02,12.5,L,B1,PACK-A1"
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "pack.csv"
            path.write_text(header + "\n" + line + "\n", encoding="utf-8")
            rows = run(folder)
        packed = facts(rows)
        self.assertEqual(len(packed), 1)
        self.assertEqual(packed[0]["value"], "12.5")
        self.assertEqual(packed[0]["period_start"], "2026-11-02")
        self.assertEqual(files(rows)["pack.csv"]["status"], "read")
        self.assertEqual(files(rows)["pack.csv"]["value"], "1")

    def test_same_folder_twice_is_the_same_file(self):
        self.assertEqual(run(DATA), self.rows)

    def test_xlsx_shared_strings_are_read(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "book.xlsx"
            with zipfile.ZipFile(path, "w") as book:
                book.writestr("xl/workbook.xml", "<workbook xmlns=\"http://schemas.openxmlformats.org/spreadsheetml/2006/main\"><sheets><sheet name=\"Only\"/></sheets></workbook>")
                book.writestr("xl/sharedStrings.xml", "<sst xmlns=\"http://schemas.openxmlformats.org/spreadsheetml/2006/main\"><si><t>Hello</t></si></sst>")
                book.writestr("xl/worksheets/sheet1.xml", "<worksheet xmlns=\"http://schemas.openxmlformats.org/spreadsheetml/2006/main\"><sheetData><row><c r=\"A1\" t=\"s\"><v>0</v></c></row></sheetData></worksheet>")
            sheets = _xlsx_sheets(path)
        self.assertEqual(sheets[0][1][1]["A"], "Hello")

    def test_docker_image_writes_the_same_rows(self):
        probe = subprocess.run(["docker", "info"], capture_output=True)
        if probe.returncode != 0:
            self.skipTest("docker is not running")
        image = "lumera-shallows"
        folder = Path(__file__).resolve().parents[1]
        build = subprocess.run(
            ["docker", "build", "-t", image, str(folder)],
            capture_output=True,
            text=True,
        )
        self.assertEqual(build.returncode, 0, build.stderr[-500:])
        with tempfile.TemporaryDirectory() as out_dir:
            run = subprocess.run(
                [
                    "docker", "run", "--rm",
                    "-v", f"{DATA}:/data:ro",
                    "-v", f"{out_dir}:/out",
                    image, "/data", "/out/out.csv",
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(run.returncode, 0, run.stderr[-500:])
            self.assertEqual(run.stdout.strip(), "211")
            with (Path(out_dir) / "out.csv").open(encoding="utf-8") as handle:
                written = list(csv.DictReader(handle))
        self.assertEqual(written, self.rows)
