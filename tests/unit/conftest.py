import fakeredis
import pytest
from app import app


@pytest.fixture
def redis_palsu():
    server = fakeredis.FakeServer()
    klien = fakeredis.FakeRedis(server=server, decode_responses=True)
    yield klien
    klien.flushall()


@pytest.fixture
def client(redis_palsu):
    app.config["TESTING"] = True
    app.config["REDIS_KLIEN"] = redis_palsu
    yield app.test_client()
    app.config["REDIS_KLIEN"] = None
