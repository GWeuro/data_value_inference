from fastapi import APIRouter, Depends, Header, HTTPException, status, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.config import settings
from ...core.errors import APIError
from ...core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from ...db.session import get_session
from ...models.user import User
from ...schemas.auth import AuthResponse, LoginRequest, RegisterRequest, UserResponse

router = APIRouter(tags=["auth"])


async def get_current_user(
    request: Request,
    authorization: str | None = Header(None),
    session: AsyncSession = Depends(get_session)
) -> User:
    """Dependency to retrieve and validate the currently logged in user."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication token missing or invalid",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = authorization.split(" ")[1]
    payload = decode_access_token(token)
    if not payload or "sub" not in payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session expired or signature invalid",
            headers={"WWW-Authenticate": "Bearer"},
        )

    username = payload["sub"]
    result = await session.execute(select(User).where(User.username == username))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authenticated user no longer exists",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account is deactivated",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Set user_id in request state for logging middleware
    request.state.user_id = str(user.id)

    return user


@router.post("/auth/register", response_model=AuthResponse, status_code=201)
async def register(payload: RegisterRequest, session: AsyncSession = Depends(get_session)):
    # 1. 校验注册码
    if payload.signup_code != settings.signup_code:
        raise APIError("INVALID_SIGNUP_CODE", "注册校验码错误，无法完成注册", http_status=400)

    # 2. 检查用户名冲突
    result = await session.execute(select(User).where(User.username == payload.username))
    existing = result.scalar_one_or_none()
    if existing:
        raise APIError("USER_ALREADY_EXISTS", "该用户名已被注册", http_status=400)

    # 3. 创建用户
    hashed = hash_password(payload.password)
    user = User(username=payload.username, hashed_password=hashed, is_active=True)
    session.add(user)
    await session.commit()
    await session.refresh(user)

    # 4. 自动生成Token并返回
    token = create_access_token({"sub": user.username})
    return AuthResponse(access_token=token, username=user.username)


@router.post("/auth/login", response_model=AuthResponse)
async def login(payload: LoginRequest, session: AsyncSession = Depends(get_session)):
    # 1. 查找用户
    result = await session.execute(select(User).where(User.username == payload.username))
    user = result.scalar_one_or_none()

    if not user or not verify_password(payload.password, user.hashed_password):
        raise APIError("INVALID_CREDENTIALS", "用户名或密码错误", http_status=401)

    if not user.is_active:
        raise APIError("ACCOUNT_DEACTIVATED", "用户账号已被禁用", http_status=403)

    # 2. 生成Token并返回
    token = create_access_token({"sub": user.username})
    return AuthResponse(access_token=token, username=user.username)


@router.get("/auth/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    return UserResponse(
        id=str(current_user.id),
        username=current_user.username,
        is_active=current_user.is_active,
    )
