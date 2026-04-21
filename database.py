import sqlite3

DB = "attendance.db"


def init_db():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS students (
        sid TEXT PRIMARY KEY,
        name TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        sid TEXT,
        name TEXT,
        date TEXT,
        in_time TEXT,
        out_time TEXT
    )
    """)

    conn.commit()
    conn.close()


def add_student(sid, name):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("INSERT OR REPLACE INTO students VALUES (?,?)", (sid, name))
    conn.commit()
    conn.close()


def get_students():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("SELECT sid, name FROM students")
    data = cur.fetchall()
    conn.close()
    return data


def update_student(old_sid, sid, name):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("UPDATE students SET sid=?, name=? WHERE sid=?", (sid, name, old_sid))
    conn.commit()
    conn.close()


def delete_student(sid):
    conn = sqlite3.connect("attendance.db")
    cur = conn.cursor()

    cur.execute("DELETE FROM students WHERE sid=?", (sid,))
    cur.execute("DELETE FROM attendance WHERE sid=?", (sid,))  # IMPORTANT

    conn.commit()
    conn.close()


def mark_attendance(sid, name, date, time):
    conn = sqlite3.connect("attendance.db")
    cur = conn.cursor()

    # check if already exists today
    cur.execute("""
        SELECT id, in_time, out_time 
        FROM attendance 
        WHERE sid=? AND date=?
    """, (sid, date))

    row = cur.fetchone()

    # CASE 1: first time → IN
    if not row:
        cur.execute("""
            INSERT INTO attendance (sid, name, date, in_time, out_time)
            VALUES (?, ?, ?, ?, NULL)
        """, (sid, name, date, time))

    else:
        record_id, in_time, out_time = row

        # CASE 2: exists but no OUT → set OUT
        if out_time is None:
            cur.execute("""
                UPDATE attendance 
                SET out_time=?
                WHERE id=?
            """, (time, record_id))

    conn.commit()
    conn.close()


def get_today(date):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    cur.execute("""
    SELECT sid, name, date, in_time, out_time
    FROM attendance
    WHERE date=?
    """, (date,))

    data = cur.fetchall()
    conn.close()
    return data 