from uuid import uuid4

from fastapi.testclient import TestClient

from database import SessionLocal, engine
from main import app, redis_client
from models import User, WishList


def test_health_without_postgres(monkeypatch):
    def reject_postgres_connection(*args, **kwargs):
        raise AssertionError("The health endpoint must not connect to Postgres")

    monkeypatch.setattr(engine, "connect", reject_postgres_connection)
    monkeypatch.setattr(redis_client, "ping", lambda: True)

    response = TestClient(app).get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["redis"] == "healthy"


def test_wishlists_reads_from_postgres():
    title = f"CI wishlist {uuid4()}"

    with TestClient(app) as client, SessionLocal() as session:
        owner = User(email=f"{uuid4()}@example.com", full_name="CI test user")
        wishlist = WishList(title=title, owner=owner)
        session.add(wishlist)
        session.commit()
        wishlist_id = wishlist.id

        try:
            redis_client.delete("all_wishlists")
            response = client.get("/wishlists")

            assert response.status_code == 200
            record = next(item for item in response.json() if item["id"] == wishlist_id)
            assert record["title"] == title
            assert record["owner_name"] == "CI test user"
        finally:
            session.delete(wishlist)
            session.delete(owner)
            session.commit()
            redis_client.delete("all_wishlists")
