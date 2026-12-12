import os
import pytest
import redis
from app import app


def buat_klien():
    host = os.getenv("REDIS_HOST", "127.0.0.1")
    port = int(os.getenv("REDIS_PORT", "6379"))
    db = int(os.getenv("REDIS_DB", "15"))
    return redis.Redis(host=host, port=port, db=db, decode_responses=True)


@pytest.fixture
def redis_nyata():
    # Pengaman: test ini mengosongkan database, jadi hanya boleh di DB 15.
    if os.getenv("REDIS_DB") != "15":
        pytest.fail("integration test wajib memakai REDIS_DB=15")
    r = buat_klien()
    try:
        r.ping()
    except redis.exceptions.ConnectionError as e:
        # fail, bukan skip: test yang dilewati diam-diam adalah false green
        pytest.fail(f"Redis tidak dapat dihubungi: {e}")
    r.flushdb()
    yield r
    r.flushdb()
    r.close()


@pytest.fixture
def client_nyata(redis_nyata):
    app.config["TESTING"] = True
    app.config["REDIS_KLIEN"] = redis_nyata
    yield app.test_client()
    app.config["REDIS_KLIEN"] = None
