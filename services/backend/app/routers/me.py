from fastapi import APIRouter, Depends
from app.middleware.jwt_auth import get_current_user
from app.models.users import User
from app.schemas.auth import UserResponse

router = APIRouter(prefix="/api/v1", tags=["user"])


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user
