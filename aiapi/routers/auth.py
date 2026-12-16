from fastapi import APIRouter, Depends
from aiapi.security import verify_api_key, create_access_token
from aiapi.schemas import TokenRequest, TokenResponse

router = APIRouter(prefix="/auth", tags=["authentication"])

@router.post("/token", response_model=TokenResponse)
def issue_token(payload: TokenRequest, role: str = Depends(verify_api_key)):
    return TokenResponse(access_token=create_access_token(role), role=role)
