
from task_planner import decompose_task, parse_action

from state import (
    create_state,
    add_task,
    add_result,
    add_action,
    record_observation,
    complete_task,
    next_step,
    can_continue,
    finish,
)


async def run_agent_loop(
    user_request,
    planner,
    execute_action,
    format_answer,
    tools,
    client
):

    # 1. Create initial state
    state = create_state(user_request)

    # 2. Store available tool names
    available_tools = [tool.name for tool in tools]

    # 3. Decompose user request
    planner_tasks = decompose_task(user_request)

    # 4. Store tasks
    for task in planner_tasks:
        add_task(state, task)

    # 5. Start agent loop
    while can_continue(state):

        print(f"\nStep {state['current_step'] + 1}:---")

        # Ask planner for the next decision
        action = planner(state, tools).strip()

        print("Planner Decision:", action)

        # Check whether planner wants to finish
        if action == "FINISH":
            answer = format_answer(state)
            finish(state, answer)
            break

        # Parse task, tool and arguments
        task, tool_name, arguments = parse_action(action)

        # Validate planner response
        if not task or not tool_name:
            add_result(state, "Error: Invalid planner decision.")
            next_step(state)
            continue

        # Validate selected task
        pending_tasks = [
            item["task"]
            for item in state["tasks"]
            if item["status"] == "pending"
        ]

        if task not in pending_tasks:
            add_result(state, "Error: Planner selected an invalid or completed task.")
            next_step(state)
            continue

        # Validate selected tool
        if tool_name not in available_tools:
            add_result(state, f"Error: Invalid tool selected: {tool_name}")
            next_step(state)
            continue

        # Store current task
        state["current_task"] = task

        # Execute selected tool with arguments
        observation = await execute_action(
            tool_name,
            client,
            arguments
        )

        print("Observation:", observation)

        # Store action and observation
        add_action(state, tool_name)

        record_observation(
            state,
            tool_name,
            observation
        )

        add_result(state, observation)

        # Mark task completed only after successful execution
        if not observation.lower().startswith("error"):
            complete_task(state, task)
        else:
            print("Task execution failed. The planner can retry.")

        # Move to next step
        next_step(state)

    # 6. Generate final answer
    if not state["finished"]:

        answer = format_answer(state)
        finish(state, answer)

    return state
