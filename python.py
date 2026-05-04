from flask import Flask, render_template, Response, request, redirect, session, send_file
from camera import generate_frames
from register import generate_register_frames, register_student
import pandas as pd
import os

app = Flask(__name__)
app.secret_key = "secret123"

# 🔐 LOGIN
@app.route('/login', methods=["GET","POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "1234":
            session["user"] = username
            return redirect("/")
        else:
            return "Invalid Login"

    return render_template("login.html")


@app.route('/logout')
def logout():
    session.pop("user", None)
    return redirect("/login")


# 🏠 HOME
@app.route('/')
def index():
    if "user" not in session:
        return redirect("/login")
    return render_template("index.html")


# 🎥 ATTENDANCE CAMERA
@app.route('/video')
def video():
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')


# 📷 REGISTER PAGE
@app.route('/register')
def register():
    return render_template("register.html")


# 📷 REGISTER CAMERA
@app.route('/register_video')
def register_video():
    return Response(generate_register_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')


# 📸 CAPTURE STUDENT
@app.route('/capture', methods=["POST"])
def capture():

    name = request.form["name"]
    student_id = request.form["student_id"]
    department = request.form["department"]

    register_student(name, student_id, department)

    return "<script>alert('Registration Successful');window.location='/'</script>"


# 📊 DASHBOARD (VIEW ATTENDANCE)
@app.route('/dashboard')
def dashboard():

    if not os.path.exists("attendance.csv"):
        data = []
    else:
        df = pd.read_csv("attendance.csv")
        data = df.values.tolist()

    return render_template("dashboard.html", data=data)


# 📥 DOWNLOAD EXCEL
@app.route('/download')
def download():

    df = pd.read_csv("attendance.csv")
    df.to_excel("attendance.xlsx", index=False)

    return send_file("attendance.xlsx", as_attachment=True)


# 🚀 RUN
if __name__ == "__main__":
    app.run(debug=True)