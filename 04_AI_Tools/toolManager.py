

from Tools import (
    get_current_time,
    roll_dice,
    generate_password
)

def execute_tool(user_input):
    """
    Execute the appropriate tool based on user input.
    """
    if "time" in user_input.lower():
        return f"Current Date and Time: {get_current_time()}"
    elif "roll" in user_input.lower():
        return f"You rolled: {roll_dice()}"
    elif "password" in user_input.lower():
        return f"Generated Password: {generate_password()}"
    else:
        return None