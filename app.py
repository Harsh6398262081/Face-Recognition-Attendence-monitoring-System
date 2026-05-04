from flask import Flask, render_template, Response, request, redirect, session, send_file
import cv2
import face_recognition
import pickle
import pandas as pd
from datetime import datetime
import os
import pyttsx3
import threading

engine = pyttsx3.init()

def speak(text):
    def run():
        engine.say(text)
        engine.runAndWait()
    threading.Thread(target=run).start()

app = Flask(__name__)
app.secret_key = "secret123"

# 🔐 API KEY (optional)
API_KEY = "mysecret123"

# Camera
camera = cv2.VideoCapture(0)
camera.set(3, 640)
camera.set(4, 480)

process_this_frame = True
encodings_cache = None


# =========================
# 🔥 LOAD ENCODINGS (CACHE)
# =========================
def load_encodings():
    global encodings_cache

    if encodings_cache is not None:
        return encodings_cache

    if not os.path.exists("encodings.pickle"):
        encodings_cache = {"encodings": [], "names": []}
        return encodings_cache

    try:
        with open("encodings.pickle", "rb") as f:
            encodings_cache = pickle.load(f)
    except:
        encodings_cache = {"encodings": [], "names": []}

    return encodings_cache


def reset_cache():
    global encodings_cache
    encodings_cache = None


# =========================
# 🔥 ATTENDANCE FUNCTION
# =========================
def mark_attendance(name):

    file = "attendance.csv"

    now = datetime.now()
    date = now.strftime("%d-%m-%Y")
    time = now.strftime("%H:%M:%S")
    day = now.strftime("%A")

    status = "On Time" if now.hour < 10 else "Late"

    try:
        df = pd.read_csv(file)
    except:
        df = pd.DataFrame(columns=["Name","Date","Day","Time","Status"])

    if ((df["Name"] == name) & (df["Date"] == date)).any():
        return "ALREADY", status

    new = pd.DataFrame([[name, date, day, time, status]],
                       columns=["Name","Date","Day","Time","Status"])

    df = pd.concat([df, new])
    df.to_csv(file, index=False)

    return "MARKED", status


# =========================
# 🎥 CAMERA STREAM
# =========================
def generate_frames():
    global process_this_frame

    while True:

        success, frame = camera.read()
        if not success:
            break

        small = cv2.resize(frame, (0, 0), fx=0.5, fy=0.5)
        rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)

        boxes = []
        results = []

        data = load_encodings()

        if process_this_frame and len(data["encodings"]) > 0:

            boxes = face_recognition.face_locations(rgb)
            encodings = face_recognition.face_encodings(rgb, boxes)

            for encoding in encodings:

                matches = face_recognition.compare_faces(
                    data["encodings"], encoding)

                name = "Unknown"
                status_text = ""
                color = (0, 0, 255)

                if True in matches:

                    name = data["names"][matches.index(True)]
                    result, status = mark_attendance(name)

                    if result == "MARKED":
                        status_text = f"{status}"
                        color = (0, 255, 0)
                    else:
                        status_text = "Already Done"
                        color = (0, 165, 255)

                else:
                    os.makedirs("unknown_faces", exist_ok=True)
                    cv2.imwrite(f"unknown_faces/{cv2.getTickCount()}.jpg", frame)
                    status_text = "Unknown"

                results.append((name, status_text, color))

        process_this_frame = not process_this_frame

        for (top, right, bottom, left), (name, status_text, color) in zip(boxes, results):

            top *= 2
            right *= 2
            bottom *= 2
            left *= 2

            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)

            cv2.putText(frame, name, (left, top - 25),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

            cv2.putText(frame, status_text, (left, top - 5),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

        ret, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')


# =========================
# 📷 REGISTER STUDENT
# =========================
def register_student(name):

    os.makedirs("faces", exist_ok=True)
    path = f"faces/{name}"
    os.makedirs(path, exist_ok=True)

    encodings_new = []
    count = 0

    cam = cv2.VideoCapture(0)

    while count < 5:
        ret, frame = cam.read()

        if ret:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            boxes = face_recognition.face_locations(rgb)
            encodings = face_recognition.face_encodings(rgb, boxes)

            for e in encodings:
                encodings_new.append(e)

            cv2.imwrite(f"{path}/{count}.jpg", frame)
            count += 1

    cam.release()

    # Save encodings
    if os.path.exists("encodings.pickle"):
        try:
            with open("encodings.pickle", "rb") as f:
                data = pickle.load(f)
        except:
            data = {"encodings": [], "names": []}
    else:
        data = {"encodings": [], "names": []}

    data["encodings"].extend(encodings_new)
    data["names"].extend([name]*len(encodings_new))

    with open("encodings.pickle", "wb") as f:
        pickle.dump(data, f)

    reset_cache()


# =========================
# 🔐 LOGIN
# =========================
@app.route('/login', methods=["GET","POST"])
def login():
    if request.method == "POST":
        if request.form["username"] == "admin" and request.form["password"] == "1234":
            session["user"] = "admin"
            return redirect("/")
        else:
            return "Invalid Login"
    return render_template("login.html")


@app.route('/logout')
def logout():
    session.pop("user", None)
    return redirect("/login")


# =========================
# 🏠 HOME
# =========================
@app.route('/')
def index():
    if "user" not in session:
        return redirect("/login")
    return render_template("index.html")


@app.route('/video')
def video():
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')


# =========================
# ➕ REGISTER ROUTE
# =========================
@app.route('/register', methods=["POST"])
def register():
    name = request.form["name"]
    register_student(name)

    return redirect("/")  # 🔥 IMPORTANT (no page change)

# =========================
# 📊 DASHBOARD
# =========================
@app.route('/dashboard')
def dashboard():

    if not os.path.exists("attendance.csv"):
        data = []
    else:
        df = pd.read_csv("attendance.csv")
        data = df.values.tolist()

    return render_template("dashboard.html", data=data)


# =========================
# 📥 DOWNLOAD
# =========================
@app.route('/download')
def download():

    df = pd.read_csv("attendance.csv")
    df.to_excel("attendance.xlsx", index=False)

    return send_file("attendance.xlsx", as_attachment=True)


# =========================
# 🚀 RUN
# =========================
if __name__ == "__main__":
    app.run(debug=True)
