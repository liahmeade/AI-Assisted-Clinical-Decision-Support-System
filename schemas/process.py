from pydantic import BaseModel
from typing import Any

class ProcessRequest(BaseModel):
    input_id: int

class ProcessResponse(BaseModel):
    message: str
    request_id: int
    input_id: int
    status: str
    result: dict[str, Any]