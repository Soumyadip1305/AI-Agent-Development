
def get_current_time():
    """
    Returns the current date and time.
    """
    from datetime import datetime
    return datetime.now().strftime('%d-%m-%Y %H:%M:%S')

def role_dice():
    """
    Simulates rolling a six-sided die and returns the result.
    """
    import random
    return random.randint(1, 6)

def password_generator(length=12):
    """
    Generates a random password of specified length.
    """
    import random
    import string

    characters = string.ascii_letters + string.digits + string.punctuation
    password = ''.join(random.choice(characters) for _ in range(length))
    return password