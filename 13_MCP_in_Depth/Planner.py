import json

from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)


def build_tool_descriptions(tools):

    descriptions = ""

    for tool in tools:

        descriptions += f"""
        Tool:
        {tool.name}

        Description:
        {tool.description}

        Input Schema:
        {tool.input_schema}

        ----------------------------
        """

    return descriptions

def planner(state, tools):

    tool_descriptions = build_tool_descriptions(tools)

    prompt = f"""
        You are an AI Planner.

        Your job is to decide ONLY the next action.

        User Request:
        {state["user_request"]}

        Completed Actions:
        {state["action"]}

        Previous Observations:
        {state["observation"]}

        Available Tools:
        {tool_descriptions}

        Rules:

        1. Choose only ONE next action.
        2. Use a tool ONLY when the user request requires that tool.
        3. Do not use random tools for mathematical questions,
        general knowledge, explanations, or ordinary conversation.
        4. Never repeat a tool that has already been successfully executed,
        unless the user explicitly requires multiple executions.
        5. Carefully check previous observations.
        6. If the required information is already available in observations,
        return FINISH.
        7. If no tool is required, return FINISH immediately.
        8. If the user's request is completely satisfied, return FINISH.
        9. Available actions are ONLY the listed tool names or FINISH.
        10. Return ONLY one action. No explanation, punctuation,
            markdown, or additional text.

        USE exactly this FORMAT:
        {{
        "tool":"tool_name",
        "arguments":{{
        "argument_name":"argument_value"
        }}
        }}

        for FINISH, return:
        {{
        "tool":"FINISH",
        "arguments":{{}}
        }}
        Next Action:
     """
 
    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        response_format={"type":"json_object"},
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a decision-making planner. "
                    "Choose the most appropriate next action. "
                    "Do not call tools unnecessarily. "
                    "Once the task is satisfied, always return FINISH."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return json.loads(response.choices[0].message.content.strip())