# Clinical Decision Support System (DSS)

A backend system for AI-assisted clinical decision support, developed as part of an Honors in the Major undergraduate research project at Florida State University.

The project focuses on designing, implementing, and evaluating a modular backend architecture that supports clinical data management, patient-level access control, and AI-assisted emergency triage.

## Project Overview

This project implements a REST API that allows authenticated clinical users to manage patient records, submit clinical information, and request AI-assisted triage assessments.

The backend integrates the Google Gemini API to generate structured clinical decision-support responses using Emergency Severity Index (ESI) Version 5 guidance. Clinical information is stored in a PostgreSQL relational database, while authentication and authorization mechanisms help protect patient-level data.

The system was designed as a modular monolith, separating API routes, business logic, database operations, and AI processing into distinct components.

**This project is a research prototype. AI-generated assessments are intended to support clinical decision-making and are not a substitute for professional medical judgment.**

## Technology Stack

| Category | Technologies |
|---|---|
| Language | Python |
| Backend Framework | FastAPI, Uvicorn |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Database Migrations | Alembic |
| AI Integration | Google Gemini API |
| Authentication | JWT, Argon2 |
| Data Validation | Pydantic |
| Load Testing | Locust |
| Data Processing | Pandas |
| Visualization | Matplotlib |
| Testing | Pytest |

## System Architecture

The application follows a layered architecture that separates incoming API requests from database operations and AI processing.

```text
                 Client
                   |
                   v
              FastAPI API
                   |
                   v
              Route Layer
                   |
                   v
              Service Layer
                /      \
               v        v
          PostgreSQL   Gemini API
               |        |
               v        v
          Stored Data  AI Response
```

The primary components include:

- **API Layer:** Handles HTTP requests, response formatting, and request validation.
- **Route Layer:** Organizes application endpoints by functionality.
- **Service Layer:** Contains authentication, database, logging, and AI-processing logic.
- **Database Layer:** Manages relational data using PostgreSQL and SQLAlchemy.
- **AI Service:** Integrates with the Gemini API to generate structured clinical decision-support responses.

## Features

- REST API built with FastAPI.
- Patient and clinical input management.
- PostgreSQL database with relational data models.
- JWT-based authentication.
- Argon2 password hashing.
- Organization-based user management and patient-level access controls.
- AI-assisted emergency triage using the Google Gemini API.
- Structured AI responses validated with Pydantic schemas.
- Application logging.
- Database migration management with Alembic.
- Performance evaluation using Locust.
- Data preprocessing and analysis scripts for MIMIC-IV-ED Demo data.

## Project Structure

```text
DSS/
├── analysis/
│   ├── clean_logs.py
│   ├── compute_metrics.py
│   ├── generate_baseline_graphs.py
│   ├── generate_graphs.py
│   └── prepare_mimic_data.py
│
├── backend/
│   ├── config.py
│   └── security.py
│
├── database/
│   ├── database.py
│   ├── import_mimic_data.py
│   ├── init_db.py
│   └── local_settings.py
│
├── load_tests/
│   └── locustfile.py
│
├── migrations/
│   ├── env.py
│   └── versions/
│
├── models/
│   └── models.py
│
├── routes/
│   ├── auth.py
│   ├── input.py
│   ├── organizations.py
│   ├── patients.py
│   ├── process.py
│   └── retrieve.py
│
├── schemas/
│   ├── ai_response.py
│   ├── auth.py
│   ├── input.py
│   ├── organizations.py
│   ├── patients.py
│   ├── process.py
│   └── retrieve.py
│
├── services/
│   ├── ai_service.py
│   ├── auth_service.py
│   ├── database_service.py
│   └── logging_service.py
│
├── tests/
│   ├── test_ai.py
│   ├── test_db.py
│   └── test_routes.py
│
├── main.py
├── alembic.ini
├── requirements.txt
└── .gitignore
```

Runtime files, local environment configuration, database files, and MIMIC-derived data are excluded from the public repository.

## Getting Started

### Prerequisites

Before running the application, make sure you have:

- Python 3.11 or later
- PostgreSQL 16 or later
- pip
- A Google Gemini API key

### Installation

**1. Clone the repository**

```bash
git clone https://github.com/liahmeade/AI-Assisted-Clinical-Decision-Support.git
cd AI-Assisted-Clinical-Decision-Support
```

**2. Create a virtual environment**

```bash
python -m venv venv
```

