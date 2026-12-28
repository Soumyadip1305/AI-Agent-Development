import json

from llm import call_llm


def review(task, research, code):

    prompt = f"""
You are a strict Senior Python Developer and Code Reviewer.

Your responsibility is to check the accuracy of the
research and generated solution.

ORIGINAL TASK:
{task}

RESEARCH MATERIAL:
{research}

GENERATED SOLUTION:
{code}

REVIEW CHECKLIST:

1. Does the solution answer the original task?
2. Are all Python concepts factually correct?
3. Are examples and code syntactically correct?
4. Are explanations consistent with Python behavior?
5. Are there any missing important points?
6. Are there any irrelevant or misleading statements?

IMPORTANT PYTHON FACTS:

For Lists:
- Ordered
- Mutable
- Allow duplicate elements
- Support indexing and slicing

For Tuples:
- Ordered
- Immutable
- Allow duplicate elements
- Support indexing and slicing

For Sets:
- Mutable
- Contain unique hashable elements
- Do not guarantee iteration order

Only use facts relevant to the original task.

Do not invent errors.
Do not confuse lists, tuples and sets.

If the solution is correct, return approved.

If important corrections are required, return needs_revision.

Return ONLY valid JSON:

{{
    "status": "approved",
    "feedback": "The solution is correct."
}}

OR

{{
    "status": "needs_revision",
    "feedback": "Explain the corrections required."
}}

No Markdown fences. No additional text.
"""

    content = call_llm([{"role": "user", "content": prompt}])

    content = content.strip()

    if content.startswith("```"):
        content = content.replace("```json", "")
        content = content.replace("```", "").strip()

    result = json.loads(content)

    if result.get("status") not in ["approved", "needs_revision"]:
        raise ValueError("Invalid reviewer status")

    if not isinstance(result.get("feedback"), str):
        raise ValueError("Invalid reviewer feedback")

    return result
