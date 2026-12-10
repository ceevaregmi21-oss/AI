
positive_words = ["good", "great", "delicious", "excellent", "friendly", "tasty", "clean", "nice"]
negative_words = ["bad", "poor", "cold", "tasteless", "rude", "slow", "bland"]

comments = [
    ("The food was delicious and service was great", "HAPPY"),
    ("The food was cold and tasteless", "UNHAPPY"),
    ("The meal was okay", "OK"),
    ("The service was not good", "UNHAPPY"),
    ("The staff was not rude", "HAPPY"),
    ("The food was bland", "UNHAPPY"),
    ("The canteen was clean", "HAPPY"),
    ("The portion was tiny", "UNHAPPY")
]

def analyze_comment(comment):
    words = comment.lower().split()
    score = 0
    flip = False

    for word in words:
        word = word.strip(".,!?")

        if word == "not":
            flip = True
            continue

        points = 0

        if word in positive_words:
            points = 1
        elif word in negative_words:
            points = -1

        if flip:
            points = -points
            flip = False

        score += points

    if score > 0:
        return "HAPPY"
    elif score < 0:
        return "UNHAPPY"
    else:
        return "OK"

mistakes = 0

for comment, actual in comments:
    predicted = analyze_comment(comment)

    print("Comment:", comment)
    print("Actual:", actual)
    print("Predicted:", predicted)

    if predicted != actual:
        mistakes += 1
        print("Result: WRONG")
    else:
        print("Result: CORRECT")

    print("-" * 40)

print("Total Comments:", len(comments))
print("Total Mistakes:", mistakes)
