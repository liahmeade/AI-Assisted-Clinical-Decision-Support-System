from pydantic import BaseModel, Field


class PatientCreate(BaseModel):
    patient_identifier: str = Field(min_length=1, max_length=255)
    organization_id: int


class PatientResponse(BaseModel):
    id: int
    patient_identifier: str
    organization_id: int

    model_config = {"from_attributes": True}


class PatientAccessCreate(BaseModel):
    user_id: int


class PatientAccessResponse(BaseModel):
    user_id: int
    patient_id: int
    granted_by: int

    model_config = {"from_attributes": True}