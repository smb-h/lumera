import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from shore.extract import build_graph
from shore.service import app

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"


def rows(graph, **match):
    found = []
    for row in graph.facts():
        if all(row.get(key) == value for key, value in match.items()):
            found.append(row)
    return found


class ShoreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graph = build_graph(DATA)

    def test_packing_keeps_duplicate_rows_and_comma_decimals(self):
        packed = rows(self.graph, fact="packed_litres")
        duplicates = [row for row in packed if row["status"] == "duplicate"]
        self.assertEqual(len(duplicates), 5)
        comma = rows(self.graph, fact="packed_litres", source_place="row 4")[0]
        self.assertEqual(comma["value"], "19896")
        self.assertEqual(comma["period_start"], "2026-11-02")
        kinds = {edge["type"] for edge in self.graph.edges}
        self.assertIn("DUPLICATE_OF", kinds)

    def test_october_total_is_actual_and_november_energy_is_estimated(self):
        october = rows(self.graph, source_file="IMG_4471.jpg", fact="electricity_total")[0]
        self.assertEqual(october["value"], "56238.89")
        self.assertEqual(october["unit"], "USD")
        self.assertEqual(october["period_start"], "2026-10-01")
        self.assertEqual(october["period_end"], "2026-10-31")
        self.assertEqual(october["status"], "read")
        november = rows(self.graph, source_file="IMG_4502.jpg", fact="day_energy_07_00_24_00")[0]
        self.assertEqual(november["value"], "293600")
        self.assertEqual(november["status"], "estimated")
        november_total = rows(self.graph, source_file="IMG_4502.jpg", fact="electricity_total")[0]
        self.assertEqual(november_total["status"], "estimated")

    def test_both_price_lists_stay_and_blank_price_is_absent(self):
        prices = rows(self.graph, fact="price.CAN-330-B")
        self.assertEqual(sorted(row["value"] for row in prices), ["106.04", "96.4"])
        listed = [
            row for row in self.graph.facts()
            if row["fact"] == "price.END-202-T" and row["source_place"].startswith("Price list")
        ]
        self.assertEqual(listed, [])
        update = rows(self.graph, fact="price.END-202-T")
        self.assertEqual(len(update), 1)
        self.assertTrue(any(edge["type"] == "SUPERSEDES" for edge in self.graph.edges))

    def test_cover_rules_stay_contradicted(self):
        cover = rows(self.graph, fact="cover_rule")
        self.assertEqual(len(cover), 2)
        self.assertTrue(all(row["status"] == "contradicted" for row in cover))
        self.assertTrue(any(edge["type"] == "CONTRADICTS" for edge in self.graph.edges))

    def test_status_words_match_the_kind_of_claim(self):
        self.assertEqual(rows(self.graph, fact="annual_energy_cost")[0]["status"], "approximate")
        self.assertEqual(rows(self.graph, fact="energy_share")[0]["status"], "approximate")
        self.assertEqual(rows(self.graph, fact="blend_limit")[0]["status"], "unknown")
        speeds = {row["value"]: row["status"] for row in rows(self.graph, fact="filler_speed")}
        self.assertEqual(speeds["A at 60%"], "corrected")
        self.assertEqual(speeds["A and B at 60%"], "read")

    def test_scan_keeps_pilot_claim_and_handwriting_apart(self):
        saving = rows(self.graph, fact="cooling_saving", source_file="scan_20261130_0912.pdf")[0]
        self.assertEqual(saving["status"], "second_hand")
        note = rows(self.graph, source_place="page 2 handwritten")[0]
        self.assertEqual(note["value"], "off")
        self.assertEqual(note["source_file"], "scan_20261130_0912.pdf")

    def test_rebuild_is_stable(self):
        again = build_graph(DATA)
        self.assertEqual(
            [row["id"] for row in self.graph.facts()],
            [row["id"] for row in again.facts()],
        )

    def test_api_extracts_into_the_graph(self):
        client = TestClient(app)
        created = client.post("/extract", json={"data_dir": str(DATA)})
        self.assertEqual(created.status_code, 200)
        facts = client.get("/facts")
        self.assertEqual(facts.status_code, 200)
        self.assertTrue(any(row["value"] == "56238.89" for row in facts.json()))
        graph = client.get("/graph")
        self.assertIn("edges", graph.json())
        csv_text = client.get("/facts.csv")
        self.assertIn("period_start", csv_text.text)


if __name__ == "__main__":
    unittest.main()
