

import cv2
import numpy as np
import onnxruntime as ort
import os
import time


path = os.path.dirname(os.path.abspath(__file__))
model = ort.InferenceSession(path + "/modnet.onnx")
name = model.get_inputs()[0].name


def remove_bg(frame):
    h, w = frame.shape[:2]
    img = cv2.resize(frame, (256, 256))
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img = (img.astype(np.float32) / 127.5 - 1).transpose(2, 0, 1)[None]


    mask = model.run(None, {name: img})[0][0, 0]
    mask = cv2.resize(mask, (w, h))
    mask = (mask > 0.35).astype(np.uint8)


    n, labels, stats, _ = cv2.connectedComponentsWithStats(mask)
    if n > 1:
        mask = (labels == (1 + np.argmax(stats[1:, 4]))).astype(np.uint8)


    mask = cv2.GaussianBlur(mask, (9, 9), 0)
    return mask[:, :, None]


def add_person(bg, person, mask):
    return (person * mask + bg * (1 - mask)).astype(np.uint8)


video = cv2.VideoCapture(0, cv2.CAP_DSHOW)

    # Set webcam resolution
video.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
video.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
clones = []
freeze = 0
while True:
    ok, frame = video.read()
    if not ok:
        break


    frame = cv2.flip(frame, 1)
    mask = remove_bg(frame)


    if freeze and time.time() >= freeze:
        clones.append((frame.copy(), mask.copy()))
        freeze = 0


    view = frame.copy()


    for person, m in clones:
        view = add_person(view, person, m)


    view = add_person(view, frame, mask)


    cv2.putText(view, f"Clones: {len(clones)} | SPACE: Add | U: Undo | C: Clear | S: Save | Q: Quit",
                (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,255), 2)


    if freeze:
        cv2.putText(view, str(int(freeze-time.time())+1),
                    (300, 250), cv2.FONT_HERSHEY_SIMPLEX, 4, (255,255,255), 8)


    cv2.imshow("Clone Me", view)
    key = cv2.waitKey(5) & 255


    if key == ord('q') or key == 27:
        break
    elif key == 32 and not freeze:
        freeze = time.time() + 3
    elif key == ord('u') and clones:
        clones.pop()
    elif key == ord('c'):
        clones.clear()
    elif key == ord('s') and len(clones) >= 2:
        photo = frame.copy()
        for person, m in clones:
            photo = add_person(photo, person, m)
        cv2.imwrite(path + "/clone_photo.jpg", photo)
        print("Photo saved!")
video.release()
cv2.destroyAllWindows

