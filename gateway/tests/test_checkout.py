import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_checkout_success(client: AsyncClient):
    """Test successful checkout"""
    checkout_data = {
        "tenant": "test_tenant",
        "items": [
            {"sku": "LAPTOP001", "quantity": 1}
        ]
    }
    
    response = await client.post("/api/checkout", json=checkout_data)
    assert response.status_code == 200
    
    data = response.json()
    assert "order_id" in data
    assert "status" in data
    assert "total" in data
    assert "message" in data
    assert data["status"] == "pending"
    assert isinstance(data["order_id"], int)

@pytest.mark.asyncio
async def test_checkout_invalid_sku(client: AsyncClient):
    """Test checkout with invalid SKU"""
    checkout_data = {
        "tenant": "test_tenant",
        "items": [
            {"sku": "INVALID_SKU", "quantity": 1}
        ]
    }
    
    response = await client.post("/api/checkout", json=checkout_data)
    assert response.status_code == 404

@pytest.mark.asyncio
async def test_checkout_insufficient_stock(client: AsyncClient):
    """Test checkout with insufficient stock"""
    checkout_data = {
        "tenant": "test_tenant",
        "items": [
            {"sku": "LAPTOP001", "quantity": 10000}  # Very high quantity
        ]
    }
    
    response = await client.post("/api/checkout", json=checkout_data)
    assert response.status_code == 400

@pytest.mark.asyncio
async def test_checkout_multiple_items(client: AsyncClient):
    """Test checkout with multiple items"""
    checkout_data = {
        "tenant": "test_tenant",
        "items": [
            {"sku": "LAPTOP001", "quantity": 1},
            {"sku": "PHONE001", "quantity": 2}
        ]
    }
    
    response = await client.post("/api/checkout", json=checkout_data)
    assert response.status_code == 200
    
    data = response.json()
    assert data["total"] > 0

@pytest.mark.asyncio
async def test_checkout_invalid_quantity(client: AsyncClient):
    """Test checkout with invalid quantity"""
    checkout_data = {
        "tenant": "test_tenant",
        "items": [
            {"sku": "LAPTOP001", "quantity": 0}
        ]
    }
    
    response = await client.post("/api/checkout", json=checkout_data)
    assert response.status_code == 400