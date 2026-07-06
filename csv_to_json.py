import pandas as pd
import json

# Baca dataset kaggle
df = pd.read_csv("healthcare_dataset.csv")

# Ambil sebagian data agar proses konversi lebih ringan
df = df.head(50)

records = []
for index, row in df.iterrows():
    records.append({
        "id": f"Patient{index+1}",
        "type": "Patient",
        "name": row["Name"],
        "age": int(row["Age"]),
        "gender": row["Gender"],
        "blood_type": row["Blood Type"],
        "disease": row["Medical Condition"],
        "doctor": row["Doctor"],
        "hospital": row["Hospital"],
        "insurance": row["Insurance Provider"],
        "medication": row["Medication"],
        "admission_type": row["Admission Type"],
        "test_result": row["Test Results"]
    })

with open("data.json", "w") as f:
    json.dump(records, f, indent=4)

print("JSON berhasil dibuat!")