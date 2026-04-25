import sqlite3

conn = sqlite3.connect("V3.db")
cursor = conn.cursor()

cursor.execute('''
    DELETE FROM USER_ENTRIES 
    WHERE NO = (SELECT MAX(NO) FROM USER_ENTRIES)
''')

conn.commit()
conn.close()