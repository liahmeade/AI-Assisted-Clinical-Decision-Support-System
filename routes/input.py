from fastapi import APIRouter, HTTPException, status, Depends

from schemas.input import ClinicalInputRequest, ClinicalInputResponse
from database.database import SessionLocal
from services.database_service import (
    get_patient_by_id_with_session,
    user_has_patient_access_with_session,
    create_clinical_input_with_session
)
from backend.security import get_current_user
from models.models import User

router = APIRouter(prefix="/input", tags=["Clinical Inputs"])


@router.post(
    "/",
    response_model=ClinicalInputResponse,
    status_code=status.HTTP_201_CREATED
)
def submit_clinical_input(
    input: ClinicalInputRequest,
    current_user: User = Depends(get_current_user)
):
    with SessionLocal() as session:
        try:
            # Retrieve patient
            patient = get_patient_by_id_with_session(
                session,
                input.patient_id
            )

            if not patient:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Patient not found"
                )

            # Check organization membership and patient access
            if not user_has_patient_access_with_session(
                session,
                current_user.id,
                patient
            ):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You do not have access to this patient"
                )

            # Create clinical input
            clinical_input = create_clinical_input_with_session(
                session,
                patient_id=patient.id,
                input_data=input.input_data
            )

            # Commit transaction
            session.commit()
            session.refresh(clinical_input)

            return ClinicalInputResponse(
                message="Clinical input saved successfully",
                input_id=clinical_input.id,
                patient_id=clinical_input.patient_id
            )

        except Exception:
            session.rollback()
            raise
