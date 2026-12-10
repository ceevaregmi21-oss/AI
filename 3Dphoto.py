
import cv2
import numpy as np
import onnxruntime as ort
import os

path = os.path.dirname(os.path.abspath(__file__))

# Load ONNX model
model = ort.InferenceSession(
    os.path.join(path, "depth.onnx")
)

# Open camera
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

if not cap.isOpened():
    print("Camera not found!")
    exit()

# Depth prediction function
def get_depth(frame):

    img = cv2.resize(frame, (252, 252))
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    img = img.astype(np.float32) / 255.0
    img = np.transpose(img, (2, 0, 1))
    img = img[None]

    depth = model.run(
        None,
        {model.get_inputs()[0].name: img}
    )[0][0]

    depth = np.squeeze(depth)

    depth = cv2.resize(
        depth,
        (frame.shape[1], frame.shape[0])
    )

    depth = cv2.normalize(
        depth, None, 0, 255, cv2.NORM_MINMAX
    )

    depth = depth.astype(np.uint8)

    return depth


print("Camera started. Press Q to quit or SPACE to save.")

# Main camera loop
while True:

    ret, frame = cap.read()

    if not ret:
        print("Cannot read camera frame!")
        break

    # Generate depth map
    depth = get_depth(frame)

    # Apply color map
    output = cv2.applyColorMap(
        depth, cv2.COLORMAP_INFERNO
    )

    # Display windows
    cv2.imshow("3D Photo - Camera", frame)
    cv2.imshow("Depth Map", output)

    key = cv2.waitKey(1) & 0xFF

    # Save image
    if key == 32:

        cv2.imwrite("3D_photo.png", frame)
        cv2.imwrite("3D_depth.png", output)

        print("Images saved successfully!")

    # Exit
    if key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
