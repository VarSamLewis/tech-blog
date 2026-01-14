"""Authentication service for Auth0 and JWT management."""
import httpx
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from jose import jwt, JWTError
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.config import settings
from app.models.user import User
from app.schemas.user import UserCreate


class AuthService:
    """Service for handling authentication with Auth0 and JWT."""

    def __init__(self):
        """Initialize Auth0 authentication service."""
        self.auth0_domain = settings.AUTH0_DOMAIN
        self.client_id = settings.AUTH0_CLIENT_ID
        self.client_secret = settings.AUTH0_CLIENT_SECRET
        self.audience = settings.AUTH0_AUDIENCE
        self.algorithms = settings.AUTH0_ALGORITHMS

    async def get_auth0_public_key(self) -> Dict[str, Any]:
        """
        Fetch Auth0 public key for JWT verification.

        Returns:
            Dict containing the JWKS (JSON Web Key Set).
        """
        jwks_url = f"https://{self.auth0_domain}/.well-known/jwks.json"
        async with httpx.AsyncClient() as client:
            response = await client.get(jwks_url)
            response.raise_for_status()
            return response.json()

    async def verify_auth0_token(self, token: str) -> Dict[str, Any]:
        """
        Verify an Auth0 JWT token.

        Args:
            token: The JWT token to verify

        Returns:
            Dict containing the decoded token payload

        Raises:
            HTTPException: If token is invalid or expired
        """
        try:
            # For RS256 (Auth0), we'd need to fetch the public key
            # For development, we can use the JWT_SECRET for HS256
            unverified_header = jwt.get_unverified_header(token)

            # Decode and verify the token
            payload = jwt.decode(
                token,
                settings.JWT_SECRET,  # In production, use Auth0 public key
                algorithms=[settings.JWT_ALGORITHM],
                audience=self.audience,
                issuer=f"https://{self.auth0_domain}/"
            )

            return payload
        except JWTError as e:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Could not validate credentials: {str(e)}",
                headers={"WWW-Authenticate": "Bearer"},
            )

    def create_access_token(
        self,
        data: Dict[str, Any],
        expires_delta: Optional[timedelta] = None
    ) -> str:
        """
        Create a JWT access token.

        Args:
            data: Data to encode in the token
            expires_delta: Optional expiration time delta

        Returns:
            Encoded JWT token
        """
        to_encode = data.copy()

        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(
                minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
            )

        to_encode.update({
            "exp": expire,
            "iat": datetime.utcnow(),
            "iss": f"https://{self.auth0_domain}/"
        })

        encoded_jwt = jwt.encode(
            to_encode,
            settings.JWT_SECRET,
            algorithm=settings.JWT_ALGORITHM
        )

        return encoded_jwt

    async def get_or_create_user(
        self,
        db: Session,
        auth_payload: Dict[str, Any]
    ) -> User:
        """
        Get existing user or create a new one from Auth0 payload.

        Args:
            db: Database session
            auth_payload: Decoded Auth0 JWT payload

        Returns:
            User object
        """
        auth_provider_id = auth_payload.get("sub")
        email = auth_payload.get("email")
        name = auth_payload.get("name") or auth_payload.get("nickname") or email

        if not auth_provider_id or not email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid auth payload: missing sub or email"
            )

        # Check if user exists
        user = db.query(User).filter(
            User.auth_provider_id == auth_provider_id
        ).first()

        if not user:
            # Create new user
            user = User(
                auth_provider_id=auth_provider_id,
                email=email,
                display_name=name
            )
            db.add(user)
            db.commit()
            db.refresh(user)

        return user

    async def exchange_code_for_token(
        self,
        code: str,
        redirect_uri: str
    ) -> Dict[str, Any]:
        """
        Exchange authorization code for access token (OAuth2 flow).

        Args:
            code: Authorization code from Auth0
            redirect_uri: Redirect URI used in the authorization request

        Returns:
            Dict containing access_token, id_token, etc.
        """
        token_url = f"https://{self.auth0_domain}/oauth/token"

        data = {
            "grant_type": "authorization_code",
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "code": code,
            "redirect_uri": redirect_uri
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(token_url, json=data)

            if response.status_code != 200:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Failed to exchange code for token"
                )

            return response.json()

    async def refresh_access_token(
        self,
        refresh_token: str
    ) -> Dict[str, Any]:
        """
        Refresh an access token using a refresh token.

        Args:
            refresh_token: The refresh token

        Returns:
            Dict containing new access_token
        """
        token_url = f"https://{self.auth0_domain}/oauth/token"

        data = {
            "grant_type": "refresh_token",
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "refresh_token": refresh_token
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(token_url, json=data)

            if response.status_code != 200:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Failed to refresh token"
                )

            return response.json()


# Global instance
auth_service = AuthService()
