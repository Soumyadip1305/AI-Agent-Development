from datetime import datetime
import random
from fastmcp import FastMCP

mcp = FastMCP("TimeServer")


@mcp.tool()
def roll_dice():
    """Roll a six-sided dice."""
    return random.randint(1, 6)


@mcp.tool()
def current_time():
    """Return current date and time."""
    return datetime.now().strftime("%H:%M:%S")

@mcp.tool()
def add_numbers(a: int, b: int):
    """Add two numbers."""
    return a + b


@mcp.tool()
def current_date():
    """Return current date."""
    return datetime.now().strftime("%d-%m-%Y")


@mcp.tool()
def generate_password(length: int = 12):
    """Generate a random password of specified length."""
    characters = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$%^&*()"
    return "".join(random.choice(characters) for _ in range(length))


if __name__ == "__main__":
    print("Running the server")
    mcp.run()