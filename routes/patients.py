from fastapi import APIRouter, Depends, HTTPException, status
from backend.security import get_current_user
from models.models import User
from schemas.patients import (
    PatientCreate,
    PatientResponse,
    PatientAccessCreate,
    PatientAccessResponse
)
from services.database_service import (
    create_patient_with_access,
    get_patient_by_identifier,
    get_organization_member,
    get_patient_by_id,
    user_has_patient_access,
    grant_patient_access
)
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

router = APIRouter(prefix="/patients", tags=["Patients"])


@router.post(
    "/",
    response_model=PatientResponse,
    status_code=status.HTTP_201_CREATED
)
def create_new_patient(
    patient: PatientCreate,
    current_user: User = Depends(get_current_user)
):
    membership = get_organization_member(
        current_user.id,
        patient.organization_id
    )

    if not membership:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a member of this organization"
        )

    try:
        return create_patient_with_access(
            patient_identifier=patient.patient_identifier,
            organization_id=patient.organization_id,
            user_id=current_user.id
        )

    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A patient with this identifier already exists in this organization"
        )

    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="A database error occurred while creating the patient"
        )

@router.get(
    "/{organization_id}/{patient_identifier}",
    response_model=PatientResponse
)
def retrieve_patient(
    organization_id: int,
    patient_identifier: str,
    current_user: User = Depends(get_current_user)
):
    membership = get_organization_member(
        current_user.id,
        organization_id
    )

    if not membership:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a member of this organization"
        )

    patient = get_patient_by_identifier(
        patient_identifier=patient_identifier,
        organization_id=organization_id
    )

    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found"
        )

    from services.database_service import user_has_patient_access

    if not user_has_patient_access(current_user.id, patient.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have access to this patient"
        )

    return patient


@router.post(
    "/{patient_id}/access",
    response_model=PatientAccessResponse,
    status_code=status.HTTP_201_CREATED
)
def grant_access(
    patient_id: int,
    access_request: PatientAccessCreate,
    current_user: User = Depends(get_current_user)
):
    from services.database_service import (
        get_patient_by_id,
        user_has_patient_access
    )

    patient = get_patient_by_id(patient_id)

    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found"
        )

    membership = get_organization_member(
        current_user.id,
        patient.organization_id
    )

    if not membership or membership.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only organization administrators can grant patient access"
        )

    target_membership = get_organization_member(
        access_request.user_id,
        patient.organization_id
    )

    if not target_membership:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The user must belong to the patient's organization"
        )

    try:
        return grant_patient_access(
            user_id=access_request.user_id,
            patient_id=patient_id,
            granted_by=current_user.id
        )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to grant patient access"
        )