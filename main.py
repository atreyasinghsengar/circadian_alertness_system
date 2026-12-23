from flask import Flask, jsonify, render_template, request, send_from_directory
import cv2
import numpy as np
from pathlib import Path

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024  # 2 MB per frame

# OpenCV ships these Haar cascade XML files with the Python package.
CASCADE_DIR = Path(cv2.data.haarcascades)
FACE_CASCADE = cv2.CascadeClassifier(str(CASCADE_DIR / "haarcascade_frontalface_default.xml"))
EYE_CASCADE = cv2.CascadeClassifier(str(CASCADE_DIR / "haarcascade_eye_tree_eyeglasses.xml"))

if FACE_CASCADE.empty():
    raise RuntimeError("Could not load OpenCV face cascade.")
if EYE_CASCADE.empty():
    raise RuntimeError("Could not load OpenCV eye cascade.")


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/alarm.mp3")
def alarm():
    # Keep the original 1.mp3 in the repository root.
    return send_from_directory(app.root_path, "1.mp3", mimetype="audio/mpeg")


@app.post("/api/detect")
def detect():
    uploaded = request.files.get("frame")
    if uploaded is None:
        return jsonify(error="Missing frame upload."), 400

    raw = uploaded.read()
    if not raw:
        return jsonify(error="Empty frame upload."), 400

    encoded = np.frombuffer(raw, dtype=np.uint8)
    frame = cv2.imdecode(encoded, cv2.IMREAD_COLOR)
    if frame is None:
        return jsonify(error="Invalid image frame."), 400

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    gray = cv2.equalizeHist(gray)

    faces = FACE_CASCADE.detectMultiScale(
        gray, scaleFactor=1.1, minNeighbors=5, minSize=(70, 70)
    )

    if len(faces) == 0:
        return jsonify(
            face_detected=False,
            eyes_detected=0,
            status="no_face",
            message="No face detected. Sit in front of the camera."
        )

    # Use the largest detected face to reduce interference from background faces.
    x, y, w, h = max(faces, key=lambda box: box[2] * box[3])
    face_gray = gray[y:y + h, x:x + w]

    # Restrict eye search to the upper part of the face.
    upper_face = face_gray[: int(h * 0.70), :]
    eyes = EYE_CASCADE.detectMultiScale(
        upper_face, scaleFactor=1.1, minNeighbors=8, minSize=(15, 15)
    )

    eye_count = len(eyes)
    return jsonify(
        face_detected=True,
        eyes_detected=eye_count,
        status="eyes_visible" if eye_count >= 2 else "eyes_not_detected",
        message="Face and eyes detected." if eye_count >= 2
                else "Eyes not clearly detected. Checking for prolonged closure."
    )


@app.errorhandler(413)
def too_large(_error):
    return jsonify(error="Frame is too large. Reduce camera resolution."), 413


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
