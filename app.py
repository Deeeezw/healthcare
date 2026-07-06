import json
import os

from flask import Flask, render_template, jsonify, request
from SPARQLWrapper import SPARQLWrapper, JSON
import pandas as pd
import plotly.express as px

app = Flask(__name__)

FUSEKI_URL = "http://localhost:3030/semantic/query"

PREFIX = """
PREFIX hc: <http://127.0.0.1:5000/db/>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX geo: <http://www.opengis.net/ont/geosparql#>
"""

# ====================================
# HELPER
# ====================================

def run_query(query):

    sparql = SPARQLWrapper(FUSEKI_URL)

    sparql.setQuery(PREFIX + query)

    sparql.setReturnFormat(JSON)

    return sparql.query().convert()


# ====================================
# HOME
# ====================================

@app.route("/")
def home():

    query = """
    SELECT ?patient ?name ?doctor ?hospital ?medication ?disease
    WHERE {

        ?patient rdf:type hc:Patient ;
                 hc:first_name ?name ;
                 hc:treatedBy ?doctor ;
                 hc:registeredAt ?hospital ;
                 hc:usesMedication ?medication ;
                 hc:hasDisease ?disease .

    }
    LIMIT 100
    """

    results = run_query(query)

    data = []

    for item in results["results"]["bindings"]:

        data.append({

            "patient":
                item["patient"]["value"].split("/")[-1],

            "name":
                item["name"]["value"],

            "doctor":
                item["doctor"]["value"].split("/")[-1],

            "hospital":
                item["hospital"]["value"].split("/")[-1],

            "medication":
                item["medication"]["value"].split("/")[-1],

            "disease":
                item["disease"]["value"].split("/")[-1]

        })

    # ---- Load scraped descriptions for tooltips ----
    descriptions = {}

    if os.path.exists("scraped_medications.json"):
        with open("scraped_medications.json", encoding="utf-8") as f:
            for item in json.load(f):
                descriptions[item["name"]] = item.get("description", "")

    if os.path.exists("scraped_diseases.json"):
        with open("scraped_diseases.json", encoding="utf-8") as f:
            for item in json.load(f):
                descriptions[item["name"]] = item.get("description", "")

    return render_template(
        "index.html",
        data=data,
        descriptions=descriptions
    )


# ====================================
# DATA API
# ====================================

@app.route("/data")
def data():

    query = """
    SELECT ?patient ?name ?doctor ?hospital ?medication ?disease
    WHERE {

        ?patient rdf:type hc:Patient ;
                 hc:first_name ?name ;
                 hc:treatedBy ?doctor ;
                 hc:registeredAt ?hospital ;
                 hc:usesMedication ?medication ;
                 hc:hasDisease ?disease .

    }
    LIMIT 100
    """

    results = run_query(query)

    data = []

    for item in results["results"]["bindings"]:

        data.append({

            "patient":
                item["patient"]["value"],

            "name":
                item["name"]["value"],

            "doctor":
                item["doctor"]["value"],

            "hospital":
                item["hospital"]["value"],

            "medication":
                item["medication"]["value"],

            "disease":
                item["disease"]["value"]

        })

    return jsonify(data)


# ====================================
# ENTITY DETAIL
# ====================================

@app.route("/entity/<entity_id>")
def entity(entity_id):

    query = f"""
    SELECT ?p ?o
    WHERE {{

        <http://127.0.0.1:5000/db/{entity_id}>
        ?p ?o

    }}
    """

    results = run_query(query)

    data = []

    for item in results["results"]["bindings"]:

        predicate = item["p"]["value"].split("/")[-1]

        obj = item["o"]["value"]

        if "/" in obj:
            obj = obj.split("/")[-1]

        data.append({

            "predicate": predicate,
            "object": obj

        })

    return render_template(
        "detail.html",
        entity=entity_id,
        data=data
    )


# ====================================
# RELATIONS
# ====================================

