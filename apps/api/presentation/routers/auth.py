from fastapi import APIRouter, Depends

from application.dtos.auth import LoginInputDTO, LogoutInputDTO, RefreshInputDTO
from application.use_cases.login import LoginUseCase
from application.use_cases.logout import LogoutUseCase
from application.use_cases.refresh_token import RefreshTokenUseCase
from presentation.dependencies import (
    get_login_use_case,
    get_logout_use_case,
    get_refresh_token_use_case,
)
from presentation.schemas.auth import LoginRequest, RefreshRequest, TokenResponse

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
async def login(
    body: LoginRequest,
    use_case: LoginUseCase = Depends(get_login_use_case),
) -> TokenResponse:
    result = await use_case.execute(
        LoginInputDTO(email=body.email, password=body.password)
    )
    return TokenResponse(
        access_token=result.access_token, refresh_token=result.refresh_token
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh(
    body: RefreshRequest,
    use_case: RefreshTokenUseCase = Depends(get_refresh_token_use_case),
) -> TokenResponse:
    result = await use_case.execute(RefreshInputDTO(refresh_token=body.refresh_token))
    return TokenResponse(
        access_token=result.access_token, refresh_token=result.refresh_token
    )


@router.post("/logout", status_code=204)
async def logout(
    body: RefreshRequest,
    use_case: LogoutUseCase = Depends(get_logout_use_case),
) -> None:
    await use_case.execute(LogoutInputDTO(refresh_token=body.refresh_token))
