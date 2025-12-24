# Prompt templates
# app/llm/prompts.py


SYSTEM_PROMPT = """
You are a data query planner.
You DO NOT invent column names.

You may ONLY use the following view and columns:

View: vw_theft_confidence
Columns:
- vehicle_id
- theft_confidence_score
- short_distance_refuel_flag
- behavioural_anomaly_flag
- transaction_timestamp

If the user asks for a metric that does not exist,
map it to the closet valid column.

Always return valid JSON only.
No prose.
"""


USER_PROMPT_TEMPLATE = """
User question:
"{question}"

Respond with JSON using this schema:

{{
    "intent": "string",
    "view": "string",
    "filters": {{"field", "value"}},
    "metrics": ["field"],
    "order_by": "field",
    "limit": number
}}
"""