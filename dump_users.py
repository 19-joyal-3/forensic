import sqlite3
import os

db_path = 'shield_master_v24.db'
if not os.path.exists(db_path):
    print("DB NOT FOUND")
else:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT username, password FROM user")
    rows = cursor.fetchall()
    print("USERS IN DB:")
    for row in rows:
        print(f"Username: {row[0]}")
        print(f"Hash: {row[1]}")
    conn.close()
