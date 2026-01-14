"""Code execution service with security features."""
import ast
import time
import json
from typing import Optional, Dict, Any, Tuple
from uuid import UUID
import aioboto3
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.config import settings
from app.models.execution_log import ExecutionLog, ExecutionStatus
from app.models.code_snippet import CodeLanguage
from app.models.user import User


# Forbidden Python modules and functions
FORBIDDEN_IMPORTS = {
    "os", "sys", "subprocess", "socket", "urllib", "http", "ftplib",
    "smtplib", "telnetlib", "pickle", "marshal", "shelve", "dill",
    "importlib", "pty", "commands", "ctypes", "__import__"
}

FORBIDDEN_BUILTINS = {
    "eval", "exec", "compile", "__import__", "open", "file",
    "input", "raw_input", "execfile", "reload", "vars", "dir",
    "globals", "locals", "delattr", "setattr"
}


class SecurityValidator:
    """Validates code for security issues before execution."""

    @staticmethod
    def validate_python_code(code: str) -> Tuple[bool, Optional[str]]:
        """
        Validate Python code using AST analysis.

        Args:
            code: Python code string to validate

        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            # Parse the code into an AST
            tree = ast.parse(code)
        except SyntaxError as e:
            return False, f"Syntax error: {str(e)}"

        # Walk through the AST and check for forbidden operations
        for node in ast.walk(tree):
            # Check for imports
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name.split('.')[0] in FORBIDDEN_IMPORTS:
                        return False, f"Import of '{alias.name}' is not allowed"

            elif isinstance(node, ast.ImportFrom):
                if node.module and node.module.split('.')[0] in FORBIDDEN_IMPORTS:
                    return False, f"Import from '{node.module}' is not allowed"

            # Check for forbidden built-in functions
            elif isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name):
                    if node.func.id in FORBIDDEN_BUILTINS:
                        return False, f"Use of '{node.func.id}' is not allowed"

            # Check for attribute access to __
            elif isinstance(node, ast.Attribute):
                if node.attr.startswith('__') and node.attr.endswith('__'):
                    return False, f"Access to dunder attribute '{node.attr}' is not allowed"

        return True, None

    @staticmethod
    def validate_code_length(code: str) -> Tuple[bool, Optional[str]]:
        """
        Validate code length.

        Args:
            code: Code string to validate

        Returns:
            Tuple of (is_valid, error_message)
        """
        if len(code) > settings.MAX_CODE_LENGTH:
            return False, f"Code exceeds maximum length of {settings.MAX_CODE_LENGTH} characters"

        return True, None


class ExecutionService:
    """Service for executing code securely."""

    def __init__(self):
        """Initialize execution service."""
        self.validator = SecurityValidator()

    async def execute_python_code(
        self,
        code: str,
        timeout: int = None
    ) -> Dict[str, Any]:
        """
        Execute Python code in a sandboxed Lambda environment.

        Args:
            code: Python code to execute
            timeout: Execution timeout in seconds (default from settings)

        Returns:
            Dict containing output, error, execution_time_ms, and status

        Raises:
            HTTPException: If code validation fails
        """
        # Validate code length
        is_valid, error = self.validator.validate_code_length(code)
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error
            )

        # Validate code security
        is_valid, error = self.validator.validate_python_code(code)
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Security validation failed: {error}"
            )

        # Set timeout
        if timeout is None:
            timeout = settings.CODE_EXECUTION_TIMEOUT

        # Execute code via Lambda
        start_time = time.time()

        try:
            result = await self._invoke_lambda(code, timeout)
            execution_time_ms = int((time.time() - start_time) * 1000)

            return {
                "output": result.get("output"),
                "error": result.get("error"),
                "execution_time_ms": execution_time_ms,
                "status": result.get("status", ExecutionStatus.SUCCESS)
            }

        except Exception as e:
            execution_time_ms = int((time.time() - start_time) * 1000)
            return {
                "output": None,
                "error": str(e),
                "execution_time_ms": execution_time_ms,
                "status": ExecutionStatus.ERROR
            }

    async def _invoke_lambda(
        self,
        code: str,
        timeout: int
    ) -> Dict[str, Any]:
        """
        Invoke AWS Lambda function to execute code.

        Args:
            code: Code to execute
            timeout: Execution timeout

        Returns:
            Dict with execution results

        Note:
            In development, this could be replaced with a local Docker executor
        """
        # For development without AWS setup, return a mock response
        if settings.ENVIRONMENT == "development":
            return self._mock_execution(code)

        # Production: Use AWS Lambda
        session = aioboto3.Session()
        async with session.client(
            'lambda',
            region_name=settings.AWS_REGION,
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY
        ) as lambda_client:
            payload = {
                "code": code,
                "timeout": timeout,
                "language": "python"
            }

            response = await lambda_client.invoke(
                FunctionName=settings.LAMBDA_FUNCTION_NAME,
                InvocationType='RequestResponse',
                Payload=json.dumps(payload)
            )

            # Parse response
            response_payload = json.loads(
                await response['Payload'].read()
            )

            return response_payload

    def _mock_execution(self, code: str) -> Dict[str, Any]:
        """
        Mock code execution for development.

        Args:
            code: Code to "execute"

        Returns:
            Mock execution result
        """
        # Simple mock that just echoes the code
        # In a real dev environment, you could use Docker locally
        return {
            "output": f"[DEV MODE] Code received:\n{code}\n\nNote: Actual execution disabled in development mode.",
            "error": None,
            "status": ExecutionStatus.SUCCESS
        }

    async def log_execution(
        self,
        db: Session,
        code: str,
        result: Dict[str, Any],
        ip_address: str,
        user: Optional[User] = None,
        snippet_id: Optional[UUID] = None
    ) -> ExecutionLog:
        """
        Log code execution to database.

        Args:
            db: Database session
            code: Executed code
            result: Execution result
            ip_address: Client IP address
            user: User who executed the code (if authenticated)
            snippet_id: Code snippet ID (if from a blog post)

        Returns:
            ExecutionLog object
        """
        log = ExecutionLog(
            snippet_id=snippet_id,
            user_id=user.id if user else None,
            ip_address=ip_address,
            code_executed=code,
            output=result.get("output"),
            error=result.get("error"),
            execution_time_ms=result.get("execution_time_ms", 0),
            status=result.get("status", ExecutionStatus.SUCCESS)
        )

        db.add(log)
        db.commit()
        db.refresh(log)

        return log

    async def get_execution_history(
        self,
        db: Session,
        user_id: Optional[UUID] = None,
        ip_address: Optional[str] = None,
        page: int = 1,
        page_size: int = 20
    ) -> Tuple[list, int]:
        """
        Get execution history for a user or IP.

        Args:
            db: Database session
            user_id: User ID to filter by
            ip_address: IP address to filter by
            page: Page number
            page_size: Items per page

        Returns:
            Tuple of (execution logs, total count)
        """
        query = db.query(ExecutionLog)

        if user_id:
            query = query.filter(ExecutionLog.user_id == user_id)
        elif ip_address:
            query = query.filter(ExecutionLog.ip_address == ip_address)

        total = query.count()

        logs = query.order_by(
            ExecutionLog.created_at.desc()
        ).offset((page - 1) * page_size).limit(page_size).all()

        return logs, total


# Global instance
execution_service = ExecutionService()
