"""
@FileName       :responses.py
@Time           :2026/4/6 23:42
@Author         :XMAN
@Description:   :
"""

from __future__ import annotations

from typing import Any, Generic, Optional, TypeVar

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from starlette.exceptions import HTTPException as StarletteHTTPException

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    code: int
    message: str
    data: Optional[T] = None


def ok(data: Any = None, message: str = "OK") -> ApiResponse[Any]:
    return ApiResponse(code=0, message=message, data=data)


def fail(code: int, message: str, data: Any = None) -> ApiResponse[Any]:
    return ApiResponse(code=code, message=message, data=data)


async def http_exception_handler(_: Request, exc: StarletteHTTPException) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content=fail(code=exc.status_code, message=exc.detail).model_dump(),
    )


async def validation_exception_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content=fail(code=422, message="Validation Error", data=exc.errors()).model_dump(),
    )


async def api_error_handler(_: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=500,
        content=fail(code=500, message="Internal Server Error").model_dump(),
    )

