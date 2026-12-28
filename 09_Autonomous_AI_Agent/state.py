def create_state(user_req, max_steps=5):

    return {
        "user_request": user_req,
        "current_step": 0,
        "max_steps": max_steps,
        "action": [],
        "observation": [],
        "finished": False,
        "final_answer": ""
    }


def add_action(state, action):
    state["action"].append(action)


def record_observation(state, action, observation):
    state["observation"].append({
        "step": state["current_step"],
        "action": action,
        "observation": observation
    })


def next_step(state):
    state["current_step"] += 1


def can_continue(state):
    return (
        not state["finished"]
        and state["current_step"] < state["max_steps"]
    )


def finish(state, ans):
    state["final_answer"] = ans
    state["finished"] = True