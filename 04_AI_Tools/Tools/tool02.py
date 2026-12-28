import random

def roll_dice(sides=6):
    """Simulate rolling a die with a given number of sides."""
    return random.randint(1, sides)

# print(roll_dice())  # Roll a standard 6-sided die
# print(roll_dice(20))  # Roll a 20-sided die