# Note pentru mentenanta (AI)

## Identitate

- Firma: **CLASIC COMEX SRL**, CIF `3947263`.
- Sursa: API-ul public WordPress al 9to5.ro,profili `_company_id = 7134`,
  cu status `publish`.

## Reguli

- Nu sterge joburi din afara prefixului `https://www.9to5.ro/loc-de-munca/`.
- `find_jobs()` intoarce `None` daca API-ul 9to5.ro nu poate fi citit; atunci
  scraperul iese cu eroare si nu atinge joburile existente.
- Anunturile cu status `expired` nu sunt preluate.
- Nu include nume de persoane, telefoane personale sau date din CV-uri.
