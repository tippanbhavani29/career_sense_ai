import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from backend.database import get_db
from backend.models.orm_models import User, Role, Institution
from backend.models.schemas import UserRegister, UserLogin, TokenResponse, UserOut
from backend.utils.auth import hash_password, verify_password, create_access_token, get_current_user
import uuid

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=TokenResponse, status_code=201)
async def register(payload: UserRegister, db: AsyncSession = Depends(get_db)):
    try:
        # Check email exists
        existing = await db.execute(select(User).where(User.email == payload.email))
        if existing.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="Email already registered")

        # Get role
        role_result = await db.execute(select(Role).where(Role.name == payload.role))
        role = role_result.scalar_one_or_none()
        if not role:
            raise HTTPException(status_code=400, detail="Invalid role")

        # Create institution if needed
        institution_id = None
        if payload.role == "institution" and payload.institution_name:
            inst = Institution(
                name=payload.institution_name,
                description=f"Institution: {payload.institution_name}",
            )
            db.add(inst)
            await db.flush()
            institution_id = inst.id

        user = User(
            email=payload.email,
            full_name=payload.full_name,
            hashed_password=hash_password(payload.password),
            role_id=role.id,
            institution_id=institution_id,
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)

        # Update institution admin
        if institution_id:
            inst.admin_id = user.id
            await db.commit()

        token = create_access_token({"sub": str(user.id), "role": payload.role})
        logger.info(f"New user registered: {user.email} as {payload.role}")
        return TokenResponse(access_token=token, role=payload.role, user_id=str(user.id))

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Registration error: {e}")
        await db.rollback()
        raise HTTPException(status_code=500, detail="Registration failed")


@router.post("/login", response_model=TokenResponse)
async def login(payload: UserLogin, db: AsyncSession = Depends(get_db)):
    try:
        result = await db.execute(
            select(User, Role).join(Role, User.role_id == Role.id).where(User.email == payload.email)
        )
        row = result.first()
        if not row:
            raise HTTPException(status_code=401, detail="Invalid credentials")

        user, role = row
        if not user.is_active:
            raise HTTPException(status_code=401, detail="Account is deactivated")
        if not verify_password(payload.password, user.hashed_password):
            raise HTTPException(status_code=401, detail="Invalid credentials")

        token = create_access_token({"sub": str(user.id), "role": role.name})
        logger.info(f"User logged in: {user.email}")
        return TokenResponse(access_token=token, role=role.name, user_id=str(user.id))

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error: {e}")
        raise HTTPException(status_code=500, detail="Login failed")


@router.get("/me", response_model=UserOut)
async def get_me(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    try:
        result = await db.execute(select(Role).where(Role.id == current_user.role_id))
        role = result.scalar_one_or_none()
        return UserOut(
            id=current_user.id,
            email=current_user.email,
            full_name=current_user.full_name,
            role=role.name if role else "student",
            is_active=current_user.is_active,
            created_at=current_user.created_at,
        )
    except Exception as e:
        logger.error(f"Get me error: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch user info")
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    # Fix bcrypt limitation safely
    password = password.encode('utf-8')[:72].decode('utf-8', errors='ignore')
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    plain_password = plain_password.encode('utf-8')[:72].decode('utf-8', errors='ignore')
    return pwd_context.verify(plain_password, hashed_password)