# SQL safety and governance checks
# app/sql/validator.py

ALLOWED_VIEWS = {
    "vw_theft_confidence",
    "vw_fuel_rules"
}


def validate_sql(sql: str) -> None:
    if "raw_fuel_transactions" in sql.lower():
        raise ValueError("Access to raw tables is not permitted")