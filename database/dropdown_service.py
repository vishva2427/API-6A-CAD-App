
from database.db_connection import get_connection


# ==========================================
# API 6A DATABASE DROPDOWN SERVICE
# Only verified and active dimensions
# ==========================================


def get_flange_types():

    connection = get_connection()

    if connection is None:
        return []

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT DISTINCT
                ft.flange_type_id,
                ft.flange_type_code,
                ft.description
            FROM dbo.flange_type_master ft
            INNER JOIN dbo.flange_dimensions fd
                ON fd.flange_type_id = ft.flange_type_id
            WHERE ft.is_active = 1
              AND fd.is_active = 1
              AND fd.is_verified = 1
            ORDER BY ft.flange_type_code
        """)

        rows = cursor.fetchall()

        return [
            {
                "id": row[0],
                "code": row[1],
                "description": row[2]
            }
            for row in rows
        ]

    except Exception as error:
        print("Flange Type Error:", error)
        return []

    finally:
        connection.close()


def get_pressures(flange_type_id):

    connection = get_connection()

    if connection is None:
        return []

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT DISTINCT
                fd.pressure_psi
            FROM dbo.flange_dimensions fd
            INNER JOIN dbo.pressure_master pm
                ON pm.pressure_psi = fd.pressure_psi
            WHERE fd.flange_type_id = ?
              AND fd.is_active = 1
              AND fd.is_verified = 1
              AND pm.is_active = 1
            ORDER BY fd.pressure_psi
        """, (flange_type_id,))

        return [row[0] for row in cursor.fetchall()]

    except Exception as error:
        print("Pressure Error:", error)
        return []

    finally:
        connection.close()


def get_flange_styles(flange_type_id, pressure_psi):

    connection = get_connection()

    if connection is None:
        return []

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT DISTINCT
                fs.flange_style_id,
                fs.flange_style_code,
                fs.description
            FROM dbo.flange_dimensions fd
            INNER JOIN dbo.flange_style_master fs
                ON fs.flange_style_id = fd.flange_style_id
            WHERE fd.flange_type_id = ?
              AND fd.pressure_psi = ?
              AND fd.is_active = 1
              AND fd.is_verified = 1
              AND fs.is_active = 1
            ORDER BY fs.flange_style_id
        """, (flange_type_id, pressure_psi))

        return [
            {
                "id": row[0],
                "code": row[1],
                "description": row[2]
            }
            for row in cursor.fetchall()
        ]

    except Exception as error:
        print("Flange Style Error:", error)
        return []

    finally:
        connection.close()



def get_nominal_sizes(flange_type_id, pressure_psi, flange_style_id):

    connection = get_connection()

    if connection is None:
        return []

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                nominal_size,
                CASE nominal_size
                    WHEN '2 1/16' THEN 1
                    WHEN '2 9/16' THEN 2
                    WHEN '3 1/8' THEN 3
                    WHEN '4 1/16' THEN 4
                    WHEN '5 1/8' THEN 5
                    WHEN '7 1/16' THEN 6
                    WHEN '9' THEN 7
                    WHEN '11' THEN 8
                    WHEN '13 5/8' THEN 9
                    WHEN '16 3/4' THEN 10
                    WHEN '20 3/4' THEN 11
                    WHEN '21 1/4' THEN 12
                    ELSE 99
                END AS sort_order
            FROM dbo.flange_dimensions
            WHERE flange_type_id = ?
              AND pressure_psi = ?
              AND flange_style_id = ?
              AND is_active = 1
              AND is_verified = 1
            GROUP BY nominal_size
            ORDER BY sort_order
        """, (
            flange_type_id,
            pressure_psi,
            flange_style_id
        ))

        return [row[0] for row in cursor.fetchall()]

    except Exception as error:
        print("Nominal Size Error:", error)
        return []

    finally:
        connection.close()



def get_flange_dimensions(
    flange_type_id,
    pressure_psi,
    flange_style_id,
    nominal_size
):

    connection = get_connection()

    if connection is None:
        return None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM dbo.flange_dimensions
            WHERE flange_type_id = ?
              AND pressure_psi = ?
              AND flange_style_id = ?
              AND nominal_size = ?
              AND is_active = 1
              AND is_verified = 1
        """, (
            flange_type_id,
            pressure_psi,
            flange_style_id,
            nominal_size
        ))

        row = cursor.fetchone()

        if row is None:
            return None

        columns = [column[0] for column in cursor.description]

        return dict(zip(columns, row))

    except Exception as error:
        print("Dimension Error:", error)
        return None

    finally:
        connection.close()
