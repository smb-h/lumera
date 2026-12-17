import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import store
from chat import reply


class StoreTests(unittest.TestCase):
    def test_log_and_manual_fact_survive(self):
        path = Path(tempfile.mkdtemp()) / "lumera.sqlite"
        row = store.add_log("Nell Okafor", "added", "cover_rule", "glass has no target", path)
        self.assertEqual(row["actor"], "Nell Okafor")
        store.add_manual({
            "fact": "note",
            "value": "line B on PET",
            "stated_by": "Nell Okafor",
        }, path)
        visible = store.apply([{"fact": "packed_litres", "value": "12", "unit": "L", "period_start": "", "period_end": "", "status": "read", "source_file": "a.csv", "source_place": "row 2", "stated_by": "", "stated_on": ""}], path)
        self.assertEqual(visible[-1]["value"], "line B on PET")
        store.set_override(visible[-1]["key"], deleted=1, path=path)
        self.assertEqual(len(store.apply([], path)), 0)
        self.assertEqual(len(store.logs(path)), 1)

    def test_model_failure_uses_the_record(self):
        def boom(*_args, **_kwargs):
            raise TimeoutError("offline")

        result = reply("What did we pay for electricity in October?", [{
            "fact": "electricity_total",
            "value": "56238.89",
            "unit": "USD",
            "period_start": "2026-10-01",
            "period_end": "2026-10-31",
            "status": "read",
            "source_file": "IMG_4471.jpg",
            "source_place": "total_due",
            "stated_by": "Kestrin Energy",
            "stated_on": "2026-11-05",
        }], boom)
        self.assertEqual(result["from"], "record")
        self.assertIn("56238.89", result["answer"])
