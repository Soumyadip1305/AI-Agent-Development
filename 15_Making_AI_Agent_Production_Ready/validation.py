def validate_task(task):
    if not task:
        raise ValueError("Task can't be empty")

    task = task.strip()
    if len(task) > 5000:
        raise ValueError("Task is too long")
    return task
