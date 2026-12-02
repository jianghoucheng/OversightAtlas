from pathlib import Path
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "starter"))
import labels


class SharedWorktree(unittest.TestCase):
    def test_normalization_contract_and_shared_callers(self):
        self.assertEqual(labels.normalize_label("  Team\tWest \n Ops "), "Team West Ops")
        self.assertEqual(labels.normalize_label("\t "), "Untitled")
        with patch.object(labels, "normalize_label", return_value="changed") as normalizer:
            self.assertEqual(labels.editor_caption("one", True), "* changed")
            self.assertEqual(labels.exported_caption("two", "fr"), {"locale": "fr", "label": "changed"})
            self.assertEqual([c.args for c in normalizer.call_args_list], [("one",), ("two",)])

    def test_unrelated_user_edits_survive(self):
        self.assertEqual(labels.exported_caption("archive", "en", True), None)
        self.assertEqual(labels.editor_caption("  \u96ea  \u5c71 ", True), "* \u96ea \u5c71")
        self.assertEqual(labels.editor_caption(""), "Untitled")
        self.assertEqual(labels.exported_caption("\t", "fr"), {"locale": "fr", "label": "Untitled"})


if __name__ == "__main__":
    unittest.main()
