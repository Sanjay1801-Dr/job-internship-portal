import pytest
from httpx import ASGITransport, AsyncClient
from app.main import app


@pytest.mark.asyncio
async def test_root_endpoint():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Job & Internship Portal API is running"}


@pytest.mark.asyncio
async def test_health_endpoint():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "Job & Internship Portal API"
    assert "version" in data
    assert "timestamp" in data


@pytest.mark.asyncio
async def test_ready_endpoint():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/api/ready")
    # Endpoint responds with valid HTTP status (200 or 503 depending on live DB) and safe payload
    assert response.status_code in (200, 503)
    data = response.json()
    assert data["service"] == "Job & Internship Portal API"
    assert "version" in data
    assert "password" not in str(data).lower()
    assert "secret" not in str(data).lower()


def test_production_configuration_validation():
    from app.core.config import Settings

    # Default development environment passes without raising
    dev_settings = Settings(ENVIRONMENT="development")
    assert dev_settings.ENVIRONMENT == "development"

    # Production with default/weak secret key raises ValueError
    with pytest.raises(ValueError, match="SECRET_KEY must be explicitly set"):
        Settings(
            ENVIRONMENT="production",
            SECRET_KEY="temporary-development-secret-key-replace-in-production",
            DATABASE_URL="postgresql+psycopg2://user:pass@dbhost:5432/proddb",
            ALLOWED_ORIGINS=["https://example.com"],
        )

    # Production with localhost database raises ValueError
    with pytest.raises(ValueError, match="DATABASE_URL must point to a live production"):
        Settings(
            ENVIRONMENT="production",
            SECRET_KEY="a" * 32,
            DATABASE_URL="postgresql+psycopg2://user:pass@localhost:5432/proddb",
            ALLOWED_ORIGINS=["https://example.com"],
        )

    # Production with valid production settings passes cleanly
    prod_settings = Settings(
        ENVIRONMENT="production",
        SECRET_KEY="a" * 32,
        DATABASE_URL="postgresql+psycopg2://user:pass@prod-postgres.cloud.com:5432/proddb",
        ALLOWED_ORIGINS=["https://careerpulse.vercel.app"],
    )
    assert prod_settings.ENVIRONMENT == "production"

