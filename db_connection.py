
import mysql.connector
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Connect to MySQL
def get_connection():
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    return connection


# Test connection
if __name__ == "__main__":
    try:
        conn = get_connection()

        if conn.is_connected():
            print("Successfully connected to MySQL!")

        conn.close()

    except mysql.connector.Error as error:
        print("Database connection failed:", error)
