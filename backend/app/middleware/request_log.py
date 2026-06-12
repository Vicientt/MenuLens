import time

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from app.logging_config import get_logger

logger = get_logger("api")


class RequestLogMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        start = time.perf_counter()
        method = request.method
        path = request.url.path

        logger.info("→ %s %s", method, path)
        try:
            response = await call_next(request)
            ms = (time.perf_counter() - start) * 1000
            logger.info("← %s %s | %d | %.0fms", method, path, response.status_code, ms)
            return response
        except Exception:
            ms = (time.perf_counter() - start) * 1000
            logger.exception("✗ %s %s | error | %.0fms", method, path, ms)
            raise
