# stores SQL queries

import pandas as pd

from database.mysql_connection import get_mysql_connection


def get_all_drivers():
    connection = get_mysql_connection()

    query = """
        SELECT
            driver_id,
            driver_ref,
            given_name,
            family_name,
            CONCAT(
                given_name,
                ' ',
                family_name
            ) AS driver_name
        FROM Drivers
        ORDER BY
            family_name,
            given_name
    """

    result = pd.read_sql(
        query,
        connection
    )

    connection.close()
    return result



def get_driver_history(
    driver_id,
    start_season,
    end_season
):
    connection = get_mysql_connection()

    query = """
        SELECT
            ra.season,
            ra.round_number,
            ra.race_name,
            ra.race_date,
            c.name AS constructor_name,
            re.grid_position,
            re.result_order,
            re.points,
            re.laps_completed,
            re.status_text,
            re.status_category,
            re.is_classified,
            re.is_finisher
        FROM Results AS re

        JOIN Races AS ra
            ON re.race_id = ra.race_id

        JOIN Constructors AS c
            ON re.constructor_id = c.constructor_id

        WHERE re.driver_id = %s
          AND ra.season BETWEEN %s AND %s

        ORDER BY
            ra.season,
            ra.round_number
    """

    result = pd.read_sql(
        query,
        connection,
        params=(
            int(driver_id),
            int(start_season),
            int(end_season)
        )
    )

    connection.close()
    return result


def get_lap_times(race_id, driver_ids):
    connection = get_mysql_connection()

    placeholders = ", ".join(
        ["%s"] * len(driver_ids)
    )

    query = f"""
        SELECT
            lt.race_id,
            lt.driver_id,
            CONCAT(
                d.given_name,
                ' ',
                d.family_name
            ) AS driver_name,
            lt.lap_number,
            lt.position,
            lt.lap_time_ms,
            lt.is_deleted,
            lt.beyond_official_lap_count,
            lt.race_time_outlier
        FROM LapTimes AS lt

        JOIN Drivers AS d
            ON lt.driver_id = d.driver_id

        WHERE lt.race_id = %s
          AND lt.driver_id IN ({placeholders})
          AND COALESCE(lt.is_deleted, 0) = 0
          AND COALESCE(lt.race_time_outlier, 0) = 0

        ORDER BY
            lt.driver_id,
            lt.lap_number
    """

    parameters = [
        int(race_id),
        *[int(driver_id) for driver_id in driver_ids]
    ]

    result = pd.read_sql(
        query,
        connection,
        params=parameters
    )

    connection.close()
    return result