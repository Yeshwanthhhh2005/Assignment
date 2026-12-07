# fetches books from the open library api and saves them in a sqlite database

import requests
import sqlite3

url = "https://openlibrary.org/search.json"

def get_books():
    # ask the api for some books about python
    params = {"q": "python programming", "limit": 15}

    try:
        r = requests.get(url, params=params, timeout=10)
    except Exception as e:
        print("could not reach the api:", e)
        return []

    if r.status_code != 200:
        print("something went wrong, status code:", r.status_code)
        return []

    data = r.json()
    books = []

    for item in data["docs"]:
        title = item.get("title", "unknown")

        # author_name is a list so just take the first one
        if "author_name" in item:
            author = item["author_name"][0]
        else:
            author = "unknown"

        year = item.get("first_publish_year", 0)

        books.append((title, author, year))

    return books


def save_books(books):
    conn = sqlite3.connect("books.db")
    cur = conn.cursor()

    cur.execute("""CREATE TABLE IF NOT EXISTS books (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT,
                    author TEXT,
                    year INTEGER)""")

    # clear it first so we dont add the same books again every time we run it
    cur.execute("DELETE FROM books")

    for b in books:
        cur.execute("INSERT INTO books (title, author, year) VALUES (?, ?, ?)", b)

    conn.commit()
    conn.close()


def show_books():
    conn = sqlite3.connect("books.db")
    cur = conn.cursor()
    cur.execute("SELECT title, author, year FROM books")
    rows = cur.fetchall()

    print("")
    print("Books in the database:")
    print("-" * 60)

    for row in rows:
        print(row[0], "|", row[1], "|", row[2])

    print("-" * 60)
    print("total:", len(rows), "books")
    conn.close()


books = get_books()
print("got", len(books), "books from the api")
save_books(books)
show_books()
