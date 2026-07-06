import pandas as pd

from rdflib import (
    Graph,
    Namespace,
    Literal,
    RDF
)

from rdflib.namespace import (
    RDFS,
    OWL,
    XSD
)

# ==========================================
# LOAD DATASET KAGGLE
# ==========================================

df = pd.read_csv("healthcare_dataset.csv")

# agar ringan saat demo
df = df.head(100)

# ==========================================
# RDF GRAPH
# ==========================================

g = Graph()

HC = Namespace("http://127.0.0.1:5000/db/")
GEO = Namespace("http://www.opengis.net/ont/geosparql#")

g.bind("hc", HC)
g.bind("rdfs", RDFS)
g.bind("owl", OWL)
g.bind("geo", GEO)

# ==========================================
# OWL CLASSES
# ==========================================

classes = [
    HC.Person,
    HC.Patient,
    HC.Doctor,
    HC.Hospital,
    HC.Medication,
    HC.Disease
]

for c in classes:
    g.add((c, RDF.type, OWL.Class))

# ==========================================
# RDFS LABEL
# ==========================================

g.add((HC.Person, RDFS.label, Literal("Person")))
g.add((HC.Patient, RDFS.label, Literal("Patient")))
g.add((HC.Doctor, RDFS.label, Literal("Doctor")))
g.add((HC.Hospital, RDFS.label, Literal("Hospital")))
g.add((HC.Medication, RDFS.label, Literal("Medication")))
g.add((HC.Disease, RDFS.label, Literal("Disease")))

# ==========================================
# RDFS SUBCLASS
# ==========================================

g.add((HC.Patient, RDFS.subClassOf, HC.Person))
g.add((HC.Doctor, RDFS.subClassOf, HC.Person))

# ==========================================
# OBJECT PROPERTY
# ==========================================

object_properties = [
    HC.treatedBy,
    HC.registeredAt,
    HC.usesMedication,
    HC.hasDisease
]

for prop in object_properties:
    g.add((prop, RDF.type, OWL.ObjectProperty))

# label property

g.add((HC.treatedBy,
       RDFS.label,
       Literal("treated by")))

g.add((HC.registeredAt,
       RDFS.label,
       Literal("registered at")))

g.add((HC.usesMedication,
       RDFS.label,
       Literal("uses medication")))

g.add((HC.hasDisease,
       RDFS.label,
       Literal("has disease")))

# ==========================================
# DATATYPE PROPERTY
# ==========================================

datatype_properties = [
    HC.first_name,
    HC.gender,
    HC.age,
    HC.blood_type,
    HC.disease_name
]

for prop in datatype_properties:
    g.add((prop, RDF.type, OWL.DatatypeProperty))

# ==========================================
# GEO CLASS
# ==========================================

g.add((HC.Location, RDF.type, OWL.Class))

# ==========================================
# BUILD KNOWLEDGE GRAPH
# ==========================================

for index, row in df.iterrows():

    pid = index + 1

    patient = HC[f"Patient{pid}"]
    doctor = HC[f"Doctor{pid}"]
    hospital = HC[f"Hospital{pid}"]
    medication = HC[f"Medication{pid}"]

    disease_name = str(row["Medical Condition"])

    disease = HC[
        disease_name
        .replace(" ", "_")
        .replace("/", "_")
    ]

    # ======================================
    # RDF TYPE
    # ======================================

    g.add((patient, RDF.type, HC.Patient))
    g.add((doctor, RDF.type, HC.Doctor))
    g.add((hospital, RDF.type, HC.Hospital))
    g.add((medication, RDF.type, HC.Medication))
    g.add((disease, RDF.type, HC.Disease))

    # ======================================
    # PATIENT DATA
    # ======================================

    g.add((
        patient,
        HC.first_name,
        Literal(str(row["Name"]))
    ))

    if "Gender" in row:
        g.add((
            patient,
            HC.gender,
            Literal(str(row["Gender"]))
        ))

    # ======================================
    # RELATIONSHIP
    # ======================================

    g.add((
        patient,
        HC.treatedBy,
        doctor
    ))

    g.add((
        patient,
        HC.registeredAt,
        hospital
    ))

    g.add((
        patient,
        HC.usesMedication,
        medication
    ))

    g.add((
        patient,
        HC.hasDisease,
        disease
    ))

    # ======================================
    # DOCTOR DATA
    # ======================================

    g.add((
        doctor,
        HC.first_name,
        Literal(str(row["Doctor"]))
    ))

    # ======================================
    # HOSPITAL DATA
    # ======================================

    g.add((
        hospital,
        HC.first_name,
        Literal(str(row["Hospital"]))
    ))

    # ======================================
    # MEDICATION DATA
    # ======================================

    g.add((
        medication,
        HC.first_name,
        Literal(str(row["Medication"]))
    ))

    # ======================================
    # DISEASE DATA
    # ======================================

    g.add((
        disease,
        HC.disease_name,
        Literal(disease_name)
    ))

    # ======================================
    # GEOSPARQL
    # ======================================

    lat = -8.65 + (pid * 0.001)
    lon = 115.21 + (pid * 0.001)

    wkt = f"POINT({lon} {lat})"

    g.add((
        hospital,
        GEO.asWKT,
        Literal(
            wkt,
            datatype=GEO.wktLiteral
        )
    ))

# ==========================================
# OWL REASONING EXAMPLE
# ==========================================

g.add((HC.CancerPatient, RDF.type, OWL.Class))
g.add((HC.CancerPatient, RDFS.subClassOf, HC.Patient))

# ==========================================
# SAVE TTL
# ==========================================

g.serialize(
    destination="healthcare.ttl",
    format="turtle"
)

print("=" * 60)
print("RDF + RDFS + OWL + GEOSPARQL BERHASIL DIBUAT")
print("File : healthcare.ttl")
print("Dataset : healthcare_dataset.csv")
print("Jumlah Data :", len(df))
print("=" * 60)