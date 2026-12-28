from llm import call_llm
from validation import validate_task

from logger import logger

from workers.research_agent import research
from workers.coding_agent import write_code
from workers.reviewer_agent import review

from agent.state import create_state
from config import MAX_REVISIONS


def get_expected_worker(state):

    # Step 1: Research must happen first.
    if not state["research"]:
        return "research"

    # Step 2: Generate code after research.
    if not state["code"]:
        return "coding"

    # Step 3: Handle reviewer feedback.
    if isinstance(state["review"], dict):

        status = state["review"].get("status")

        if status == "needs_revision":

            if state["revision_count"] >= MAX_REVISIONS:
                return "finish"

            return "coding"

        if status == "approved":
            return "finish"

    # Step 4: Review generated code.
    return "review"


def choose_worker(state):

    expected = get_expected_worker(state)

    prompt = f"""
You are the Manager Agent of a multi-agent system.

Original Task:
{state["task"]}

Research:
{state["research"]}

Code:
{state["code"]}

Review:
{state["review"]}

History:
{state["history"]}

Revision Count:
{state["revision_count"]}

Maximum Revisions:
{MAX_REVISIONS}

The next valid worker is:

{expected}

You MUST select this worker.

Available workers:
research
coding
review
finish

Return ONLY one word.
"""

    response = call_llm([{"role": "user", "content": prompt}])

    decision = response.strip().lower()

    # Guardrail against invalid LLM decisions.
    if decision != expected:

        logger.warning(
            f"Invalid manager decision: {decision}. "
            f"Expected: {expected}. Applying workflow guardrail."
        )

        return expected

    return decision


def run_manager(task):

    validate_task(task)

    state = create_state(task)

    while True:

        worker = choose_worker(state)

        print(f"\nManager selected: {worker}")

        if worker == "research":

            state["research"] = research(state["task"])

            print("\nResearch Result:")
            print(state["research"])

            state["history"].append("research")

        elif worker == "coding":

            feedback = ""

            if isinstance(state["review"], dict):

                if state["review"].get("status") == "needs_revision":

                    feedback = state["review"].get("feedback", "")

                    state["revision_count"] += 1

            state["code"] = write_code(state["task"], state["research"], feedback)

            # New code requires a fresh review.
            state["review"] = ""

            state["history"].append("coding")

        elif worker == "review":

            state["review"] = review(state["task"], state["research"], state["code"])

            print("\nReview Result:")
            print(state["review"])

            state["history"].append("review")

        elif worker == "finish":

            print("\nManager: Workflow completed.")
            break

        else:

            raise ValueError(f"Unknown worker: {worker}")

    return state
