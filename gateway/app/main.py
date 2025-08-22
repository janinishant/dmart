from fastapi import FastAPI
from app.routers import products, orders, checkout
from app.config import settings
from app.database import init_db
from app.redis_client import init_redis
import logging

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

app = FastAPI(title="DMART Gateway Service", version="1.0.0")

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