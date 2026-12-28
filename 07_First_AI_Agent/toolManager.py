from tools import get_current_time, role_dice, password_generator


def execute_tool(tool_name):

    if tool_name == "get_current_time":
        result = get_current_time()

    elif tool_name == "role_dice":
        result = role_dice()

    elif tool_name == "password_generator":
        result = password_generator()

    else:
        result = None

    return result