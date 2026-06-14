import hashlib
import json
import os

# Store users.json in the AI_Assistant directory (parent of utils)
USERS_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "users.json")

def hash_password(password: str, salt: str = "student_bot_salt_129847") -> str:
    """
    Hashes a password with a static salt using SHA-256.
    """
    return hashlib.sha256((password + salt).encode('utf-8')).hexdigest()

def load_users() -> dict:
    """
    Loads users from the JSON file. If it doesn't exist, seeds a default user.
    """
    if not os.path.exists(USERS_FILE):
        # Seed default user
        default_users = {
            "student@example.com": hash_password("password123")
        }
        save_users(default_users)
        return default_users
    try:
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        # If read fails or file is corrupt, return seeded default
        return {"student@example.com": hash_password("password123")}

def save_users(users: dict):
    """
    Saves users dict to the JSON file.
    """
    try:
        with open(USERS_FILE, "w", encoding="utf-8") as f:
            json.dump(users, f, indent=4)
    except Exception as e:
        print(f"Error saving users file: {e}")

def register_user(email: str, password: str) -> tuple:
    """
    Validates and registers a new user.
    Returns (success: bool, message: str).
    """
    email = email.strip().lower()
    if not email or "@" not in email or "." not in email.split("@")[-1]:
        return False, "Invalid email address format."
    if len(password) < 6:
        return False, "Password must be at least 6 characters long."
    
    users = load_users()
    if email in users:
        return False, "An account with this email already exists."
        
    users[email] = hash_password(password)
    save_users(users)
    return True, "Registration successful! Switch to the Login tab to access your account."

def verify_user(email: str, password: str) -> bool:
    """
    Verifies if the credentials match a registered user.
    """
    email = email.strip().lower()
    users = load_users()
    if email not in users:
        return False
    return users[email] == hash_password(password)
