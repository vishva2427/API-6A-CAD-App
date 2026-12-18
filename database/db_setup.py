
from database.db_connection import get_connection


def check_database_tables():

    connection = get_connection()

    if connection is None:
        print("Database connection failed!")
        return

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT TABLE_NAME
            FROM INFORMATION_SCHEMA.TABLES
            WHERE TABLE_TYPE = 'BASE TABLE'
            ORDER BY TABLE_NAME
        """)

        tables = cursor.fetchall()

        print("\nDATABASE TABLES")

        for table in tables:
            print(table[0])

        cursor.close()

    except Exception as error:
        print("Database Setup Check Error:", error)

    finally:
        connection.close()


if __name__ == "__main__":
    check_database_tables()
