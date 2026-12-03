
from fastapi import APIRouter, HTTPException, status, Depends
from time import perf_counter

from schemas.process import ProcessRequest, ProcessResponse
from services.database_service import (
    get_clinical_input,
    create_processing_request,
    update_processing_request,
    create_result,
    user_has_patient_access
)
from services.ai_service import process_clinical_input
from services.logging_service import log_ai_processing
from backend.security import get_current_user
from models.models import User

router = APIRouter(prefix="/process", tags=["AI Processing"])


@router.post("/", response_model=ProcessResponse)
def process_input(
    request: ProcessRequest,
    current_user: User = Depends(get_current_user)
):
    clinical_input = get_clinical_input(request.input_id)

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

    processing_request = create_processing_request(
        patient_id=clinical_input.patient_id,
        input_id=clinical_input.id
    )

    start_time = perf_counter()

    try:
        result_data = process_clinical_input(clinical_input.input_data)

    except Exception as exc:
        latency_ms = (perf_counter() - start_time) * 1000

        update_processing_request(
            request_id=processing_request.id,
            status="failed",
            latency_ms=latency_ms
        )

        log_ai_processing(
            request_id=processing_request.id,
            input_id=clinical_input.id,
            status="failed",
            latency_ms=latency_ms
        )

        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="AI processing failed"
        ) from exc

    latency_ms = (perf_counter() - start_time) * 1000

    try:
        create_result(
            request_id=processing_request.id,
            result_data=result_data
        )

        update_processing_request(
            request_id=processing_request.id,
            status="completed",
            latency_ms=latency_ms
        )

        log_ai_processing(
            request_id=processing_request.id,
            input_id=clinical_input.id,
            status="completed",
            latency_ms=latency_ms
        )

    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save processing results"
        ) from exc

    return ProcessResponse(
        message="Clinical input processed successfully",
        request_id=processing_request.id,
        input_id=clinical_input.id,
        status="completed",
        result=result_data
    )
