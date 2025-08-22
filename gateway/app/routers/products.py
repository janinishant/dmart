from fastapi import APIRouter, HTTPException, Depends
from typing import List
import logging
from app.models import ProductResponse, ProductsResponse
from app.database import get_database, Database
from app.redis_client import get_redis, RedisClient

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/products", response_model=ProductsResponse)
async def get_products(
    limit: int = 10,
    database: Database = Depends(get_database),
    redis_client: RedisClient = Depends(get_redis)
):
    """
    Get a list of products with Redis cache fallback to Postgres.
    Returns 10 products by default with metadata like description, price.
    """
    cache_key = f"products:limit:{limit}"
    
    try:
        # Try to get from Redis cache first
        cached_products = await redis_client.get(cache_key)
        if cached_products:
            logger.info(f"Retrieved {len(cached_products['products'])} products from Redis cache")
            return ProductsResponse(**cached_products)
        
        # Fallback to database
        logger.info("Cache miss - fetching products from database")
        query = """
            SELECT id, sku, name, price, stock_qty 
            FROM products 
            WHERE stock_qty > 0 
            ORDER BY created_at DESC 
            LIMIT $1
        """
        
        rows = await database.execute_query(query, limit)
        
        products = []
        for row in rows:
            product = ProductResponse(
                id=row['id'],
                sku=row['sku'],
                name=row['name'],
                price=float(row['price']),
                stock_qty=row['stock_qty']
            )
            products.append(product)
        
        # Get total count for metadata
        count_query = "SELECT COUNT(*) as total FROM products WHERE stock_qty > 0"
        total_row = await database.execute_one(count_query)
        total_count = total_row['total'] if total_row else 0
        
        response_data = {
            "products": [product.dict() for product in products],
            "total": total_count
        }
        
        # Cache the result
        await redis_client.set(cache_key, response_data)
        
        logger.info(f"Retrieved {len(products)} products from database and cached result")
        return ProductsResponse(products=products, total=total_count)
        
    except Exception as error:
        logger.error(f"Error fetching products: {error}")
        raise HTTPException(status_code=500, detail="Failed to fetch products")