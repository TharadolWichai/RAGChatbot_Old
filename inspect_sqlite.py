import sqlite3

# Connect to the SQLite database
conn = sqlite3.connect('embeddings/chroma.sqlite3')
cursor = conn.cursor()

# Query to list all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()

# Print all table names
for table in tables:
    print(table)

# Close the connection
conn.close()