from fastapi import FastAPI, Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from app.routers import products, orders, checkout
from app.config import settings
from app.database import init_db
from app.redis_client import init_redis
import logging
import time
import json

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("dev.log"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

class RequestResponseLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Log request
        start_time = time.time()
        request_body = None
        
        # Read request body if present
        if request.method in ["POST", "PUT", "PATCH"]:
            request_body = await request.body()
            # Store original body for FastAPI to use
            request._body = request_body
        
        logger.info(
            f"method={request.method} path={request.url.path} "
            f"query_params={dict(request.query_params)} "
            f"headers={dict(request.headers)} "
            f"body={request_body.decode() if request_body else None}"
        )
        
        # Call the endpoint
        response = await call_next(request)
        
        # Calculate response time
        process_time = time.time() - start_time
        
        # Log response (note: can't easily read response body without consuming the stream)
        logger.info(
            f"method={request.method} path={request.url.path} "
            f"status_code={response.status_code} "
            f"response_time={process_time:.4f} "
            f"response_headers={dict(response.headers)}"
        )
        
        return response

app = FastAPI(title="DMART Gateway Service", version="1.0.0")

# Add logging middleware
app.add_middleware(RequestResponseLoggingMiddleware)

app.include_router(products.router, prefix="/api")
app.include_router(orders.router, prefix="/api")
app.include_router(checkout.router, prefix="/api")

@app.on_event("startup")
async def startup_event():
    await init_db()
    await init_redis()
    logger.info("Gateway service started successfully")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Gateway service shutting down")


@app.get("/health")
async def health_check():
    return {"status": "healthy"}