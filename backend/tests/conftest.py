import pytest
from app.core.rate_limiter import reset_all_rate_limits


@pytest.fixture(autouse=True)
def clean_rate_limits():
    """
    Reset in-process rate limiter state before and after each test function
    to ensure isolated test execution and prevent rate limit exhaustion across the test suite.
    """
    reset_all_rate_limits()
    yield
    reset_all_rate_limits()
