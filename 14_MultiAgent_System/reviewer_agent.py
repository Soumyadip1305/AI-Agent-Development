import json

from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))


def review(task, research, code):

    prompt = f"""
You are a strict Senior Python Developer and Code Reviewer.

Your job is to identify factual, logical and technical mistakes.

ORIGINAL TASK:
{task}

RESEARCH MATERIAL:
{research}

GENERATED SOLUTION:
{code}

REVIEW CHECKLIST:

1. Task Coverage:
   Does the solution answer every part of the original task?

2. Factual Accuracy:
   Are all Python concepts explained correctly?

3. Python Correctness:
   Are the data structures and their properties described correctly?

4. Syntax:
   Is the Python code syntactically valid?

5. Logic:
   Does the code perform the intended operations?

6. Expected Output:
   Are the comments and expected outputs correct?

7. Research Consistency:
   Identify any incorrect claims copied from research.

IMPORTANT:
For Python sets and tuples, verify:
- Sets contain unique hashable elements.
- Sets are mutable.
- Sets do not guarantee iteration order.
- Tuples are ordered and immutable.
- Tuples allow duplicate elements.

Do not approve a solution containing factual mistakes.

If any important correction is required, return needs_revision.

Return ONLY valid JSON in this exact structure:

{{
    "status": "approved",
    "feedback": "The solution is correct."
}}

OR

{{
    "status": "needs_revision",
    "feedback": "Clearly explain every issue that needs correction."
}}

Do not include Markdown fences or additional text.
"""

    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
    )

    content = response.choices[0].message.content.strip()

    # Remove Markdown JSON fences if generated
    if content.startswith("```"):
        content = content.replace("```json", "").replace("```", "").strip()

    result = json.loads(content)

    if result.get("status") not in ["approved", "needs_revision"]:
        raise ValueError("Invalid reviewer status")

    return result
