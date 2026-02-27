import json
import mysql.connector
from config import Config


class DatabaseService:
    """
    Database Service Layer
    Handles:
    - Saving resume analysis results
    - Fetching user dashboard data
    - Deleting records
    - MySQL connection management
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

    # ================= SAVE RESUME ANALYSIS =================

    def save_resume_analysis(
        self,
        user_id: int,
        filename: str,
        extracted_text: str,
        skills: list,
        score: float,
        recommended_roles: list
    ) -> bool:
        """
        Saves AI analysis results to database
        """
        connection = self._get_connection()
        cursor = connection.cursor()

        try:
            query = """
                INSERT INTO resume_analyses 
                (user_id, filename, extracted_text, skills, score, recommended_roles)
                VALUES (%s, %s, %s, %s, %s, %s)
            """

            # Convert lists to JSON for storage
            skills_json = json.dumps(skills)
            roles_json = json.dumps(recommended_roles)

            values = (
                user_id,
                filename,
                extracted_text,
                skills_json,
                score,
                roles_json
            )

            cursor.execute(query, values)
            connection.commit()
            return True

        except mysql.connector.Error as err:
            raise Exception(f"Error saving resume analysis: {err}")

        finally:
            cursor.close()
            connection.close()

    # ================= GET USER ANALYSES (FOR DASHBOARD) =================

    def get_user_analyses(self, user_id: int) -> list:
        """
        Fetch all resume analysis records for a specific user
        """
        connection = self._get_connection()
        cursor = connection.cursor(dictionary=True)

        try:
            query = """
                SELECT id, filename, skills, score, recommended_roles, created_at
                FROM resume_analyses
                WHERE user_id = %s
                ORDER BY created_at DESC
            """
            cursor.execute(query, (user_id,))
            records = cursor.fetchall()

            for record in records:
                record["skills"] = self._safe_json_load(record.get("skills"))
                record["recommended_roles"] = self._safe_json_load(
                    record.get("recommended_roles")
                )

            return records

        except mysql.connector.Error as err:
            raise Exception(f"Error fetching user analyses: {err}")

        finally:
            cursor.close()
            connection.close()

    # ================= GET ALL ANALYSES =================

    def get_all_analyses(self) -> list:
        """
        Fetch all resume analysis records (admin/analytics use)
        """
        connection = self._get_connection()
        cursor = connection.cursor(dictionary=True)

        try:
            query = """
                SELECT id, user_id, filename, skills, score, recommended_roles, created_at
                FROM resume_analyses
                ORDER BY created_at DESC
            """
            cursor.execute(query)
            records = cursor.fetchall()

            for record in records:
                record["skills"] = self._safe_json_load(record.get("skills"))
                record["recommended_roles"] = self._safe_json_load(
                    record.get("recommended_roles")
                )

            return records

        except mysql.connector.Error as err:
            raise Exception(f"Error fetching all analyses: {err}")

        finally:
            cursor.close()
            connection.close()

    # ================= DELETE ANALYSIS RECORD =================

    def delete_analysis(self, record_id: int, user_id: int) -> bool:
        """
        Delete a resume analysis record (user-specific security)
        """
        connection = self._get_connection()
        cursor = connection.cursor()

        try:
            query = """
                DELETE FROM resume_analyses
                WHERE id = %s AND user_id = %s
            """
            cursor.execute(query, (record_id, user_id))
            connection.commit()
            return True

        except mysql.connector.Error as err:
            raise Exception(f"Error deleting record: {err}")

        finally:
            cursor.close()
            connection.close()

    # ================= HELPER: =================

    def _safe_json_load(self, data):
        """
        Safely converts JSON string to Python object
        Prevents crashes if data is None or invalid
        """
        if not data:
            return []

        try:
            return json.loads(data)
        except (json.JSONDecodeError, TypeError):
            return []