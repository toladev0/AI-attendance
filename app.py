import streamlit as st
import cv2
import os
import pandas as pd
import shutil
import sqlite3
from datetime import datetime
from io import BytesIO

from database import (
    init_db,
    mark_attendance,
    add_student,
    get_students,
    delete_student,
    get_today
)

from recognition import recognize_face, load_faces


# ================= INIT =================
init_db()
load_faces()

st.set_page_config(page_title="School Attendance System", layout="wide")

# session state
if "run" not in st.session_state:
    st.session_state.run = False

if "reg_cam" not in st.session_state:
    st.session_state.reg_cam = False

if "captured_frame" not in st.session_state:
    st.session_state.captured_frame = None

if "seen" not in st.session_state:
    st.session_state.seen = set()

today = str(datetime.now().date())


# ================= SIDEBAR =================
st.sidebar.title("🏫 School System")

page = st.sidebar.radio(
    "Menu",
    [
        "🎥 Camera",
        "🧑‍🎓 Register Student",
        "📋 Student List",
        "📊 Attendance List",
        "📁 Export",
        "⚙️ Settings"
    ]
)


# ================= CAMERA =================
def camera():
    st.title("🎥 Camera Attendance")

    c1, c2 = st.columns(2)

    with c1:
        if st.button("▶ Start Camera"):
            st.session_state.run = True
            st.session_state.seen = set()

    with c2:
        if st.button("⏹ Stop Camera"):
            st.session_state.run = False
            st.session_state.seen = set()

    frame_box = st.empty()
    cap = cv2.VideoCapture(0)

    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )

    frame_skip = 2
    i = 0
    last_faces = []

    while st.session_state.run:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        i += 1

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        if i % frame_skip == 0:
            faces = face_cascade.detectMultiScale(rgb, 1.2, 5)
            last_faces = []

            for (x, y, w, h) in faces:
                face = rgb[y:y+h, x:x+w]

                name, sid = recognize_face(face)

                # ===== FIX DUPLICATE ATTENDANCE =====
                if name != "Unknown" and sid not in st.session_state.seen:
                    st.session_state.seen.add(sid)

                    mark_attendance(
                        sid,
                        name,
                        today,
                        datetime.now().strftime("%H:%M:%S")
                    )

                last_faces.append((x, y, w, h, name))

        for (x, y, w, h, name) in last_faces:
            color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
            cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
            cv2.putText(frame, name, (x, y-10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

        frame_box.image(frame, channels="BGR", use_container_width=True)

    cap.release()


# ================= REGISTER =================
def register():
    st.title("🧑‍🎓 Register Student")

    sid = st.text_input("Student ID")
    name = st.text_input("Name")

    st.markdown("## 📸 Camera Capture")

    c1, c2 = st.columns(2)

    with c1:
        if st.button("▶ Open Camera"):
            st.session_state.reg_cam = True

    with c2:
        if st.button("📸 Capture Photo"):
            st.session_state.capture_now = True

    frame_box = st.empty()
    cap = cv2.VideoCapture(0)

    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )

    while st.session_state.reg_cam:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        faces = face_cascade.detectMultiScale(rgb, 1.3, 5)

        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)

        frame_box.image(frame, channels="BGR", use_container_width=True)

        if st.session_state.get("capture_now", False):
            st.session_state.captured_frame = frame.copy()
            st.session_state.reg_cam = False
            st.session_state.capture_now = False
            break

    cap.release()

    photos = st.file_uploader(
        "Upload Images (optional)",
        type=["jpg", "png", "jpeg"],
        accept_multiple_files=True
    )

    if st.button("📌 Register Student"):

        if not sid or not name:
            st.error("Fill all fields")
            return

        folder = f"known_faces/{sid}_{name}".replace(" ", "_")
        os.makedirs(folder, exist_ok=True)

        saved = 0

        if st.session_state.captured_frame is not None:
            cv2.imwrite(f"{folder}/camera.jpg", st.session_state.captured_frame)
            saved += 1

        if photos:
            for p in photos:
                with open(f"{folder}/{p.name}", "wb") as f:
                    f.write(p.read())
                saved += 1

        if saved == 0:
            st.error("Capture or upload image required")
            return

        add_student(sid, name)
        load_faces()

        st.session_state.captured_frame = None

        st.success("Student registered!")


# ================= STUDENT LIST =================
def student_list():
    st.title("📋 Student List")

    students = get_students()

    search = st.text_input("🔍 Search")

    if search:
        students = [
            s for s in students
            if search.lower() in s[0].lower() or search.lower() in s[1].lower()
        ]

    if not students:
        st.info("No students found")
        return

    df = pd.DataFrame(students, columns=["ID", "Name"])
    st.dataframe(df, use_container_width=True)

# ================= ATTENDANCE =================
def attendance_list():
    st.title("📊 Attendance List")

    data = get_today(today)

    if not data:
        st.info("No records today")
        return

    df = pd.DataFrame(data, columns=["SID", "Name", "Date", "IN", "OUT"])
    st.dataframe(df, use_container_width=True)


# ================= EXPORT =================
def export():
    st.title("📁 Export Attendance")

    data = get_today(today)

    if not data:
        st.warning("No data")
        return

    df = pd.DataFrame(data, columns=["SID", "Name", "Date", "IN", "OUT"])

    output = BytesIO()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False)

    st.download_button(
        "⬇ Download Excel",
        data=output.getvalue(),
        file_name=f"attendance_{today}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )


# ================= SETTINGS =================
def settings():
    st.title("⚙️ Settings")

    st.warning("⚠️ This will delete ALL data")

    confirm = st.text_input("Type RESET")

    if st.button("RESET SYSTEM"):

        if confirm != "RESET":
            st.error("Type RESET")
            return

        conn = sqlite3.connect("attendance.db")
        cur = conn.cursor()
        cur.execute("DELETE FROM students")
        cur.execute("DELETE FROM attendance")
        conn.commit()
        conn.close()

        if os.path.exists("known_faces"):
            shutil.rmtree("known_faces")
            os.makedirs("known_faces")

        st.session_state.run = False
        st.session_state.seen = set()
        st.session_state.captured_frame = None

        reset_face_db()
        load_faces()

        st.success("System reset complete")


# ================= ROUTER =================
if page == "🎥 Camera":
    camera()

elif page == "🧑‍🎓 Register Student":
    register()

elif page == "📋 Student List":
    student_list()

elif page == "📊 Attendance List":
    attendance_list()

elif page == "📁 Export":
    export()

elif page == "⚙️ Settings":
    settings()