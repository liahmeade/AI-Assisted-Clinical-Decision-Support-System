import os
from dotenv import load_dotenv

load_dotenv()

postgresql = {
    "pguser": os.getenv("PGUSER"),
    "pgpasswd": os.getenv("PGPASSWORD"),
    "pghost": os.getenv("PGHOST", "localhost"),
    "pgport": int(os.getenv("PGPORT", "5432")),
    "pgdb": os.getenv("PGDATABASE", "dss_db")
}