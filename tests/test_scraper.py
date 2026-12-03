import unittest
from unittest import mock

from scraper import api, index, ninetofive
from scraper.config import company_config, scraper_config


class TestConfig(unittest.TestCase):
    def test_company_identity(self):
        self.assertEqual(company_config["id"], "3947263")
        self.assertEqual(company_config["company"], "CLASIC COMEX SRL")
        self.assertEqual(scraper_config["source"], "9to5.ro")

    def test_prefix_is_9to5_job_url(self):
        self.assertTrue(scraper_config["jobDetailsPrefix"].startswith("https://www.9to5.ro/"))


class TestCompanyFilter(unittest.TestCase):
    def test_accepts_our_company_id(self):
        row = {"meta": {"_company_id": "7134", "_company_name": "SC CLASIC COMEX SRL"}}
        self.assertTrue(ninetofive.belongs_to_company(row))

    def test_rejects_other_company(self):
        row = {"meta": {"_company_id": "3867", "_company_name": "TINERVIS GROUP SRL"}}
        self.assertFalse(ninetofive.belongs_to_company(row))

    def test_rejects_rows_without_meta(self):
        self.assertFalse(ninetofive.belongs_to_company({"meta": []}))


class TestUnavailableSource(unittest.TestCase):
    def test_find_jobs_none_when_source_unavailable(self):
        with mock.patch.object(ninetofive, "fetch_page", side_effect=OSError("offline")):
            self.assertIsNone(ninetofive.find_jobs())

    def test_find_jobs_none_on_bad_payload(self):
        with mock.patch.object(ninetofive, "fetch_page", return_value={}):
            self.assertIsNone(ninetofive.find_jobs())


class TestMapping(unittest.TestCase):
    def test_map_to_job(self):
        job = index.map_to_job(
            {"title": "Vopsitor Auto", "url": "https://www.9to5.ro/loc-de-munca/x/",
              "location": ["Oradea"], "date": "2026-10-31"},
            "2026-12-03T12:00:00Z",
        )
        self.assertEqual(job["cif"], "3947263")
        self.assertEqual(job["company"], "CLASIC COMEX SRL")
        self.assertEqual(job["location"], ["Oradea"])
        self.assertEqual(job["status"], "scraped")

    def test_map_to_job_default_location(self):
        job = index.map_to_job(
            {"title": "Tinichigiu", "url": "https://www.9to5.ro/loc-de-munca/y/"},
            "2026-12-03T12:00:00Z",
        )
        self.assertEqual(job["location"], ["Oradea"])


class TestCleanup(unittest.TestCase):
    def test_only_our_prefix(self):
        existing = [
            {"url": "https://www.9to5.ro/loc-de-munca/vechi/"},
            {"url": "https://mediere.anofm.ro/app/module/mediere/job/1"},
        ]
        stale = api.stale_urls(existing, set(), scraper_config["jobDetailsPrefix"])
        self.assertEqual(stale, [existing[0]["url"]])


if __name__ == "__main__":
    unittest.main()
