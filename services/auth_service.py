import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config


class AuthService:
    """
    Authentication Service
    Handles:
    - User Registration
    - Login Authentication
    - Password Hashing (Security)
    - User Existence Checks
    """

    def __init__(self):
        self.db_config = Config.MYSQL_CONFIG

    # ================= DATABASE CONNECTION =================

    def _get_connection(self):
        """
        Create and return MySQL database connection
        """
        try:
            connection = mysql.connector.connect(**self.db_config)
            return connection
        except mysql.connector.Error as err:
            raise Exception(f"Database connection error: {err}")

    # ================= USER REGISTRATION =================

    def register_user(self, name: str, email: str, password: str) -> bool:
        """
        Registers a new user with hashed password
        """
        connection = self._get_connection()
        cursor = connection.cursor(dictionary=True)

        try:
            # Hash password for security
            hashed_password = generate_password_hash(password)

            query = """
                INSERT INTO users (name, email, password)
                VALUES (%s, %s, %s)
            """
            values = (name, email, hashed_password)

            cursor.execute(query, values)
            connection.commit()

            return True

        except mysql.connector.Error as err:
            raise Exception(f"Error registering user: {err}")

        finally:
            cursor.close()
            connection.close()

    # ================= USER AUTHENTICATION (LOGIN) =================

    def authenticate_user(self, email: str, password: str):
        """
        Verifies user credentials during login
        Returns user dict if valid, else None
        """
        connection = self._get_connection()
        cursor = connection.cursor(dictionary=True)

        try:
            query = "SELECT * FROM users WHERE email = %s"
            cursor.execute(query, (email,))
            user = cursor.fetchone()

            if user and check_password_hash(user["password"], password):
                return {
                    "id": user["id"],
                    "name": user["name"],
                    "email": user["email"]
                }

            return None

        except mysql.connector.Error as err:
            raise Exception(f"Authentication error: {err}")

        finally:
            cursor.close()
            connection.close()

    # ================= CHECK IF USER EXISTS =================

    def user_exists(self, email: str) -> bool:
        """
        Checks if a user already exists with given email
        """
        connection = self._get_connection()
        cursor = connection.cursor()

        try:
            query = "SELECT id FROM users WHERE email = %s"
            cursor.execute(query, (email,))
            result = cursor.fetchone()
            return result is not None

        except mysql.connector.Error as err:
            raise Exception(f"User existence check error: {err}")

        finally:
            cursor.close()
            connection.close()

    # ================= GET USER BY ID =================

    def get_user_by_id(self, user_id: int):
        """
        Fetch user details by ID (useful for dashboard/session)
        """
        connection = self._get_connection()
        cursor = connection.cursor(dictionary=True)

        try:
            query = "SELECT id, name, email FROM users WHERE id = %s"
            cursor.execute(query, (user_id,))
            user = cursor.fetchone()
            return user

        except mysql.connector.Error as err:
            raise Exception(f"Error fetching user: {err}")

        finally:
            cursor.close()
            connection.close()