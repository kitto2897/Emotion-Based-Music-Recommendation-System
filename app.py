from flask import Flask, render_template, request, jsonify
import sqlite3
import os
import cv2
from fer import FER
import speech_recognition as sr

app = Flask(__name__)

DB_PATH = "songs.db"

# -------- EMOTION MATCH FUNCTION --------
def match_emotion(text):
    text = text.lower()
    if "happy" in text:
        return "Happy"
    elif "sad" in text:
        return "Sad"
    elif "angry" in text:
        return "Angry"
    elif "neutral" in text:
        return "Neutral"
    elif "motivated" in text or "motivation" in text:
        return "Motivated"
    elif "trending" in text:
        return "Trending"
    else:
        return "Neutral"


# -------- CAMERA EMOTION --------
def detect_emotion():
    detector = FER(mtcnn=True)
    cap = cv2.VideoCapture(0)

    cv2.namedWindow("Emotion Detection", cv2.WINDOW_NORMAL)
    cv2.setWindowProperty("Emotion Detection", cv2.WND_PROP_TOPMOST, 1)

    final_emotion = None

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        results = detector.detect_emotions(frame)

        for face in results:
            x, y, w, h = face["box"]
            emotion, _ = max(face["emotions"].items(), key=lambda item: item[1])
            emotion = emotion.capitalize()
            final_emotion = emotion

            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(frame, emotion, (x, y - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

        cv2.imshow("Emotion Detection", frame)
        cv2.setWindowProperty("Emotion Detection", cv2.WND_PROP_TOPMOST, 1)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

    if final_emotion is None:
        final_emotion = "Neutral"
    return final_emotion


# -------- VOICE EMOTION --------
def voice_detect():
    r = sr.Recognizer()

    try:
        with sr.Microphone() as source:
            r.adjust_for_ambient_noise(source, duration=1)
            audio = r.listen(source, timeout=5)

        text = r.recognize_google(audio)
        mood = match_emotion(text)
        return mood

    except:
        return "Neutral"


# -------- DATABASE HELPERS --------
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # allow song["name"], etc.
    return conn


def get_playlist_db(mood):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM songs WHERE mood = ?", (mood,))
    songs = [row["name"] for row in cursor.fetchall()]
    conn.close()
    return songs


# -------- ROUTES --------

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/get_playlist", methods=["POST"])
def get_playlist():
    mood = request.form.get("mood")
    songs = get_playlist_db(mood)
    return jsonify(songs)


@app.route("/camera")
def camera():
    mood = detect_emotion()
    return jsonify({"mood": mood})


@app.route("/voice")
def voice():
    mood = voice_detect()
    return jsonify({"mood": mood})


if __name__ == "__main__":
    app.run(debug=True)