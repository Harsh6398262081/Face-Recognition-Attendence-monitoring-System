import pandas as pd
from datetime import datetime
from voice import speak

def mark_attendance(name):

    file = "attendance.csv"

    now = datetime.now()

    date = now.strftime("%d-%m-%Y")
    time = now.strftime("%H:%M:%S")
    day = now.strftime("%A")

    hour = now.hour

    # Status logic
    if hour < 10:
        status = "On Time"
    else:
        status = "Late"

    try:
        df = pd.read_csv(file)
    except:
        df = pd.DataFrame(columns=["Name","Date","Day","Time","Status"])

    # Already marked
    if ((df["Name"] == name) & (df["Date"] == date)).any():
        speak(f"{name}, attendance already marked")
        return "ALREADY", status

    # New entry
    new = pd.DataFrame([[name, date, day, time, status]],
                       columns=["Name","Date","Day","Time","Status"])

    df = pd.concat([df, new])
    df.to_csv(file, index=False)

    speak(f"{name}, attendance marked {status}")

    return "MARKED", status