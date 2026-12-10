
labels = ["Cat", "Dog", "Bird", "Car", "Person"]

guesses = [
    [0.90, 0.05, 0.02, 0.01, 0.02],
    [0.10, 0.75, 0.05, 0.05, 0.05],
    [0.15, 0.10, 0.65, 0.05, 0.05],
    [0.05, 0.10, 0.05, 0.70, 0.10],
    [0.20, 0.15, 0.10, 0.05, 0.50],
    [0.35, 0.30, 0.10, 0.10, 0.15]
]

def detect_objects(guesses, threshold):

    print("\nConfidence Threshold:", threshold)
    print("-" * 45)

    for i, scores in enumerate(guesses):

        best_index = scores.index(max(scores))
        best_name = labels[best_index]
        confidence = scores[best_index]

        if confidence >= threshold:
            print(
                f"Guess {i+1}: {best_name} "
                f"({confidence * 100:.0f}%) - Accepted"
            )
        else:
            print(
                f"Guess {i+1}: {best_name} "
                f"({confidence * 100:.0f}%) - Rejected"
            )

detect_objects(guesses, 0.30)
detect_objects(guesses, 0.60)
detect_objects(guesses, 0.80)
