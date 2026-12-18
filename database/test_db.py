
from database.db_connection import get_connection

connection = get_connection()

if connection:
    cursor = connection.cursor()

    for table in [
        "flange_type_master",
        "flange_style_master",
        "pressure_master"
    ]:
        print(f"\n========== {table} ==========")

        cursor.execute(f"SELECT * FROM dbo.{table}")

        columns = [col[0] for col in cursor.description]

        print(" | ".join(columns))

        for row in cursor.fetchall():
            print(" | ".join(str(value) for value in row))

    cursor.close()
    connection.close()
