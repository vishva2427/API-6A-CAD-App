
from database.db_connection import get_connection


# ==========================================
# API 6A TYPE 6B - 3000 PSI
# PDF Page: 3
# Catalogue Page: 69
# Unit: mm
# ==========================================

TYPE_ID = 1
PRESSURE = 3000

BLIND_RTJ_ID = 1
WELDING_NECK_RTJ_ID = 2

SOURCE = "API_6A_FLANGES_CATALOGUE"
PDF_PAGE = 3
CATALOGUE_PAGE = 69


# Size, B, OD, C, K, P, E, T, Q,
# X, BC, N, H, LN, HL, JL, Ring

FLANGE_DATA = [

    ("2 1/16", 53.2, 215, 3, 124, 95.25, 7.9,
     46.1, 38.1, 104.8, 165.1, 8, 26, 109.6, 60.3, 50.0, 24),

    ("2 9/16", 65.9, 245, 3, 137, 107.95, 7.9,
     49.3, 41.3, 123.8, 190.5, 8, 29, 112.7, 73.0, 59.7, 27),

    ("3 1/8", 81.8, 240, 3, 156, 123.83, 7.9,
     46.1, 38.1, 127.0, 190.5, 8, 26, 109.5, 88.9, 74.4, 31),

    ("4 1/16", 108.7, 290, 3, 181, 149.23, 7.9,
     52.4, 44.4, 158.8, 235.0, 8, 32, 122.2, 114.3, 98.0, 37),

    ("5 1/8", 131.0, 350, 3, 216, 180.98, 7.9,
     58.8, 50.8, 190.5, 279.4, 8, 35, 134.9, 141.3, 122.9, 41),

    ("7 1/16", 181.8, 380, 6, 241, 211.15, 7.9,
     63.5, 55.6, 235.0, 317.5, 12, 32, 147.6, 168.3, 147.1, 45),

    ("9", 229.4, 470, 6, 308, 269.88, 7.9,
     71.5, 63.5, 298.5, 393.7, 12, 39, 169.9, 219.1, 189.7, 49),

    ("11", 280.2, 545, 6, 362, 323.85, 7.9,
     77.8, 69.9, 368.3, 469.9, 16, 39, 192.1, 273.0, 237.2, 53),

    ("13 5/8", 346.9, 610, 6, 419, 381.00, 7.9,
     87.4, 79.4, 419.1, 533.4, 20, 39, None, None, None, 57),

    ("16 3/4", 426.2, 705, 6, 524, 469.90, 11.2,
     100.1, 88.9, 508.0, 616.0, 20, 45, None, None, None, 66),

    ("20 3/4", 527.8, 855, 6, 648, 584.20, 12.7,
     120.7, 108.0, 622.3, 749.3, 20, 54, None, None, None, 74)

]


def import_type6b_3000():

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

                # Blind RTJ does not use welding-neck dimensions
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

                    print(
                        f"SKIPPED: {size}, Style {style_id}"
                    )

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

                print(
                    f"INSERTED: {size}, Style {style_id}"
                )

        connection.commit()

        print("\n===== 3000 PSI IMPORT COMPLETED =====")
        print("Inserted:", inserted)
        print("Skipped:", skipped)

    except Exception as error:

        connection.rollback()

        print("\nIMPORT ERROR:", error)
        print("All changes rolled back.")

    finally:
        connection.close()


if __name__ == "__main__":
    import_type6b_3000()
