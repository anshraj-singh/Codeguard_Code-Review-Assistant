from pymongo import MongoClient
from pymongo.errors import PyMongoError

from app.config import MONGODB_URL, DATABASE_NAME

from app.logger import get_logger

logger = get_logger(__name__)


client = None
reviews_collection = None

if MONGODB_URL:
    try:
        client = MongoClient(
            MONGODB_URL,
            serverSelectionTimeoutMS=5000
        )

        database = client[DATABASE_NAME]
        reviews_collection = database["reviews"]

        # Check connection
        client.admin.command("ping")

        logger.info("MongoDB connected successfully")

    except PyMongoError as error:
        print(f"MongoDB connection failed: {error}")
        client = None
        reviews_collection = None


def save_review(review: dict):
    if reviews_collection is None:
        raise RuntimeError("MongoDB is not connected")

    reviews_collection.insert_one(review)


def get_all_reviews(skip: int = 0, limit: int = 10, severity: str | None = None):
    if reviews_collection is None:
        raise RuntimeError("MongoDB is not connected")

    query = {}

    if severity == "high":
        query["summary.high"] = {"$gt": 0}

    elif severity == "medium":
        query["summary.medium"] = {"$gt": 0}

    elif severity == "low":
        query["summary.low"] = {"$gt": 0}

    return list(
        reviews_collection.find(
            query,
            {"_id": 0, "code": 0}
        )
        .sort("created_at", -1)
        .skip(skip)
        .limit(limit)
    )


def get_review_by_id(review_id: str):
    if reviews_collection is None:
        logger.exception("MongoDB connection failed")

    return reviews_collection.find_one(
        {"review_id": review_id},
        {"_id": 0}
    )