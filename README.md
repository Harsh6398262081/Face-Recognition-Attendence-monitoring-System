# 🎓 Face Recognition Attendance Monitoring System

## 📌 Project Overview

The **Face Recognition Attendance Monitoring System** is an automated solution that uses computer vision to mark attendance in real-time. It replaces traditional manual methods with a fast, secure, and contactless system.

The system detects and recognizes faces using a webcam and automatically records attendance with **date, day, time, and status (On-Time/Late)**.

---

## 🚀 Features

* 🎥 Real-time face detection & recognition
* 🧑‍🎓 Student registration using camera
* 📅 Automatic attendance marking
* ⏰ Late / On-Time detection
* 📊 Attendance dashboard
* 📥 Download attendance in Excel format
* 🔊 Voice feedback (registration & attendance)
* 🚫 Unknown face detection & storage
* 🔐 Admin login system
* ⚡ Fast processing using caching

---

## 🛠️ Technologies Used

* **Programming Language:** Python
* **Framework:** Flask
* **Libraries:**

  * OpenCV
  * face_recognition
  * NumPy
  * Pandas
  * pyttsx3
  * OpenPyXL

---

## 📁 Project Structure

```
Face-Recognition-Attendance-Monitoring-System/
│
├── app.py
├── encodings.pickle
├── attendance.csv
├── requirements.txt
│
├── faces/
├── unknown_faces/
│
├── templates/
│   ├── index.html
│   ├── login.html
│   ├── dashboard.html
│
```

---

## ⚙️ Installation & Setup

### 🔹 Step 1: Clone Repository

```
git clone https://github.com/Harsh6398262081/Face-Recognition-Attendence-monitoring-System.git
cd Face-Recognition-Attendence-monitoring-System
```

---

### 🔹 Step 2: Create Virtual Environment

```
python -m venv my_venv
my_venv\Scripts\activate
```

---

### 🔹 Step 3: Install Dependencies

```
pip install -r requirements.txt
```

---

### 🔹 Step 4: Run Application

```
python app.py
```

---

### 🔹 Step 5: Open in Browser

```
http://127.0.0.1:5000
```

---

## 🔐 Login Credentials

```
Username: admin
Password: 1234
```

---

## 📊 How It Works

1. User logs into the system
2. Camera starts automatically
3. Register student (captures face images)
4. System encodes face data
5. When student appears → face recognized
6. Attendance marked automatically
7. Data stored in CSV file
8. Dashboard shows records

---

## 📷 Output

* Live camera feed with face detection
* Attendance dashboard with records
* Excel report download

---

## ⚠️ Important Notes

* Ensure webcam is connected
* Good lighting improves accuracy
* First register at least one student
* Delete `attendance.csv` if format issues occur

---

## 🚀 Future Enhancements

* Cloud deployment
* Mobile app integration
* AI-based analytics dashboard
* Multi-camera support
* Email/SMS notifications

---

## 👨‍💻 Author

**Harsh Kumar**
GitHub: https://github.com/Harsh6398262081

---

## ⭐ Conclusion

This project demonstrates the use of **Artificial Intelligence and Computer Vision** in real-world applications, providing a **smart, efficient, and secure attendance system**.

---
