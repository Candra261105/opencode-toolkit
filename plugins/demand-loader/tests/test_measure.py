import importlib.util
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location("measure", Path(__file__).parents[1] / "measure.py")
measure = importlib.util.module_from_spec(spec)
spec.loader.exec_module(measure)


class MeasurementTests(unittest.TestCase):
    def test_descendants_are_counted_once_without_disclosing_arguments(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for pid, parent, cmd in [(1, 0, "npm ccxt-mcp private-token"),
                                     (2, 1, "node child private-token"),
                                     (3, 0, "unrelated")]:
                p = root / str(pid)
                p.mkdir()
                (p / "cmdline").write_text(cmd)
                (p / "status").write_text(f"PPid:\t{parent}\nVmRSS:\t1024 kB\n")
                (p / "smaps_rollup").write_text("Pss: 512 kB\n")
            result = measure.collect(root)
            self.assertEqual(result["processes"], 2)
            self.assertEqual(result["pss_mib"], 1)
            self.assertEqual(result["rss_mib"], 2)
            self.assertNotIn("private-token", str(result))

    def test_missing_pss_is_reported_not_claimed_complete(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "1"
            p.mkdir()
            (p / "cmdline").write_text("ccxt-mcp")
            (p / "status").write_text("PPid: 0\nVmRSS: 1024 kB\n")
            self.assertEqual(measure.collect(Path(tmp))["pss_missing"], 1)


if __name__ == "__main__":
    unittest.main()
