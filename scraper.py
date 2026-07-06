"""
scraper.py
==========
Scrapes Wikipedia for descriptions of:
  - Medications found in healthcare_dataset.csv
  - Diseases (Medical Conditions) found in healthcare_dataset.csv

Saves results to:
  - scraped_medications.json
  - scraped_diseases.json

Also appends new RDF triples (hc:description, hc:wikiUrl) into healthcare.ttl.

Usage:
    python scraper.py
"""

import json
import time

import pandas as pd
import requests
from rdflib import Graph, Namespace, Literal, RDF
from rdflib.namespace import OWL

# ============================================================
# CONFIG
# ============================================================

DATASET_PATH   = "healthcare_dataset.csv"
MEDICATION_COL = "Medication"
DISEASE_COL    = "Medical Condition"
TTL_PATH       = "healthcare.ttl"
MED_OUTPUT     = "scraped_medications.json"
DISEASE_OUTPUT = "scraped_diseases.json"

# Wikipedia REST API — no API key needed, completely free
WIKI_API = "https://en.wikipedia.org/api/rest_v1/page/summary/{title}"

# Courtesy delay between requests so we don't hammer Wikipedia
REQUEST_DELAY = 1.0   # seconds

HC  = Namespace("http://127.0.0.1:5000/db/")
GEO = Namespace("http://www.opengis.net/ont/geosparql#")


# ============================================================
# WIKIPEDIA HELPER
# ============================================================

def slugify(name: str) -> str:
    """Convert a name to a Wikipedia-friendly title slug."""
    return name.strip().replace(" ", "_")


def fetch_wikipedia_summary(name: str) -> dict:
    """
    Fetch the extract (summary) of a Wikipedia article.
    Returns a dict with keys: name, wiki_title, description, url
    Returns None if the article is not found.
    """
    slug = slugify(name)
    url  = WIKI_API.format(title=slug)

    try:
        resp = requests.get(url, timeout=10, headers={
            "User-Agent": "SemanticHealthcareBot/1.0 (educational project)"
        })

        if resp.status_code == 200:
            data = resp.json()

            # Skip disambiguation pages
            if data.get("type") == "disambiguation":
                print(f"  [~] '{name}' is a disambiguation page — skipping")
                return None

            return {
                "name":        name,
                "wiki_title":  data.get("title", ""),
                "description": data.get("extract", "")[:500],   # first 500 chars
                "url":         data.get("content_urls", {})
                                   .get("desktop", {})
                                   .get("page", "")
            }

        elif resp.status_code == 404:
            print(f"  [x] '{name}' not found on Wikipedia")
            return None

        else:
            print(f"  [!] Unexpected status {resp.status_code} for '{name}'")
            return None

    except requests.RequestException as e:
        print(f"  [!] Request error for '{name}': {e}")
        return None


# ============================================================
# SCRAPE FUNCTION
# ============================================================

def scrape_items(names: list, label: str) -> list:
    """
    Scrape Wikipedia summaries for a list of names.
    Returns a list of result dicts.
    """
    results = []
    total   = len(names)

    print(f"\n{'='*55}")
    print(f"  Scraping {label} ({total} unique items)")
    print(f"{'='*55}")

    for i, name in enumerate(names, start=1):
        print(f"  [{i}/{total}] {name} ...", end=" ", flush=True)
        result = fetch_wikipedia_summary(name)

        if result:
            print(f"OK — {len(result['description'])} chars")
            results.append(result)
        else:
            # Fallback: try with "(medication)" or "(disease)" appended
            singular = label.lower().rstrip("s")
            fallback_name = f"{name} ({singular})"
            print(f"trying fallback '{fallback_name}' ...", end=" ", flush=True)
            result = fetch_wikipedia_summary(fallback_name)
            if result:
                result["name"] = name   # keep original name
                print(f"OK (fallback) — {len(result['description'])} chars")
                results.append(result)
            else:
                print("not found — skipping")

        time.sleep(REQUEST_DELAY)

    return results


# ============================================================
# RDF ENRICHMENT
# ============================================================

