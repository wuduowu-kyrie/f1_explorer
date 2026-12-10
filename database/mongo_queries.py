# this file stores MongoDB functions that searches races and drivers

from database.mongo_connection import get_mongo_collection


def get_all_races():
    collection = get_mongo_collection()

    cursor = collection.find(
        {},
        {
            "_id": 0,
            "race_id": 1,
            "season": 1,
            "round_number": 1,
            "race_name": 1,
            "race_date": 1,
            "circuit.name": 1
        }
    ).sort([
        ("season", 1),
        ("round_number", 1)
    ])

    return list(cursor)


def get_race_by_id(race_id):
    collection = get_mongo_collection()

    return collection.find_one(
        {
            "race_id": int(race_id)
        },
        {
            "_id": 0
        }
    )


def get_race_by_season_and_round(
    season,
    round_number
):
    collection = get_mongo_collection()

    return collection.find_one(
        {
            "season": int(season),
            "round_number": int(round_number)
        },
        {
            "_id": 0
        }
    )


def get_races_by_driver_id(driver_id):
    collection = get_mongo_collection()

    pipeline = [
        {
            "$unwind": "$results"
        },
        {
            "$match": {
                "results.driver_id": int(driver_id)
            }
        },
        {
            "$project": {
                "_id": 0,
                "race_id": 1,
                "season": 1,
                "round_number": 1,
                "race_name": 1,
                "race_date": 1,
                "circuit": 1,
                "driver_result": "$results"
            }
        },
        {
            "$sort": {
                "season": 1,
                "round_number": 1
            }
        }
    ]

    return list(collection.aggregate(pipeline))


def get_races_by_driver_ref(driver_ref):
    collection = get_mongo_collection()

    pipeline = [
        {
            "$unwind": "$results"
        },
        {
            "$match": {
                "results.driver_ref": driver_ref
            }
        },
        {
            "$project": {
                "_id": 0,
                "race_id": 1,
                "season": 1,
                "round_number": 1,
                "race_name": 1,
                "race_date": 1,
                "circuit": 1,
                "driver_result": "$results"
            }
        },
        {
            "$sort": {
                "season": 1,
                "round_number": 1
            }
        }
    ]

    return list(collection.aggregate(pipeline))