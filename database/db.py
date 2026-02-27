import mysql.connector
from mysql.connector import pooling
from config import Config


class Database:
    """
    Central Database Manager (Connection Pooling)
    
    Features:
    - MySQL connection pooling (production-grade)
    - Reusable DB connections
    - Error-safe connection handling
    - Clean architecture separation
    """

    _connection_pool = None

    @classmethod
    def initialize_pool(cls):
        """
        Initialize MySQL connection pool (called once at app startup)
        """
        if cls._connection_pool is None:
            try:
                cls._connection_pool = pooling.MySQLConnectionPool(
                    pool_name="resume_analyzer_pool",
                    pool_size=5,  # You can increase for production
                    pool_reset_session=True,
                    host=Config.DB_HOST,
                    user=Config.DB_USER,
                    password=Config.DB_PASSWORD,
                    database=Config.DB_NAME,
                    auth_plugin="mysql_native_password"
                )
                print("✅ MySQL Connection Pool Initialized Successfully")

            except mysql.connector.Error as err:
                raise Exception(f"Error initializing DB pool: {err}")

    @classmethod
    def get_connection(cls):
        """
        Get a connection from the pool
        """
        if cls._connection_pool is None:
            cls.initialize_pool()

        try:
            connection = cls._connection_pool.get_connection()
            return connection
        except mysql.connector.Error as err:
            raise Exception(f"Database connection error: {err}")

    @staticmethod
    def close_connection(connection, cursor=None):
        """
        Safely close cursor and connection
        """
        try:
            if cursor:
                cursor.close()
            if connection and connection.is_connected():
                connection.close()
        except mysql.connector.Error as err:
            print(f"Error closing DB connection: {err}")