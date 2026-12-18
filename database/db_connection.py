
import pyodbc


def get_connection():

    # Local SQL Server instance
    server = "localhost"
    database = "api6a_cad"

    connection_string = (
        "DRIVER={ODBC Driver 18 for SQL Server};"
        f"SERVER={server};"
        f"DATABASE={database};"
        "Trusted_Connection=yes;"
        "Encrypt=no;"
        "Connection Timeout=10;"
    )

    try:
        connection = pyodbc.connect(connection_string)

        print("Database Connected Successfully!")

        return connection

    except pyodbc.Error as error:

        print("Database Connection Error:", error)

        return None
