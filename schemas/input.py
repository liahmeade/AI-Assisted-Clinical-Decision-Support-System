from pydantic import BaseModel, Field
from typing import Any

class ClinicalInputRequest(BaseModel):
    patient_id: int
    input_data: dict[str, Any]

class ClinicalInputResponse(BaseModel):
    message: str
    input_id: int
    patient_id: int