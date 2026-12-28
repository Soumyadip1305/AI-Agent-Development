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
    client
):

    state = create_state(user_request)

    # Store all available tool names
    available_tools = [tool.name for tool in tools]

    while can_continue(state):

        # Ask Planner to select the next action
        action = planner(state, tools)
        action = action.strip()

        # Prevent repeating completed actions
        if action in state["action"]:
            print("Repeated Action Detected:", action)
            action = "FINISH"

        # Validate Planner's selected action
        if action not in available_tools and      action != "FINISH":
            print("Invalid Tool Selected:", action)
            action = "FINISH"

        print("Planner Selected:", action)

        # Check whether the agent should finish
        if action == "FINISH":

            answer = format_answer(state)

            finish(state, answer)

            break

        # Execute the selected tool
        observation = await execute_action(
            action,
            client
        )

        # Store action and observation in state
        add_action(state, action)

        record_observation(
            state,
            action,
            observation
        )

        # Move to the next step
        next_step(state)

    # Fallback if maximum steps reached
    if not state["finished"]:

        answer = format_answer(state)

        finish(state, answer)

    return state