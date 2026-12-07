# AccuKnox Assignments

G Yeshwanth Kumar Reddy

Responses to the three assignments for the AI Security Engineer role.

Everything is in this repo. There is also a single PDF of all three if that is
easier to read in one go: [Yeshwanth Kumar Reddy.pdf](./Yeshwanth%20Kumar%20Reddy.pdf)

## Assignment 1

Three python scripts and two links. Full write up in
[assignment-1/README.md](./assignment-1/README.md).

| Task | File |
|---|---|
| 1. API data retrieval and storage | [books_api.py](./assignment-1/books_api.py) |
| 2. Data processing and visualization | [student_scores.py](./assignment-1/student_scores.py) |
| 3. CSV data import to a database | [csv_to_db.py](./assignment-1/csv_to_db.py) |
| 4. Most complex python code | [NoInternet_DocQA_Agent](https://github.com/Yeshwanthhhh2005/NoInternet_DocQA_Agent) |
| 5. Most complex database code | [Whatsapp](https://github.com/Yeshwanthhhh2005/Whatsapp) |

To run them:

```
cd assignment-1
pip install -r requirements.txt
python books_api.py
python student_scores.py
python csv_to_db.py
```

Task 2 produces this chart:

![Student test scores](assignment-1/scores_chart.png)

## Assignment 2

[assignment-2/answers.md](./assignment-2/answers.md)

Self rating, the key architectural components of an LLM based chatbot, and an
explanation of vector databases with the choice I made for my own platform and
why.

## Assignment 3

[assignment-3/answers.md](./assignment-3/answers.md)

BotPlexus, a multi tenant RAG chatbot platform I built and run, and the three
things about it that were genuinely hard. Live at
[botplexus.com](https://botplexus.com).

## Notes

The `.db` files are not committed because the scripts create them on each run.
