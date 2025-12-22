# app/sql/schema.py


RAW_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS raw_fuel_transactions AS
SELECT *
FROM read_csv_auto("data/synthetic/fuel_transactions.csv")
"""


CURATED_FACT_SQL = """
CREATE OR REPLACE TABLE curated_fact_fuel_transaction AS
SELECT
    vehicle_id,
    transaction_timestamp,
    fuel_volume_litres,
    odometer_miles,
    odometer_miles
        -   LAG(odometer_miles)
            OVER (PARTITION BY vehicle_id ORDER BY transaction_timestamp)
        AS miles_travelled
FROM raw_fuel_transactions
"""


RULE_VIEW_SQL = """
CREATE OR REPLACE VIEW vw_fuel_rules AS
SELECT
    vehicle_id,
    transaction_timestamp,
    fuel_volume_litres,
    miles_travelled,

    CASE WHEN fuel_volume_litres > 80 THEN 1 ELSE 0 END AS overfill_flag,

    CASE
        WHEN miles_travelled IS NOT NULL
            AND miles_travelled < 20
            AND fuel_volume_litres > 20
            THEN 1
            ELSE 0
    END AS short_distance_refuel_flag
FROM curated_fact_fuel_transaction
"""


SCORING_VIEW_SQL = """
CREATE OR REPLACE VIEW vw_theft_confidence AS
SELECT
    vehicle_id,
    transaction_timestamp,
    overfill_flag,
    short_distance_refuel_flag,
    overfill_flag * 60
    + short_distance_refuel_flag * 40 AS theft_confidence_score
FROM vw_fuel_rules
"""
