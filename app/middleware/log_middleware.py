import time
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from app.logs.log_config import logger

class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        logger.info(f"→ {request.method} {request.url.path}")
        
        response = await call_next(request)

        process_time = time.time() - start_time
        
        logger.info(f"← {request.method} {request.url.path} - Status: {response.status_code} - Time: {process_time:.3f}s")
        
        return response