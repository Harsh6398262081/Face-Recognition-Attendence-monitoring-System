import cv2
import face_recognition
import pickle
import os
from attendance import mark_attendance

camera = cv2.VideoCapture(0)
camera.set(3, 640)
camera.set(4, 480)

process_this_frame = True

# CACHE
encodings_cache = None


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
                    # Unknown face save
                    if not os.path.exists("unknown_faces"):
                        os.makedirs("unknown_faces")

                    cv2.imwrite(
                        f"unknown_faces/{cv2.getTickCount()}.jpg", frame)

                    status_text = "Unknown"

                results.append((name, status_text, color))

        process_this_frame = not process_this_frame

        # Draw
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