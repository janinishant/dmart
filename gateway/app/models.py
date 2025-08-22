from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from enum import Enum

class ProductResponse(BaseModel):
    id: int
    sku: str
    name: str
    price: float
    stock_qty: int

class ProductsResponse(BaseModel):
    products: List[ProductResponse]
    total: int

class OrderStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PROCESSING = "processing"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class OrderResponse(BaseModel):
    id: int
    tenant: str
    status: OrderStatus
    total: float
    created_at: datetime
    updated_at: datetime

class CheckoutRequest(BaseModel):
    tenant: str
    items: List[dict]  # [{"sku": "ABC123", "quantity": 2}]

class CheckoutResponse(BaseModel):
    order_id: int
    status: str
    total: float
    message: str