from fastapi import APIRouter, HTTPException, Depends
import logging
from datetime import datetime
from app.models import CheckoutRequest, CheckoutResponse
from app.database import get_database, Database

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/checkout", response_model=CheckoutResponse)
async def start_checkout(
    checkout_request: CheckoutRequest,
    database: Database = Depends(get_database)
):
    """
    Start the checkout journey by creating an order.
    """
    try:
        # Validate items and calculate total
        total_amount = 0.0
        valid_items = []
        
        for item in checkout_request.items:
            sku = item.get('sku')
            quantity = item.get('quantity', 1)
            
            if not sku or quantity <= 0:
                raise HTTPException(status_code=400, detail=f"Invalid item: {item}")
            
            # Check if product exists and has sufficient stock
            product_query = "SELECT id, name, price, stock_qty FROM products WHERE sku = $1"
            product = await database.execute_one(product_query, sku)
            
            if not product:
                raise HTTPException(status_code=404, detail=f"Product not found: {sku}")
            
            if product['stock_qty'] < quantity:
                raise HTTPException(
                    status_code=400, 
                    detail=f"Insufficient stock for {sku}. Available: {product['stock_qty']}, Requested: {quantity}"
                )
            
            item_total = float(product['price']) * quantity
            total_amount += item_total
            
            valid_items.append({
                'sku': sku,
                'quantity': quantity,
                'price': float(product['price']),
                'item_total': item_total
            })
        
        # Create order
        order_query = """
            INSERT INTO orders (tenant, status, total, created_at, updated_at) 
            VALUES ($1, $2, $3, $4, $5) 
            RETURNING id
        """
        now = datetime.utcnow()
        order_row = await database.execute_one(
            order_query, 
            checkout_request.tenant, 
            'pending', 
            total_amount, 
            now, 
            now
        )
        
        if not order_row:
            raise HTTPException(status_code=500, detail="Failed to create order")
        
        order_id = order_row['id']
        
        # Create inventory reservations for each item
        for item in valid_items:
            reservation_query = """
                INSERT INTO inventory_reservations (order_id, sku, qty, status, created_at)
                VALUES ($1, $2, $3, $4, $5)
            """
            await database.execute_command(
                reservation_query,
                order_id,
                item['sku'],
                item['quantity'],
                'reserved',
                now
            )
        
        logger.info(f"Checkout started for tenant {checkout_request.tenant}, order_id: {order_id}, total: ${total_amount}")
        
        return CheckoutResponse(
            order_id=order_id,
            status="pending",
            total=total_amount,
            message=f"Checkout initiated successfully. Order ID: {order_id}"
        )
        
    except HTTPException:
        raise
    except Exception as error:
        logger.error(f"Error during checkout: {error}")
        raise HTTPException(status_code=500, detail="Checkout failed")