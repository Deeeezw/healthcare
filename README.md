# Healthcare knowledge graph

Final project for a Semantic Web course. It takes the first 100 patients from a [synthetic healthcare dataset on Kaggle](https://www.kaggle.com/datasets/prasad22/healthcare-dataset), turns them into an RDF graph, and shows the result in a Flask app that queries it with SPARQL. The same rows can also be loaded into Neo4j to look at as a property graph.

```
healthcare_dataset.csv ── rdf_converter.py ── healthcare.ttl ── Fuseki ── app.py
                       └─ neo4j_import.py ─── Neo4j
```

## Running it

You need Python 3 and [Apache Jena Fuseki](https://jena.apache.org/download/) 6, which needs Java 21. The graph is already in the repo as `healthcare.ttl`, so you can skip the conversion scripts the first time.

1. Install the Python packages. `requirements.txt` is missing two that the app needs, so use this instead:

   ```bash
   pip install flask pandas rdflib SPARQLWrapper plotly neo4j requests
   ```

2. Start Fuseki from its own folder, with a dataset called `semantic`:

   ```bash
   ./fuseki-server --update --mem /semantic
   ```

   On Windows it's `.\fuseki-server`.

3. Open http://localhost:3030, choose the `semantic` dataset and upload `healthcare.ttl`. The dataset is in memory, so you have to upload it again whenever Fuseki restarts.

4. Start the app and open http://localhost:5000:

   ```bash
   python app.py
   ```

The app doesn't use Neo4j. If you want the data there too, start a local database, set your password in `neo4j_import.py` and run it.

## Rebuilding the graph

```bash
python rdf_converter.py   # writes healthcare.ttl from the CSV
python scraper.py         # adds Wikipedia summaries to it
```

Run them in that order, because `rdf_converter.py` overwrites `healthcare.ttl` and drops anything the scraper added. Then upload the file to Fuseki again.

The scraper also saves two JSON files that aren't in the repo. Until you run it, `/wiki/<name>` returns 404 and the table has no tooltips.

`pipeline.py` runs the CSV, RDF and Neo4j steps and then starts Flask straight away. It doesn't run the scraper or upload to Fuseki, so do the upload yourself. `csv_to_json.py` writes `data.json`, which nothing else reads.

## Pages and endpoints

| | |
|---|---|
| `/` | table of patients with their doctor, hospital, medication and disease |
| `/entity/<id>` | every triple about one thing, such as `/entity/Patient1` |
| `/analytics` | chart of patients per disease |
| `/data` | the patient table as JSON |
| `/relations` | which doctor treats which patient |
| `/search/<keyword>` | search by name |
| `/ontology` | the OWL classes |
| `/geo` | hospital locations as WKT points |
| `/wiki/<name>` | Wikipedia summary of a medication or disease |
| `/scrape-status` | what the scraper has fetched |

## The graph

The committed `healthcare.ttl` has 1,466 triples under `http://127.0.0.1:5000/db/`, with the prefix `hc:`.

- `Patient` and `Doctor` are subclasses of `Person`. The other classes are `Hospital`, `Medication`, `Disease`, `Location` and `CancerPatient`.
- A patient is linked by `treatedBy`, `registeredAt`, `usesMedication` and `hasDisease`.

A few things that look odd when you query it:

- Each patient gets their own doctor, hospital and medication node, so there are 100 medication nodes for 5 actual medications. Diseases are shared. In Neo4j, all of them are matched by name and shared.
- Medication summaries are on separate nodes such as `hc:Medication_Aspirin`, which aren't linked to any patient.
- `first_name` holds the full name, and doctors, hospitals and medications use it too.
- Hospital coordinates are made up. They're evenly spaced points near Denpasar, there to try out GeoSPARQL's WKT format.
- `age` and `blood_type` are declared but have no values. `CancerPatient` is declared, but nothing is assigned to it and no reasoner runs.
