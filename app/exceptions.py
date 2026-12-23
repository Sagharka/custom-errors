from fastapi import Request
from fastapi.responses import JSONResponse


# ---------- Custom exceptions ----------


class NotFoundError(Exception):
    """A requested resource does not exist."""

    def __init__(self, detail: str = "Resource not found"):
        self.detail = detail
        super().__init__(detail)


class DuplicateError(Exception):
    """A unique constraint would be violated."""

    def __init__(self, detail: str = "Resource already exists"):
        self.detail = detail
        super().__init__(detail)


class AppValidationError(Exception):
    """A domain rule that Pydantic does not check was broken."""

    def __init__(self, detail: str = "Invalid data"):
        self.detail = detail
        super().__init__(detail)


# ---------- Handlers ----------


def error_response(status_code: int, error: str, message: str) -> JSONResponse:
    """Build every error body in one place so the format stays consistent."""
    return JSONResponse(
        status_code=status_code,
        content={"error": error, "message": message, "status_code": status_code},
    )


async def not_found_handler(request: Request, exc: NotFoundError) -> JSONResponse:
    return error_response(404, "Not Found", exc.detail)


async def duplicate_handler(request: Request, exc: DuplicateError) -> JSONResponse:
    return error_response(409, "Duplicate", exc.detail)


async def app_validation_handler(
    request: Request, exc: AppValidationError
) -> JSONResponse:
    return error_response(422, "Validation Error", exc.detail)
