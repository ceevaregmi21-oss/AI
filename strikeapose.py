import os
import random
import time
import cv2
import numpy as np
import onnxruntime

path = os.path.dirname(os.path.abspath(__file__))
model = onnxruntime.InferenceSession(path + "/movenet.onnx")
poses = ["One Hand", "Two Hands", "Namaste"]
order = random.sample(poses, 3)
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)  
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
score = 0
turn = 0
held = None

while True:
  ret, frame = cap.read()
  if not ret:
    break

  frame = cv2.flip(frame, 1)
  h, w = frame.shape[:2]
  size = max(h, w)
  img = cv2.copyMakeBorder(
      frame, 0, size - h, 0, size - w, cv2.BORDER_CONSTANT
  )
  img = cv2.resize(img, (192, 192))
  img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
  img = img.astype(np.int32)[None]
  p = model.run(None, {"input": img})[0][0, 0]

  # Wrist positions
  lw = p[9]
  rw = p[10]
  left = lw[2] > 0.2
  right = rw[2] > 0.2
  match = False

  if turn < 3:
    pose = order[turn]
    if pose == "One Hand":
      match = left or right
    elif pose == "Two Hands":
      match = left and right
    elif pose == "Namaste":
      distance = np.linalg.norm(lw[:2] - rw[:2])
      match = left and right and distance < 0.15

    if match:
      if held is None:
        held = time.time()
      elif time.time() - held > 1:
        score += 1
        turn += 1
        held = None
    else:
      held = None

    cv2.putText(
        frame, "Show: " + pose, (20, 50), 0, 1, (0, 255, 255), 2
    )
    cv2.putText(
        frame,
        "Score: " + str(score) + "/3",
        (20, 100),
        0,
        0.8,
        (255, 255, 255),
        2,
    )
    cv2.putText(
        frame,
        "Left: " + str(left) + " Right: " + str(right),
        (20, 150),
        0,
        0.6,
        (0, 255, 0),
        2,
    )
  else:
    cv2.putText(
        frame, "Game Over! Press R", (20, 100), 0, 1, (0, 255, 0), 2
    )

  cv2.imshow("Hand Game", frame)
  key = cv2.waitKey(1) & 255
  if key == ord("q"):
    break
  if key == ord("r"):
    order = random.sample(poses, 3)
    score = turn = 0
    held = None

cap.release()
cv2.destroyAllWindows()