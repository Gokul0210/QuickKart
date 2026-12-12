
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "quickkart.db"

connection = sqlite3.connect(DB_PATH)

try:
    cursor = connection.cursor()

    cursor.execute("PRAGMA table_info(users)")
    columns = [column[1] for column in cursor.fetchall()]

    if "vendor_status" not in columns:
        cursor.execute("""
            ALTER TABLE users
            ADD COLUMN vendor_status VARCHAR(20)
            NOT NULL DEFAULT 'not_applicable'
        """)
        print("vendor_status column added successfully.")
    else:
        print("vendor_status column already exists.")

    # Keep existing vendor accounts working.
    cursor.execute("""
        UPDATE users
        SET vendor_status = 'approved'
        WHERE role = 'vendor'
    """)

    connection.commit()

    cursor.execute("""
        SELECT id, name, email, role, vendor_status
        FROM users
    """)

    print("\nCurrent user statuses:")
    for user in cursor.fetchall():
        print(user)

except Exception:
    connection.rollback()
    raise

finally:
    connection.close()
