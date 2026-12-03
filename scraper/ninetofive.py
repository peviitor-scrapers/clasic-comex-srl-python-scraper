"""Citirea joburilor active ale firmei de pe 9to5.ro.

Sursa este API-ul public WordPress al 9to5.ro (`job-listings`). Filtrul
`status=publish` exclude anunturile expirate, iar `_company_id = 7134`
identifica profilul firmei (CIF 3947263). Sunt ignorate anunturile mai vechi
de `maxAgeDays`.

Daca API-ul nu poate fi citit sau raspunsul nu are formatul asteptat,
`find_jobs()` intoarce `None`; apelantul nu sterge atunci joburile existente.
"""

import html as H
import json
import urllib.error
import urllib.parse
import urllib.request
from datetime import date

from .config import scraper_config

SOURCE = scraper_config["sourceApi"]
SEARCH_TERMS = scraper_config["searchTerms"]
COMPANY_ID = str(scraper_config["companyId"])
COMPANY_NAME = scraper_config["companyName"].upper()
PREFIX = scraper_config["jobDetailsPrefix"]
MAX_AGE = int(scraper_config["maxAgeDays"])
USER_AGENT = scraper_config["userAgent"]


def clean(text):
    return H.unescape(" ".join(str(text or "").split())).strip()


def belongs_to_company(row):
    """True numai pentru anunturile acestei firme (profil 9to5)."""
    meta = row.get("meta")
    if not isinstance(meta, dict):
        return False
    company_id = str(meta.get("_company_id") or "").strip()
    if company_id:
        return company_id == COMPANY_ID
    return COMPANY_NAME in clean(meta.get("_company_name")).upper()


def fetch_page(term, page):
    query = urllib.parse.urlencode({
        "search": term,
        "status": "publish",
        "per_page": 100,
        "page": page,
    })
    request = urllib.request.Request(
        f"{SOURCE}?{query}", headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.loads(response.read().decode("utf-8", "replace"))


def find_jobs():
    """Joburile active sau None daca sursa nu poate fi citita."""
    jobs, seen = [], set()
    today = date.today()
    try:
        for term in SEARCH_TERMS:
            page = 1
            while True:
                rows = fetch_page(term, page)
                if not isinstance(rows, list):
                    return None
                for row in rows:
                    if not isinstance(row, dict) or row.get("status") != "publish":
                        continue
                    if not belongs_to_company(row):
                        continue
                    link = clean(row.get("link"))
                    title = clean((row.get("title") or {}).get("rendered"))
                    if not title or not link or link in seen or not link.startswith(PREFIX):
                        continue
                    published = str(row.get("date") or "")[:10]
                    try:
                        age = (today - date.fromisoformat(published)).days
                    except ValueError:
                        continue
                    if age > MAX_AGE:
                        continue
                    seen.add(link)
                    meta = row.get("meta") or {}
                    jobs.append({
                        "title": title,
                        "url": link,
                        "location": clean(meta.get("_job_location")) or None,
                        "date": published,
                    })
                if len(rows) < 100:
                    break
                page += 1
    except (urllib.error.HTTPError, urllib.error.URLError, OSError, ValueError) as exc:
        print(f"AVERTISMENT: 9to5.ro indisponibil: {exc}")
        return None
    return jobs
