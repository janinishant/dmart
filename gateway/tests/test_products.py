import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_get_products_success(client: AsyncClient):
    """Test successful retrieval of products"""
    response = await client.get("/api/products")
    assert response.status_code == 200
    
    data = response.json()
    assert "products" in data
    assert "total" in data
    assert isinstance(data["products"], list)
    assert isinstance(data["total"], int)

@pytest.mark.asyncio
async def test_get_products_with_limit(client: AsyncClient):
    """Test products endpoint with custom limit"""
    response = await client.get("/api/products?limit=5")
    assert response.status_code == 200
    
    data = response.json()
    assert len(data["products"]) <= 5

@pytest.mark.asyncio
async def test_product_response_structure(client: AsyncClient):
    """Test that product response has correct structure"""
    response = await client.get("/api/products?limit=1")
    assert response.status_code == 200
    
    data = response.json()
    if data["products"]:
        product = data["products"][0]
        required_fields = ["id", "sku", "name", "price", "stock_qty"]
        for field in required_fields:
            assert field in product
        assert isinstance(product["price"], (int, float))
        assert isinstance(product["stock_qty"], int)