import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from app.database import get_db
from app.core.security import verify_password, get_password_hash, create_access_token

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])


class RegisterRequest(BaseModel):
    username: str
    email: str
    password: str
    role: str = "VIEWER"
    department: str = ""


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str


# In-memory user store for demo (replace with DB in production)
_users: dict = {}


@router.post("/register", response_model=TokenResponse)
async def register(request: RegisterRequest):
    if request.username in _users:
        raise HTTPException(status_code=400, detail="Username already registered")
    user_id = str(uuid.uuid4())
    _users[request.username] = {
        "id": user_id,
        "username": request.username,
        "email": request.email,
        "password_hash": get_password_hash(request.password),
        "role": request.role,
        "department": request.department,
    }
    token = create_access_token({"sub": user_id, "role": request.role, "username": request.username})
    return TokenResponse(access_token=token, role=request.role)


@router.post("/login", response_model=TokenResponse)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = _users.get(form_data.username)
    if not user or not verify_password(form_data.password, user["password_hash"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    token = create_access_token({"sub": user["id"], "role": user["role"], "username": user["username"]})
    return TokenResponse(access_token=token, role=user["role"])
