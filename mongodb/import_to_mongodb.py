	# reads data from MySQL and convert to MongoDB documents

from decimal import Decimal

from database.mysql_connection import get_mysql_connection
from database.mongo_connection import get_mongo_collection


def decimal_to_float(value):
    """Convert MySQL DECIMAL into a MongoDB-compatible float."""
    if isinstance(value, Decimal):
        return float(value)

    return value


def tinyint_to_bool(value):
    """Convert MySQL TINYINT into Boolean while preserving NULL."""
    if value is None:
        return None

    return bool(value)


def import_races(start_season, end_season):
    mysql_connection = get_mysql_connection()
    cursor = mysql_connection.cursor(dictionary=True)

    collection = get_mongo_collection()

    cursor.execute(
        """
        SELECT
            r.race_id,
            r.source_session_id,
            r.season,
            r.round_number,
            r.race_name,
            r.race_date,

            c.circuit_id,
            c.source_api_id AS circuit_source_api_id,
            c.circuit_ref,
            c.name AS circuit_name,
            c.locality,
            c.country,
            c.latitude,
            c.longitude

        FROM Races AS r

        JOIN Circuits AS c
            ON r.circuit_id = c.circuit_id

        WHERE r.season BETWEEN %s AND %s

        ORDER BY
            r.season,
            r.round_number
        """,
        (start_season, end_season)
    )

    races = cursor.fetchall()
    imported_count = 0

    for race in races:
        cursor.execute(
            """
            SELECT
                re.driver_id,
                d.source_api_id AS driver_source_api_id,
                d.driver_ref,
                d.given_name,
                d.family_name,
                d.nationality AS driver_nationality,

                re.constructor_id,
                con.source_api_id AS constructor_source_api_id,
                con.constructor_ref,
                con.name AS constructor_name,
                con.nationality AS constructor_nationality,

                re.source_session_entry_id,
                re.grid_position,
                re.result_order,
                re.points,
                re.laps_completed,
                re.status_code,
                re.status_text,
                re.is_classified,
                re.status_category,
                re.is_finisher,
                re.eligible_position_gain,
                re.observed_lap_count,
                re.missing_recorded_lap_count,
                re.extra_recorded_lap_count

            FROM Results AS re

            JOIN Drivers AS d
                ON re.driver_id = d.driver_id

            JOIN Constructors AS con
                ON re.constructor_id = con.constructor_id

            WHERE re.race_id = %s

            ORDER BY
                re.result_order,
                re.driver_id
            """,
            (race["race_id"],)
        )

        mysql_results = cursor.fetchall()
        mongo_results = []

        for result in mysql_results:
            driver_name = (
                f'{result["given_name"]} '
                f'{result["family_name"]}'
            )

            mongo_result = {
                "driver_id": result["driver_id"],
                "source_api_id": (
                    result["driver_source_api_id"]
                ),
                "driver_ref": result["driver_ref"],
                "driver_name": driver_name,
                "driver_nationality": (
                    result["driver_nationality"]
                ),

                "constructor_id": result["constructor_id"],
                "constructor_source_api_id": (
                    result["constructor_source_api_id"]
                ),
                "constructor_ref": (
                    result["constructor_ref"]
                ),
                "constructor_name": (
                    result["constructor_name"]
                ),
                "constructor_nationality": (
                    result["constructor_nationality"]
                ),

                "source_session_entry_id": (
                    result["source_session_entry_id"]
                ),
                "grid_position": result["grid_position"],
                "result_order": result["result_order"],
                "points": decimal_to_float(
                    result["points"]
                ),
                "laps_completed": (
                    result["laps_completed"]
                ),
                "status_code": result["status_code"],
                "status_text": result["status_text"],
                "status_category": (
                    result["status_category"]
                ),

                "is_classified": tinyint_to_bool(
                    result["is_classified"]
                ),
                "is_finisher": tinyint_to_bool(
                    result["is_finisher"]
                ),
                "eligible_position_gain": tinyint_to_bool(
                    result["eligible_position_gain"]
                ),

                "observed_lap_count": (
                    result["observed_lap_count"]
                ),
                "missing_recorded_lap_count": (
                    result["missing_recorded_lap_count"]
                ),
                "extra_recorded_lap_count": (
                    result["extra_recorded_lap_count"]
                )
            }

            mongo_results.append(mongo_result)

        document = {
            "race_id": race["race_id"],
            "source_session_id": (
                race["source_session_id"]
            ),
            "season": race["season"],
            "round_number": race["round_number"],
            "race_name": race["race_name"],
            "race_date": race["race_date"].isoformat(),

            "circuit": {
                "circuit_id": race["circuit_id"],
                "source_api_id": (
                    race["circuit_source_api_id"]
                ),
                "circuit_ref": race["circuit_ref"],
                "name": race["circuit_name"],
                "locality": race["locality"],
                "country": race["country"],
                "latitude": decimal_to_float(
                    race["latitude"]
                ),
                "longitude": decimal_to_float(
                    race["longitude"]
                )
            },

            "results": mongo_results
        }

        collection.replace_one(
            {"race_id": race["race_id"]},
            document,
            upsert=True
        )

        imported_count += 1

    cursor.close()
    mysql_connection.close()

    print(
        f"Imported or updated {imported_count} races "
        f"from {start_season} through {end_season}."
    )


if __name__ == "__main__":
    # Uncomment the first line to get data from 2024 to 2025 seasons [FOR TESTING]
    # import_races(2024, 2025)
    # Uncomment the second line to get data from 2015 to 2025 seasons [FINAL VERSION]
    import_races(2015, 2025)
    