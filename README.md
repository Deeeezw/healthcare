# 🏥 Healthcare Semantic Web Knowledge Graph

A full-stack **Semantic Web** application that transforms a raw healthcare CSV dataset into a queryable, visualizable **Knowledge Graph** using RDF, OWL, SPARQL, Apache Jena Fuseki, Neo4j, and Flask.

> **University Project** — Final Assignment, Semantic Web Course

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Prerequisites](#-prerequisites)
- [Setup & Installation](#-setup--installation)
- [Running the Application](#-running-the-application)
- [API Endpoints](#-api-endpoints)
- [Ontology Design](#-ontology-design)
- [Web Scraping](#-web-scraping)
- [Screenshots](#-screenshots)
- [Rubric Compliance](#-rubric-compliance)

---

## 🌐 Overview

This project demonstrates the full **Semantic Web pipeline**:

```
CSV Dataset → JSON → RDF Turtle (OWL/RDFS) → Fuseki Triplestore → Flask Web App
                                           ↘ Neo4j Graph Database
                                           ↘ Wikipedia Scraping (enrichment)
```

The domain is **Healthcare**, with entities including Patients, Doctors, Hospitals, Medications, and Diseases — all interconnected through meaningful semantic relationships.

---

## ✨ Features

### Core
- 🧠 **Knowledge Graph** with 1,466+ RDF triples
- 🔍 **SPARQL Queries** — 7 different queries against Apache Jena Fuseki
- 🏛️ **OWL Ontology** — Classes, Object Properties, Datatype Properties, subClassOf hierarchy
- 📊 **Dashboard** — Interactive Bootstrap table with search, statistics cards
- 🗺️ **GeoSPARQL** — Hospital locations encoded as WKT POINT coordinates
- 🔗 **Entity Detail** — Click any entity to view all its RDF triples

### Bonus
- ⚡ **REST API** — 10 JSON endpoints via Flask
- 🕷️ **Web Scraping** — Wikipedia descriptions for all medications & diseases
- 💊 **Tooltip Descriptions** — Hover over disease/medication to see Wikipedia summary
- 📈 **Analytics Chart** — Disease distribution histogram (Plotly)
- 🗃️ **Dual Storage** — Apache Jena Fuseki + Neo4j

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| RDF/Ontology | `rdflib` 7.x |
| SPARQL Triplestore | Apache Jena Fuseki 6.1.0 |
| Graph Database | Neo4j Desktop 2.1.4 |
| SPARQL Client | `SPARQLWrapper` |
| Web Framework | Flask 3.x |
| Data Processing | `pandas` |
| Visualization | `Plotly Express` |
| Web Scraping | `requests` + Wikipedia REST API |
| Frontend | Bootstrap 5.3 + Bootstrap Icons |
| Runtime | Python 3.x, Java 21 |

---

## 📁 Project Structure

```
semantic/
├── app.py                    # Flask web application & all routes
├── pipeline.py               # Master pipeline runner
├── csv_to_json.py            # Step 1: CSV → JSON
├── rdf_converter.py          # Step 2: JSON → RDF Turtle (OWL/RDFS/GeoSPARQL)
├── neo4j_import.py           # Step 3: Import to Neo4j
├── scraper.py                # Wikipedia scraper (enriches RDF)
├── generate_report.py        # Generates project report (.docx)
├── healthcare_dataset.csv    # Source dataset (Kaggle)
├── healthcare.ttl            # Generated RDF Turtle file
├── data.json                 # Intermediate JSON
├── requirements.txt          # Python dependencies
├── .gitignore
└── templates/
    ├── index.html            # Main dashboard
    └── detail.html           # Entity detail page
```

---

## 📦 Prerequisites

Before running this project, you need:

| Tool | Version | Download |
|---|---|---|
| Python | 3.8+ | [python.org](https://www.python.org/downloads/) |
| Java JDK | **21+** | [oracle.com](https://www.oracle.com/java/technologies/downloads/#java21) |
| Apache Jena Fuseki | 6.x | [jena.apache.org](https://jena.apache.org/download/) |
| Neo4j Desktop | Latest | [neo4j.com/download](https://neo4j.com/download/) |

---

## ⚙️ Setup & Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/semantic-web-healthcare.git
cd semantic-web-healthcare
```

### 2. Install Python dependencies

```bash
pip install flask pandas rdflib py2neo neo4j requests beautifulsoup4 SPARQLWrapper plotly python-docx
```

### 3. Start Apache Jena Fuseki

Extract Fuseki zip, then in the Fuseki folder:

```powershell
.\fuseki-server --update --mem /semantic
```

> Fuseki will run at `http://localhost:3030` with dataset name `semantic`.

### 4. Setup Neo4j

1. Open **Neo4j Desktop** → Create a new project
2. Add a **Local DBMS**, set password to `devin123`
3. Click **Start** to launch the database

---

## 🚀 Running the Application

Run each step in order from the project folder:

```bash
# Step 1: Convert CSV to JSON
python csv_to_json.py

# Step 2: Convert to RDF Turtle (OWL + RDFS + GeoSPARQL)
python rdf_converter.py

# Step 3: Import to Neo4j (make sure Neo4j is running)
python neo4j_import.py
```

**Manual step — Upload TTL to Fuseki:**
1. Open `http://localhost:3030`
2. Click the `semantic` dataset → **Upload data**
3. Select `healthcare.ttl` → Upload

```bash
# Step 4 (Optional): Scrape Wikipedia for enriched descriptions
python scraper.py
# If you ran scraper.py, re-upload healthcare.ttl to Fuseki

# Step 5: Start the Flask app
python app.py
```

Open your browser: **http://localhost:5000** 🎉

---

## 🔌 API Endpoints

| Endpoint | Method | Type | Description |
|---|---|---|---|
| `/` | GET | HTML | Main dashboard with patient table |
| `/data` | GET | JSON | All patient data |
| `/entity/<id>` | GET | HTML | RDF triple detail for any entity |
| `/relations` | GET | JSON | Patient → Doctor relationships |
| `/search/<keyword>` | GET | JSON | Search patients by name |
| `/analytics` | GET | HTML | Disease distribution chart (Plotly) |
| `/ontology` | GET | JSON | List of all OWL classes |
| `/geo` | GET | JSON | Hospital GeoSPARQL coordinates |
| `/wiki/<name>` | GET | JSON | Wikipedia description for medication/disease |
| `/scrape-status` | GET | JSON | Summary of all scraped items |

### Example responses

**`GET /wiki/Aspirin`**
```json
{
  "type": "Medication",
  "name": "Aspirin",
  "description": "Aspirin, also known as acetylsalicylic acid (ASA), is a nonsteroidal anti-inflammatory drug...",
  "url": "https://en.wikipedia.org/wiki/Aspirin"
}
```

**`GET /scrape-status`**
```json
{
  "medications": [
    {"name": "Aspirin", "has_description": true},
    {"name": "Ibuprofen", "has_description": true}
  ],
  "diseases": [
    {"name": "Cancer", "has_description": true},
    {"name": "Diabetes", "has_description": true}
  ]
}
```

---

## 🧠 Ontology Design

### Class Hierarchy

```
owl:Thing
  └── hc:Person
        ├── hc:Patient        (subClassOf hc:Person)
        └── hc:Doctor         (subClassOf hc:Person)
  └── hc:Hospital
  └── hc:Medication
  └── hc:Disease
  └── hc:CancerPatient        (subClassOf hc:Patient — OWL Reasoning)
  └── hc:Location             (GeoSPARQL)
```

### Object Properties

| Property | Domain | Range |
|---|---|---|
| `hc:treatedBy` | Patient | Doctor |
| `hc:registeredAt` | Patient | Hospital |
| `hc:usesMedication` | Patient | Medication |
| `hc:hasDisease` | Patient | Disease |

### Datatype Properties

`hc:first_name` · `hc:gender` · `hc:age` · `hc:blood_type` · `hc:disease_name` · `hc:description` · `hc:wikiUrl`

### Namespace

```
PREFIX hc:  <http://127.0.0.1:5000/db/>
PREFIX geo: <http://www.opengis.net/ont/geosparql#>
```

---

## 🕷️ Web Scraping

`scraper.py` uses the **Wikipedia REST API** (no API key needed) to fetch descriptions for:

- **5 Medications:** Aspirin, Ibuprofen, Lipitor, Paracetamol, Penicillin
- **6 Diseases:** Arthritis, Asthma, Cancer, Diabetes, Hypertension, Obesity

Results are saved to `scraped_medications.json` and `scraped_diseases.json`, and **22 new RDF triples** (`hc:description`, `hc:wikiUrl`) are added to `healthcare.ttl`.

Descriptions appear as **hover tooltips** on the disease badges and medication names in the main dashboard.

---

## 📊 Knowledge Graph Statistics

| Component | Count |
|---|---|
| Total RDF Triples | 1,466 |
| OWL Classes | 7 |
| Object Properties | 4 |
| Datatype Properties | 7 |
| Patient Instances | 100 |
| Doctor Instances | 100 |
| Hospital Instances | 100 (with WKT coordinates) |
| Unique Diseases | 6 |
| Unique Medications | 5 |

---

## 📝 Rubric Compliance

| Criteria | Weight | Status |
|---|---|---|
| Domain Analysis & Ontology | 20 pts | ✅ Full |
| RDF & RDFS Implementation | 20 pts | ✅ Full |
| Data Storage (Graph DB) | 20 pts | ✅ Full |
| Semantic Query (SPARQL) | 20 pts | ✅ Full |
| UI Visualization | 20 pts | ✅ Full |
| **REST API Bonus** | +5 | ✅ |
| **Web Scraping Bonus** | +5 | ✅ |
| **GeoSPARQL Bonus** | +5 | ✅ |
| **Analytics Dashboard Bonus** | +5 | ✅ |

---

## 🗂️ Dataset

Source: [Kaggle — Healthcare Dataset](https://www.kaggle.com/datasets/prasad22/healthcare-dataset)

The dataset contains synthetic patient records with fields: Name, Age, Gender, Blood Type, Medical Condition, Doctor, Hospital, Insurance Provider, Billing Amount, Medication, Test Results.

---

## 📄 License

This project is for educational purposes only.
