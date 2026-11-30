import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import scraper  # noqa: E402


class TestScraper(unittest.TestCase):
    def test_constants(self):
        self.assertEqual(scraper.CIF, "3947263")
        self.assertTrue(scraper.COMPANY)
        self.assertEqual(scraper.COMPANY_ID, "7134")
        self.assertTrue(scraper.UPLOAD_URL.startswith("https://"))

    def test_build_job(self):
        job = scraper.build_job(
            {"title": "Test Job", "url": "https://example.com/job",
             "date": "2026-11-30", "location": ["Oradea"]},
            "2026-11-30T12:00:00Z",
        )
        self.assertEqual(job["cif"], scraper.CIF)
        self.assertEqual(job["company"], scraper.COMPANY)
        self.assertEqual(job["title"], "Test Job")
        self.assertEqual(job["status"], "scraped")
        self.assertEqual(job["location"], ["Oradea"])


if __name__ == "__main__":
    unittest.main()
