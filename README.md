# CLASIC COMEX SRL - scraper peviitor.ro

Scraper Python pentru joburile publicate de **CLASIC COMEX SRL** (CIF `3947263`) pe
[9to5.ro](https://www.9to5.ro/company/sc-clasic-comex-srl/).
Sursa este API-ul public WordPress `job-listings`, filtrat dupa profilul
firmei (`_company_id = 7134`) si statusul `publish`.
Joburile sunt publicate in API-ul [peviitor.ro](https://api.peviitor.ro).

## Ce face

1. Citeste joburile active ale firmei din API-ul public 9to5.ro.
2. Exclude anunturile cu status `expired` si pe cele mai vechi de 180 de zile.
3. Publica joburile in `POST /v1/scraper/jobs/upload/`.
4. Sterge din peviitor doar joburile proprii (prefixul
   `https://www.9to5.ro/loc-de-munca/`) care nu mai apar in sursa.
5. Daca sursa nu poate fi citita, nu sterge joburile existente.
6. Regenereaza `docs/jobs.md`, `docs/company.json`, `docs/index.html`.

## Rulare

```bash
python -m unittest discover -s tests -v
python -m scraper.index               # dry-run
python -m scraper.index --upload      # publicare + cleanup
```

Fara dependinte externe; necesita Python 3.9+.

## Structura

- `scraper/index.py` - orchestrare.
- `scraper/ninetofive.py` - citirea joburilor de pe 9to5.ro.
- `scraper/api.py` - API-ul peviitor (upload, delete, company core).
- `scraper/job_validator.py`, `scraper/validate_jobs.py` - verificare joburi.
- `scraper/recover.py` - refacerea documentului de companie.
- `scraper/markdown_generator.py` - generarea paginii `docs/`.
- `scraper/config/` - `company.json`, `scraper.json`.
- `tests/`, `docs/`, `ai/`.

## Workflow-uri

| Workflow | Rol |
| --- | --- |
| `job-seeker-ro-spider.yml` | ruleaza zilnic scraperul si publica joburile |
| `automation-testing.yml` | teste la push/PR + verificare company core |
| `job-deep-validate.yml` | verificare saptamanala a URL-urilor de job |
| `automation-template-sync-check.yml` | verifica fisierele obligatorii de template |
| `job-recovery-from-disaster.yml` | reface compania in company core la nevoie |