def enrich_rdf(medications: list, diseases: list):
    """
    Load the existing healthcare.ttl, add hc:description and
    hc:wikiUrl triples for medications and diseases, then save.
    """
    print(f"\n{'='*55}")
    print("  Enriching RDF Knowledge Graph with scraped data")
    print(f"{'='*55}")

    g = Graph()

    try:
        g.parse(TTL_PATH, format="turtle")
        print(f"  Loaded {len(g)} triples from {TTL_PATH}")
    except Exception as e:
        print(f"  [!] Could not load {TTL_PATH}: {e}")
        print("      Skipping RDF enrichment.")
        return

    # ---- define new datatype properties ----
    for prop in [HC.description, HC.wikiUrl]:
        g.add((prop, RDF.type, OWL.DatatypeProperty))

    added = 0

    # ---- enrich medications ----
    # rdf_converter uses HC["MedicationN"] as the node, but we can also
    # add triples on a canonical medication-name node for reuse.
    for item in medications:
        med_node = HC[f"Medication_{item['name'].replace(' ', '_').replace('/', '_')}"]

        if item.get("description"):
            g.add((med_node, HC.description, Literal(item["description"])))
            added += 1

        if item.get("url"):
            g.add((med_node, HC.wikiUrl, Literal(item["url"])))
            added += 1

    # ---- enrich diseases ----
    for item in diseases:
        dis_node = HC[item["name"].replace(" ", "_").replace("/", "_")]

        if item.get("description"):
            g.add((dis_node, HC.description, Literal(item["description"])))
            added += 1

        if item.get("url"):
            g.add((dis_node, HC.wikiUrl, Literal(item["url"])))
            added += 1

    g.serialize(destination=TTL_PATH, format="turtle")
    print(f"  Added {added} new triples → saved to {TTL_PATH}")
    print(f"  Total triples now: {len(g)}")


# ============================================================
# MAIN
# ============================================================

def main():
    print("\n" + "=" * 55)
    print("   SEMANTIC HEALTHCARE — WIKIPEDIA SCRAPER")
    print("=" * 55)

    # ------ Load CSV ------
    try:
        df = pd.read_csv(DATASET_PATH)
        df = df.head(100)     # match rdf_converter.py scope
        print(f"\n  Loaded '{DATASET_PATH}' — {len(df)} rows")
    except FileNotFoundError:
        print(f"\n  [!] File not found: {DATASET_PATH}")
        print("      Make sure healthcare_dataset.csv is in this folder.")
        return

    # ------ Unique medications & diseases ------
    unique_meds     = sorted(df[MEDICATION_COL].dropna().unique().tolist())
    unique_diseases = sorted(df[DISEASE_COL].dropna().unique().tolist())

    print(f"\n  Unique Medications ({len(unique_meds)}): {unique_meds}")
    print(f"  Unique Diseases    ({len(unique_diseases)}): {unique_diseases}")

    # ------ Scrape ------
    med_results     = scrape_items(unique_meds,     label="Medications")
    disease_results = scrape_items(unique_diseases, label="Diseases")

    # ------ Save JSON ------
    with open(MED_OUTPUT, "w", encoding="utf-8") as f:
        json.dump(med_results, f, indent=4, ensure_ascii=False)
    print(f"\n  Saved {len(med_results)} medication results → {MED_OUTPUT}")

    with open(DISEASE_OUTPUT, "w", encoding="utf-8") as f:
        json.dump(disease_results, f, indent=4, ensure_ascii=False)
    print(f"  Saved {len(disease_results)} disease results  → {DISEASE_OUTPUT}")

    # ------ Enrich RDF ------
    enrich_rdf(med_results, disease_results)

    print("\n" + "=" * 55)
    print("  SCRAPING COMPLETE")
    print("=" * 55)
    print("\nNext steps:")
    print("  1. Re-upload healthcare.ttl to Apache Jena Fuseki")
    print("  2. Run app.py — the /entity/<id> page now shows descriptions")
    print("  3. Use the new /wiki/<name> Flask route to query descriptions")
    print()


if __name__ == "__main__":
    main()
