
import mysql.connector
from mysql.connector import Error


def get_db_connection():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="SoftwareEng",
            database="bangla_sentiment_pro"
        )

        return connection

    except Error as e:
        print(f"Database connection error: {e}")
        return None
