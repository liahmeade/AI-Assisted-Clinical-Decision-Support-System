from pydantic import BaseModel, Field
from typing import Literal


class AIResponse(BaseModel):
    esi_level: int | None = Field(
        description="Proposed ESI level from 1 to 5, or null if insufficient information."
    )

    priority_rationale: str

    critical_findings: list[str]

    high_risk_indicators: list[str]

    additional_assessment: list[str]

    resource_considerations: list[str]

    uncertainties: list[str]

    requires_clinician_review: bool