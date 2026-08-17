import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from main import extract_fields, route_claim


class ClaimsAgentTests(unittest.TestCase):
    def test_fast_track(self):
        text = Path("sample_documents/claim_fast_track.txt").read_text()
        fields = extract_fields(text)
        _, route, _ = route_claim(fields)
        self.assertEqual(route, "Fast-track")

    def test_manual_review(self):
        text = Path("sample_documents/claim_manual_review.txt").read_text()
        fields = extract_fields(text)
        missing, route, _ = route_claim(fields)
        self.assertIn("initial_estimate", missing)
        self.assertEqual(route, "Manual review")

    def test_investigation(self):
        text = Path("sample_documents/claim_investigation.txt").read_text()
        fields = extract_fields(text)
        _, route, _ = route_claim(fields)
        self.assertEqual(route, "Investigation Flag")

    def test_specialist(self):
        text = Path("sample_documents/claim_specialist.txt").read_text()
        fields = extract_fields(text)
        _, route, _ = route_claim(fields)
        self.assertEqual(route, "Specialist Queue")


if __name__ == "__main__":
    unittest.main()
