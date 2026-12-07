# reads user info from a csv file and puts it into a sqlite database

import csv
import sqlite3
import os

csv_file = "users.csv"
db_file = "users.db"

# check the file is actually there first
if not os.path.exists(csv_file):
    print("cannot find", csv_file)
    exit()

conn = sqlite3.connect(db_file)
cur = conn.cursor()

cur.execute("""CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                email TEXT UNIQUE)""")

f = open(csv_file, "r")
reader = csv.DictReader(f)   # DictReader deals with the header row for us

added = 0
skipped = 0

for row in reader:
    name = row["name"].strip()
    email = row["email"].strip()

    # skip rows that are missing something
    if name == "" or email == "":
        print("skipping a row because it is empty")
        skipped = skipped + 1
        continue

    try:
        cur.execute("INSERT INTO users (name, email) VALUES (?, ?)", (name, email))
        added = added + 1
    except sqlite3.IntegrityError:
        # this happens when the email is already in the table
        print("skipping", email, "- already in the database")
        skipped = skipped + 1

f.close()
conn.commit()

print("")
print("added", added, "users")
print("skipped", skipped, "rows")

# read it back to check it worked
print("")
print("What is in the database now:")
print("-" * 50)
cur.execute("SELECT id, name, email FROM users")
for row in cur.fetchall():
    print(row[0], row[1], "-", row[2])
print("-" * 50)

conn.close()
