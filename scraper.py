#!/usr/bin/env python3
"""Scraper pentru CLASIC COMEX SRL (CIF 3947263) - peviitor.ro.

Sursa: API-ul public WordPress al 9to5.ro (tip job_listing), filtrat după
_company_id = 7134 (profilul cu _company_cui = 3947263). Sunt excluse
anunțurile expirate (validThrough) și cele mai vechi de 180 de zile.

Repo dedicat deoarece runnerul central nu livrează joburile acestei firme
(GET /v1/scraper/jobs/?cif=3947263 -> 404 la data verificării).
"""

import argparse
import html as H
import json
import re
import urllib.parse
import urllib.request
from datetime import date, datetime, timezone

CIF = "3947263"
COMPANY = "CLASIC COMEX SRL"
LOCATION = "Oradea"
SOURCE = "https://www.9to5.ro/wp-json/wp/v2/job-listings"
COMPANY_ID = "7134"
SEARCH = "CLASIC COMEX"
UPLOAD_URL = "https://api.peviitor.ro/v1/scraper/jobs/upload/"
USER_AGENT = "clasic-comex-srl-python-scraper"
MAX_AGE = 180


def clean(text):
    return H.unescape(" ".join(str(text or "").split())).strip()


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read().decode("utf-8", "replace")


def job_details(link):
    """Citește JSON-LD JobPosting pentru dată/expirare; întoarce dict sau {}."""
    try:
        page = fetch(link)
    except Exception:
        return {}
    for block in re.findall(
        r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>([\s\S]*?)</script>',
        page, re.I,
    ):
        try:
            data = json.loads(block)
        except ValueError:
            continue
        if isinstance(data, dict) and data.get("@type") == "JobPosting":
            return data
    return {}


def find_jobs():
    jobs, seen = [], set()
    page = 1
    today = date.today()
    while True:
        query = urllib.parse.urlencode({"search": SEARCH, "per_page": 100, "page": page})
        rows = json.loads(fetch(f"{SOURCE}?{query}"))
        if not isinstance(rows, list) or not rows:
            break
        for row in rows:
            if row.get("status") != "publish":
                continue
            meta = row.get("meta") or {}
            if str(meta.get("_company_id") or "") != COMPANY_ID:
                continue
            title = clean(H.unescape((row.get("title") or {}).get("rendered")))
            link = row.get("link") or ""
            if not title or not link or link in seen:
                continue
            published = str(row.get("date") or "")[:10]
            details = job_details(link)
            if details:
                published = str(details.get("datePosted") or published)[:10]
                valid_to = str(details.get("validThrough") or "")[:10]
                if valid_to and valid_to < today.isoformat():
                    continue
            try:
                age = (today - date.fromisoformat(published)).days
            except ValueError:
                continue
            if age > MAX_AGE:
                continue
            seen.add(link)
            jobs.append({
                "title": title,
                "url": link,
                "date": published,
                "location": clean(meta.get("_job_location")) or LOCATION,
            })
        if len(rows) < 100:
            break
        page += 1
    return jobs


def build_job(job, scraped_at):
    return {
        "url": job["url"],
        "title": job["title"],
        "company": COMPANY,
        "cif": CIF,
        "location": [job.get("location") or LOCATION] if not isinstance(job.get("location"), list) else job["location"],
        "workmode": "on-site",
        "date": scraped_at,
        "status": "scraped",
    }


def upload(jobs):
    body = json.dumps(jobs, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        UPLOAD_URL, data=body, method="POST",
        headers={"Content-Type": "application/json", "User-Agent": USER_AGENT},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read().decode("utf-8", "replace")


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--upload", action="store_true")
    do_upload = parser.parse_args().upload
    scraped_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    print(f"Sursa: {SOURCE} (company {COMPANY_ID})")
    jobs = find_jobs()
    print(f"Joburi gasite: {len(jobs)}")
    for job in jobs:
        print(f"  - {job['title']} | {job.get('date', '')} | {job['url']}")
    payload = [build_job(job, scraped_at) for job in jobs]
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    if do_upload:
        if payload:
            print("Uploading...")
            print(upload(payload))
        else:
            print("No jobs found - nothing to upload.")
    else:
        print("DRY RUN - nothing was sent. Run with --upload to send the jobs.")


if __name__ == "__main__":
    main()
