# tests/test_query_planning.py

from app.sql.executor import execute_plan


def test_execute_plan():
    plan = {
        "intent": "top theft risks",
        "view": "vw_theft_confidence",
        "filters": {},
        "metrics": ["vehicle_id", "theft_confidence_score"],
        "order_by": "theft_confidence_score",
        "limit": 5,
    }

    df = execute_plan(plan)
    assert not df.empty