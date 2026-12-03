from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

HINTS = {
    "email": "Enter a valid email address.",
    "username": "Username must be 3 to 20 letters, numbers or underscores.",
    "password": "Password must be 8 to 128 characters.",
    "new_password": "New password must be 8 to 128 characters.",
    "text": "Type between 2 and 200 characters.",
}


class ApiError(Exception):
    def __init__(self, status: int, detail: str, code: str):
        self.status, self.detail, self.code = status, detail, code


def install(app: FastAPI):
    @app.exception_handler(ApiError)
    async def api_error(request: Request, error: ApiError):
        return JSONResponse({"detail": error.detail, "code": error.code}, status_code=error.status)

    @app.exception_handler(RequestValidationError)
    async def invalid(request: Request, error: RequestValidationError):
        first = error.errors()[0]
        field = str(first["loc"][-1])
        return JSONResponse({"detail": HINTS.get(field, "Invalid request."), "code": "VALIDATION_ERROR"}, status_code=422)
