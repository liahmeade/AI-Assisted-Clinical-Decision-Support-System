from database.database import SessionLocal
from models.models import (
    User,
    Patients,
    Clinical_inputs,
    Processing_requests,
    Results,
    Organizations,
    Organization_members,
    Patient_access
)
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError


def create_user(username: str, password_hash: str):
    with SessionLocal() as session:
        try:
            user = User(username=username, password_hash=password_hash)

            session.add(user)
            session.commit()
            session.refresh(user)

            return user

        except Exception:
            session.rollback()
            raise


def get_user_by_username(username: str):
    with SessionLocal() as session:
        statement = select(User).where(User.username == username)
        user = session.scalars(statement).first()

        return user


def create_patient(patient_identifier: str):
    with SessionLocal() as session:
        try:
            patient = Patients(
                patient_identifier=patient_identifier,
                organization_id=organization_id
            )

            session.add(patient)
            session.commit()
            session.refresh(patient)

            return patient

        except Exception:
            session.rollback()
            raise


def get_patient_by_identifier(patient_identifier: str, organization_id: int):
    with SessionLocal() as session:
        statement = select(Patients).where(
            Patients.patient_identifier == patient_identifier,
            Patients.organization_id == organization_id
        )
        patient = session.scalars(statement).first()

        return patient


def get_patient_by_id(patient_id: int):
    with SessionLocal() as session:
        patient = session.get(Patients, patient_id)
        return patient


def create_clinical_input(patient_id: int, input_data: dict):
    with SessionLocal() as session:
        try:
            clinical_input = Clinical_inputs(
                patient_id=patient_id,
                input_data=input_data
            )

            session.add(clinical_input)
            session.commit()
            session.refresh(clinical_input)

            return clinical_input

        except Exception:
            session.rollback()
            raise


# --------------------------------------------------
# SESSION-AWARE FUNCTIONS FOR /input/
# --------------------------------------------------

def get_patient_by_id_with_session(session, patient_id: int):
    return session.get(Patients, patient_id)


def user_has_patient_access_with_session(
    session,
    user_id: int,
    patient: Patients
):
    membership = session.execute(
        select(Organization_members).where(
            Organization_members.user_id == user_id,
            Organization_members.organization_id == patient.organization_id
        )
    ).scalar_one_or_none()

    if not membership:
        return False

    if membership.role == "admin":
        return True

    access = session.execute(
        select(Patient_access.id).where(
            Patient_access.user_id == user_id,
            Patient_access.patient_id == patient.id
        )
    ).scalar_one_or_none()

    return access is not None


def create_clinical_input_with_session(
    session,
    patient_id: int,
    input_data: dict
):
    clinical_input = Clinical_inputs(
        patient_id=patient_id,
        input_data=input_data
    )

    session.add(clinical_input)
    session.flush()

    return clinical_input


# --------------------------------------------------
# EXISTING FUNCTIONS
# --------------------------------------------------

def get_clinical_input(input_id: int):
    with SessionLocal() as session:
        statement = select(Clinical_inputs).where(
            Clinical_inputs.id == input_id
        )
        clinical_input = session.scalars(statement).first()

        return clinical_input


def create_processing_request(patient_id: int, input_id: int):
    with SessionLocal() as session:
        try:
            request = Processing_requests(
                patient_id=patient_id,
                input_id=input_id
            )

            session.add(request)
            session.commit()
            session.refresh(request)

            return request

        except Exception:
            session.rollback()
            raise


def update_processing_request(
    request_id: int,
    status: str,
    latency_ms: float
):
    with SessionLocal() as session:
        try:
            request = session.get(Processing_requests, request_id)

            if request is None:
                return None

            request.status = status
            request.latency_ms = latency_ms

            if status == "completed":
                request.completed_at = func.now()

            session.commit()
            session.refresh(request)

            return request

        except Exception:
            session.rollback()
            raise


def create_result(request_id: int, result_data: dict):
    with SessionLocal() as session:
        try:
            result = Results(
                request_id=request_id,
                result_data=result_data
            )

            session.add(result)
            session.commit()
            session.refresh(result)

            return result

        except Exception:
            session.rollback()
            raise


