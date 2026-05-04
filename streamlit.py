import streamlit as st
import cv2
import face_recognition
import pickle
import pandas as pd
import os
from datetime import datetime

st.set_page_config(page_title="Face Attendance System", layout="wide")

st.title("🎓 Face Recognition Attendance System")

# Sidebar
menu = st.sidebar.selectbox("Menu", ["Home", "Register Student", "Dashboard"])

# Load encodings
def load_encodings():
    if not os.path.exists("encodings.pickle"):
        return {"encodings": [], "names": []}
    try:
        with open("encodings.pickle", "rb") as f:
            return pickle.load(f)
    except:
        return {"encodings": [], "names": []}


# Attendance function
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
        return "Already Marked"

    new = pd.DataFrame([[name,date,day,time,status]],
                       columns=["Name","Date","Day","Time","Status"])

    df = pd.concat([df,new])
    df.to_csv(file,index=False)

    return f"Marked ({status})"


# 🏠 HOME (LIVE CAMERA)
if menu == "Home":

    st.subheader("📸 Live Attendance Camera")

    run = st.checkbox("Start Camera")

    FRAME_WINDOW = st.image([])

    camera = cv2.VideoCapture(0)

    data = load_encodings()

    while run:
        ret, frame = camera.read()

        if not ret:
            st.error("Camera not working")
            break

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        boxes = face_recognition.face_locations(rgb)
        encodings = face_recognition.face_encodings(rgb, boxes)

        for encoding, box in zip(encodings, boxes):

            matches = face_recognition.compare_faces(data["encodings"], encoding)

            name = "Unknown"

            if True in matches:
                name = data["names"][matches.index(True)]
                result = mark_attendance(name)
                label = f"{name} - {result}"
            else:
                label = "Unknown"

            top, right, bottom, left = box

            cv2.rectangle(frame,(left,top),(right,bottom),(0,255,0),2)
            cv2.putText(frame,label,(left,top-10),
                        cv2.FONT_HERSHEY_SIMPLEX,0.7,(0,255,0),2)

        FRAME_WINDOW.image(frame, channels="BGR")

    camera.release()


# ➕ REGISTER
elif menu == "Register Student":

    st.subheader("➕ Register New Student")

    name = st.text_input("Enter Name")

    if st.button("Capture Face"):

        os.makedirs("faces", exist_ok=True)
        path = f"faces/{name}"
        os.makedirs(path, exist_ok=True)

        camera = cv2.VideoCapture(0)

        encodings_new = []
        count = 0

        st.info("Capturing 5 images...")

        while count < 5:
            ret, frame = camera.read()

            if ret:
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                boxes = face_recognition.face_locations(rgb)
                encodings = face_recognition.face_encodings(rgb, boxes)

                for e in encodings:
                    encodings_new.append(e)

                cv2.imwrite(f"{path}/{count}.jpg", frame)
                count += 1

        camera.release()

        # Save encodings
        if os.path.exists("encodings.pickle"):
            with open("encodings.pickle", "rb") as f:
                data = pickle.load(f)
        else:
            data = {"encodings": [], "names": []}

        data["encodings"].extend(encodings_new)
        data["names"].extend([name]*len(encodings_new))

        with open("encodings.pickle", "wb") as f:
            pickle.dump(data, f)

        st.success(f"{name} Registered Successfully!")


# 📊 DASHBOARD
elif menu == "Dashboard":

    st.subheader("📊 Attendance Dashboard")

    if os.path.exists("attendance.csv"):
        df = pd.read_csv("attendance.csv")

        st.dataframe(df)

        st.subheader("📈 Statistics")
        st.bar_chart(df["Status"].value_counts())

        # Download
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button("Download CSV", csv, "attendance.csv")

    else:
        st.warning("No attendance data yet")