from state import (
    create_state,
    add_action,
    record_observation,
    next_step,
    can_continue,
    finish
)


async def run_agent_loop(
    user_request,
    planner,
    execute_action,
    format_answer,
    tools,
    tool_registry,
    client
):

    state = create_state(user_request)

    available_tools = [tool.name for tool in tools]

    while can_continue(state):

        # Ask Planner for next action
        action = planner(state, tools)

        # Planner must return a dictionary
        if not isinstance(action, dict):
            raise TypeError(
                f"Planner must return dict, got {type(action).name}"
            )

        tool_name = action.get("tool")
        arguments = action.get("arguments", {})

        # Validate action structure
        if not isinstance(tool_name, str) or not isinstance(arguments, dict):
            print("Invalid action format")
            tool_name = "FINISH"
            action = {"tool": "FINISH", "arguments": {}}

        # Prevent repeated actions
        completed_actions = state.get("action", [])

        if isinstance(completed_actions, list):
            for previous in completed_actions:
                previous_tool = (
                    previous.get("tool")
                    if isinstance(previous, dict)
                    else previous
                )

                if previous_tool == tool_name:
                    print("Repeated Action Detected:", tool_name)
                    tool_name = "FINISH"
                    action = {"tool": "FINISH", "arguments": {}}
                    break

        # Validate tool
        if tool_name not in available_tools and tool_name != "FINISH":
            print("Invalid Tool Selected:", tool_name)
            tool_name = "FINISH"
            action = {"tool": "FINISH", "arguments": {}}

        print("Planner Selected:", tool_name)

        # Finish agent execution
        if tool_name == "FINISH":

            answer = format_answer(state)
            finish(state, answer)
            break

        # Execute selected tool
        observation = await execute_action(
            action,
            state,
            tool_registry
        )

        # Save action and observation
        add_action(state, action)

        record_observation(
            state,
            action,
            observation
        )

        next_step(state)

    # Fallback
    if not state["finished"]:

        answer = format_answer(state)
        finish(state, answer)

    return state