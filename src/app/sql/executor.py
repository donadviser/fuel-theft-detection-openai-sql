# SQL execution layer
# src/app/sql/executor.py

import duckdb
from app.sql import schema


DB_PATH = "data/fuel.duckdb"


def get_connection():
    return duckdb.connect(DB_PATH)


def initialise_database():
    con = get_connection()
    con.execute(schema.RAW_TABLE_SQL)
    con.execute(schema.CURATED_FACT_SQL)
    con.execute(schema.RULE_VIEW_SQL)
    con.execute(schema.BASELINE_VIEW_SQL)
    con.execute(schema.DEVIATION_VIEW_SQL)
    con.execute(schema.RULE_COUNT_VIEW_SQL)
    con.execute(schema.SCORING_VIEW_SQL)

    check_sql_database(con)
    con.close()


def check_sql_database(con):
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

    prove_score = con.execute("""
        SELECT
            triggered_rule_count,
            COUNT(*) AS cnt
        FROM vw_theft_rule_count
        GROUP BY triggered_rule_count
        ORDER BY triggered_rule_count
        """).fetchdf()
    print(prove_score)


def execute_plan(plan: dict):
    view = plan['view']
    metrics = plan['metrics']

    print(f"view: {view}")
    print(f"metrics: {metrics}")

    allowed_metrics = schema.ALLOWED_VIEWS.get(view, set())

    invalid = set(metrics) - allowed_metrics
    if invalid:
        raise ValueError(f"Invalid metrics requested: {invalid}")

    con =  get_connection()

    base_query = f"SELECT {', '.join(plan['metrics'])} FROM {plan['view']}"

    filters = plan.get("filters", {})
    if filters:
        conditions = [
            f"{field} = '{value}'" for field, value in filters.items()
        ]
        base_query += " WHERE " + " AND ".join(conditions)

    if "order_by" in plan:
        base_query += f" ORDER BY {plan['order_by']} DESC"

    if "limit" in plan:
        base_query += f" LIMIT {plan['limit']}"

    result = con.execute(base_query).fetchdf()

    con.close()
    return result