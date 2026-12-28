from state import (
    create_state,
    add_task,
    add_action,
    record_observation,
    add_result,
    complete_task,
    all_tasks_completed,
    next_step,
    can_continue,
    finish,
    add_memory
)

from memory import (
    save_memory,
    save_semantic_memory,
    search_semantic_memories
)

from memory_extractor import extract_memory
from task_planner import decompose_task


def parse_decision(decision):

    task = None
    tool = None

    for line in decision.splitlines():

        line = line.strip()

        if line.startswith("TASK:"):
            task = line[5:].strip()

        elif line.startswith("TOOL:"):
            tool = line[5:].strip()

    return task, tool


def persist_memory(user_request, answer):

    try:
        # Save the conversation
        save_memory(user_request, answer)

        # Extract useful long-term information
        fact = extract_memory(
            user_request,
            answer
        )

        if fact and fact.strip().upper() != "NONE":

            save_semantic_memory(fact)

            print("\nLong-term memory saved.")

    except Exception as error:

        print(
            "\nMemory saving warning:",
            error
        )


def finalize(state, user_request, format_answer):

    answer = format_answer(state)

    finish(state, answer)

    persist_memory(
        user_request,
        answer
    )

    return state


async def run_agent_loop(
    user_request,
    planner,
    execute_action,
    format_answer,
    tools,
    client
):

    state = create_state(user_request)

    # --------------------------------
    # Step 1: Retrieve previous memories
    # --------------------------------

    memories = search_semantic_memories(
        user_request,
        top_k=3
    )

    for memory in memories:
        add_memory(state, memory)

    # --------------------------------
    # Step 2: Decompose user request
    # --------------------------------

    planned_tasks = decompose_task(
        user_request,
        tools
    )

    for task in planned_tasks:
        add_task(state, task)

    print("\nTask Plan")
    print("---------")

    if not planned_tasks:
        print("- No tool execution required.")

    else:
        for item in state["tasks"]:
            print("-", item["task"])

    # --------------------------------
    # Step 3: Handle empty task list
    # --------------------------------

    if not planned_tasks:

        return finalize(
            state,
            user_request,
            format_answer
        )

    # --------------------------------
    # Step 4: Autonomous execution loop
    # --------------------------------

    available_tool_names = {
        tool.name for tool in tools
    }

    while can_continue(state):

        if all_tasks_completed(state):

            print("\nAll tasks completed.")

            return finalize(
                state,
                user_request,
                format_answer
            )

        print(
            f"\n--- Step {state['current_step'] + 1} ---"
        )

        # Ask planner for next decision
        decision = planner(
            state,
            tools
        )

        print("\nPlanner Decision:")
        print(decision)

        # --------------------------------
        # Check FINISH
        # --------------------------------

        if decision.strip().upper() == "FINISH":

            return finalize(
                state,
                user_request,
                format_answer
            )

        # --------------------------------
        # Parse decision
        # --------------------------------

        task, tool = parse_decision(decision)

        if not task or not tool:

            print("\nInvalid planner decision.")

            add_result(
                state,
                "Invalid planner decision."
            )

            break

        # --------------------------------
        # Validate pending task
        # --------------------------------

        pending_tasks = [
            item["task"]
            for item in state["tasks"]
            if item["status"] == "pending"
        ]

        if task not in pending_tasks:

            print("\nPlanner selected an invalid task.")

            add_result(
                state,
                f"Invalid task selected: {task}"
            )

            break

        # --------------------------------
        # Validate MCP tool
        # --------------------------------

        if tool not in available_tool_names:

            print(
                f"\nInvalid MCP tool: {tool}"
            )

            add_result(
                state,
                f"Invalid tool selected: {tool}"
            )

            break

        state["current_task"] = task

        # --------------------------------
        # Execute valid tool
        # --------------------------------

        try:

            observation = await execute_action(
                tool,
                state,
                client
            )

            observation = str(observation)

        except Exception as error:

            observation = f"Error: {error}"

        print("\nObservation:", observation)

        # --------------------------------
        # Update state
        # --------------------------------

        add_action(
            state,
            tool
        )

        record_observation(
            state,
            tool,
            observation
        )

        add_result(
            state,
            observation
        )

        # --------------------------------
        # Task completion
        # --------------------------------

        if observation.lower().startswith("error"):

            print("\nTask execution failed.")

        else:

            complete_task(
                state,
                task
            )

            print("\nTask completed.")

        next_step(state)

    # --------------------------------
    # Step 5: Stop safely
    # --------------------------------

    if not state["finished"]:

        state["results"].append(
            "Agent stopped because its execution "
            "limit was reached or a decision was invalid."
        )

        return finalize(
            state,
            user_request,
            format_answer
        )

    return state