Activate the environment:

macOS/Linux:

```bash
source venv/bin/activate
```

Windows:

```bash
venv\Scripts\activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

### Environment Configuration

Create a `.env` file in the project root.

Configure the environment variables required by the application, including your PostgreSQL connection details and Gemini API key.

Example:

```env
PGUSER=your_postgres_username
PGPASSWORD=your_postgres_password
PGHOST=localhost
PGPORT=5432
PGDATABASE=dss_db

GEMINI_API_KEY=your_gemini_api_key

JWT_SECRET_KEY=your_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Replace the example values with your local configuration. Never commit your `.env` file or expose API keys, database passwords, or JWT signing secrets.

The variable names in this example should match the configuration expected by the application.

## Database Setup

**1. Create the PostgreSQL database**

Create a local PostgreSQL database named:

```sql
CREATE DATABASE dss_db;
```

**2. Initialize the database**

Run the database initialization script:

```bash
python database/init_db.py
```

**3. Apply database migrations**

```bash
alembic upgrade head
```

The application uses SQLAlchemy for database operations and Alembic to manage schema migrations.

## Dataset Setup

### MIMIC-IV-ED Demo

This project uses the **MIMIC-IV-ED Demo v2.2** dataset from PhysioNet for clinical input preparation and backend testing.

The dataset is not included in this repository. You must download it separately before running the data preparation and import scripts.

**1. Download the dataset**

Visit the official PhysioNet dataset page:

https://physionet.org/content/mimic-iv-ed-demo/2.2/

Download the MIMIC-IV-ED Demo v2.2 dataset.

**2. Extract the triage data**

Locate `triage.csv.gz` in the dataset's `ed/` directory.

Extract the file and place `triage.csv` in the following location:

```text
data/
└── mimic/
    └── triage.csv
```

The `data/mimic/` directory is excluded from Git tracking and must be populated locally.

**3. Prepare the dataset**

Run the preprocessing script from the project root:

```bash
python analysis/prepare_mimic_data.py
```

The script reads `triage.csv` and:

- Assigns consistent internal patient identifiers.
- Preserves the original subject and stay identifiers in source metadata.
- Extracts the clinical input fields used by the application.
- Converts missing values into JSON `null` values.
- Identifies potentially unusual values using quality flags without modifying the original values.

The processed records are saved to:

```text
data/mimic/processed_triage.json
```

**4. Import the prepared records**

After preprocessing, run:

```bash
python database/import_mimic_data.py
```

This imports the prepared records into the PostgreSQL database.

**Important:** The preprocessing script requires only `triage.csv`. It does not read the other MIMIC-IV-ED files.

MIMIC-IV-ED Demo is a de-identified research dataset distributed under the Open Data Commons Open Database License (ODbL). Users are responsible for following the dataset's license and citation requirements. The full MIMIC-IV-ED dataset has separate credentialing and data use requirements.

Dataset citation:

Johnson, A., Bulgarelli, L., Pollard, T., Celi, L. A., Horng, S., & Mark, R. (2023). *MIMIC-IV-ED Demo (version 2.2).* PhysioNet. https://doi.org/10.13026/jzz5-vs76

## Running the Application

Start the FastAPI application from the project root:

```bash
uvicorn main:app --reload
```

The application will be available at:

```text
http://127.0.0.1:8000
```

FastAPI automatically provides interactive API documentation:

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## API Overview

The API is organized into several route modules:

| Module | Responsibility |
|---|---|
| `auth.py` | User registration, authentication, and token management |
| `input.py` | Submission and management of clinical inputs |
| `process.py` | AI-assisted clinical input processing |
| `retrieve.py` | Retrieval of stored clinical information and results |
| `organizations.py` | Organization management and membership |
| `patients.py` | Patient records and access management |

For the complete endpoint definitions, request schemas, and response formats, refer to the interactive Swagger documentation at `/docs`.

## Authentication and Access Control

The application uses JSON Web Tokens (JWT) to authenticate users.

- Passwords are hashed using Argon2 before being stored.
- Authenticated requests use JWT bearer tokens.
- JWTs are signed using the HS256 algorithm.
- Organization membership determines which organizational resources users can access.
- Patient-level access controls restrict access to authorized patient records.

These mechanisms provide separate authentication and authorization layers for protecting clinical data.

## Database Design

The PostgreSQL database uses a relational schema consisting of eight primary tables.

