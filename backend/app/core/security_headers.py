from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from app.core.config import settings


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """
    Middleware injecting essential HTTP security response headers
    to defend against MIME sniffing, clickjacking, cross-site leaks, and unauthorized framing.
    """

    async def dispatch(self, request: Request, call_next) -> Response:
        response = await call_next(request)

        if not getattr(settings, "SECURITY_HEADERS_ENABLED", True):
            return response

        headers = response.headers
        path = request.url.path

        # 1. Prevent MIME-type sniffing
        headers["X-Content-Type-Options"] = "nosniff"

        # 2. Defend against Clickjacking
        headers["X-Frame-Options"] = "DENY"

        # 3. Restrict Referrer leakage to cross-origin destinations
        headers["Referrer-Policy"] = "strict-origin-when-cross-origin"

        # 4. Legacy XSS filter activation
        headers["X-XSS-Protection"] = "1; mode=block"

        # 5. Disable unused browser device capabilities (Permissions Policy)
        headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"

        # 6. Content Security Policy (CSP)
        # For API requests and general responses, enforce strict API CSP.
        # For interactive documentation routes (/docs, /redoc, /openapi.json),
        # allow Swagger UI CDN resources so documentation continues to render cleanly.
        if path.startswith(("/docs", "/redoc", "/openapi.json")):
            headers["Content-Security-Policy"] = (
                "default-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
                "img-src 'self' data: https://fastapi.tiangolo.com; "
                "frame-ancestors 'none';"
            )
        else:
            headers["Content-Security-Policy"] = (
                "default-src 'self'; "
                "frame-ancestors 'none'; "
                "object-src 'none';"
            )

        return response
