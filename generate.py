import sqlite3

DB_PATH = "V3.db"  # change this if your db is in a different location

conn = sqlite3.connect(DB_PATH)
curr = conn.cursor()

curr.execute("SELECT COUNT(*) FROM USER_ENTRIES WHERE USER_RATING IS NOT NULL")
count = curr.fetchone()[0]

curr.execute("UPDATE USER_ENTRIES SET USER_RATING = NULL WHERE USER_RATING IS NOT NULL")

conn.commit()
conn.close()

print(f"Done! Cleared ratings for {count} entries.")