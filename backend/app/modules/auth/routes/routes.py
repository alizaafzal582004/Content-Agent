from fastapi import APIRouter, status

from app.modules.auth.controllers import controller
from app.modules.auth.helpers.dependencies import CurrentUser, SessionDep
from app.modules.auth.models.request_models import LoginRequest, RegisterRequest
from app.modules.auth.models.response_models import TokenResponse, UserResponse

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(data: RegisterRequest, session: SessionDep) -> UserResponse:
    return await controller.register(session, data)


@router.post("/login", response_model=TokenResponse)
async def login(data: LoginRequest, session: SessionDep) -> TokenResponse:
    return await controller.login(session, data)


@router.get("/me", response_model=UserResponse)
async def me(user: CurrentUser) -> UserResponse:
    return controller.me(user)
