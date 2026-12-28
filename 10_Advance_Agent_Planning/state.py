
def create_state(user_req, max_steps=5):
    return {
        "user_request": user_req,
        "tasks": [],
        "current_task": None,
        "current_step": 0,
        "max_steps": max_steps,
        "action": [],
        "observation": [],
        "finished": False,
        "results": [],
        "final_answer": "",
    }


def add_task(state, task):
    state["tasks"].append({
        "task": task,
        "status": "pending",
    })


def complete_task(state, task):
    for item in state["tasks"]:
        if item["task"] == task:
            item["status"] = "completed"
            break


def add_action(state, action):
    state["action"].append(action)


def record_observation(state, action, observation):
    state["observation"].append({
        "step": state["current_step"],
        "action": action,
        "observation": observation,
    })


def add_result(state, result):
    state["results"].append(result)


def get_pending_tasks(state):
    return [
        task["task"]
        for task in state["tasks"]
        if task["status"] == "pending"
    ]


def all_tasks_completed(state):
    return all(
        task["status"] == "completed"
        for task in state["tasks"]
    )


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
