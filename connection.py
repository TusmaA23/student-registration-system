
import mysql.connector

HOST = "localhost"
USER = "root"
PASSWORD = "YOUR_MYSQL_PASSWORD"


def connect_database(database_name):
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="your_actual_passwords",
            database=database_name
        )
        return connection

    except mysql.connector.Error as error:
        print(f"Error connecting to {database_name}: {error}")
        return None
