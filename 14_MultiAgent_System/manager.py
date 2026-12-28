from openai import OpenAI
from dotenv import load_dotenv
import os
from research_agent import *
from coding_agent import *
from reviewer_agent import review as review_code
from state import *

load_dotenv()
client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))

MAX_REVISION = 4


def choose_worker(state):

    review = state.get("review")
    review_status = ""

    if isinstance(review, dict):
        review_status = str(review.get("status", "")).lower()

    # Hard rules: never skip an incomplete stage

    if not state.get("research"):
        return "research"

    if not state.get("code"):
        return "coding"

    if not review:
        return "review"

    if review_status == "needs_revision":
        if state["revision_count"] >= MAX_REVISION:
            return "finish"
        return "coding"

    if review_status == "approved":
        return "finish"

    # LLM decision for any unexpected review status
    prompt = f"""
    You are the Manager Agent.

    Task: {state["task"]}
    Research: {state["research"]}
    Code: {state["code"]}
    Review: {state["review"]}
    History: {state["history"]}

    Available workers:
    research, coding, review, finish

    Choose the next worker based on the current state.

    Return ONLY one word:
    research
    coding
    review
    finish
    """

    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
    )

    worker = response.choices[0].message.content.strip().lower()
    worker = worker.replace("*", "").strip()

    if worker not in ["research", "coding", "review", "finish"]:
        return "review"

    return worker


def run_manager(task):
    state = create_state(task)
    while True:
        worker = choose_worker(state)
        print(f"\nManager selected: {worker}")
        #  So the Manager can make a structured decision.
        if worker == "research":
            state["research"] = research(state["task"])

            print("\nResearch Result:")
            print(state["research"])

            state["history"].append("research")

        elif worker == "coding":

            feedback = ""

            # Count only actual revisions
            if isinstance(state["review"], dict):
                if state["review"].get("status") == "needs_revision":

                    if state["revision_count"] >= MAX_REVISION:
                        print("Maximum revision reached.")
                        break

                    feedback = state["review"].get("feedback", "")
                    state["revision_count"] += 1

            state["code"] = write_code(state["task"], state["research"], feedback)

            state["review"] = ""
            state["history"].append("coding")
        elif worker == "review":
            state["review"] = review_code(
                state["task"], state["research"], state["code"]
            )
            state["history"].append("review")
        elif worker == "finish":
            break
        else:
            raise ValueError(f"Unknown worker: {worker}")
    return state
