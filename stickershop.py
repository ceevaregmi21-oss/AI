import cv2
import torch
import numpy as np
import matplotlib.pyplot as plt
from segment_anything import sam_model_registry, SamPredictor

image = cv2.cvtColor(cv2.imread("apple.jpg"), cv2.COLOR_BGR2RGB)

sam = sam_model_registry["vit_b"](checkpoint="sam_vit_b_01ec64.pth")
sam.to(device="cuda" if torch.cuda.is_available() else "cpu")

predictor = SamPredictor(sam)
predictor.set_image(image)

plt.imshow(image)
plt.title("Click the apple")
point = plt.ginput(1)[0]
plt.close()

points = np.array([[point[0], point[1]]])
labels = np.array([1])

masks, scores, _ = predictor.predict(
    point_coords=points,
    point_labels=labels,
    multimask_output=True
)

fig, axes = plt.subplots(1, 3, figsize=(15, 6))

for i, ax in enumerate(axes):
    ax.imshow(image)
    ax.imshow(masks[i], alpha=0.5, cmap="spring")
    ax.set_title(f"Guess {i + 1} | Score {scores[i]:.3f}")
    ax.axis("off")

plt.show()

choice = int(input("Choose the complete apple (1, 2, or 3): ")) - 1

mask = masks[choice].astype(np.uint8)
mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
mask = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 1.2)
mask = np.clip(mask * 255, 0, 255).astype(np.uint8)

rgba = np.dstack((image, mask))
ys, xs = np.where(mask > 5)

if len(xs):
    rgba = rgba[
        max(0, ys.min() - 5):min(rgba.shape[0], ys.max() + 6),
        max(0, xs.min() - 5):min(rgba.shape[1], xs.max() + 6)
    ]

cv2.imwrite("apple_sticker.png", cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA))
print("Saved apple_sticker.png")