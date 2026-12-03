from pydantic import BaseModel
from typing import Any
from datetime import datetime

class ClinicalInputRetrieveResponse(BaseModel):
    input_id: int
    patient_id: int
    input_data: dict[str, Any]
    created_at: datetime

class ResultRetrieveResponse(BaseModel):
    result_id: int
    request_id: int
    result_data: dict[str, Any]
    created_at: datetime