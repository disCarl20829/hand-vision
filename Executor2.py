from flask import Blueprint, Response, jsonify, request
import cv2
from cvzone.HandTrackingModule import HandDetector
from cvzone.ClassificationModule import Classifier
from camera_manager import camera_manager  # Import shared camera
import numpy as np
import math

executor_bp = Blueprint("executor", __name__)

detector = HandDetector(maxHands=1)
classifier = Classifier("Model/keras_model.h5", "Model/labels.txt")
offset = 20
imgSize = 300  # The image size the classifier expects
labels = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z']

detected_letters = []  # Store detected letters
hand_detected = False  # Global flag to track hand presence

def generate_frames():
    """ Generates frames for the main camera feed. """
    global hand_detected  # Use global variable
    cap_executor = camera_manager.get_camera()  # Use shared camera

    while cap_executor and cap_executor.isOpened():
        success, img = cap_executor.read()
        if not success:
            continue

        imgOutput = img.copy()
        hands, img = detector.findHands(img)

        if not hands:
            # No hands detected, reset flag but still send the frame to prevent freezing
            hand_detected = False
            _, buffer = cv2.imencode('.jpg', imgOutput)
            frame = buffer.tobytes()
            
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
            continue  # Skip processing if no hand

        hand_detected = True  # A hand is detected

        for hand in hands:
            x, y, w, h = hand['bbox']
            y_start, y_end = max(y - offset, 0), min(y + h + offset, img.shape[0])
            x_start, x_end = max(x - offset, 0), min(x + w + offset, img.shape[1])
            imgCrop = img[y_start:y_end, x_start:x_end]

            # Resize the cropped image to a fixed size (imgSize)
            imgWhite = np.ones((imgSize, imgSize, 3), np.uint8) * 255  # Create a white canvas
            aspectRatio = h / w  # Check aspect ratio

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

            # Now predict the letter using the resized and padded image
            prediction, index = classifier.getPrediction(imgWhite, draw=False)
            if 0 <= index < len(labels):
                detected_letter = labels[index]
                cv2.putText(imgOutput, detected_letter, (x, y - 26),
                            cv2.FONT_HERSHEY_COMPLEX, 1.7, (255, 255, 255), 2)

                detected_letters.append(detected_letter)  # Append letter only if a hand is detected

            # Draw bounding box
            cv2.rectangle(imgOutput, (x_start, y_start), (x_end, y_end), (255, 255, 255), 3)

        # Encode frame to send over the response
        _, buffer = cv2.imencode('.jpg', imgOutput)
        frame = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

def check_if_hand_present():
    return hand_detected  # Return True if a hand is detected, False otherwise

@executor_bp.route("/executor_video_feed")
def video_feed():
    return Response(generate_frames(), mimetype="multipart/x-mixed-replace; boundary=frame")

@executor_bp.route("/executor_release_camera", methods=["POST"])
def release_camera():
    camera_manager.release_camera()
    return "Camera Released", 200

@executor_bp.route("/get_detected_letters")
def get_detected_letters():
    global detected_letters
    return jsonify({
        "letters": detected_letters,
        "hand_detected": check_if_hand_present()  # Return whether a hand is detected
    })

@executor_bp.route("/clear_detected_letters", methods=["POST"])
def clear_detected_letters():
    detected_letters.clear()
    return "Letters Cleared", 200
