from mongoengine import connect
from app.config import settings
import mongomock


def init_db() -> None:
    """
    Connect to an in-memory MongoDB using mongomock.
    No real MongoDB server is required.
    """
    connect(
        db=settings.MONGO_DB,
        alias="default",
        host="mongodb://localhost",
        mongo_client_class=mongomock.MongoClient,
    )
    print("[DB] Connected to in-memory MongoDB (mongomock)")
