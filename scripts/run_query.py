# Run Queries
# scripts/run_query.py

import os
from dotenv import load_dotenv

from app.llm.client import OpenAIClient
from app.llm.prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE
from app.llm.parser import parse_and_validate_plan
from app.sql.executor import execute_plan

# Load environment variables from .env file
load_dotenv()

question = "Which vehicle ids have the highest fuel theft risk?"

client = OpenAIClient(api_key=os.environ["OPENAI_API_KEY"])

plan_text = client.plan_query(
    SYSTEM_PROMPT,
    USER_PROMPT_TEMPLATE.format(question=question),
)

plan = parse_and_validate_plan(plan_text)
df = execute_plan(plan)
print(df)
