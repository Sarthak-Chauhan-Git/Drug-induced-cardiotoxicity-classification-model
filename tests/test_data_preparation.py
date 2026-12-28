import io
import importlib.util
import unittest
from pathlib import Path
from unittest.mock import patch

from data_paths import FILES, checked_paths, resolve_dataset_paths
from audit_splits import summarize_smiles, overlap_report


class PathTests(unittest.TestCase):
    def test_accepts_root_or_parent(self):
        def fake_dir(path):
            return str(path).replace("\\", "/").endswith("fixture/Paper_data")
        with patch.object(Path, "is_dir", fake_dir), patch.object(Path, "is_file", return_value=True):
            actual = checked_paths("fixture")
            self.assertEqual(set(actual), set(FILES))
            self.assertEqual(actual["SMILES_TRAIN"].name, "train_validation_pipe1.csv")
            self.assertIn("Paper_data", actual["FP_TEST3"].parts)

    def test_reports_missing_files(self):
        with patch.object(Path, "is_dir", return_value=False), patch.object(Path, "is_file", return_value=False):
            with self.assertRaisesRegex(FileNotFoundError, "train_validation_pipe1.csv"):
                checked_paths("missing")

    def test_explicit_location_does_not_download(self):
        with patch("data_paths.checked_paths", return_value={"sentinel": Path("local")}) as checked:
            result = resolve_dataset_paths("local", allow_download=True)
            checked.assert_called_once_with("local")
            self.assertIn("sentinel", result)


class SplitAuditTests(unittest.TestCase):
    def test_exact_overlap_and_invalid_labels_aggregate(self):
        train = summarize_smiles(io.StringIO("SMILES,Activity\nCCO,1\nCCO,1\n,0\nCCN,\n"))
        test = summarize_smiles(io.StringIO("smiles,Label\nCCO,1\nCCC,0\n"))
        report = overlap_report({"train": train, "test": test})
        self.assertEqual(report["splits"]["train"]["duplicate_exact_smiles_rows"], 1)
        self.assertEqual(report["splits"]["train"]["blank_smiles_rows"], 1)
        self.assertEqual(report["splits"]["train"]["class_counts"]["missing_or_other"], 1)
        self.assertEqual(report["pairwise_distinct_overlap"]["train__test"]["exact"], 1)
        self.assertNotIn("CCO", str(report))

    def test_required_column_missing(self):
        with self.assertRaisesRegex(ValueError, "SMILES column"):
            summarize_smiles(io.StringIO("molecule,Label\na,1\n"))

    @unittest.skipUnless(importlib.util.find_spec("rdkit"), "RDKit optional locally")
    def test_canonical_equivalence_and_scaffold_overlap(self):
        train = summarize_smiles(io.StringIO("SMILES,Label\nCCO,1\nCc1ccccc1,0\n"), chemistry=True)
        test = summarize_smiles(io.StringIO("SMILES,Label\nOCC,1\nOc1ccccc1,0\n"), chemistry=True)
        compared = overlap_report({"train": train, "test": test})["pairwise_distinct_overlap"]["train__test"]
        self.assertEqual(compared, {"exact": 0, "canonical": 1, "scaffold": 1})


if __name__ == "__main__":
    unittest.main()
