import os
import pytest
import uuid
from app.database.db import initialize_database
from app.cache.cache import redis_client

@pytest.fixture(autouse=True)
def setup_and_teardown(monkeypatch):

    # Unique DB name per test
    test_db = f"test_{uuid.uuid4().hex}.db"
    monkeypatch.setenv("TEST_DB", test_db)

    try:
        redis_client.flushall()
    except:
        pass

    initialize_database()

    yield

    # Cleanup
    if os.path.exists(test_db):
        os.remove(test_db)

    try:
        redis_client.flushall()
    except:
        pass
