import io
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ip_purity import classify, format_table, lookup


class ClassifyTest(unittest.TestCase):
    def test_clean_residential(self):
        entry = {"status": "success", "proxy": False, "hosting": False, "mobile": False}
        self.assertEqual(classify(entry), "clean")

    def test_hosting_wins_over_proxy(self):
        entry = {"status": "success", "proxy": True, "hosting": True, "mobile": False}
        self.assertEqual(classify(entry), "hosting")

    def test_proxy_flagged(self):
        entry = {"status": "success", "proxy": True, "hosting": False, "mobile": False}
        self.assertEqual(classify(entry), "proxy-flagged")

    def test_failed_lookup(self):
        self.assertEqual(classify({"status": "fail", "message": "invalid query"}), "unknown")


class LookupTest(unittest.TestCase):
    def test_lookup_adds_verdict(self):
        payload = json.dumps([{
            "status": "success", "query": "203.0.113.1", "country": "Japan",
            "city": "Tokyo", "isp": "Example ISP", "as": "AS64500 Example",
            "proxy": False, "hosting": False, "mobile": False,
        }]).encode()

        def fake_opener(request, timeout):
            return io.BytesIO(payload)

        results = lookup(["203.0.113.1"], opener=fake_opener)
        self.assertEqual(results[0]["verdict"], "clean")
        self.assertIn("Tokyo, Japan", format_table(results))


if __name__ == "__main__":
    unittest.main()
