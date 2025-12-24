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


BASELINE_VIEW_SQL = """
CREATE OR REPLACE VIEW vw_vehicle_fuel_baseline AS
SELECT
    vehicle_id,
    transaction_timestamp,
    fuel_volume_litres,

    AVG(fuel_volume_litres) OVER (
        PARTITION BY vehicle_id
        ORDER BY transaction_timestamp
        ROWS BETWEEN 10 PRECEDING AND 1 PRECEDING
    ) AS avg_fuel_last_10,

    STDDEV_SAMP(fuel_volume_litres) OVER (
        PARTITION BY vehicle_id
        ORDER BY transaction_timestamp
        ROWS BETWEEN 10 PRECEDING AND 1 PRECEDING
    ) AS stddev_fuel_last_10

FROM curated_fact_fuel_transaction
"""


DEVIATION_VIEW_SQL = """
CREATE OR REPLACE VIEW vw_fuel_deviation AS
SELECT
    vehicle_id,
    transaction_timestamp,
    fuel_volume_litres,
    avg_fuel_last_10,
    stddev_fuel_last_10,

    CASE
        WHEN stddev_fuel_last_10 IS NULL OR stddev_fuel_last_10 = 0
        THEN NULL
        ELSE
            (fuel_volume_litres - avg_fuel_last_10)
            / stddev_fuel_last_10
    END AS fuel_z_score,

    CASE
        WHEN stddev_fuel_last_10 IS NULL
        THEN 0
        WHEN (fuel_volume_litres - avg_fuel_last_10)
                / stddev_fuel_last_10 > 3
        THEN 1
        ELSE 0
    END AS behavioural_anomaly_flag

FROM vw_vehicle_fuel_baseline
"""


RULE_COUNT_VIEW_SQL = """
CREATE OR REPLACE VIEW vw_theft_rule_count AS
SELECT
    r.vehicle_id,
    r.transaction_timestamp,

    r.overfill_flag,
    r.short_distance_refuel_flag,
    d.behavioural_anomaly_flag,

    COALESCE(r.overfill_flag, 0)
    + COALESCE(r.short_distance_refuel_flag, 0)
    + COALESCE(d.behavioural_anomaly_flag, 0)
        AS triggered_rule_count

FROM vw_fuel_rules r
LEFT JOIN vw_fuel_deviation d
    ON r.vehicle_id = d.vehicle_id
   AND r.transaction_timestamp = d.transaction_timestamp
"""



SCORING_VIEW_SQL = """
CREATE OR REPLACE VIEW vw_theft_confidence AS
SELECT
    vehicle_id,
    transaction_timestamp,

    overfill_flag,
    short_distance_refuel_flag,
    behavioural_anomaly_flag,
    triggered_rule_count,

    CASE
        WHEN triggered_rule_count = 0 THEN 0
        WHEN triggered_rule_count = 1 THEN 30
        WHEN triggered_rule_count = 2 THEN 70
        WHEN triggered_rule_count >= 3 THEN 100
    END AS theft_confidence_score

FROM vw_theft_rule_count
"""



ALLOWED_VIEWS = {
    "vw_theft_confidence": {
        "vehicle_id",
        "transaction_timestamp",
        "theft_confidence_score",
        "triggered_rule_count",
        "overfill_flag",
        "short_distance_refuel_flag",
        "behavioural_anomaly_flag",
    }
}
