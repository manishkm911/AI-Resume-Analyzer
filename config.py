import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """
    Advanced Configuration Class
    Handles:
    - Security keys
    - File uploads
    - Database settings
    - App limits
    """

    # ---------------------- SECURITY ----------------------
    SECRET_KEY = os.getenv("SECRET_KEY", "super-secret-key-change-this")

    # ---------------------- FILE UPLOAD SETTINGS ----------------------
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))

    # Folder where uploaded resumes will be stored
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")

    # Maximum file size (5MB)
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024

    # Allowed file extensions
    ALLOWED_EXTENSIONS = {"pdf"}

    # ---------------------- DATABASE CONFIG (MySQL) ----------------------
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_USER = os.getenv("DB_USER", "root")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "root")
    DB_NAME = os.getenv("DB_NAME", "resume_analyzer")

    # MySQL connection dictionary 
    MYSQL_CONFIG = {
        "host": DB_HOST,
        "user": DB_USER,
        "password": DB_PASSWORD,
        "database": DB_NAME,
        "auth_plugin": "mysql_native_password"
    }

    # ---------------------- SESSION CONFIG ----------------------
    SESSION_TYPE = "filesystem"
    SESSION_PERMANENT = False
    SESSION_USE_SIGNER = True

    # ---------------------- AI / NLP SETTINGS ----------------------
    # Top N job roles to recommend
    TOP_N_RECOMMENDATIONS = 3

    # Minimum score threshold for strong recommendation
    STRONG_MATCH_THRESHOLD = 70

    # ---------------------- APP SETTINGS ----------------------
    DEBUG = True  # Set to False in production