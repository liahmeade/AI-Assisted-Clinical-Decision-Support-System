from fastapi import APIRouter, Depends, HTTPException, status

from backend.security import get_current_user
from models.models import User
from schemas.organizations import (
    OrganizationCreate,
    OrganizationResponse,
    OrganizationMemberCreate,
    OrganizationMemberResponse
)
from services.database_service import (
    create_organization,
    get_organization,
    get_organization_member,
    get_user_organizations,
    add_organization_member
)

router = APIRouter(prefix="/organizations", tags=["Organizations"])


@router.post(
    "/",
    response_model=OrganizationResponse,
    status_code=status.HTTP_201_CREATED
)
def create_new_organization(
    organization: OrganizationCreate,
    current_user: User = Depends(get_current_user)
):
    return create_organization(
        name=organization.name,
        creator_id=current_user.id
    )


@router.get("/", response_model=list[OrganizationResponse])
def retrieve_user_organizations(
    current_user: User = Depends(get_current_user)
):
    return get_user_organizations(current_user.id)


@router.post(
    "/{organization_id}/members",
    response_model=OrganizationMemberResponse,
    status_code=status.HTTP_201_CREATED
)
def add_member(
    organization_id: int,
    member: OrganizationMemberCreate,
    current_user: User = Depends(get_current_user)
):
    organization = get_organization(organization_id)

    if not organization:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found"
        )

    current_membership = get_organization_member(
        current_user.id,
        organization_id
    )

    if not current_membership or current_membership.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only organization administrators can add members"
        )

    try:
        return add_organization_member(
            user_id=member.user_id,
            organization_id=organization_id,
            role=member.role
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )