
import json
from pathlib import Path

from sqlalchemy import select

from database.database import SessionLocal
from models.models import (
    Patients,
    Clinical_inputs,
    Organizations,
    Organization_members,
    Patient_access
)


PROJECT_ROOT = Path(__file__).resolve().parent.parent
INPUT_FILE = PROJECT_ROOT / "data" / "mimic" / "processed_triage.json"

ORGANIZATION_ID = 2
IMPORT_USER_ID = 3

DATASET_NAME = "MIMIC-IV-ED-Demo"


def import_mimic_data():

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Processed dataset not found: {INPUT_FILE}"
        )

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        records = json.load(file)

    patients_created = 0
    patients_reused = 0
    inputs_created = 0
    inputs_skipped = 0
    access_grants_created = 0

    with SessionLocal() as session:

        with session.begin():

            # Verify organization exists
            organization = session.get(
                Organizations,
                ORGANIZATION_ID
            )

            if not organization:
                raise ValueError("Organization not found.")

            # Save organization name before session closes
            organization_name = organization.name

            # Verify importing user belongs to the organization
            membership = session.scalar(
                select(Organization_members).where(
                    Organization_members.user_id == IMPORT_USER_ID,
                    Organization_members.organization_id == ORGANIZATION_ID
                )
            )

            if not membership:
                raise ValueError(
                    "Importing user is not a member of this organization."
                )

            if membership.role not in ("admin", "clinician"):
                raise ValueError("Invalid organization membership role.")

            patient_mapping = {}

            # Create or reuse patients
            for record in records:

                identifier = record["patient_identifier"]

                if identifier in patient_mapping:
                    continue

                patient = session.scalar(
                    select(Patients).where(
                        Patients.patient_identifier == identifier,
                        Patients.organization_id == ORGANIZATION_ID
                    )
                )

                if patient:
                    patients_reused += 1

                else:
                    patient = Patients(
                        patient_identifier=identifier,
                        organization_id=ORGANIZATION_ID
                    )

                    session.add(patient)
                    session.flush()

                    patients_created += 1

                patient_mapping[identifier] = patient.id

                # Clinicians need explicit patient access.
                # Administrators already have access to all
                # patients in their organization.
                if membership.role == "clinician":

                    existing_access = session.scalar(
                        select(Patient_access).where(
                            Patient_access.user_id == IMPORT_USER_ID,
                            Patient_access.patient_id == patient.id
                        )
                    )

                    if not existing_access:
                        session.add(
                            Patient_access(
                                user_id=IMPORT_USER_ID,
                                patient_id=patient.id,
                                granted_by=IMPORT_USER_ID
                            )
                        )

                        access_grants_created += 1

            # Find previously imported clinical inputs
            patient_ids = list(patient_mapping.values())

            existing_inputs = session.scalars(
                select(Clinical_inputs).where(
                    Clinical_inputs.patient_id.in_(patient_ids)
                )
            ).all()

            existing_stays = set()

            for clinical_input in existing_inputs:

                data = clinical_input.input_data or {}

                if data.get("source_dataset") == DATASET_NAME:
                    existing_stays.add(
                        (
                            clinical_input.patient_id,
                            str(data.get("source_stay_id"))
                        )
                    )

            # Import clinical inputs
            for record in records:

                patient_id = patient_mapping[
                    record["patient_identifier"]
                ]

                stay_id = str(record["source_stay_id"])
                unique_key = (patient_id, stay_id)

                if unique_key in existing_stays:
                    inputs_skipped += 1
                    continue

                input_data = {
                    **record["input_data"],
                    "source_dataset": DATASET_NAME,
                    "source_subject_id": record["source_subject_id"],
                    "source_stay_id": record["source_stay_id"],
                    "quality_flags": record["quality_flags"]
                }

                clinical_input = Clinical_inputs(
                    patient_id=patient_id,
                    input_data=input_data
                )

                session.add(clinical_input)

                # Prevent duplicates within the current import
                existing_stays.add(unique_key)

                inputs_created += 1

    # Database transaction has committed successfully
    print("\nMIMIC-IV-ED import completed successfully.")
    print("------------------------------------------")
    print(f"Organization: {organization_name}")
    print(f"Patients created: {patients_created}")
    print(f"Patients reused: {patients_reused}")
    print(f"Clinical inputs created: {inputs_created}")
    print(f"Clinical inputs skipped: {inputs_skipped}")
    print(f"Patient access grants created: {access_grants_created}")
    print(f"Total source records: {len(records)}")


if __name__ == "__main__":
    import_mimic_data()
