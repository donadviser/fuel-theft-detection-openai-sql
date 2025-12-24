# LLM response parsing and validation
# app/llm/parser.py

import json
from app.sql.validator import ALLOWED_VIEWS


def parse_and_validate_plan(plan_text: str) -> dict:
    try:
        plan = json.loads(plan_text)
    except json.JSONDecodeError as exc:
        raise ValueError("Invalid JSON returned by OpenAI") from exc

    if plan["view"] not in ALLOWED_VIEWS:
        raise ValueError(f"View {plan['view']} is not permitted")

    return plan
