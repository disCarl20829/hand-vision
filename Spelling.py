from flask import Blueprint, Response, jsonify
import cv2
from cvzone.HandTrackingModule import HandDetector
from cvzone.ClassificationModule import Classifier
from camera_manager import camera_manager  # Import shared camera
import math
import numpy as np

spelling_bp = Blueprint("spelling", __name__)

detector = HandDetector(maxHands=1)
classifier = Classifier("Model/keras_model.h5", "Model/labels.txt")
labels = [chr(i) for i in range(ord('A'), ord('Z') + 1)]  # A-Z list

offset = 20
current_letter = ""  # Store detected letter globally
imgSize = 300  # The size the model expects

def generate_frames():
    """Generates frames for the spelling game."""
    global current_letter
    cap_spelling = camera_manager.get_camera()  # Use shared camera

    while cap_spelling and cap_spelling.isOpened():
        success, img = cap_spelling.read()
        if not success:
            continue

        imgOutput = img.copy()
        hands, img = detector.findHands(img)

        if hands:
            x, y, w, h = hands[0]['bbox']
            y_start, y_end = max(y - offset, 0), min(y + h + offset, img.shape[0])
            x_start, x_end = max(x - offset, 0), min(x + w + offset, img.shape[1])
            imgCrop = img[y_start:y_end, x_start:x_end]

            # Draw white bounding box around hand
            cv2.rectangle(imgOutput, (x_start, y_start), (x_end, y_end), (255, 255, 255), 3)

            if imgCrop.shape[0] > 0 and imgCrop.shape[1] > 0:
                # Resize and pad image to match model input size
                imgWhite = np.ones((imgSize, imgSize, 3), np.uint8) * 255  # White canvas

                aspectRatio = h / w
                if aspectRatio > 1:  # Portrait-like image
                    k = imgSize / h
                    wCal = math.ceil(k * w)
                    imgResize = cv2.resize(imgCrop, (wCal, imgSize))
                    wGap = math.ceil((imgSize - wCal) / 2)
                    imgWhite[:, wGap:wCal + wGap] = imgResize
                else:  # Landscape-like image
                    k = imgSize / w
                    hCal = math.ceil(k * h)
                    imgResize = cv2.resize(imgCrop, (imgSize, hCal))
                    hGap = math.ceil((imgSize - hCal) / 2)
                    imgWhite[hGap:hCal + hGap, :] = imgResize

                # Predict the letter from the resized and padded image
                prediction, index = classifier.getPrediction(imgWhite, draw=False)
                if 0 <= index < len(labels):
                    current_letter = labels[index]  # Store detected letter

                    cv2.putText(imgOutput, current_letter, (x, y - 26),
                                cv2.FONT_HERSHEY_COMPLEX, 1.7, (255, 255, 255), 2)

        # Encode frame to send over the response
        _, buffer = cv2.imencode('.jpg', imgOutput)
        frame = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

@spelling_bp.route("/spelling_video_feed")
def video_feed():
    return Response(generate_frames(), mimetype="multipart/x-mixed-replace; boundary=frame")

@spelling_bp.route("/spelling_release_camera", methods=["POST"])
def release_camera():
    camera_manager.release_camera()
    return "Camera Released", 200

@spelling_bp.route("/get_letter")
def get_letter():
    """Send detected letter to the frontend."""
    global current_letter
    return jsonify({"letter": current_letter})  # Send detected letter

@spelling_bp.route("/close_camera")
def close_camera():
    print("📷 Camera closing...")  # Check if this prints
    return jsonify({"message": "Camera closed"})
