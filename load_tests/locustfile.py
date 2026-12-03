
import os
import json
import random

from pathlib import Path

from locust import HttpUser, task, between, events
from locust.exception import StopUser

from sqlalchemy import select

from database.database import SessionLocal
from models.models import Patients, Clinical_inputs


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_FILE = (
    PROJECT_ROOT
    / "data"
    / "mimic"
    / "processed_triage.json"
)

ORGANIZATION_ID = int(
    os.getenv("LOAD_TEST_ORGANIZATION_ID", "2")
)

TEST_MODE = os.getenv("TEST_MODE", "submit").lower()

DATASET_NAME = "MIMIC-IV-ED-Demo"


# Load processed MIMIC records
if not DATA_FILE.exists():
    raise FileNotFoundError(
        f"MIMIC dataset not found: {DATA_FILE}"
    )

with open(DATA_FILE, "r", encoding="utf-8") as file:
    MIMIC_RECORDS = json.load(file)


if TEST_MODE not in ("submit", "process"):
    raise ValueError(
        "TEST_MODE must be either 'submit' or 'process'."
    )


# --------------------------------------------------
# LOCUST USER
# --------------------------------------------------

class CDSSUser(HttpUser):

    wait_time = between(1, 3)

    def on_start(self):

        # ------------------------------------------
        # 1. Authenticate simulated user
        # ------------------------------------------

        username = os.getenv("LOAD_TEST_USERNAME")
        password = os.getenv("LOAD_TEST_PASSWORD")

        if not username or not password:
            raise StopUser()

        response = self.client.post(
            "/auth/login",
            json={
                "username": username,
                "password": password
            },
            name="/auth/login (setup)"
        )

        if response.status_code != 200:
            print(
                f"Authentication failed: {response.status_code}"
            )
            raise StopUser()

        token = response.json().get("access_token")

        if not token:
            print("Authentication response did not contain a token.")
            raise StopUser()

        self.client.headers.update({
            "Authorization": f"Bearer {token}"
        })

        # ------------------------------------------
        # 2. Retrieve imported MIMIC database records
        # ------------------------------------------

        with SessionLocal() as session:

            if TEST_MODE == "submit":

                patients = session.execute(
                    select(
                        Patients.patient_identifier,
                        Patients.id
                    ).where(
                        Patients.organization_id == ORGANIZATION_ID,
                        Patients.patient_identifier.like("MIMIC-DEMO-%")
                    )
                ).all()

                self.patient_mapping = {
                    identifier: patient_id
                    for identifier, patient_id in patients
                }

                self.records = [
                    record for record in MIMIC_RECORDS
                    if record["patient_identifier"]
                    in self.patient_mapping
                ]

                if not self.records:
                    print("No imported MIMIC patients found.")
                    raise StopUser()

            elif TEST_MODE == "process":

                existing_inputs = session.execute(
                    select(
                        Clinical_inputs.id,
                        Clinical_inputs.input_data
                    )
                    .join(
                        Patients,
                        Clinical_inputs.patient_id == Patients.id
                    )
                    .where(
                        Patients.organization_id == ORGANIZATION_ID,
                        Patients.patient_identifier.like("MIMIC-DEMO-%")
                    )
                ).all()

                self.input_ids = [
                    input_id
                    for input_id, input_data in existing_inputs
                    if input_data
                    and input_data.get("source_dataset") == DATASET_NAME
                ]

                if not self.input_ids:
                    print("No imported MIMIC clinical inputs found.")
                    raise StopUser()


    # --------------------------------------------------
    # 3. SUBMIT CLINICAL INPUTS
    # --------------------------------------------------

    @task
    def execute_test(self):

        if TEST_MODE == "submit":
            self.submit_clinical_input()

        elif TEST_MODE == "process":
            self.process_clinical_input()


    def submit_clinical_input(self):

        record = random.choice(self.records)

        patient_id = self.patient_mapping[
            record["patient_identifier"]
        ]

        input_data = {
            **record["input_data"],
            "source_dataset": DATASET_NAME,
            "source_subject_id": record["source_subject_id"],
            "source_stay_id": record["source_stay_id"],
            "quality_flags": record["quality_flags"]
        }

        self.client.post(
            "/input/",
            json={
                "patient_id": patient_id,
                "input_data": input_data
            },
            name="/input/"
        )


    # --------------------------------------------------
    # 4. PROCESS CLINICAL INPUTS THROUGH GEMINI
    # --------------------------------------------------

    def process_clinical_input(self):

        input_id = random.choice(self.input_ids)

        self.client.post(
            "/process/",
            json={
                "input_id": input_id
            },
            name="/process/"
        )
