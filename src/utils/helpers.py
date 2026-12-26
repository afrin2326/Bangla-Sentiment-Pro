
import mysql.connector
from mysql.connector import Error


# =========================================================
# DATABASE CONNECTION
# =========================================================

def get_db_connection():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="SoftwareEng",
            database="bangla_sentiment_pro",
            charset="utf8mb4",
            use_unicode=True
        )
        return connection

    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None


# =========================================================
# 1. SAVE SENTIMENT AND EMOTION PREDICTIONS
# Existing predictions table
# =========================================================

def save_to_db(text, sentiment, emotion):
    conn = get_db_connection()

    if not conn:
        return False

    cursor = None

    try:
        cursor = conn.cursor()

        query = """
            INSERT INTO predictions
            (text_content, sentiment, emotion)
            VALUES (%s, %s, %s)
        """

        cursor.execute(query, (text, sentiment, emotion))
        conn.commit()

        return True

    except Error as e:
        print(f"Error saving prediction: {e}")
        conn.rollback()
        return False

    finally:
        if cursor:
            cursor.close()
        conn.close()


# =========================================================
# 2. GET EXISTING ANALYTICS DATA
# =========================================================

def get_analytics_data():
    conn = get_db_connection()

    if not conn:
        return None

    try:
        import pandas as pd

        query = """
            SELECT sentiment, emotion, created_at
            FROM predictions
            ORDER BY created_at DESC
        """

        df = pd.read_sql(query, conn)
        return df

    except Exception as e:
        print(f"Error retrieving analytics data: {e}")
        return None

    finally:
        conn.close()


# =========================================================
# 3. SAVE CUSTOMER FEEDBACK
# =========================================================

def save_customer_feedback(feedback_text):
    conn = get_db_connection()

    if not conn:
        return False

    cursor = None

    try:
        cursor = conn.cursor()

        query = """
            INSERT INTO customer_feedback (feedback_text)
            VALUES (%s)
        """

        cursor.execute(query, (feedback_text,))
        conn.commit()

        return True

    except Error as e:
        print(f"Error saving customer feedback: {e}")
        conn.rollback()
        return False

    finally:
        if cursor:
            cursor.close()
        conn.close()


# =========================================================
# 4. GET CUSTOMER FEEDBACK AS DATAFRAME
# Useful for dashboard display
# =========================================================

def get_customer_feedback():
    conn = get_db_connection()

    if not conn:
        return None

    try:
        import pandas as pd

        query = """
            SELECT
                id,
                feedback_text,
                sentiment,
                emotion,
                created_at
            FROM customer_feedback
            ORDER BY created_at DESC
        """

        df = pd.read_sql(query, conn)
        return df

    except Exception as e:
        print(f"Error retrieving customer feedback: {e}")
        return None

    finally:
        conn.close()


# =========================================================
# 5. GET CUSTOMER FEEDBACK RECORDS
# Used by FastAPI owner endpoints
# =========================================================

def get_customer_feedback_records():
    conn = get_db_connection()

    if not conn:
        return None

    cursor = None

    try:
        cursor = conn.cursor(dictionary=True)

        query = """
            SELECT
                id,
                feedback_text,
                sentiment,
                emotion,
                created_at
            FROM customer_feedback
            ORDER BY created_at DESC
        """

        cursor.execute(query)
        records = cursor.fetchall()

        # Convert datetime objects into JSON-compatible strings
        for record in records:
            if record["created_at"]:
                record["created_at"] = (
                    record["created_at"].isoformat()
                )

        return records

    except Error as e:
        print(f"Error retrieving feedback records: {e}")
        return None

    finally:
        if cursor:
            cursor.close()
        conn.close()


# =========================================================
# 6. UPDATE CUSTOMER FEEDBACK ANALYSIS
# =========================================================

def update_customer_feedback_analysis(
    feedback_id,
    sentiment,
    emotion
):
    conn = get_db_connection()

    if not conn:
        return False

    cursor = None

    try:
        cursor = conn.cursor()

        query = """
            UPDATE customer_feedback
            SET sentiment = %s,
                emotion = %s
            WHERE id = %s
        """

        cursor.execute(
            query,
            (sentiment, emotion, feedback_id)
        )

        conn.commit()

        # Check whether the feedback record exists.
        # This also handles cases where values are unchanged.
        cursor.execute(
            "SELECT id FROM customer_feedback WHERE id = %s",
            (feedback_id,)
        )

        return cursor.fetchone() is not None

    except Error as e:
        print(f"Error updating feedback analysis: {e}")
        conn.rollback()
        return False

    finally:
        if cursor:
            cursor.close()
        conn.close()
