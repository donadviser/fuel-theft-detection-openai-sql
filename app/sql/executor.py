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
    con.execute(schema.RULE_VIEW_SQL)
    con.execute(schema.SCORING_VIEW_SQL)

    relation = con.sql("""
            SELECT *
                FROM curated_fact_fuel_transaction
            """
    )
    print(relation)

    vw = con.execute("""
                SELECT *
                    FROM vw_theft_confidence
                        ORDER BY theft_confidence_score DESC
                        LIMIT 10
                """

    ).fetchall()
    print(vw)
    con.close()