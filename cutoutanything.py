import cv2
import numpy as np
import onnxruntime as ort
import os

path = os.path.dirname(os.path.abspath(__file__))

encoder = ort.InferenceSession(os.path.join(path, "vision_encoder_uint8.onnx"))
decoder = ort.InferenceSession(os.path.join(path, "prompt_encoder_mask_decoder_uint8.onnx"))

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

    
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

photo = mask = features = None
clicks = []

def select(event, x, y, flags, param):
    global mask
    if event == cv2.EVENT_LBUTTONDOWN and features is not None:
        clicks.append((x * 1024 / photo.shape[1], y * 1024 / photo.shape[0]))

        inputs = {
            "image_embeddings.0": features[0],
            "image_embeddings.1": features[1],
            "image_embeddings.2": features[2],
            "input_points": np.array(clicks, np.float32)[None, None],
            "input_labels": np.ones((1, 1, len(clicks)), np.int64),
            "input_boxes": np.zeros((1, 0, 4), np.float32)
        }

        result = decoder.run(None, inputs)
        mask = cv2.resize(np.squeeze(result[1]).reshape(-1, *np.squeeze(result[1]).shape[-2:])[0],
                          (photo.shape[1], photo.shape[0]))

cv2.namedWindow("Sticker Maker")
cv2.setMouseCallback("Sticker Maker", select)

while True:
    ok, frame = cap.read()
    if not ok:
        break

    view = cv2.flip(frame, 1) if photo is None else photo.copy()

    if photo is not None and mask is not None:
        view[mask > 0] = (0, 255, 255)

    cv2.imshow("Sticker Maker", view)
    key = cv2.waitKey(1) & 255

    if key == ord('q'):
        break

    elif key == 32:
        if photo is None:
            photo = cv2.flip(frame, 1)
            img = cv2.resize(photo, (1024, 1024))
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB) / 255
            img = (img - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
            features = encoder.run(None, {"pixel_values": img.astype(np.float32).transpose(2, 0, 1)[None]})
        else:
            photo = mask = features = None
            clicks.clear()

    elif key == ord('s') and mask is not None:
        sticker = np.dstack((photo, (mask > 0).astype(np.uint8) * 255))
        cv2.imwrite(os.path.join(path, "sticker.png"), sticker)
        print("Sticker saved!")

cap.release()
cv2.destroyAllWindows()