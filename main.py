import time

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.requests import Request
from starlette.middleware.cors import CORSMiddleware
from starlette.exceptions import HTTPException as StarletteHTTPException

from controller import user_router
from database import init_db
from responses import (
    api_error_handler,
    http_exception_handler,
    validation_exception_handler,
)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
)


@app.middleware("http")
async def request_time(request: Request, call_next):
    """ 记录请求时间 """
    start_time = time.time()
    response = await call_next(request)
    end_time = time.time()
    response.headers["X-Processing-Time"] = str(end_time - start_time)
    return response


@app.on_event("startup")
def _startup() -> None:
    init_db()


app.include_router(user_router, tags=["Users"])

app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, api_error_handler)
