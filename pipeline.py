import os

print("==========================================")
print("     SEMANTIC WEB HEALTHCARE PIPELINE     ")
print("==========================================")

print("\n[1] Convert CSV ke JSON...")
os.system("python csv_to_json.py")

print("\n[2] Convert JSON ke RDF Turtle...")
os.system("python rdf_converter.py")

print("\n[3] Import ke Neo4j...")
os.system("python neo4j_import.py")

print("\n[!] Pipeline Pemrosesan Data Selesai.")
print("[i] Langkah manual wajib: Upload file 'healthcare.ttl' ke Apache Jena Fuseki (Dataset: 'semantic').")
print("[i] Jalankan Neo4j Desktop Anda sebelum melangkah ke Flask.")

print("\n[4] Menjalankan Flask API...")
os.system("python app.py")