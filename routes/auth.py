from fastapi import APIRouter, HTTPException, status
from schemas.auth import UserRegister, UserLogin, TokenResponse
from services.auth_service import(hash_password, verify_password, create_access_token)
from services.database_service import(create_user, get_user_by_username)

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", status_code=status.HTTP_201_CREATED)
def register_user(user: UserRegister):
    existing_user = get_user_by_username(user.username)
    
    if existing_user:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already registered")

    hashed_password = hash_password(user.password)
    new_user = create_user(user.username, hashed_password)

    return {
    "message": "User registered successfully",
    "user_id": new_user.id
    }

@router.post("/login", response_model=TokenResponse)
def login_user(user: UserLogin):
    existing_user = get_user_by_username(user.username)
    if not existing_user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")
    
    password_is_valid = verify_password(user.password, existing_user.password_hash)
    
    if not password_is_valid:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")

    new_access_token = create_access_token(str(existing_user.id))
    return TokenResponse(
        access_token=new_access_token,
        token_type="bearer"
    )