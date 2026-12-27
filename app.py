from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from pathlib import Path

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
DB_PATH = Path(__file__).with_name("database.db")

# এই তালিকাটি প্রতিটি প্রজেক্টের নিজস্ব তথ্যের ঘর নির্ধারণ করে।
APP_TITLE = 'Library Management System'
TABLE_NAME = 'books'
FIELDS = [('title', 'বইয়ের নাম'), ('author', 'লেখক'), ('isbn', 'ISBN'), ('category', 'বিভাগ'), ('quantity', 'কপি সংখ্যা'), ('status', 'অবস্থা')]


def get_db():
    """SQLite ডেটাবেজে সংযোগ তৈরি করে।"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """প্রথমবার চালালে টেবিল তৈরি করে।"""
    columns = ", ".join(f'"{key}" TEXT NOT NULL DEFAULT ""' for key, label in FIELDS)
    with get_db() as conn:
        conn.execute(
            f'CREATE TABLE IF NOT EXISTS "{TABLE_NAME}" '
            f'(id INTEGER PRIMARY KEY AUTOINCREMENT, {columns}, created_at TEXT DEFAULT CURRENT_TIMESTAMP)'
        )


@app.route("/")
def index():
    """সব রেকর্ড দেখায়; q থাকলে সার্চ করে।"""
    q = request.args.get("q", "").strip()
    columns = [key for key, label in FIELDS]
    with get_db() as conn:
        if q:
            where = " OR ".join(f'"{col}" LIKE ?' for col in columns)
            params = [f"%{q}%"] * len(columns)
            records = conn.execute(
                f'SELECT * FROM "{TABLE_NAME}" WHERE {where} ORDER BY id DESC', params
            ).fetchall()
        else:
            records = conn.execute(
                f'SELECT * FROM "{TABLE_NAME}" ORDER BY id DESC'
            ).fetchall()
    return render_template("index.html", title=APP_TITLE, fields=FIELDS,
                           records=records, q=q)


@app.route("/add", methods=["POST"])
def add():
    values = [request.form.get(key, "").strip() for key, label in FIELDS]
    if not any(values):
        flash("কমপক্ষে একটি ঘরে তথ্য লিখুন।", "error")
        return redirect(url_for("index"))
    columns = ", ".join(f'"{key}"' for key, label in FIELDS)
    placeholders = ", ".join("?" for _ in FIELDS)
    with get_db() as conn:
        conn.execute(
            f'INSERT INTO "{TABLE_NAME}" ({columns}) VALUES ({placeholders})', values
        )
    flash("নতুন তথ্য সফলভাবে যোগ হয়েছে।", "success")
    return redirect(url_for("index"))


@app.route("/edit/<int:record_id>", methods=["GET", "POST"])
def edit(record_id):
    with get_db() as conn:
        record = conn.execute(
            f'SELECT * FROM "{TABLE_NAME}" WHERE id = ?', (record_id,)
        ).fetchone()
        if record is None:
            flash("রেকর্ডটি পাওয়া যায়নি।", "error")
            return redirect(url_for("index"))
        if request.method == "POST":
            values = [request.form.get(key, "").strip() for key, label in FIELDS]
            assignments = ", ".join(f'"{key}" = ?' for key, label in FIELDS)
            conn.execute(
                f'UPDATE "{TABLE_NAME}" SET {assignments} WHERE id = ?',
                values + [record_id]
            )
            flash("তথ্য আপডেট হয়েছে।", "success")
            return redirect(url_for("index"))
    return render_template("edit.html", title=APP_TITLE, fields=FIELDS, record=record)


@app.route("/delete/<int:record_id>", methods=["POST"])
def delete(record_id):
    with get_db() as conn:
        conn.execute(f'DELETE FROM "{TABLE_NAME}" WHERE id = ?', (record_id,))
    flash("রেকর্ড মুছে ফেলা হয়েছে।", "success")
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
