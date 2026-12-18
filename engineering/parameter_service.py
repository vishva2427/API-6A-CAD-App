
from database.db_connection import get_connection


# =====================================================
# 1. GET FLANGE TYPES
# =====================================================

def get_flange_types():

    connection = get_connection()

    if connection is None:
        return []

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT flange_type_code
            FROM dbo.flange_type_master
            WHERE is_active = 1
            ORDER BY flange_type_code
        """)

        records = cursor.fetchall()

        return [row[0] for row in records]

    except Exception as error:
        print("Flange Type Error:", error)
        return []

    finally:
        connection.close()


# =====================================================
# 2. GET PRESSURE RATINGS
# =====================================================

def get_pressure_ratings():

    connection = get_connection()

    if connection is None:
        return []

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT pressure_psi
            FROM dbo.pressure_master
            WHERE is_active = 1
            ORDER BY pressure_psi
        """)

        records = cursor.fetchall()

        return [row[0] for row in records]

    except Exception as error:
        print("Pressure Rating Error:", error)
        return []

    finally:
        connection.close()


# =====================================================
# 3. GET FLANGE STYLES
# =====================================================

def get_flange_styles():

    connection = get_connection()

    if connection is None:
        return []

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                flange_style_code,
                description
            FROM dbo.flange_style_master
            WHERE is_active = 1
            ORDER BY flange_style_id
        """)

        records = cursor.fetchall()

        return [
            {
                "code": row[0],
                "description": row[1]
            }
            for row in records
        ]

    except Exception as error:
        print("Flange Style Error:", error)
        return []

    finally:
        connection.close()


# =====================================================
# 4. GET AVAILABLE NOMINAL SIZES
# =====================================================

def get_available_sizes(
    flange_type,
    pressure_psi,
    flange_style
):

    connection = get_connection()

    if connection is None:
        return []

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT DISTINCT
                d.nominal_size

            FROM dbo.flange_dimensions d

            INNER JOIN dbo.flange_type_master ft
                ON d.flange_type_id = ft.flange_type_id

            INNER JOIN dbo.flange_style_master fs
                ON d.flange_style_id = fs.flange_style_id

            WHERE ft.flange_type_code = ?
              AND d.pressure_psi = ?
              AND fs.flange_style_code = ?
              AND d.is_active = 1
              AND d.is_verified = 1

            ORDER BY d.nominal_size
        """, (
            flange_type,
            pressure_psi,
            flange_style
        ))

        records = cursor.fetchall()

        return [row[0] for row in records]

    except Exception as error:
        print("Nominal Size Error:", error)
        return []

    finally:
        connection.close()


# =====================================================
# 5. GET SELECTED FLANGE DIMENSIONS
# =====================================================

def get_flange_dimensions(
    flange_type,
    pressure_psi,
    flange_style,
    nominal_size
):

    connection = get_connection()

    if connection is None:
        return None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT d.*

            FROM dbo.flange_dimensions d

            INNER JOIN dbo.flange_type_master ft
                ON d.flange_type_id = ft.flange_type_id

            INNER JOIN dbo.flange_style_master fs
                ON d.flange_style_id = fs.flange_style_id

            WHERE ft.flange_type_code = ?
              AND d.pressure_psi = ?
              AND fs.flange_style_code = ?
              AND d.nominal_size = ?
              AND d.is_active = 1
              AND d.is_verified = 1
        """, (
            flange_type,
            pressure_psi,
            flange_style,
            nominal_size
        ))

        record = cursor.fetchone()

        if record is None:
            return None

        # Get SQL column names
        columns = [
            column[0]
            for column in cursor.description
        ]

        # Convert SQL record into dictionary
        dimensions = dict(zip(columns, record))

        # Standard dimension mapping
        dimensions["bore_diameter"] = dimensions.get("B")
        dimensions["outer_diameter"] = dimensions.get("OD")
        dimensions["bolt_circle"] = dimensions.get("BC")
        dimensions["bolt_hole_count"] = dimensions.get("N")
        dimensions["thickness"] = dimensions.get("T")

# Bolt hole diameter from SQL column H
        dimensions["bolt_hole_diameter"] = dimensions.get("H")
        dimensions["chamfer_c"] = dimensions.get("C")

        return dimensions

    except Exception as error:
        print("Dimension Lookup Error:", error)
        return None

    finally:
        connection.close()


# =====================================================
# 6. GET AVAILABLE PRESSURE RATINGS
# =====================================================

def get_available_pressures(
    flange_type,
    flange_style
):

    connection = get_connection()

    if connection is None:
        return []

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT DISTINCT
                d.pressure_psi

            FROM dbo.flange_dimensions d

            INNER JOIN dbo.flange_type_master ft
                ON d.flange_type_id = ft.flange_type_id

            INNER JOIN dbo.flange_style_master fs
                ON d.flange_style_id = fs.flange_style_id

            WHERE ft.flange_type_code = ?
              AND fs.flange_style_code = ?
              AND d.is_active = 1
              AND d.is_verified = 1

            ORDER BY d.pressure_psi
        """, (
            flange_type,
            flange_style
        ))

        records = cursor.fetchall()

        return [row[0] for row in records]

    except Exception as error:
        print("Available Pressure Error:", error)
        return []

    finally:
        connection.close()
