import sqlite3
from pathlib import Path

db_path = Path(__file__).parent / "quickkart.db"

connection = sqlite3.connect(db_path)
cursor = connection.cursor()

try:
    cursor.execute("PRAGMA table_info(order_items)")
    columns = [row[1] for row in cursor.fetchall()]

    if "vendor_status" not in columns:
        cursor.execute("""
            ALTER TABLE order_items
            ADD COLUMN vendor_status VARCHAR(30)
            NOT NULL DEFAULT 'pending'
        """)
        print("Added vendor_status column.")
    else:
        print("vendor_status column already exists.")

    cursor.execute("""
        UPDATE order_items
        SET vendor_status = (
            SELECT orders.status
            FROM orders
            WHERE orders.id = order_items.order_id
        )
        WHERE vendor_status = 'pending'
    """)

    connection.commit()
    print("Vendor order status migration completed.")

except Exception:
    connection.rollback()
    raise

finally:
    connection.close()