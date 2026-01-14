"""Authentication router."""
from fastapi import APIRouter, Depends, HTTPException, status, Body
from sqlalchemy.orm import Session
from typing import Dict

from app.database import get_db
from app.schemas.user import UserResponse
from app.services.auth_service import auth_service
from app.utils.security import get_current_user
from app.models.user import User

router = APIRouter()


@router.post("/callback")
async def auth_callback(
    code: str = Body(..., embed=True),
    redirect_uri: str = Body(..., embed=True),
    db: Session = Depends(get_db)
) -> Dict:
    """
    Handle OAuth2 callback from Auth0.

    Exchange authorization code for access token and create/update user.

    Args:
        code: Authorization code from Auth0
        redirect_uri: Redirect URI used in authorization request
        db: Database session

    Returns:
        Dict containing access_token and user information
    """
    # Exchange code for tokens
    token_response = await auth_service.exchange_code_for_token(code, redirect_uri)

    # Verify the ID token and get user info
    id_token = token_response.get("id_token")
    if not id_token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No ID token in response"
        )

    # Decode the ID token to get user info
    user_payload = await auth_service.verify_auth0_token(id_token)

    # Get or create user in database
    user = await auth_service.get_or_create_user(db, user_payload)

    # Create our own access token
    access_token = auth_service.create_access_token(
        data={"sub": user.auth_provider_id, "email": user.email}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": UserResponse.model_validate(user)
    }


@router.post("/refresh")
async def refresh_token(
    refresh_token: str = Body(..., embed=True)
) -> Dict:
    """
    Refresh an access token using a refresh token.

    Args:
        refresh_token: Refresh token

    Returns:
        Dict containing new access_token
    """
    token_response = await auth_service.refresh_access_token(refresh_token)

    return {
        "access_token": token_response.get("access_token"),
        "token_type": "bearer"
    }


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
) -> UserResponse:
    """
    Get current authenticated user information.

    Args:
        current_user: Current authenticated user from JWT

    Returns:
        UserResponse with current user details
    """
    return UserResponse.model_validate(current_user)


@router.get("/status")
async def auth_status():
    """
    Check authentication service status.

    Returns:
        Dict with status information
    """
    return {
        "status": "ok",
        "auth_provider": "auth0",
        "domain": auth_service.auth0_domain
    }
