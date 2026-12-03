import json
from pathlib import Path

import pandas as pd


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = PROJECT_ROOT / "data" / "mimic" / "triage.csv"
OUTPUT_FILE = PROJECT_ROOT / "data" / "mimic" / "processed_triage.json"


def prepare_data():
    # Load original dataset
    df = pd.read_csv(INPUT_FILE)

    # Assign consistent internal identifiers.
    # Original MIMIC identifiers remain in source metadata.
    unique_subjects = sorted(df["subject_id"].unique())

    patient_mapping = {
        subject_id: f"MIMIC-DEMO-{index:04d}"
        for index, subject_id in enumerate(unique_subjects, start=1)
    }

    records = []

    for _, row in df.iterrows():

        # Clinical information submitted to the CDSS
        input_data = {
            "temperature": row["temperature"],
            "heartrate": row["heartrate"],
            "resprate": row["resprate"],
            "o2sat": row["o2sat"],
            "sbp": row["sbp"],
            "dbp": row["dbp"],
            "pain": row["pain"],
            "acuity": row["acuity"],
            "chiefcomplaint": row["chiefcomplaint"]
        }

        # Convert pandas missing values into JSON null.
        input_data = {
            key: None if pd.isna(value) else value
            for key, value in input_data.items()
        }

        # Identify potentially unusual values without modifying them.
        quality_flags = []

        if input_data["dbp"] is not None:
            if input_data["dbp"] > 300:
                quality_flags.append("unusual_diastolic_blood_pressure")

        if input_data["pain"] is not None:
            try:
                pain_value = float(input_data["pain"])

                if pain_value < 0 or pain_value > 10:
                    quality_flags.append("pain_value_outside_0_10")

            except (ValueError, TypeError):
                quality_flags.append("non_numeric_pain_value")

        if input_data["temperature"] is not None:
            if 30 <= input_data["temperature"] <= 45:
                quality_flags.append("possible_celsius_temperature")

        records.append({
            "patient_identifier": patient_mapping[row["subject_id"]],
            "source_subject_id": int(row["subject_id"]),
            "source_stay_id": int(row["stay_id"]),
            "input_data": input_data,
            "quality_flags": quality_flags
        })

    # Save processed records
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(records, file, indent=4, allow_nan=False)

    # Report
    print("MIMIC-IV-ED preprocessing completed.")
    print(f"Original records: {len(df)}")
    print(f"Unique patients: {len(unique_subjects)}")
    print(f"Processed records: {len(records)}")
    print(f"Records with quality flags: {sum(bool(r['quality_flags']) for r in records)}")
    print(f"Output file: {OUTPUT_FILE}")


if __name__ == "__main__":
    prepare_data()