def get_result(request_id: int):
    with SessionLocal() as session:
        statement = select(Results).where(
            Results.request_id == request_id
        )
        result = session.scalars(statement).first()

        return result


def get_user_by_id(user_id: int):
    with SessionLocal() as session:
        user = session.get(User, user_id)
        return user


def create_organization(name: str, creator_id: int):
    with SessionLocal() as session:
        try:
            organization = Organizations(name=name)
            session.add(organization)
            session.flush()

            membership = Organization_members(
                user_id=creator_id,
                organization_id=organization.id,
                role="admin"
            )

            session.add(membership)
            session.commit()
            session.refresh(organization)

            return organization

        except Exception:
            session.rollback()
            raise


def get_organization(organization_id: int):
    with SessionLocal() as session:
        return session.execute(
            select(Organizations).where(
                Organizations.id == organization_id
            )
        ).scalar_one_or_none()


def add_organization_member(
    user_id: int,
    organization_id: int,
    role: str
):
    if role not in ["admin", "clinician"]:
        raise ValueError("Invalid organization role")

    with SessionLocal() as session:
        try:
            existing = session.execute(
                select(Organization_members).where(
                    Organization_members.user_id == user_id,
                    Organization_members.organization_id == organization_id
                )
            ).scalar_one_or_none()

            if existing:
                raise ValueError(
                    "User is already a member of this organization"
                )

            membership = Organization_members(
                user_id=user_id,
                organization_id=organization_id,
                role=role
            )

            session.add(membership)
            session.commit()
            session.refresh(membership)

            return membership

        except Exception:
            session.rollback()
            raise


def get_organization_member(user_id: int, organization_id: int):
    with SessionLocal() as session:
        return session.execute(
            select(Organization_members).where(
                Organization_members.user_id == user_id,
                Organization_members.organization_id == organization_id
            )
        ).scalar_one_or_none()


def get_user_organizations(user_id: int):
    with SessionLocal() as session:
        return session.execute(
            select(Organizations)
            .join(
                Organization_members,
                Organizations.id == Organization_members.organization_id
            )
            .where(Organization_members.user_id == user_id)
        ).scalars().all()


def grant_patient_access(
    user_id: int,
    patient_id: int,
    granted_by: int
):
    with SessionLocal() as session:
        try:
            existing = session.execute(
                select(Patient_access).where(
                    Patient_access.user_id == user_id,
                    Patient_access.patient_id == patient_id
                )
            ).scalar_one_or_none()

            if existing:
                return existing

            access = Patient_access(
                user_id=user_id,
                patient_id=patient_id,
                granted_by=granted_by
            )

            session.add(access)
            session.commit()
            session.refresh(access)

            return access

        except Exception:
            session.rollback()
            raise


def user_has_patient_access(user_id: int, patient_id: int):
    with SessionLocal() as session:
        patient = session.execute(
            select(Patients).where(Patients.id == patient_id)
        ).scalar_one_or_none()

        if not patient:
            return False

        membership = session.execute(
            select(Organization_members).where(
                Organization_members.user_id == user_id,
                Organization_members.organization_id == patient.organization_id
            )
        ).scalar_one_or_none()

        if not membership:
            return False

        if membership.role == "admin":
            return True

        access = session.execute(
            select(Patient_access).where(
                Patient_access.user_id == user_id,
                Patient_access.patient_id == patient_id
            )
        ).scalar_one_or_none()

        return access is not None


def create_patient_with_access(
    patient_identifier: str,
    organization_id: int,
    user_id: int
):
    with SessionLocal() as session:
        try:
            patient = Patients(
                patient_identifier=patient_identifier,
                organization_id=organization_id
            )

            session.add(patient)
            session.flush()

            access = Patient_access(
                user_id=user_id,
                patient_id=patient.id,
                granted_by=user_id
            )

            session.add(access)

            session.commit()
            session.refresh(patient)

            return patient

        except Exception:
            session.rollback()
            raise


def get_processing_request(request_id: int):
    with SessionLocal() as session:
        return session.execute(
            select(Processing_requests).where(
                Processing_requests.id == request_id
            )
        ).scalar_one_or_none()
