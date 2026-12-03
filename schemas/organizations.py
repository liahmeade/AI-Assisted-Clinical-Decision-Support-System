from pydantic import BaseModel, Field


class OrganizationCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)


class OrganizationResponse(BaseModel):
    id: int
    name: str

    model_config = {"from_attributes": True}


class OrganizationMemberCreate(BaseModel):
    user_id: int
    role: str


class OrganizationMemberResponse(BaseModel):
    user_id: int
    organization_id: int
    role: str

    model_config = {"from_attributes": True}