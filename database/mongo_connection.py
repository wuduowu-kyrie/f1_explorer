# create MongoDB connection

import os

from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()

_client = None


def get_mongo_database():
    global _client

    if _client is None:
        _client = MongoClient(os.getenv("MONGO_URI"))

    database_name = os.getenv("MONGO_DATABASE")
    return _client[database_name]


def get_mongo_collection():
    database = get_mongo_database()
    return database["races"]