import logging
from fastapi import FastAPI, Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api import api_router
from app.core.config import settings
from app.core.security_headers import SecurityHeadersMiddleware
from app.schemas.health import RootMessageResponse

logger = logging.getLogger("app.security")

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description=settings.DESCRIPTION,
    docs_url="/docs" if settings.DOCS_ENABLED else None,
    redoc_url="/redoc" if settings.DOCS_ENABLED else None,
)

# 1. Security Headers Middleware (Nosniff, X-Frame-Options, CSP, Referrer, Permissions)
app.add_middleware(SecurityHeadersMiddleware)

# 2. CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 3. Global Safe Exception Handlers (Prevent stack trace & sensitive leakage on 500s)
@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
        headers=getattr(exc, "headers", None),
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": jsonable_encoder(exc.errors())},
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    # Log details safely server-side without exposing internal state to client
    logger.error(
        "Unhandled exception on %s %s: %s",
        request.method,
        request.url.path,
        exc,
        exc_info=True,
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An internal server error occurred. Please try again later."},
    )

# Root endpoint
@app.get(
    "/",
    response_model=RootMessageResponse,
    tags=["Root"],
    summary="Root Service Verification",
    description="Returns acknowledgment that the Job & Internship Portal API is running."
)
async def root() -> RootMessageResponse:
    return RootMessageResponse(
        message="Job & Internship Portal API is running"
    )

# Include API Router under /api
app.include_router(api_router, prefix="/api")


if __name__ == "__main__":
    import uvicorn
    reload_enabled = settings.DEBUG and settings.ENVIRONMENT.lower() not in ("production", "prod")
    uvicorn.run("app.main:app", host=settings.HOST, port=settings.PORT, reload=reload_enabled)

