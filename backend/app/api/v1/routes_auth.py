from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Header, HTTPException, Request, Response, status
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
from ...models.user import RefreshSession, User
from ...schemas.auth import AuthResponse, LoginRequest, RegisterRequest, UserResponse
from ...services.auth_sessions import (
    create_refresh_session,
    parse_refresh_token,
    refresh_secret_matches,
    refresh_session_is_active,
    rotate_refresh_session,
)

router = APIRouter(tags=["auth"])


def set_refresh_cookie(response: Response, token: str, expires_at: datetime) -> None:
    max_age = max(0, int((expires_at - datetime.now(timezone.utc)).total_seconds()))
    response.set_cookie(
        key=settings.refresh_cookie_name,
        value=token,
        max_age=max_age,
        httponly=True,
        secure=settings.refresh_cookie_secure,
        samesite="lax",
        path="/",
    )


async def issue_tokens(user: User, response: Response, session: AsyncSession) -> AuthResponse:
    refresh_session, refresh_token = create_refresh_session(str(user.id))
    session.add(refresh_session)
    await session.commit()
    set_refresh_cookie(response, refresh_token, refresh_session.expires_at)
    access_token = create_access_token({"sub": user.username})
    return AuthResponse(access_token=access_token, username=user.username)


def clear_refresh_cookie(response: Response) -> None:
    response.delete_cookie(
        key=settings.refresh_cookie_name,
        secure=settings.refresh_cookie_secure,
        httponly=True,
        samesite="lax",
        path="/",
    )


def invalid_refresh_session(response: Response, detail: str) -> HTTPException:
    clear_refresh_cookie(response)
    set_cookie = response.headers.get("set-cookie")
    headers = {"Set-Cookie": set_cookie} if set_cookie else None
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers=headers,
    )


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
async def register(
    payload: RegisterRequest,
    response: Response,
    session: AsyncSession = Depends(get_session),
):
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

    # 4. 自动生成短期访问令牌与可轮换刷新会话
    return await issue_tokens(user, response, session)


@router.post("/auth/login", response_model=AuthResponse)
async def login(
    payload: LoginRequest,
    response: Response,
    session: AsyncSession = Depends(get_session),
):
    # 1. 查找用户
    result = await session.execute(select(User).where(User.username == payload.username))
    user = result.scalar_one_or_none()

    if not user or not verify_password(payload.password, user.hashed_password):
        raise APIError("INVALID_CREDENTIALS", "用户名或密码错误", http_status=401)

    if not user.is_active:
        raise APIError("ACCOUNT_DEACTIVATED", "用户账号已被禁用", http_status=403)

    # 2. 生成短期访问令牌与可轮换刷新会话
    return await issue_tokens(user, response, session)


@router.post("/auth/refresh", response_model=AuthResponse)
async def refresh_access_token(
    request: Request,
    response: Response,
    session: AsyncSession = Depends(get_session),
):
    raw_token = request.cookies.get(settings.refresh_cookie_name)
    parsed = parse_refresh_token(raw_token or "")
    if parsed is None:
        raise invalid_refresh_session(response, "Refresh session missing or invalid")

    session_id, secret = parsed
    result = await session.execute(
        select(RefreshSession)
        .where(RefreshSession.id == session_id)
        .with_for_update()
    )
    refresh_session = result.scalar_one_or_none()
    if refresh_session is None:
        raise invalid_refresh_session(response, "Refresh session missing or invalid")

    now = datetime.now(timezone.utc)
    if not refresh_secret_matches(refresh_session, secret):
        refresh_session.revoked_at = now
        await session.commit()
        raise invalid_refresh_session(response, "Refresh token reuse detected")

    if not refresh_session_is_active(refresh_session, now):
        refresh_session.revoked_at = refresh_session.revoked_at or now
        await session.commit()
        raise invalid_refresh_session(response, "Refresh session expired or revoked")

    user = await session.get(User, refresh_session.user_id)
    if user is None or not user.is_active:
        refresh_session.revoked_at = now
        await session.commit()
        raise invalid_refresh_session(response, "User account unavailable")

    refresh_token = rotate_refresh_session(refresh_session, now)
    await session.commit()
    set_refresh_cookie(response, refresh_token, refresh_session.expires_at)
    access_token = create_access_token({"sub": user.username})
    return AuthResponse(access_token=access_token, username=user.username)


@router.post("/auth/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    request: Request,
    response: Response,
    session: AsyncSession = Depends(get_session),
):
    raw_token = request.cookies.get(settings.refresh_cookie_name)
    parsed = parse_refresh_token(raw_token or "")
    if parsed is not None:
        session_id, secret = parsed
        result = await session.execute(
            select(RefreshSession)
            .where(RefreshSession.id == session_id)
            .with_for_update()
        )
        refresh_session = result.scalar_one_or_none()
        if refresh_session is not None and refresh_secret_matches(refresh_session, secret):
            refresh_session.revoked_at = datetime.now(timezone.utc)
            await session.commit()

    clear_refresh_cookie(response)


@router.get("/auth/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    return UserResponse(
        id=str(current_user.id),
        username=current_user.username,
        is_active=current_user.is_active,
    )
