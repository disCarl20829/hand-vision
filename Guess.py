from flask import Blueprint, render_template, Response, jsonify, request
import cv2
from cvzone.HandTrackingModule import HandDetector
from cvzone.ClassificationModule import Classifier
from camera_manager import camera_manager  # Shared camera
import random
import math
import numpy as np
import traceback

guess_bp = Blueprint("guess_bp", __name__)

detector = HandDetector(maxHands=1)
classifier = Classifier("Model/keras_model.h5", "Model/labels.txt")
labels = [chr(i) for i in range(ord('A'), ord('Z') + 1)]  # A-Z list

target_letter = random.choice(labels)  # Random target letter
current_letter = ""  # Stores detected letter
offset = 20  # To ensure bounding box around hand doesn't cut off

imgSize = 300  # The size the model expects

def generate_frames():
    """Generates camera frames for hand sign detection."""
    cap_guess = camera_manager.get_camera()  # Shared camera

    while cap_guess and cap_guess.isOpened():
        try:
            success, img = cap_guess.read()
            if not success:
                continue

            imgOutput = img.copy()
            hands, img = detector.findHands(img)

            if hands:
                x, y, w, h = hands[0]['bbox']
                cv2.rectangle(imgOutput, (x, y), (x + w, y + h), (255, 255, 255), 2)

                imgCrop = img[max(y - offset, 0): min(y + h + offset, img.shape[0]),
                              max(x - offset, 0): min(x + w + offset, img.shape[1])]

                if imgCrop.shape[0] > 20 and imgCrop.shape[1] > 20:  
                    # Resize and pad the cropped hand area for consistent input size
                    imgWhite = np.ones((imgSize, imgSize, 3), np.uint8) * 255  # Create a white canvas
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
                        global current_letter
                        current_letter = labels[index]

                        cv2.putText(imgOutput, current_letter, (x, y - 26),
                                    cv2.FONT_HERSHEY_COMPLEX, 1.7, (255, 255, 255), 2)

            # Encode frame to send over the response
            _, buffer = cv2.imencode('.jpg', imgOutput)
            frame = buffer.tobytes()

            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

        except Exception as e:
            print("❌ Error in generate_frames():", e)
            traceback.print_exc()

@guess_bp.route("/guess_video_feed")
def video_feed():
    return Response(generate_frames(), mimetype="multipart/x-mixed-replace; boundary=frame")

@guess_bp.route("/guess_release_camera", methods=["POST"])
def release_camera():
    camera_manager.release_camera()
    return "Camera Released", 200

@guess_bp.route("/get_guess_data")
def get_guess_data():
    """Returns the current letter and target letter."""
    global target_letter  
    return jsonify({"letter": current_letter, "target": target_letter})

@guess_bp.route("/reset_guess", methods=["POST"])
def reset_guess():
    """Manually changes the target letter."""
    global target_letter
    target_letter = random.choice(labels)
    return jsonify({"new_target": target_letter})

@guess_bp.route("/guess")
def guess_game():
    return render_template("Minigames/Guess.html")  # Ensure correct template path
