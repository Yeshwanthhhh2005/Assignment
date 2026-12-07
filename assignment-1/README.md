# Assignment 1

Five tasks. The first three are code, the last two are links to things I built before.

## Setup

```
pip install -r requirements.txt
```

Needs python 3.

## 1. API data retrieval and storage

`books_api.py`

Fetches books from the Open Library API (no API key needed), saves the title,
author and publication year into a sqlite database called `books.db`, then reads
them back out and prints them.

```
python books_api.py
```

The table gets cleared at the start of each run so the same books don't get
added twice. Some books on Open Library have no author or no year listed, those
come out as "unknown" and 0 instead of crashing.

## 2. Data processing and visualization

`student_scores.py`

Fetches student test scores from an API, calculates the average, and draws a bar
chart. The chart is saved as `scores_chart.png` with a red dashed line showing
the average.

```
python student_scores.py
```

![Student test scores](scores_chart.png)

The scores are fetched from `scores.json` in this repo, over the github raw url.
That url only resolves once this repo is pushed and public, so if you are running
it before then, the script falls back to data stored inside the file and still
draws the chart. Either way it runs.

## 3. CSV data import to a database

`csv_to_db.py`

Reads `users.csv` (name and email) and inserts each row into a sqlite database
called `users.db`, then prints the table contents.

```
python csv_to_db.py
```

The email column is UNIQUE, so running it a second time skips users that are
already there instead of duplicating them. Empty rows are skipped too.

## 4. Most complex python code I have written

https://github.com/Yeshwanthhhh2005/NoInternet_DocQA_Agent

An offline document QA agent. It answers questions about your PDF, DOCX and TXT
files using only those files and your own CPU, with no internet and no API keys.
Retrieval is hybrid (FAISS for dense vectors plus BM25 for keywords) and there
are three separate layers that make it refuse to answer when the documents do
not contain the answer. 101 tests, strict mypy, and the evaluation numbers are
measured rather than claimed.

## 5. Most complex database code I have written

https://github.com/Yeshwanthhhh2005/Whatsapp

A WhatsApp Web style messenger with a FastAPI backend. The database side uses
SQLAlchemy models split across users, conversations and messages, Postgres in
production with Alembic migrations, and SQLite as a zero setup fallback. It uses
keyset pagination for loading message history rather than OFFSET, which is the
part I would point at first. 49 backend tests cover pagination and read receipts.

## Notes

The `.db` files and the chart are not committed because the scripts generate
them when you run them.
