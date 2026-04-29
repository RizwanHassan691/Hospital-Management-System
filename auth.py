from app.services.db import Database
from app.models.user import User

class AuthService:
    def __init__(self):
        self.db = Database()

    def login(self, username, password):
        """
        Authenticate user. In a real application, password should be hashed
        and compared using a library like bcrypt. Here we use plaintext for the lab.
        """
        if not username or not password:
            return False, "Username and Password are required."

        query = "SELECT * FROM users WHERE username = %s AND password = %s"
        result = self.db.fetch_one(query, (username, password))

        if result:
            user = User(
                id=result['id'],
                username=result['username'],
                role=result['role']
            )
            return True, user
        else:
            return False, "Invalid username or password."

    def register(self, username, password, role="receptionist"):
        """Register a new user (admin functionality)"""
        # Check if username exists
        check_query = "SELECT id FROM users WHERE username = %s"
        if self.db.fetch_one(check_query, (username,)):
            return False, "Username already exists."
        
        query = "INSERT INTO users (username, password, role) VALUES (%s, %s, %s)"
        success, message = self.db.execute_query(query, (username, password, role))
        
        if success:
            return True, "User registered successfully."
        else:
            return False, f"Registration failed: {message}"
