from fastapi import APIRouter, HTTPException, status, Depends

from schemas.retrieve import (
    ClinicalInputRetrieveResponse,
    ResultRetrieveResponse
)
from services.database_service import (
    get_clinical_input,
    get_result,
    get_processing_request,
    user_has_patient_access
)
from backend.security import get_current_user
from models.models import User

router = APIRouter(prefix="/retrieve", tags=["Data Retrieval"])


@router.get(
    "/input/{input_id}",
    response_model=ClinicalInputRetrieveResponse
)
def retrieve_clinical_input(
    input_id: int,
    current_user: User = Depends(get_current_user)
):
    clinical_input = get_clinical_input(input_id)

    if not clinical_input:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Clinical input not found"
        )

    if not user_has_patient_access(
        current_user.id,
        clinical_input.patient_id
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have access to this patient's clinical input"
        )

    return ClinicalInputRetrieveResponse(
        input_id=clinical_input.id,
        patient_id=clinical_input.patient_id,
        input_data=clinical_input.input_data,
        created_at=clinical_input.created_at
    )


@router.get(
    "/result/{request_id}",
    response_model=ResultRetrieveResponse
)
def retrieve_ai_result(
    request_id: int,
    current_user: User = Depends(get_current_user)
):
    processing_request = get_processing_request(request_id)

    if not processing_request:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Processing request not found"
        )

    if not user_has_patient_access(
        current_user.id,
        processing_request.patient_id
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have access to this patient's results"
        )

    result = get_result(request_id)

    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="AI result not found"
        )

    return ResultRetrieveResponse(
        result_id=result.id,
        request_id=result.request_id,
        result_data=result.result_data,
        created_at=result.created_at
    )