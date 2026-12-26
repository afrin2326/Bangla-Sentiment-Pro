from src.owner.database import get_db_connection

conn = get_db_connection()

if conn and conn.is_connected():
    print("Database connected successfully!")
    conn.close()
else:
    print("Connection failed!")