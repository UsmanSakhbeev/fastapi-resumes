import time
import logging
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.types import ASGIApp

class RequestLogMiddleware(BaseHTTPMiddleware):
    def __init__(self, app: ASGIApp) -> None:
        super().__init__(app)
        self.logger = logging.getLogger("app.request")

    async def dispatch(self, request: Request, call_next):
        start = time.perf_counter()
        try:
            response = await call_next(request)
        except Exception:
            dur_ms = (time.perf_counter() - start) * 1000
            self.logger.exception("%s %s -> 500 (%.1f ms) ip=%s",
                                  request.method, request.url.path, dur_ms,
                                  request.client.host if request.client else "-")
            raise
        else:
            dur_ms = (time.perf_counter() - start) * 1000
            user_id = getattr(request.state, "user_id", None)
            self.logger.info("%s %s -> %s (%.1f ms) ip=%s user_id=%s",
                             request.method, request.url.path, response.status_code, dur_ms,
                             request.client.host if request.client else "-", user_id)
            return response
