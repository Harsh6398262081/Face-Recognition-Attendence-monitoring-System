from flask import request, redirect, session

def login_user():
    if request.form["username"]=="admin" and request.form["password"]=="1234":
        session["user"]="admin"
        return True
    return False