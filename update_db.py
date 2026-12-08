import sqlite3

conn = sqlite3.connect("electrician.db")

conn.execute("""
    ALTER TABLE service_jobs
    ADD COLUMN appointment_date DATETIME
""")

conn.commit()
conn.close()

print("Database updated successfully")