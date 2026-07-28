import tempfile
import unittest
from datetime import date
from pathlib import Path

from paper_radar.digest import render, write_digest
from paper_radar.models import Paper


class DigestTests(unittest.TestCase):
    def test_escapes_untrusted_metadata(self):
        item = Paper(
            "id", "", "<script>alert(1)</script>", "", (), "J", "2026-01-01",
            'https://example.com/?x="bad"', 3, ("topic",),
        )
        output = render([item], date(2026, 1, 2))
        self.assertNotIn("<script>", output)
        self.assertIn("&lt;script&gt;", output)

    def test_write_digest(self):
        with tempfile.TemporaryDirectory() as directory:
            path = write_digest(Path(directory), "hello", date(2026, 1, 2))
            self.assertEqual(path.read_text(), "hello")
            self.assertEqual(path.name, "2026-01-02.html")


if __name__ == "__main__":
    unittest.main()

