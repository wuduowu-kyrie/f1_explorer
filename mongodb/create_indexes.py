	# creates indexes for MongoDB collection

from database.mongo_connection import get_mongo_collection


def create_indexes():
    collection = get_mongo_collection()

    indexes = []

    indexes.append(
        collection.create_index(
            "race_id",
            unique=True
        )
    )

    indexes.append(
        collection.create_index(
            [
                ("season", 1),
                ("round_number", 1)
            ],
            unique=True
        )
    )

    indexes.append(
        collection.create_index(
            "results.driver_id"
        )
    )

    indexes.append(
        collection.create_index(
            "results.driver_ref"
        )
    )

    print("MongoDB indexes created:")

    for index_name in indexes:
        print(f"- {index_name}")


if __name__ == "__main__":
    create_indexes()