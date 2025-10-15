from fastapi import APIRouter, HTTPException, Depends
import logging
from app.models import OrderResponse, OrderStatus
from app.database import get_database, Database

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/orders/{order_id}", response_model=OrderResponse)
async def get_order_status(
    order_id: int,
    database: Database = Depends(get_database)
):
    """
    Get order status by ID - pollable endpoint for checking order progress.
    """
    try:
        query = """
            SELECT id, tenant, status, total, created_at, updated_at 
            FROM orders 
            WHERE id = $1
        """
        
        order_row = await database.execute_one(query, order_id)
        
        if not order_row:
            logger.warning(f"Order not found: {order_id}")
            raise HTTPException(status_code=404, detail=f"Order {order_id} not found")
        
        order = OrderResponse(
            id=order_row['id'],
            tenant=order_row['tenant'],
            status=OrderStatus(order_row['status']),
            total=float(order_row['total']),
            created_at=order_row['created_at'],
            updated_at=order_row['updated_at']
        )
        
        logger.warning(f"Retrieved order status for order_id: {order_id}, status: {order.status}")
        return order
        
    except HTTPException:
        raise
    except Exception as error:
        logger.error(f"Error fetching order {order_id}: {error}")
        raise HTTPException(status_code=500, detail="Failed to fetch order status")