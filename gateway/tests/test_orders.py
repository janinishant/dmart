import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_get_order_success(client: AsyncClient):
    """Test successful order retrieval after checkout"""
    # First, create an order via checkout
    checkout_data = {
        "tenant": "test_tenant",
        "items": [
            {"sku": "LAPTOP001", "quantity": 1}
        ]
    }
    
    checkout_response = await client.post("/api/checkout", json=checkout_data)
    assert checkout_response.status_code == 200
    
    order_id = checkout_response.json()["order_id"]
    
    # Now test retrieving the order
    response = await client.get(f"/api/orders/{order_id}")
    assert response.status_code == 200
    
    data = response.json()
    required_fields = ["id", "tenant", "status", "total", "created_at", "updated_at"]
    for field in required_fields:
        assert field in data
    
    assert data["id"] == order_id
    assert data["tenant"] == "test_tenant"
    assert data["status"] == "pending"

@pytest.mark.asyncio
async def test_get_order_not_found(client: AsyncClient):
    """Test order retrieval with non-existent order ID"""
    response = await client.get("/api/orders/99999")
    assert response.status_code == 404

@pytest.mark.asyncio
async def test_order_response_structure(client: AsyncClient):
    """Test that order response has correct structure and types"""
    # Create an order first
    checkout_data = {
        "tenant": "test_tenant",
        "items": [
            {"sku": "PHONE001", "quantity": 1}
        ]
    }
    
    checkout_response = await client.post("/api/checkout", json=checkout_data)
    order_id = checkout_response.json()["order_id"]
    
    # Get the order
    response = await client.get(f"/api/orders/{order_id}")
    assert response.status_code == 200
    
    data = response.json()
    assert isinstance(data["id"], int)
    assert isinstance(data["tenant"], str)
    assert isinstance(data["status"], str)
    assert isinstance(data["total"], (int, float))
    assert isinstance(data["created_at"], str)
    assert isinstance(data["updated_at"], str)