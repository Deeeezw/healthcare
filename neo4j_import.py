from neo4j import GraphDatabase
import pandas as pd

URI = "bolt://localhost:7687"
USERNAME = "neo4j"
PASSWORD = "devin123" # Sesuaikan dengan password database Neo4j Desktop Anda

driver = GraphDatabase.driver(URI, auth=(USERNAME, PASSWORD))

df = pd.read_csv("healthcare_dataset.csv")
df = df.head(100) # Samakan limit dengan RDF agar visualisasinya sinkron

with driver.session() as session:
    for index, row in df.iterrows():
        # Menggunakan Parameterized Query ($param) agar aman dari syntax error tanda kutip
        query = """
        MERGE (p:Patient {name: $patient})
        SET p.gender = $gender

        MERGE (d:Disease {name: $disease})
        MERGE (doc:Doctor {name: $doctor})
        MERGE (h:Hospital {name: $hospital})
        MERGE (m:Medication {name: $medication})

        MERGE (p)-[:HAS_DISEASE]->(d)
        MERGE (p)-[:TREATED_BY]->(doc)
        MERGE (p)-[:VISITS]->(h)
        MERGE (p)-[:USES]->(m)
        """
        
        session.run(
            query,
            patient=str(row["Name"]),
            gender=str(row["Gender"]),
            disease=str(row["Medical Condition"]),
            doctor=str(row["Doctor"]),
            hospital=str(row["Hospital"]),
            medication=str(row["Medication"])
        )

driver.close()
print("Import Neo4j Desktop sukses dan aman!")