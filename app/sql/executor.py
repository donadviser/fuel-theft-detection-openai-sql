# SQL execution layer
# app/sql/executor.py

import duckdb
from sql import schema

DB_PATH = "data/fuel.duckdb"


def get_connection():
    return duckdb.connect(DB_PATH)


def initialise_database():
    con = get_connection()
    con.execute(schema.RAW_TABLE_SQL)
    con.execute(schema.CURATED_FACT_SQL)
    con.execute(schema.BASELINE_VIEW_SQL)
    con.execute(schema.DEVIATION_VIEW_SQL)
    con.execute(schema.RULE_VIEW_SQL)
    con.execute(schema.SCORING_VIEW_SQL)

    relation = con.sql("""
            SELECT *
                FROM vw_theft_confidence
            """
    )
    print(relation)

    vw = con.execute("""
    SELECT
        tc.vehicle_id,
        d.fuel_volume_litres,
        d.avg_fuel_last_10,
        d.fuel_z_score,
        d.behavioural_anomaly_flag,
        tc.overfill_flag,
        tc.short_distance_refuel_flag,
        tc.theft_confidence_score
    FROM vw_theft_confidence tc
    JOIN vw_fuel_deviation d
    ON tc.vehicle_id = d.vehicle_id
    AND tc.transaction_timestamp = d.transaction_timestamp
    ORDER BY tc.theft_confidence_score DESC
    LIMIT 15
    """).fetchdf()
    print(vw)
    con.close()