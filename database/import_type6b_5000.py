
from database.db_connection import get_connection


# ==========================================
# API 6A TYPE 6B - 5000 PSI
# Catalogue Page: 70
# PDF Page: 4
# Unit: mm
# ==========================================

TYPE_ID = 1
PRESSURE = 5000

BLIND_RTJ_ID = 1
WELDING_NECK_RTJ_ID = 2

SOURCE = "API_6A_FLANGES_CATALOGUE"
PDF_PAGE = 4
CATALOGUE_PAGE = 70


# Size, B, OD, C, K, P, E, T, Q,
# X, BC, N, H, LN, HL, JL, Ring

FLANGE_DATA = [

    ("2 1/16", 53.2, 215, 3, 124, 95.25, 7.9,
     46.1, 38.1, 104.8, 165.1, 8, 26, 109.5, 60.3, 43.7, 24),

    ("2 9/16", 65.9, 245, 3, 137, 107.95, 7.9,
     49.3, 41.3, 123.8, 190.5, 8, 29, 112.7, 73.0, 54.9, 27),

    ("3 1/8", 81.8, 265, 3, 168, 136.53, 7.9,
     55.6, 47.7, 133.3, 202.2, 8, 32, 125.4, 88.9, 67.5, 35),

    ("4 1/16", 108.7, 310, 3, 194, 161.93, 7.9,
     62.0, 54.0, 161.9, 241.3, 8, 35, 131.8, 114.3, 88.1, 39),

    ("5 1/8", 131.0, 375, 3, 229, 193.68, 7.9,
     81.0, 73.1, 196.8, 292.1, 8, 42, 163.5, 141.3, 110.3, 44),

    ("7 1/16", 181.8, 395, 6, 248, 211.15, 9.7,
     92.1, 82.6, 228.6, 317.5, 12, 39, 181.0, 168.3, 132.6, 46),

    ("9", 229.4, 485, 6, 318, 269.88, 11.2,
     103.2, 92.1, 291.9, 393.7, 12, 45, 223.8, 219.1, 173.8, 50),

    ("11", 280.2, 585, 6, 371, 323.85, 11.2,
     119.1, 108.0, 368.3, 482.6, 12, 51, 265.1, 273.1, 216.7, 54)

]


def import_type6b_5000():

    connection = get_connection()

    if connection is None:
        print("Database connection failed!")
        return

    inserted = 0
    skipped = 0

    try:

        cursor = connection.cursor()

        for row in FLANGE_DATA:

            (
                size, B, OD, C, K, P, E, T, Q,
                X, BC, N, H, LN, HL, JL, ring_number
            ) = row

            for style_id in [BLIND_RTJ_ID, WELDING_NECK_RTJ_ID]:

                # Blind RTJ does not use hub dimensions
                if style_id == BLIND_RTJ_ID:

                    style_X = None
                    style_LN = None
                    style_HL = None
                    style_JL = None

                else:

                    style_X = X
                    style_LN = LN
                    style_HL = HL
                    style_JL = JL

                cursor.execute("""
                    SELECT COUNT(*)
                    FROM dbo.flange_dimensions
                    WHERE flange_type_id = ?
                      AND pressure_psi = ?
                      AND flange_style_id = ?
                      AND nominal_size = ?
                """, (
                    TYPE_ID,
                    PRESSURE,
                    style_id,
                    size
                ))

                exists = cursor.fetchone()[0]

                if exists > 0:

                    print(f"SKIPPED: {size}, Style {style_id}")
                    skipped += 1
                    continue

                cursor.execute("""
                    INSERT INTO dbo.flange_dimensions
                    (
                        flange_type_id,
                        pressure_psi,
                        flange_style_id,
                        nominal_size,
                        B, OD, C, K, P, E, T, Q,
                        X, BC, N, H, LN, HL, JL,
                        ring_number,
                        dimension_unit,
                        source_document,
                        pdf_page_no,
                        catalogue_page_no,
                        is_verified,
                        is_active
                    )
                    VALUES
                    (
                        ?, ?, ?, ?,
                        ?, ?, ?, ?, ?, ?, ?, ?,
                        ?, ?, ?, ?, ?, ?, ?,
                        ?, ?, ?, ?, ?, ?, ?
                    )
                """, (
                    TYPE_ID,
                    PRESSURE,
                    style_id,
                    size,
                    B, OD, C, K, P, E, T, Q,
                    style_X, BC, N, H,
                    style_LN, style_HL, style_JL,
                    ring_number,
                    "mm",
                    SOURCE,
                    PDF_PAGE,
                    CATALOGUE_PAGE,
                    False,
                    True
                ))

                inserted += 1

                print(f"INSERTED: {size}, Style {style_id}")

        connection.commit()

        print("\n===== 5000 PSI IMPORT COMPLETED =====")
        print("Inserted:", inserted)
        print("Skipped:", skipped)

    except Exception as error:

        connection.rollback()

        print("\nIMPORT ERROR:", error)
        print("All changes rolled back.")

    finally:
        connection.close()


if __name__ == "__main__":
    import_type6b_5000()
