# clasic-comex-srl-python-scraper

Scraper Python pentru joburile **CLASIC COMEX SRL** (CIF `3947263`), trimise către
[peviitor.ro](https://peviitor.ro).

Sursa: API-ul public WordPress al [9to5.ro](https://www.9to5.ro/) (`job-listings`), filtrat după
`_company_id = 7134` (profilul cu `_company_cui = 3947263`). Anunțurile expirate (`validThrough`)
și cele mai vechi de 180 de zile sunt excluse.

Repo dedicat deoarece runnerul central nu livrează joburile acestei firme în API
(`/v1/scraper/jobs/?cif=3947263` -> 404 la data verificării, 30.11.2026).

## Rulare

```bash
python scraper.py            # dry run
python scraper.py --upload   # trimite joburile către API
```

Workflow-ul `.github/workflows/scrape.yml` rulează zilnic și la `workflow_dispatch`.
