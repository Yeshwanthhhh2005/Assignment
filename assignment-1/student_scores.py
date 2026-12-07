# gets student test scores from an api, works out the average and draws a bar chart

import requests
import matplotlib.pyplot as plt

# the scores are kept in scores.json in this repo and fetched over http
api_url = "https://raw.githubusercontent.com/Yeshwanthhhh2005/assignment/main/assignment-1/scores.json"

# backup data in case the api is down, so the chart still works
backup = [
    {"name": "Aarav", "score": 78},
    {"name": "Diya", "score": 92},
    {"name": "Rohan", "score": 65},
    {"name": "Ishita", "score": 88},
    {"name": "Kabir", "score": 54},
    {"name": "Meera", "score": 73},
    {"name": "Arjun", "score": 95},
    {"name": "Sara", "score": 81},
]


def get_data():
    try:
        r = requests.get(api_url, timeout=5)
        if r.status_code == 200:
            print("got the data from the api")
            return r.json()
        else:
            print("api gave status", r.status_code, "- using backup data")
            return backup
    except:
        print("could not reach the api - using backup data")
        return backup


students = get_data()

# split it into two lists, one for names and one for scores
names = []
scores = []
for s in students:
    names.append(s["name"])
    scores.append(s["score"])

# work out the average
average = sum(scores) / len(scores)

print("")
print("Student scores:")
for i in range(len(names)):
    print(names[i], "->", scores[i])

print("")
print("number of students:", len(scores))
print("highest score:", max(scores))
print("lowest score:", min(scores))
print("average score:", round(average, 2))

# now the bar chart
plt.figure(figsize=(9, 5))
plt.bar(names, scores, color="skyblue", edgecolor="black")

# a red line showing where the average is
plt.axhline(y=average, color="red", linestyle="--", label="average = " + str(round(average, 2)))

plt.title("Student Test Scores")
plt.xlabel("Student")
plt.ylabel("Score")
plt.ylim(0, 100)
plt.legend()

# write the score on top of each bar
for i in range(len(scores)):
    plt.text(i, scores[i] + 1, str(scores[i]), ha="center")

plt.savefig("scores_chart.png")
print("")
print("chart saved as scores_chart.png")
plt.show()
