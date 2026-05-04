import cv2
import os
import pickle
import face_recognition
from database import cursor, conn
from voice import speak
import camera

register_camera = cv2.VideoCapture(0)


def generate_register_frames():
    while True:
        success, frame = register_camera.read()
        if not success:
            break

        ret, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()

        yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n'+frame+b'\r\n')


def register_student(name, student_id, department):

    os.makedirs("faces", exist_ok=True)

    student_path = os.path.join("faces", name)
    os.makedirs(student_path, exist_ok=True)

    cursor.execute("INSERT INTO students VALUES (?,?,?)",
                   (name, student_id, department))
    conn.commit()

    encodings_new = []
    count = 0

    while count < 5:

        ret, frame = register_camera.read()

        if ret:

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            boxes = face_recognition.face_locations(rgb)
            encodings = face_recognition.face_encodings(rgb, boxes)

            for e in encodings:
                encodings_new.append(e)

            cv2.imwrite(f"{student_path}/{count}.jpg", frame)

            count += 1

    # Load old encodings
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

    # Reset cache
    camera.reset_cache()

    speak("Registration successful")