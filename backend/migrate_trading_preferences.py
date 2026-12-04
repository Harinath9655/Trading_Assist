
import sqlite3

DATABASE_PATH = "trading.db"

connection = sqlite3.connect(DATABASE_PATH)
cursor = connection.cursor()

cursor.execute("PRAGMA table_info(trading_preferences)")
columns = [column[1] for column in cursor.fetchall()]

if "preferred_sectors" not in columns:
    cursor.execute("""
        ALTER TABLE trading_preferences
        ADD COLUMN preferred_sectors TEXT
    """)
    connection.commit()
    print("SUCCESS: preferred_sectors column added.")
else:
    print("INFO: preferred_sectors column already exists.")

connection.close()
print("Database migration completed.")
