import os
import mysql.connector
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

mysql_conn = mysql.connector.connect(
    host=os.getenv("MYSQL_HOST"),
    port=int(os.getenv("MYSQL_PORT", 3306)),
    user=os.getenv("MYSQL_USER"),
    password=os.getenv("MYSQL_PASSWORD"),
    database=os.getenv("MYSQL_DATABASE")
)

mongo_client = MongoClient(os.getenv("MONGO_URI"))
mongo_db = mongo_client[os.getenv("MONGO_DATABASE")]
race_collection = mongo_db["races"]

cursor = mysql_conn.cursor(dictionary=True)

cursor.execute("""
    SELECT
        r.race_id,
        r.season,
        r.round,
        r.race_name,
        r.race_date,
        c.circuit_id,
        c.name AS circuit_name,
        c.locality,
        c.country
    FROM Races r
    JOIN Circuits c
        ON r.circuit_id = c.circuit_id
    WHERE r.season = %s
    ORDER BY r.round
""", (2025,))

races = cursor.fetchall()

for race in races:
    cursor.execute("""
        SELECT
            re.driver_id,
            CONCAT(d.given_name, ' ', d.family_name) AS driver_name,
            re.constructor_id,
            con.name AS constructor_name,
            re.grid_position,
            re.result_order,
            re.points,
            re.status_text
        FROM Results re
        JOIN Drivers d
            ON re.driver_id = d.driver_id
        JOIN Constructors con
            ON re.constructor_id = con.constructor_id
        WHERE re.race_id = %s
        ORDER BY re.result_order
    """, (race["race_id"],))

    results = cursor.fetchall()

    document = {
        "race_id": race["race_id"],
        "season": race["season"],
        "round": race["round"],
        "race_name": race["race_name"],
        "race_date": str(race["race_date"]),
        "circuit": {
            "circuit_id": race["circuit_id"],
            "name": race["circuit_name"],
            "locality": race["locality"],
            "country": race["country"]
        },
        "results": results
    }

    race_collection.replace_one(
        {"race_id": race["race_id"]},
        document,
        upsert=True
    )

print(f"Imported {len(races)} races into MongoDB.")

cursor.close()
mysql_conn.close()
mongo_client.close()