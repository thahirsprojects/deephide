import re

def validate_password(password: str):
    """Check password strength with strict rules."""
    if len(password) < 8:
        return False, "Must be at least 8 characters long"
    if not re.search(r"[A-Z]", password):
        return False, "Missing uppercase letter"
    if not re.search(r"[a-z]", password):
        return False, "Missing lowercase letter"
    if not re.search(r"\d", password):
        return False, "Missing number"
    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        return False, "Missing special character"
    return True, "Strong"