@app.route("/relations")
def relations():

    query = """
    SELECT ?patient ?name ?doctor
    WHERE {

        ?patient rdf:type hc:Patient ;
                 hc:first_name ?name ;
                 hc:treatedBy ?doctor .

    }
    LIMIT 100
    """

    results = run_query(query)

    data = []

    for item in results["results"]["bindings"]:

        data.append({

            "patient":
                item["patient"]["value"].split("/")[-1],

            "name":
                item["name"]["value"],

            "doctor":
                item["doctor"]["value"].split("/")[-1]

        })

    return jsonify(data)


# ====================================
# SEARCH
# ====================================

@app.route("/search/<keyword>")
def search(keyword):

    query = f"""
    SELECT ?patient ?name
    WHERE {{

        ?patient hc:first_name ?name .

        FILTER(
            CONTAINS(
                LCASE(STR(?name)),
                "{keyword.lower()}"
            )
        )
    }}
    """

    results = run_query(query)

    return jsonify(
        results["results"]["bindings"]
    )


# ====================================
# ANALYTICS
# ====================================

@app.route("/analytics")
def analytics():

    query = """
    SELECT ?disease
    WHERE {

        ?patient hc:hasDisease ?disease .

    }
    """

    results = run_query(query)

    diseases = []

    for item in results["results"]["bindings"]:

        diseases.append(
            item["disease"]["value"].split("/")[-1]
        )

    df = pd.DataFrame(
        diseases,
        columns=["Disease"]
    )

    fig = px.histogram(
        df,
        x="Disease",
        title="Disease Distribution"
    )

    return fig.to_html()


# ====================================
# ONTOLOGY
# ====================================

@app.route("/ontology")
def ontology():

    query = """
    SELECT ?class
    WHERE {

        ?class rdf:type owl:Class .

    }
    """

    results = run_query(query)

    return jsonify(
        results["results"]["bindings"]
    )


# ====================================
# GEOSPARQL
# ====================================

@app.route("/geo")
def geo():

    query = """
    SELECT ?hospital ?location
    WHERE {

        ?hospital geo:asWKT ?location .

    }
    """

    results = run_query(query)

    return jsonify(
        results["results"]["bindings"]
    )


# ====================================
# WIKI INFO (from scraper.py output)
# ====================================

@app.route("/wiki/<name>")
def wiki_info(name):
    """
    Returns scraped Wikipedia description for a medication or disease.
    Checks both scraped_medications.json and scraped_diseases.json.

    Usage:
      GET /wiki/Aspirin
      GET /wiki/Cancer
    """
    result = {}

    # Search in medications
    if os.path.exists("scraped_medications.json"):
        with open("scraped_medications.json", encoding="utf-8") as f:
            meds = json.load(f)
        for item in meds:
            if item["name"].lower() == name.lower():
                result = {"type": "Medication", **item}
                break

    # Search in diseases if not found yet
    if not result and os.path.exists("scraped_diseases.json"):
        with open("scraped_diseases.json", encoding="utf-8") as f:
            diseases = json.load(f)
        for item in diseases:
            if item["name"].lower() == name.lower():
                result = {"type": "Disease", **item}
                break

    if result:
        return jsonify(result)
    else:
        return jsonify({"error": f"No scraped data found for '{name}'"}), 404


@app.route("/scrape-status")
def scrape_status():
    """
    Shows a summary of all scraped items.
    Useful to confirm scraper.py has been run.
    """
    status = {"medications": [], "diseases": []}

    if os.path.exists("scraped_medications.json"):
        with open("scraped_medications.json", encoding="utf-8") as f:
            meds = json.load(f)
        status["medications"] = [
            {"name": m["name"], "has_description": bool(m.get("description"))}
            for m in meds
        ]
    else:
        status["medications_note"] = "scraped_medications.json not found — run scraper.py first"

    if os.path.exists("scraped_diseases.json"):
        with open("scraped_diseases.json", encoding="utf-8") as f:
            diseases = json.load(f)
        status["diseases"] = [
            {"name": d["name"], "has_description": bool(d.get("description"))}
            for d in diseases
        ]
    else:
        status["diseases_note"] = "scraped_diseases.json not found — run scraper.py first"

    return jsonify(status)


if __name__ == "__main__":
    app.run(
        debug=True,
        port=5000
    )