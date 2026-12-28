from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))


def write_code(task, research, feedback=""):

    prompt = f"""
You are an expert Python Developer and Technical Educator.

Your responsibility is to generate an accurate solution.

ORIGINAL TASK:
{task}

RESEARCH MATERIAL:
{research}

PREVIOUS REVIEWER FEEDBACK:
{feedback}

INSTRUCTIONS:

1. Understand every part of the original task.
2. Use the research material as a reference.
3. Do not blindly trust incorrect or contradictory statements
   in the research. Apply your Python knowledge.
4. Ensure all explanations are factually correct.
5. Ensure Python code is syntactically correct.
6. Verify every expected output manually.
7. Do not make incorrect claims about Python data structures.
8. If reviewer feedback is provided, fix every identified issue.

IMPORTANT PYTHON FACTS:
- A set stores unique hashable elements.
- A set is mutable.
- A set does not guarantee iteration order.
- A tuple is ordered and immutable.
- A tuple can contain duplicate elements.
- A tuple can contain mutable objects.

RETURN:
1. Short explanation.
2. Complete Python code where required.
3. Expected output where relevant.

Do not claim that code was executed unless it actually was.
"""

    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
    )

    return response.choices[0].message.content