| Table | Purpose |
|---|---|
| `users` | Stores user account information |
| `organizations` | Stores organization records |
| `organization_members` | Associates users with organizations and their roles |
| `patients` | Stores patient records |
| `patient_access` | Manages patient-level user access |
| `clinical_inputs` | Stores submitted clinical information |
| `processing_requests` | Tracks AI-processing requests |
| `results` | Stores generated clinical decision-support results |

SQLAlchemy models define the database structure and relationships. Clinical input data is stored separately from patient records and generated processing results.

## AI Integration

The application integrates the Google Gemini API to generate AI-assisted clinical decision-support responses.

The AI service uses:

- Google Gemini API.
- `gemini-3.5-flash-lite` model configuration.
- Emergency Severity Index (ESI) Version 5 guidance.
- Structured JSON responses.
- Pydantic response validation.

The AI service is designed to return structured information that can be stored and retrieved by the backend.

AI-generated assessments are intended to assist clinicians and require professional review. The system does not independently diagnose patients or replace clinical judgment.

## Logging

The application includes a logging service for recording application activity.

Logs are written locally and can be processed using the scripts in the `analysis/` directory.

Log files are excluded from the public repository because runtime logs may contain sensitive application or request information.

## Performance Evaluation

Backend performance was evaluated using Locust to simulate concurrent API users and measure response latency, throughput, and failure rates.

### Testing Environment

| Component | Configuration |
|---|---|
| Hardware | MacBook Air M1, 8 GB RAM |
| Operating System | macOS Tahoe 26.2 |
| Python | 3.12.13 |
| FastAPI | 0.162.2 |
| SQLAlchemy | 2.0.51 |
| Locust | 2.47.0 |
| Test Duration | 2 minutes |
| Spawn Rate | 5 users/second |
| Concurrent Users | 10, 25, 50, 100, and 200 |

The backend and Locust load generator ran on the same machine.

### Optimization

Performance testing identified database operations associated with patient lookup, access verification, and clinical input insertion as an area for optimization.

The optimized implementation reused a shared SQLAlchemy session and transaction for these operations, reducing repeated database overhead.

### Performance Results

The following results compare the baseline and optimized implementations at 200 concurrent users.

| Metric | Baseline | Optimized |
|---|---:|---:|
| Average Response Time | 882.39 ms | 22.08 ms |
| 95th Percentile Response Time | 3,800 ms | 100 ms |
| Throughput | 56.27 RPS | 83.50 RPS |
| Failures | Not reported here | 0 |

The optimization reduced average response latency by approximately **40x** while increasing throughput and maintaining zero recorded failures in the optimized test.

### Performance Test Scope

The load tests focused on the clinical input submission workflow using `/input` in submit mode.

Gemini processing latency was excluded from these measurements. The results therefore represent backend submission performance rather than end-to-end AI processing performance.

Because the backend and load generator ran on the same laptop, the measurements should be interpreted within the context of the local testing environment rather than as production infrastructure benchmarks.

## Analysis and Visualization

The `analysis/` directory contains scripts used to process application logs, calculate performance metrics, and generate visualizations.

Available scripts include:

| Script | Purpose |
|---|---|
| `clean_logs.py` | Cleans application log data |
| `compute_metrics.py` | Calculates performance metrics |
| `generate_baseline_graphs.py` | Generates baseline performance graphs |
| `generate_graphs.py` | Generates optimized performance graphs |
| `prepare_mimic_data.py` | Prepares MIMIC-IV-ED Demo triage records |

Performance graphs and aggregate results are available in the `results/` directory.

## Testing

The project includes tests for AI functionality, database operations, and API routes.

Run the test suite from the project root:

```bash
pytest
```

## Limitations

- The project is a research prototype and has not been validated for clinical deployment.
- AI-generated responses require clinician review.
- The system does not train or fine-tune its own AI model.
- Load testing focused on clinical input submission and did not evaluate Gemini processing under concurrent load.
- Performance measurements were collected on a local development machine rather than production infrastructure.
- The project does not establish clinical accuracy or demonstrate improved patient outcomes.

## Disclaimer

This project was developed for academic research and educational purposes.

It is not intended to provide medical diagnoses, treatment recommendations, or autonomous clinical decisions. AI-generated outputs should not be used as a substitute for evaluation by qualified healthcare professionals.

## Author

**Jaliah Meade**  
Florida State University  
B.S. Computer Science

GitHub: https://github.com/liahmeade