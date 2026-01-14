"""Code execution router."""
from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from sqlalchemy.orm import Session
from typing import Optional

from app.database import get_db
from app.models.user import User
from app.schemas.code import (
    ExecuteCodeRequest,
    ExecuteCodeResponse,
    ExecutionHistoryResponse,
    ExecutionLogResponse,
    RateLimitStatus
)
from app.services.execution_service import execution_service
from app.services.rate_limiter import rate_limiter
from app.utils.security import get_optional_user, get_client_ip

router = APIRouter()


@router.post("/server", response_model=ExecuteCodeResponse)
async def execute_server_code(
    request: Request,
    execute_request: ExecuteCodeRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user)
):
    """
    Execute Python code on the server in a sandboxed environment.

    Rate limits apply: 10/minute, 100/hour, 500/day per user or IP.

    Args:
        request: FastAPI request for IP extraction
        execute_request: Code execution request
        db: Database session
        current_user: Optional authenticated user

    Returns:
        ExecuteCodeResponse with output/error and execution time

    Raises:
        HTTPException: If rate limit exceeded or validation fails
    """
    # Get identifier for rate limiting (user ID or IP)
    identifier = str(current_user.id) if current_user else get_client_ip(request)

    # Check and enforce rate limit
    rate_limiter.check_and_enforce(identifier)

    # Execute the code
    result = await execution_service.execute_python_code(
        code=execute_request.code,
        timeout=None  # Use default from settings
    )

    # Log execution
    await execution_service.log_execution(
        db=db,
        code=execute_request.code,
        result=result,
        ip_address=get_client_ip(request),
        user=current_user,
        snippet_id=execute_request.snippet_id
    )

    return ExecuteCodeResponse(**result)


@router.get("/history", response_model=ExecutionHistoryResponse)
async def get_execution_history(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
    request: Request = None
):
    """
    Get execution history for the current user or IP.

    Args:
        page: Page number
        page_size: Items per page
        db: Database session
        current_user: Optional authenticated user
        request: FastAPI request

    Returns:
        ExecutionHistoryResponse with paginated execution logs
    """
    # Get logs by user ID or IP
    if current_user:
        logs, total = await execution_service.get_execution_history(
            db=db,
            user_id=current_user.id,
            page=page,
            page_size=page_size
        )
    else:
        ip_address = get_client_ip(request)
        logs, total = await execution_service.get_execution_history(
            db=db,
            ip_address=ip_address,
            page=page,
            page_size=page_size
        )

    log_items = [ExecutionLogResponse.model_validate(log) for log in logs]

    return ExecutionHistoryResponse(
        executions=log_items,
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/limits", response_model=RateLimitStatus)
async def get_rate_limit_status(
    request: Request,
    current_user: Optional[User] = Depends(get_optional_user)
):
    """
    Get current rate limit status for the user or IP.

    Args:
        request: FastAPI request
        current_user: Optional authenticated user

    Returns:
        RateLimitStatus with current usage and limits
    """
    # Get identifier
    identifier = str(current_user.id) if current_user else get_client_ip(request)

    # Get rate limit info without incrementing
    is_allowed, rate_limit_info = rate_limiter.check_rate_limit(
        identifier=identifier,
        increment=False
    )

    return RateLimitStatus(
        executions_per_minute=rate_limit_info["limit_per_minute"],
        executions_per_hour=rate_limit_info["limit_per_hour"],
        executions_per_day=rate_limit_info["limit_per_day"],
        remaining_minute=rate_limit_info["remaining_minute"],
        remaining_hour=rate_limit_info["remaining_hour"],
        remaining_day=rate_limit_info["remaining_day"],
        reset_minute=None,  # Could calculate actual reset time
        reset_hour=None,
        reset_day=None
    )


@router.get("/status")
async def execution_status():
    """
    Check execution service status.

    Returns:
        Dict with status information
    """
    return {
        "status": "ok",
        "execution_enabled": True,
        "supported_languages": ["python"],
        "max_execution_time": "10s",
        "rate_limits": {
            "per_minute": 10,
            "per_hour": 100,
            "per_day": 500
        }
    }
