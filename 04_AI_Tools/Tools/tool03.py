import secrets
import string

def generate_password(length=12):
    """Generate a secure random password."""
    characters = string.ascii_letters + string.digits + string.punctuation
    return ''.join(secrets.choice(characters) for _ in range(length))

# print(generate_password())  # Generate a default 12-character password
# print(generate_password(16))  # Generate a 16-character password